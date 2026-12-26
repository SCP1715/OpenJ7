#!/usr/bin/env python3
"""Связывает CTM .j7-дескрипторы с адресами из SDCC linker metadata."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
import sys
from pathlib import Path
from typing import Any

from calibration_export_common import (
    CALIBRATION_LINKER_ALIASES, DEFAULT_IHX, DEFAULT_LINK_MAP,
    DEFAULT_MANIFEST, DEFAULT_REF,
    DEFAULT_SOURCE_BIN, DEFAULT_SYMBOLS, DMRV_CELL_COUNT,
    DMRV_RECORD_INDEX, DMRV_SOURCE_HIGH_BYTE,
    DMRV_SOURCE_LOW_BYTE, EXCLUDED_CALIBRATION_RECORD_INDICES,
    FLAG_STORAGE_BASE, atomic_write,
    collect_linked_image, load_linked_addresses, parse_ihx, sha256,
    relocated_flag_addresses, validate_image_extents,
)


XOR_KEY = 0x28A6FBB8
CALIBRATION_DISPLAY_NAME_OVERRIDES = {
    "Calibration_Injector_Static_Coefficient_Bytes":
        "Статическая производительность форсунок",
}
AXIS_ADDRESS_RE = re.compile(r"(?<=-)([0-9A-Fa-f]{4})(?=-|$)")
CALIBRATION_ADDRESS_ALIASES = CALIBRATION_LINKER_ALIASES
ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OPENOLT_CAPTURE_MAP = (
    ROOT / "docs/spec/_generated/openolt_capture_ram_ids.json"
)
sys.path.insert(0, str(ROOT / "tools/spec-extract"))
import j7_parser  # noqa: E402


def get_records(template: Path) -> tuple[dict[str, Any], bytes]:
    report = j7_parser.parse_file(template)
    data = template.read_bytes()
    if not report.get("supported_container") or report.get("warnings"):
        raise ValueError("Шаблон .j7 не прошёл проверку контейнера")
    if report.get("version") != {"major": 3, "minor": 1}:
        raise ValueError("Экспорт поддерживает только ordinary CTP CTM 3.1")
    if report.get("trailing_bytes") != 0:
        raise ValueError("В .j7 есть неразобранные хвостовые байты")
    return report, data


def write_fixed_string(buffer: bytearray, offset: int, width: int,
                       value: str) -> None:
    raw = value.encode("cp1251")
    if len(raw) > width:
        raise ValueError(f"Строка {value!r} длиннее поля CTM ({width} байт)")
    buffer[offset] = len(raw)
    buffer[offset + 1:offset + 1 + width] = raw.ljust(width, b"\0")


def encode_integer_as_f64(value: int) -> bytes:
    """Кодирует целый предел в поле IEEE-754 без вычислений с float."""
    if value < 0:
        raise ValueError("Скалярные пределы должны быть неотрицательными")
    if value == 0:
        return struct.pack("<Q", 0)
    exponent = value.bit_length() - 1
    significand = value << (52 - exponent)
    fraction = significand - (1 << 52)
    encoded = ((exponent + 1023) << 52) | fraction
    return struct.pack("<Q", encoded)


def write_identity_conversion(record_bytes: bytearray,
                              conversion_offset: int) -> None:
    """Задаёт преобразование raw↔physical 1:1 для целочисленных OpenJ7 записей."""
    record_bytes[conversion_offset:conversion_offset + 48] = bytes(48)
    struct.pack_into("<5d", record_bytes, conversion_offset,
                     1.0, 0.0, 0.0, 1.0, 0.0)


def allocate_openj7_compare_id(symbol: str, used_ids: set[int]) -> int:
    """Выдаёт стабильный ID, отделяющий relocated-карту от профиля J7ESA."""
    compare_id = int.from_bytes(
        hashlib.sha256(symbol.encode("ascii")).digest()[:4], "little")
    while compare_id in used_ids:
        compare_id = (compare_id + 1) & 0xFFFFFFFF
    used_ids.add(compare_id)
    return compare_id


def append_openj7_map(output: bytes, template: bytes,
                      report: dict[str, Any], item: dict[str, Any],
                      address: int,
                      used_compare_ids: set[int] | None = None
                      ) -> tuple[bytes, dict[str, Any]]:
    """Добавляет одномерный дескриптор калибровки OpenJ7."""
    values = item.get("values")
    value_count = len(values) if isinstance(values, list) else 0
    c_type = item.get("c_type")
    const_type = {"uint8_t": 0, "int8_t": 1}.get(c_type)
    limits = {"uint8_t": (0, 0xFF), "int8_t": (-0x80, 0x7F)}
    if (item.get("kind", "map") != "map" or const_type is None
            or value_count <= 0 or int(item.get("size_bytes", 0)) != value_count
            or int(item.get("height", 1)) != 1
            or int(item.get("width", value_count)) != value_count):
        raise ValueError("Некорректная дополнительная одномерная калибровка OpenJ7")
    minimum, maximum = limits[c_type]
    if any(not isinstance(value, int) or value < minimum or value > maximum
           for value in values):
        raise ValueError("Значения не помещаются в тип хранения калибровки")
    if (item.get("symbol") == "Map_Firing_Order"
            and (value_count not in (4, 8)
                 or sorted(values) != list(range(1, value_count + 1)))):
        raise ValueError("Некорректный порядок работы цилиндров")
    if address < 0 or address + value_count > 0x10000:
        raise ValueError("Адрес калибровки выходит за CODE C509")

    seed = next((record for record in report["records"]
                 if record.get("type") == 1
                 and record.get("const_type") == const_type), None)
    if seed is None:
        raise ValueError("В шаблоне .j7 нет подходящего 1D-дескриптора")
    record_start = int(seed["file_offset"], 16)
    payload_start = int(seed["payload_offset"], 16)
    record_end = payload_start + int(seed["record_length"])
    local_payload = payload_start - record_start
    record_bytes = bytearray(template[record_start:record_end])
    if len(record_bytes) != local_payload + int(seed["record_length"]):
        raise ValueError("Не удалось извлечь полный шаблон 1D-дескриптора")

    write_fixed_string(record_bytes, 0, 64, item["display_name"])
    record_bytes[65] = int(item.get("level", 1))
    record_bytes[66] = 1  # CTM record type 1: one-dimensional map
    used_ids = used_compare_ids
    if used_ids is None:
        used_ids = {
            int(record["compare_id"], 16)
            for record in report["records"] if record.get("compare_id")
        }
    compare_id = allocate_openj7_compare_id(item["symbol"], used_ids)
    struct.pack_into("<I", record_bytes, local_payload, compare_id)
    struct.pack_into("<I", record_bytes, local_payload + 4,
                     address ^ XOR_KEY)

    value_offset = local_payload + 16
    write_fixed_string(record_bytes, value_offset, 32, item["x_units"])
    write_fixed_string(record_bytes, value_offset + 33, 32,
                       item["value_units"])
    write_fixed_string(record_bytes, value_offset + 66, 255, "")
    axis_data_offset = value_offset + 322
    x_start = float(item.get("x_start", 1.0))
    x_end = float(item.get("x_end", value_count))
    value_start = float(item.get("lower_limit", 1.0))
    value_end = float(item.get("upper_limit", value_count))
    if x_end < x_start or value_end < value_start:
        raise ValueError("Invalid calibration axis limits")
    struct.pack_into("<H", record_bytes, axis_data_offset, value_count)
    struct.pack_into("<d", record_bytes, axis_data_offset + 4, x_start)
    struct.pack_into("<d", record_bytes, axis_data_offset + 12, x_end)
    struct.pack_into("<d", record_bytes, axis_data_offset + 21, value_start)
    struct.pack_into("<d", record_bytes, axis_data_offset + 29, value_end)
    struct.pack_into("<H", record_bytes, axis_data_offset + 2, 0)
    record_bytes[local_payload + 376] = const_type
    record_bytes[local_payload + 377] = 0
    write_identity_conversion(record_bytes, axis_data_offset + 42)

    result = output + bytes(record_bytes)
    return result, {
        "name": item["display_name"],
        "symbol": item["symbol"],
        "address": f"0x{address:04X}",
        "size_bytes": value_count,
        "values": item["values"],
        "record_index": len(report["records"]),
        "compare_id": f"0x{compare_id:08X}",
        "record_checksum": "copied opaque Cs tail; CTP validation remains required",
    }

def append_openj7_scalar(output: bytes, template: bytes,
                         report: dict[str, Any], item: dict[str, Any],
                         address: int,
                         used_compare_ids: set[int] | None = None
                         ) -> tuple[bytes, dict[str, Any]]:
    """Добавляет скалярный uint8-дескриптор пользовательской калибровки."""
    values = item.get("values")
    if (item.get("kind") != "scalar" or item.get("c_type") != "uint8_t"
            or int(item.get("size_bytes", 0)) != 1 or values is None
            or len(values) != 1 or not 0 <= values[0] <= 0xFF):
        raise ValueError("Некорректная пользовательская скалярная калибровка")
    if address < 0 or address + 1 > 0x10000:
        raise ValueError(f"Адрес {item['symbol']} выходит за CODE C509")

    seed = next((record for record in report["records"]
                 if record.get("type") == 3
                 and record.get("const_type") == 0), None)
    if seed is None:
        raise ValueError("В .j7 нет скалярного uint8-дескриптора для шаблона")
    record_start = int(seed["file_offset"], 16)
    payload_start = int(seed["payload_offset"], 16)
    record_end = payload_start + int(seed["record_length"])
    local_payload = payload_start - record_start
    record_bytes = bytearray(template[record_start:record_end])
    if len(record_bytes) != local_payload + int(seed["record_length"]):
        raise ValueError("Не удалось извлечь полный шаблон scalar-дескриптора")

    write_fixed_string(record_bytes, 0, 64, item["display_name"])
    record_bytes[65] = int(item.get("level", 1))
    record_bytes[66] = 3
    used_ids = used_compare_ids
    if used_ids is None:
        used_ids = {
            int(record["compare_id"], 16)
            for record in report["records"] if record.get("compare_id")
        }
    compare_id = allocate_openj7_compare_id(item["symbol"], used_ids)
    struct.pack_into("<I", record_bytes, local_payload, compare_id)
    struct.pack_into("<I", record_bytes, local_payload + 4,
                     address ^ XOR_KEY)

    value_offset = local_payload + 16
    write_fixed_string(record_bytes, value_offset, 16, item["units"])
    record_bytes[value_offset + 17:value_offset + 25] = \
        encode_integer_as_f64(int(item.get("lower_limit", 0)))
    record_bytes[value_offset + 25:value_offset + 33] = \
        encode_integer_as_f64(int(item.get("upper_limit", 255)))
    record_bytes[value_offset + 33] = 0
    record_bytes[value_offset + 34] = 0
    write_identity_conversion(record_bytes, value_offset + 35)

    result = output + bytes(record_bytes)
    return result, {
        "name": item["display_name"],
        "symbol": item["symbol"],
        "address": f"0x{address:04X}",
        "size_bytes": 1,
        "values": values,
        "record_index": len(report["records"]),
        "compare_id": f"0x{compare_id:08X}",
        "record_checksum": "copied opaque Cs tail; CTP validation remains required",
    }


def dmrv_source_table_bytes(source_image: bytes) -> bytes:
    end_low = DMRV_SOURCE_LOW_BYTE + DMRV_CELL_COUNT
    end_high = DMRV_SOURCE_HIGH_BYTE + DMRV_CELL_COUNT
    if len(source_image) < max(end_low, end_high):
        raise ValueError("Образ-источник не содержит обе плоскости тарировки ДМРВ")
    values = bytearray()
    for index in range(DMRV_CELL_COUNT):
        low = source_image[DMRV_SOURCE_LOW_BYTE + index]
        high = source_image[DMRV_SOURCE_HIGH_BYTE + index]
        values.extend(((high << 8) | low).to_bytes(2, "little"))
    return bytes(values)


def patch_dmrv_metadata(output: bytearray, record: dict[str, Any]) -> None:
    if record.get("type") != 1 or int(record["index"]) != DMRV_RECORD_INDEX:
        raise ValueError("Запись ДМРВ не соответствует ожидаемому CTM профилю")
    if (record.get("address_decoded") != "0xFFFFFF96"
            or record.get("const_type") != 6):
        raise ValueError("У записи ДМРВ неожиданны исходный маркер или тип хранения")
    payload_start = int(record["payload_offset"], 16)
    value_offset = payload_start + 16
    x_units_offset = value_offset
    x_axis_offset = value_offset + 66
    x_axis_data_offset = value_offset + 322
    points = int.from_bytes(output[x_axis_data_offset:x_axis_data_offset + 2], "little")
    if points != DMRV_CELL_COUNT:
        raise ValueError(f"Карта ДМРВ имеет неожиданную длину оси: {points}")

    # В экспортном BIN таблица представлена как обычные little-endian uint16.
    write_fixed_string(output, x_units_offset, 32, "ADC")
    write_fixed_string(output, x_axis_offset, 255, "")
    struct.pack_into("<d", output, x_axis_data_offset + 4, 0.0)
    struct.pack_into("<d", output, x_axis_data_offset + 12, 255.0)
    output[payload_start + 376] = 2


def patch_flag_addresses(output: bytearray, records: list[dict[str, Any]],
                         source_image: bytes, flag_base: int) -> list[dict[str, Any]]:
    addresses = relocated_flag_addresses(records, flag_base)
    for record in records:
        if record.get("type") != 4:
            continue
        payload_start = int(record["payload_offset"], 16)
        for slot, encoded in enumerate(record.get("address_entries_decoded", [])):
            source_address = int(encoded, 16)
            if source_address in (0, 0xFFFFFFFF):
                continue
            if source_address >= len(source_image):
                raise ValueError(
                    f"Флаг записи {record['index']} ссылается за исходный BIN: "
                    f"0x{source_address:X}"
                )
            target_address = addresses[source_address]
            field_offset = payload_start + 4 + slot * 4
            stored = target_address ^ XOR_KEY if slot == 0 else target_address
            output[field_offset:field_offset + 4] = stored.to_bytes(4, "little")

    return [
        {
            "source_address": f"0x{source_address:04X}",
            "export_address": f"0x{target_address:04X}",
            "value": f"0x{source_image[source_address]:02X}",
        }
        for source_address, target_address in addresses.items()
    ]


def patch_configuration_flag_labels(output: bytearray,
                                    records: list[dict[str, Any]],
                                    large_pcn_maps: bool) -> list[dict[str, Any]]:
    flags = [record for record in records
             if record.get("type") == 4
             and record.get("name", "").strip() == "Флаги комплектации"]
    if len(flags) != 1:
        raise ValueError("В шаблоне .j7 ожидалась одна группа флагов комплектации")
    record = flags[0]
    addresses = record.get("address_entries_decoded", [])
    if "0x00005F03" not in addresses:
        raise ValueError("В группе флагов комплектации нет слота CODE[0x5F03]")
    slot = addresses.index("0x00005F03")
    payload_start = int(record["payload_offset"], 16)
    labels_base = payload_start + 564
    labels = {
        3: "Синхронизация фаз по пропуску зажигания",
        4: "Поцилиндровая отсечка по оборотам",
        7: "Поцилиндровая отсечка Launch",
    }
    patched = []
    for bit, label in labels.items():
        offset = labels_base + (slot * 8 + bit) * 65
        if offset + 65 > payload_start + int(record["record_length"]):
            raise ValueError(f"Поле флага CODE[0x5F03].{bit} выходит за запись CTM")
        write_fixed_string(output, offset, 64, label)
        patched.append({"slot": slot, "bit": bit, "label": label})
    implemented_flag_labels = {
        0x5F01: {
            0: "Включать основной вентилятор при включении кондиционера",
            4: "Непрерывное самообучение по ДК",
            5: "Таблица самообучения по давлению",
        },
        0x6051: {2: "Соленоид наддува"},
        0x6052: {
            2: "Не применять коррекцию асинхронной подачи по ТОЖ",
            6: "Асинхронное обогащение при ускорении",
        },
    }
    record_end = payload_start + int(record["record_length"])
    for address, bit_labels in implemented_flag_labels.items():
        address_text = f"0x{address:08X}"
        if address_text not in addresses:
            raise ValueError(
                f"В группе флагов комплектации нет слота CODE[0x{address:04X}]")
        flag_slot = addresses.index(address_text)
        for bit, label in bit_labels.items():
            offset = labels_base + (flag_slot * 8 + bit) * 65
            if offset + 65 > record_end:
                raise ValueError(
                    f"Поле флага CODE[0x{address:04X}].{bit} выходит за запись CTM")
            write_fixed_string(output, offset, 64, label)
            patched.append({"slot": flag_slot, "address": address_text,
                            "bit": bit, "label": label})

    hidden_bits = {}
    if not large_pcn_maps:
        hidden_bits[0x5F02] = (3, 4)

    for address, bits in hidden_bits.items():
        address_text = f"0x{address:08X}"
        if address_text not in addresses:
            raise ValueError(
                f"В группе флагов комплектации нет слота CODE[0x{address:04X}]")
        flag_slot = addresses.index(address_text)
        for bit in bits:
            offset = labels_base + (flag_slot * 8 + bit) * 65
            if offset + 65 > record_end:
                raise ValueError(
                    f"Поле CODE[0x{address:04X}].{bit} выходит за запись CTM")
            write_fixed_string(output, offset, 64, "")
            patched.append({"slot": flag_slot, "address": address_text,
                            "bit": bit, "label": "", "hidden": True})
    return patched


def clear_large_pcn_flags(image: bytearray,
                          flag_rebindings: list[dict[str, Any]],
                          large_pcn_maps: bool) -> dict[str, Any]:
    """В малом профиле отключает оба селектора карт больше 16x16."""
    if large_pcn_maps:
        return {"enabled": True, "export_address": None,
                "cleared_mask": "0x00"}
    entry = next((item for item in flag_rebindings
                  if int(item["source_address"], 16) == 0x5F02), None)
    if entry is None:
        raise ValueError("Не перенесён байт выбора карт CODE[0x5F02]")
    address = int(entry["export_address"], 16)
    if address >= len(image):
        raise ValueError("Байт выбора больших карт выходит за экспортный BIN")
    mask = 0x18
    image[address] &= ~mask
    return {"enabled": False, "export_address": f"0x{address:04X}",
            "cleared_mask": f"0x{mask:02X}"}


def calibration_group_insertion_point(
        records: list[dict[str, Any]], template_size: int,
        folder_name: str) -> tuple[int, int]:
    folders = [record for record in records
               if record.get("type") == 0
               and record.get("level") == 1
               and record.get("name", "").strip() == folder_name]
    if len(folders) != 1:
        raise ValueError("Expected exactly one matching .j7 folder")
    folder = folders[0]
    following_root = next((record for record in records
                           if int(record["index"]) > int(folder["index"])
                           and record.get("level") == 1), None)
    if following_root is None:
        return template_size, len(records)
    return (int(following_root["file_offset"], 16),
            int(following_root["index"]))


def sensor_group_insertion_point(records: list[dict[str, Any]],
                                 template_size: int) -> tuple[int, int]:
    return calibration_group_insertion_point(
        records, template_size, "Датчики, механизмы")


def record_parent_folder(records: list[dict[str, Any]],
                         record_index: int) -> str | None:
    """Возвращает корневую папку, внутри которой находится запись .j7."""
    if not 0 <= record_index < len(records):
        raise ValueError("Индекс записи .j7 находится вне списка")
    parent = None
    for record in records[:record_index]:
        if record.get("type") == 0 and record.get("level") == 1:
            parent = str(record.get("name", "")).strip()
    return parent

def rename_ecusystems_root_folder(
        output: bytes, report: dict[str, Any]
        ) -> tuple[bytes, dict[str, Any], list[dict[str, Any]]]:
    """Переименовывает корневую папку шаблона, сохраняя запись CTM."""
    renamed_output = bytearray(output)
    renamed_report = dict(report)
    records = [dict(record) for record in report["records"]]
    renamed = []
    for record in records:
        if (record.get("type") != 0 or record.get("level") != 1
                or record.get("name", "").strip().casefold() != "ecusystems.ru"):
            continue
        start = int(record["file_offset"], 16)
        encoded_name = "OpenJ7".encode("cp1251")
        if start < 22 or start + 69 > len(renamed_output):
            raise ValueError("Некорректное смещение корневой папки CTM")
        renamed_output[start] = len(encoded_name)
        renamed_output[start + 1:start + 65] = encoded_name.ljust(64, b"\0")
        renamed.append({"index": int(record["index"]),
                        "old_name": record["name"], "new_name": "OpenJ7"})
        record["name"] = "OpenJ7"
    renamed_report["records"] = records
    renamed_report["size_bytes"] = len(renamed_output)
    renamed_report["renamed_folders"] = renamed
    return bytes(renamed_output), renamed_report, renamed


def remove_records(output: bytes, report: dict[str, Any],
                   excluded_indices: set[int]
                   ) -> tuple[bytes, dict[str, Any], dict[int, int]]:
    """Удаляет из CTM записи профиля и пересчитывает смещения оставшихся."""
    output, report, renamed_folders = rename_ecusystems_root_folder(output, report)
    records = report["records"]
    if not excluded_indices:
        return output, report, {int(record["index"]): int(record["index"])
                                for record in records}

    kept_bytes = bytearray(output[:22])
    kept_records: list[dict[str, Any]] = []
    index_map: dict[int, int] = {}
    cursor = 22
    for record in records:
        old_index = int(record["index"])
        start = int(record["file_offset"], 16)
        payload_start = int(record["payload_offset"], 16)
        end = payload_start + int(record["record_length"])
        if start < cursor or end > len(output):
            raise ValueError("Некорректные смещения CTM при фильтрации записей")
        kept_bytes.extend(output[cursor:start])
        if old_index in excluded_indices:
            cursor = end
            continue

        new_start = len(kept_bytes)
        new_record = dict(record)
        new_record["index"] = len(kept_records)
        new_record["file_offset"] = f"0x{new_start:08X}"
        new_record["payload_offset"] = (
            f"0x{new_start + payload_start - start:08X}")
        kept_records.append(new_record)
        index_map[old_index] = int(new_record["index"])
        kept_bytes.extend(output[start:end])
        cursor = end

    kept_bytes.extend(output[cursor:])
    filtered_report = dict(report)
    filtered_report["records"] = kept_records
    filtered_report["record_count"] = len(kept_records)
    filtered_report["size_bytes"] = len(kept_bytes)
    filtered_report["renamed_folders"] = renamed_folders
    return bytes(kept_bytes), filtered_report, index_map


def select_profile_items(items: list[dict[str, Any]],
                         enabled_compile_flags: set[str]
                         ) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Отделяет калибровки, которых нет в выбранной прошивке."""
    excluded = [item for item in items
                if item.get("compile_flag")
                and item["compile_flag"] not in enabled_compile_flags]
    included = [item for item in items if item not in excluded]
    return included, excluded


def export_excluded_record_indices(
        items: list[dict[str, Any]], enabled_compile_flags: set[str]
        ) -> set[int]:
    """Возвращает записи без runtime-reader и профили, выключенные сборкой."""
    _, excluded_items = select_profile_items(items, enabled_compile_flags)
    return set(EXCLUDED_CALIBRATION_RECORD_INDICES) | {
        int(item["record_index"]) for item in excluded_items
    }


def apply_calibration_address_aliases(
        items: list[dict[str, Any]], addresses: dict[str, int],
        source_image: bytes | None = None,
        ) -> list[dict[str, Any]]:
    """Связывает подтверждённые дубликаты с адресом активного reader."""
    by_record = {int(item["record_index"]): item for item in items}
    aliases = []
    for alias_index, target_index in CALIBRATION_ADDRESS_ALIASES.items():
        alias = by_record.get(alias_index)
        target = by_record.get(target_index)
        if alias is None or target is None:
            continue
        alias_size = int(alias["size_bytes"])
        target_size = int(target["size_bytes"])
        same_storage = (
            alias.get("address") == target.get("address")
            and alias.get("c_type") == target.get("c_type")
            and 0 < alias_size <= target_size
        )
        if not same_storage:
            raise ValueError(
                f"Калибровки {alias_index} и {target_index} больше не являются "
                "совместимым адресным alias")
        alias_hash = alias["sha256"].upper()
        target_hash = target["sha256"].upper()
        if alias_size == target_size:
            bytes_match = alias_hash == target_hash
        else:
            # У короткой карты хешируется свой префикс общего блока.
            start = int(target["address"], 16)
            block = source_image[start:start + target_size] if source_image is not None else b""
            bytes_match = (len(block) == target_size and sha256(block) == target_hash
                           and sha256(block[:alias_size]) == alias_hash)
        if not bytes_match:
            raise ValueError(f"Байты калибровок {alias_index}/{target_index} не совпадают")
        if alias["symbol"] not in addresses or target["symbol"] not in addresses:
            raise ValueError("Не найден linker-адрес для подтверждённой пары alias")
        addresses[alias["symbol"]] = addresses[target["symbol"]]
        aliases.append({
            "record_index": alias_index,
            "symbol": alias["symbol"],
            "alias_of_record_index": target_index,
            "alias_of_symbol": target["symbol"],
            "linked_address": f"0x{addresses[target['symbol']]:04X}",
            "sha256": alias["sha256"],
        })
    return aliases


def remap_record_indices(value: Any, index_map: dict[int, int]) -> Any:
    """Обновляет индексы, убирая ссылки на исключённые записи."""
    if isinstance(value, dict):
        if "record_index" in value:
            old_index = int(value["record_index"])
            if old_index not in index_map:
                return None
        remapped = {}
        for key, child in value.items():
            if key == "record_index":
                remapped[key] = index_map[int(child)]
                continue
            result = remap_record_indices(child, index_map)
            if result is not None:
                remapped[key] = result
        return remapped
    elif isinstance(value, list):
        return [result for child in value
                if (result := remap_record_indices(child, index_map)) is not None]
    return value


def shift_inserted_record_indices(value: Any, insert_index: int,
        inserted_count: int) -> Any:
    """Сдвигает ссылки на записи после вставки OpenJ7-калибровок."""
    if isinstance(value, dict):
        shifted = {}
        for key, child in value.items():
            if key in ("record_index", "alias_of_record_index"):
                index = int(child)
                shifted[key] = (index + inserted_count
                    if index >= insert_index else index)
            else:
                shifted[key] = shift_inserted_record_indices(
                    child, insert_index, inserted_count)
        return shifted
    if isinstance(value, list):
        return [shift_inserted_record_indices(
            child, insert_index, inserted_count) for child in value]
    return value


def shift_record_indices_for_insertions(value: Any,
        insertions: list[tuple[int, int]]) -> Any:
    """Сдвигает ссылки с учётом нескольких точек вставки записей."""
    ordered = sorted(insertions)
    if any(index < 0 or count <= 0 for index, count in ordered):
        raise ValueError("Некорректная точка вставки пользовательской калибровки")

    def shift(index: int) -> int:
        return index + sum(count for insertion, count in ordered
                           if index >= insertion)

    if isinstance(value, dict):
        result = {}
        for key, child in value.items():
            if key in ("record_index", "alias_of_record_index"):
                result[key] = shift(int(child))
            else:
                result[key] = shift_record_indices_for_insertions(
                    child, ordered)
        return result
    if isinstance(value, list):
        return [shift_record_indices_for_insertions(child, ordered)
                for child in value]
    return value


def build_ctp_bin(ihx_path: Path, source_image: bytes,
                  flag_rebindings: list[dict[str, Any]],
                  flag_base: int, dmrv_code_address: int,
                  large_pcn_maps: bool
                  ) -> tuple[bytes, dict[str, Any]]:
    ihx = parse_ihx(ihx_path)
    image = bytearray([0xFF]) * 0x10000
    for address, value in ihx.items():
        if address >= len(image):
            raise ValueError(f"IHX адрес 0x{address:X} выходит за C509 CODE")
        image[address] = value

    dmrv_data = dmrv_source_table_bytes(source_image)
    dmrv_range = range(dmrv_code_address, dmrv_code_address + len(dmrv_data))
    flag_range = range(flag_base, flag_base + len(flag_rebindings))
    occupied = set(ihx)
    linked_last_address = max(occupied) if occupied else -1
    if dmrv_code_address + len(dmrv_data) > 0x10000:
        raise ValueError("Таблица ДМРВ выходит за пределы 16-битного CODE")
    if any(address not in occupied for address in dmrv_range):
        raise ValueError("Связанный символ ДМРВ не полностью присутствует в IHX")
    if flag_base <= linked_last_address:
        raise ValueError("Резерв флагов должен начинаться после линкерного образа")
    if occupied.intersection(flag_range):
        raise ValueError("Область флагов пересекается с байтами линкерного образа")
    if image[dmrv_code_address:dmrv_code_address + len(dmrv_data)] != dmrv_data:
        raise ValueError("Таблица ДМРВ в связанной CODE не совпадает с исходными плоскостями")
    for item in flag_rebindings:
        source_address = int(item["source_address"], 16)
        export_address = int(item["export_address"], 16)
        image[export_address] = source_image[source_address]

    extension_flag = next((item for item in flag_rebindings
                           if int(item["source_address"], 16) == 0x5F03), None)
    if extension_flag is None:
        raise ValueError("Не перенесён байт флагов комплектации CODE[0x5F03]")
    extension_address = int(extension_flag["export_address"], 16)
    extension_mask = 0x08 | 0x10 | 0x80
    image[extension_address] &= ~extension_mask
    large_pcn_flag_profile = clear_large_pcn_flags(
        image, flag_rebindings, large_pcn_maps)

    return bytes(image), {
        "compiler_ihx_occupied_bytes": len(ihx),
        "compiler_ihx_last_address": f"0x{linked_last_address:04X}",
        "compiler_ihx_file_sha256": sha256(ihx_path.read_bytes()),
        "dmrv_code_address": f"0x{dmrv_code_address:04X}",
        "dmrv_size_bytes": len(dmrv_data),
        "dmrv_layout": "J7ESA split planes: low at 0xA358, high at 0xA458",
        "flag_storage_base": f"0x{flag_base:04X}",
        "flag_storage_bytes": len(flag_rebindings),
        "flag_rebindings": flag_rebindings,
        "extension_flags_defaulted_off": {
            "export_address": f"0x{extension_address:04X}",
            "cleared_mask": f"0x{extension_mask:02X}",
        },
        "large_pcn_flags": large_pcn_flag_profile,
        "export_bin_sha256": sha256(bytes(image)),
        "export_bin_non_ff_bytes": sum(value != 0xFF for value in image),
    }


def patch_openolt_capture_ids(output: bytearray,
                              records: list[dict[str, Any]],
                              capture_map: dict[str, Any]) -> list[dict[str, Any]]:
    """Записывает CaptureRamId в поле ExInfo обычного CTM 3.1."""
    if capture_map.get("schema") != "openj7-openolt-capture-ram-ids/v1":
        raise ValueError("Неизвестная схема OpenOLT CaptureRamId")

    patched: list[dict[str, Any]] = []
    for item in capture_map.get("entries", []):
        address = int(str(item["address"]), 16)
        capture_id = int(item["capture_ram_id"])
        width = int(item["width"])
        height = int(item["height"])
        expected_shape = "1D" if height == 1 else "2D"
        matches = [record for record in records
                   if record.get("address_decoded")
                   == f"0x{address:08X}"
                   and record.get("shape") == expected_shape
                   and int(record.get("x_points", 0)) == width
                   and (height == 1
                        or int(record.get("z_points", 0)) == height)]
        if len(matches) != 1:
            raise ValueError(
                f"Для CaptureRamId {capture_id} по адресу 0x{address:04X} "
                f"ожидалась одна запись {width}x{height}, найдено {len(matches)}"
            )
        if not 1 <= capture_id <= 0xFF:
            raise ValueError(f"CaptureRamId вне диапазона byte: {capture_id}")

        record = matches[0]
        payload_start = int(record["payload_offset"], 16)
        # В CTP CTM 3.1 кривые (type 1) и поверхности (type 2) используют
        # разные Entry-типы и поэтому имеют разные смещения ExInfo.
        if record.get("type") == 1:
            ex_info_offset = payload_start + 420
        elif record.get("type") == 2:
            ex_info_offset = payload_start + 728
        else:
            raise ValueError(
                f"CaptureRamId не поддержан для записи типа {record.get('type')}"
            )
        payload_end = payload_start + int(record["record_length"])
        if ex_info_offset >= payload_end - 2:
            raise ValueError(
                f"ExInfo/CaptureRamId выходит за payload записи {record['index']}"
            )
        old_id = output[ex_info_offset]
        if old_id not in (0, capture_id):
            raise ValueError(
                f"В записи {record['index']} уже задан CaptureRamId {old_id}, "
                f"ожидался 0 или {capture_id}"
            )
        output[ex_info_offset] = capture_id
        patched.append({
            "record_index": record["index"],
            "name": record["name"],
            "address": f"0x{address:04X}",
            "capture_ram_id": capture_id,
            "payload_offset": f"0x{payload_start:08X}",
            "ex_info_offset": f"0x{ex_info_offset:08X}",
            "previous_id": old_id,
        })
    return patched


def patch_linked_addresses(template: Path, items: list[dict[str, Any]],
                           addresses: dict[str, int], source_image: bytes,
                           flag_base: int, large_pcn_maps: bool,
                           rekey_calibration_ids: bool = False
                           ) -> tuple[bytes, dict[str, Any]]:
    report, original = get_records(template)
    records = report["records"]
    output = bytearray(original)
    updated: list[dict[str, Any]] = []
    changed = 0
    seen_offsets: set[int] = set()
    used_compare_ids = {
        int(record["compare_id"], 16)
        for record in records if record.get("compare_id")
    }
    compare_id_rebindings: list[dict[str, Any]] = []
    for item in items:
        index = int(item["record_index"])
        if index >= len(records):
            raise ValueError(f"Manifest record_index={index} выходит за список .j7")
        record = records[index]
        if record.get("type") not in (1, 2, 3):
            raise ValueError(f"Запись {index} не является картой/скаляром")
        original_address = int(str(item["address"]), 16)
        decoded_address = int(record["address_decoded"], 16)
        if original_address != decoded_address:
            raise ValueError(
                f"Адрес записи {index} отличается от manifest: "
                f".j7=0x{decoded_address:X}, manifest=0x{original_address:X}"
            )
        payload_start = int(record["payload_offset"], 16)
        address_offset = payload_start + 4
        if address_offset in seen_offsets:
            raise ValueError(f"Дублируется поле адреса на offset 0x{address_offset:X}")
        seen_offsets.add(address_offset)
        target_address = addresses[item["symbol"]]
        encoded = target_address ^ XOR_KEY
        output[address_offset:address_offset + 4] = encoded.to_bytes(4, "little")
        display_name = CALIBRATION_DISPLAY_NAME_OVERRIDES.get(
            str(item["symbol"]))
        if display_name and record.get("name") != display_name:
            record_start = int(record["file_offset"], 16)
            write_fixed_string(output, record_start, 64, display_name)
        compare_id = record.get("compare_id")
        if rekey_calibration_ids:
            if compare_id is None:
                raise ValueError(
                    f"У записи {index} нет compare ID для OpenJ7-профиля")
            compare_id_offset = payload_start
            compare_id_after = allocate_openj7_compare_id(
                item["symbol"], used_compare_ids)
            output[compare_id_offset:compare_id_offset + 4] = \
                compare_id_after.to_bytes(4, "little")
            compare_id_rebindings.append({
                "record_index": index,
                "symbol": item["symbol"],
                "before": compare_id,
                "after": f"0x{compare_id_after:08X}",
            })
            compare_id = f"0x{compare_id_after:08X}"
        if target_address != decoded_address:
            changed += 1
        updated.append({
            "record_index": index,
            "name": item["name"],
            "symbol": item["symbol"],
            "source_j7_address": f"0x{decoded_address:08X}",
            "linked_address": f"0x{target_address:04X}",
            "compiler_symbol_address": f"0x{addresses[item['symbol']]:04X}",
            "compare_id": compare_id,
            "size_bytes": int(item["size_bytes"]),
            "record_type": record["type_name"],
        })

    dmrv_record = records[DMRV_RECORD_INDEX]
    patch_dmrv_metadata(output, dmrv_record)
    flag_rebindings = patch_flag_addresses(output, records, source_image, flag_base)
    configuration_flag_labels = patch_configuration_flag_labels(
        output, records, large_pcn_maps)
    flag_addresses = {
        int(item["source_address"], 16): int(item["export_address"], 16)
        for item in flag_rebindings
    }
    expected_runtime_flags = {
        0x6051: flag_base,
        0x6052: flag_base + 1,
        0x60DE: flag_base + 2,
        0x5F00: flag_base + 3,
        0x5F01: flag_base + 4,
        0x5F02: flag_base + 5,
        0x5F03: flag_base + 6,
    }
    for source_address, export_address in expected_runtime_flags.items():
        if flag_addresses.get(source_address) != export_address:
            raise ValueError(
                f"Флаг CODE[0x{source_address:04X}] должен находиться "
                f"по runtime-адресу CODE[0x{export_address:04X}]"
            )

    manifest_items = {
        int(item["record_index"]): item
        for item in items
    }
    axis_metadata_rebindings: list[dict[str, Any]] = []

    def patch_axis_string(record: dict[str, Any], key: str,
                          field_offset: int, width: int,
                          value: str) -> None:
        previous = str(record.get(key, ""))
        if previous == value:
            return
        write_fixed_string(output, field_offset, width, value)
        record[key] = value
        axis_metadata_rebindings.append({
            "record_index": record["index"],
            "field": key,
            "from": previous,
            "to": value,
        })

    for record in records:
        if record.get("type") not in (1, 2):
            continue
        item = manifest_items.get(int(record["index"]))
        axes = item.get("axes") if item is not None else None
        if not isinstance(axes, dict):
            continue
        payload_start = int(record["payload_offset"], 16)
        value_offset = payload_start + 16
        x_axis = axes.get("x") or {}
        x_axis_offset = value_offset + (3 * 33 if record["type"] == 2 else 2 * 33)
        patch_axis_string(record, "x_units", value_offset, 32,
                          str(x_axis.get("units", "")))
        patch_axis_string(record, "y_units", value_offset + 33, 32,
                          str(axes.get("value_units", "")))
        patch_axis_string(record, "x_axis_table", x_axis_offset, 255,
                          str(x_axis.get("descriptor", "")))
        if record["type"] == 2:
            y_axis = axes.get("y") or {}
            patch_axis_string(record, "z_units", value_offset + 66, 32,
                              str(y_axis.get("units", "")))
            patch_axis_string(record, "z_axis_table",
                              x_axis_offset + 1 + 255, 255,
                              str(y_axis.get("descriptor", "")))

    # Ссылки на оси в строках !NNN-AAAA... тоже адресуют данные в BIN.
    source_targets: dict[int, set[int]] = {}
    for item in items:
        source_address = int(str(item["address"]), 16)
        linked_address = int(addresses[item["symbol"]])
        source_targets.setdefault(source_address, set()).add(linked_address)
    unique_targets = {
        source: next(iter(targets))
        for source, targets in source_targets.items()
        if len(targets) == 1
    }
    ambiguous_sources = {source for source, targets in source_targets.items() if len(targets) > 1}
    axis_rebindings: list[dict[str, Any]] = []
    unresolved_axis_addresses: set[int] = set()

    def rebase_axis_field(record: dict[str, Any], key: str, field_offset: int) -> None:
        descriptor = str(record.get(key, ""))
        if not descriptor:
            return

        def replace_address(match: re.Match[str]) -> str:
            source_address = int(match.group(1), 16)
            if source_address in ambiguous_sources:
                raise ValueError(
                    f"Axis descriptor {descriptor!r} in record {record['index']} "
                    f"references ambiguous source address 0x{source_address:04X}"
                )
            target_address = unique_targets.get(source_address)
            if target_address is None:
                unresolved_axis_addresses.add(source_address)
                return match.group(1)
            return f"{target_address:04X}"

        rebased = AXIS_ADDRESS_RE.sub(replace_address, descriptor)
        if rebased == descriptor:
            return

        old_bytes = descriptor.encode("cp1251")
        new_bytes = rebased.encode("cp1251")
        absolute_offset = field_offset
        field_length = output[absolute_offset]
        if field_length != len(old_bytes):
            raise ValueError(
                f"Axis descriptor length mismatch in record {record['index']} field {key}: "
                f"stored={field_length}, parsed={len(old_bytes)}"
            )
        if bytes(output[absolute_offset + 1:absolute_offset + 1 + field_length]) != old_bytes:
            raise ValueError(
                f"Axis descriptor bytes do not match parsed value in record {record['index']} field {key}"
            )
        if len(new_bytes) != field_length:
            raise ValueError(
                f"Rebased axis descriptor changes field length in record {record['index']} field {key}"
            )
        output[absolute_offset + 1:absolute_offset + 1 + field_length] = new_bytes
        axis_rebindings.append({
            "record_index": record["index"],
            "name": record["name"],
            "field": key,
            "from": descriptor,
            "to": rebased,
        })

    for record in records:
        kind = record.get("type")
        if kind not in (1, 2):
            continue
        payload_start = int(record["payload_offset"], 16)
        value_offset = payload_start + 16  # ID сравнения, адрес и непрозрачный префикс CTP
        if kind == 1:
            # Перед описателем оси X идут две строки фиксированной ширины 32 байта.
            rebase_axis_field(record, "x_axis_table", value_offset + 2 * 33)
        else:
            # Перед X идут три строки; Z расположен сразу после описателя X шириной 255 байт.
            x_axis_offset = value_offset + 3 * 33
            rebase_axis_field(record, "x_axis_table", x_axis_offset)
            rebase_axis_field(record, "z_axis_table", x_axis_offset + 1 + 255)

    # Проверяем, что контейнер по-прежнему разбирается, а opaque Cs не затронут.
    temp_report = j7_parser.parse_file(template)
    if temp_report.get("record_count") != report.get("record_count"):
        raise ValueError("Внутренняя ошибка: количество записей изменилось")
    for item, binding in zip(items, updated):
        record = records[int(item["record_index"])]
        address = int(binding["linked_address"], 16)
        offset = int(record["payload_offset"], 16) + 4
        actual = int.from_bytes(output[offset:offset + 4], "little") ^ XOR_KEY
        if actual != address:
            raise ValueError(f"Проверка адреса записи {item['record_index']} не прошла")
        tail_start = int(record["payload_offset"], 16) + int(record["record_length"]) - 2
        if output[tail_start:tail_start + 2] != original[tail_start:tail_start + 2]:
            raise ValueError(f"Непреднамеренно изменён opaque Cs записи {item['record_index']}")
    return bytes(output), {
        "record_count": len(records),
        "bound_calibration_records": len(updated),
        "addresses_changed": changed,
        "axis_metadata_fields_updated": len(axis_metadata_rebindings),
        "axis_metadata_rebindings": axis_metadata_rebindings,
        "axis_descriptors_rebased": len(axis_rebindings),
        "axis_descriptor_unresolved_addresses": [
            f"0x{address:04X}" for address in sorted(unresolved_axis_addresses)
        ],
        "axis_descriptor_rebindings": axis_rebindings,
        "flag_rebindings": flag_rebindings,
        "configuration_flag_labels": configuration_flag_labels,
        "dmrv_override": {
            "record_index": DMRV_RECORD_INDEX,
            "source_virtual_address": "0xFFFFFF96",
            "linked_code_address": f"0x{addresses[next(item['symbol'] for item in items if int(item['record_index']) == DMRV_RECORD_INDEX)]:04X}",
            "storage": "linked uint16-le",
            "axis": "ADC, 0..255",
        },
        "opaque_cs_fields_copied_without_recalculation": len(updated),
        "bindings": updated,
        "calibration_compare_ids_rekeyed": rekey_calibration_ids,
        "compare_id_rebindings": compare_id_rebindings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--template", type=Path, default=DEFAULT_REF)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--openolt-capture-map", type=Path,
                        default=DEFAULT_OPENOLT_CAPTURE_MAP,
                        help="CaptureRamId metadata OpenOLT для карт шаблона")
    parser.add_argument("--link-map", type=Path, default=DEFAULT_LINK_MAP)
    parser.add_argument("--symbols", type=Path, default=DEFAULT_SYMBOLS)
    parser.add_argument("--ihx", type=Path, default=DEFAULT_IHX)
    parser.add_argument("--output", type=Path,
                        default=ROOT / "build-stage3/openj7_v0.1_final.j7")
    parser.add_argument("--binding-report", type=Path,
                        default=ROOT / "build-stage3/openj7_v0.1_final.addresses.json")
    parser.add_argument("--source-bin", type=Path, default=DEFAULT_SOURCE_BIN,
                        help="Закреплённый исходный BIN J7ESA для значений флагов и ДМРВ")
    parser.add_argument("--export-bin", type=Path,
                        default=ROOT / "build-stage3/openj7_v0.1_final.bin",
                        help="64-КиБ образ CTP с relocated flags и linked-таблицей ДМРВ")
    parser.add_argument("--flag-base", type=lambda value: int(value, 0),
                        default=FLAG_STORAGE_BASE,
                        help="Начало выделенной области байтов флагов в CODE")
    parser.add_argument("--identity-copy", action="store_true",
                        help="Создать неизменённую byte-exact копию шаблона")
    parser.add_argument("--preserve-opaque-cs", action="store_true",
                        help="Явно разрешить сохранение исходного opaque Cs при переносе адресов")
    parser.add_argument("--cylinder-count", type=int, choices=(4, 8),
                        default=4,
                        help="Число цилиндров, соответствующее собранному образу")
    parser.add_argument("--large-pcn-maps", action="store_true",
                        help="Образ собран с OPENJ7_LARGE_PCN_MAPS=1")
    parser.add_argument("--rekey-linked-calibration-ids", action="store_true",
                        help="Выдать relocated-калибровкам OpenJ7 compare ID, "
                             "чтобы CTP не применял профильные J7ESA offsets")
    args = parser.parse_args()

    if args.identity_copy:
        data = args.template.read_bytes()
        report, _ = get_records(args.template)
        atomic_write(args.output, data)
        copied = args.output.read_bytes()
        if copied != data:
            raise ValueError("Identity copy не совпала с исходным .j7 побайтно")
        print(f"IDENTITY PASS: {args.output} == template; SHA-256 {sha256(copied)}; "
              f"records={report['record_count']}")
        return 0

    if not args.preserve_opaque_cs:
        raise ValueError(
            "Обычный CTP Cs не пересчитывается; для тестового экспорта явно "
            "передайте --preserve-opaque-cs"
        )

    report, original = get_records(args.template)
    enabled_compile_flags = ({"OPENJ7_LARGE_PCN_MAPS"}
                             if args.large_pcn_maps else set())
    manifest, items, addresses, linked = collect_linked_image(
        args.manifest, args.template, args.link_map, args.symbols, args.ihx,
        args.flag_base, enabled_compile_flags)
    dmrv_code_address = int(linked["dmrv_code_address"], 16)
    exported_items, excluded_items = select_profile_items(
        items, enabled_compile_flags)
    excluded_record_indices = export_excluded_record_indices(
        items, enabled_compile_flags)
    excluded_legacy_calibrations = []
    source_image = args.source_bin.read_bytes()
    if len(source_image) != 0x10000:
        raise ValueError("Закреплённый исходный BIN должен иметь размер 64 КиБ")
    if sha256(source_image) != manifest["reference_bin"]["sha256"].upper():
        raise ValueError("SHA-256 исходного BIN не совпадает с calibration_manifest")
    calibration_aliases = apply_calibration_address_aliases(
        exported_items, addresses, source_image)
    custom_calibrations = manifest.get("openj7_calibrations", [])
    if not isinstance(custom_calibrations, list):
        raise ValueError("openj7_calibrations должен быть списком")
    openj7_calibrations = []
    for calibration in custom_calibrations:
        item = dict(calibration)
        variants = item.get("values_by_cylinder_count")
        if variants:
            values = variants[str(args.cylinder_count)]
            item["values"] = values
            item["size_bytes"] = len(values)
            item["width"] = len(values)
            item["height"] = 1
        openj7_calibrations.append(item)
    if openj7_calibrations:
        all_items = exported_items + openj7_calibrations
        all_addresses = load_linked_addresses(
            args.link_map, args.symbols, all_items)
        apply_calibration_address_aliases(exported_items, all_addresses, source_image)
        validate_image_extents(all_items, all_addresses,
                               parse_ihx(args.ihx))
        addresses.update({item["symbol"]: all_addresses[item["symbol"]]
                          for item in openj7_calibrations})
    output, binding = patch_linked_addresses(
        args.template, exported_items, addresses, source_image, args.flag_base,
        args.large_pcn_maps, args.rekey_linked_calibration_ids)
    capture_map = json.loads(
        args.openolt_capture_map.read_text(encoding="utf-8"))
    output_buffer = bytearray(output)
    capture_bindings = patch_openolt_capture_ids(
        output_buffer, report["records"], capture_map)
    output = bytes(output_buffer)
    binding["openolt_capture_ram_ids"] = capture_bindings
    output, filtered_report, index_map = remove_records(
        output, report, excluded_record_indices)
    binding = remap_record_indices(binding, index_map)
    binding["record_count"] = filtered_report["record_count"]
    binding["renamed_folders"] = filtered_report.get("renamed_folders", [])
    binding["excluded_legacy_calibrations"] = excluded_legacy_calibrations
    binding["excluded_compile_time_calibrations"] = [
        {"record_index": int(item["record_index"]),
         "symbol": item["symbol"],
         "compile_flag": item["compile_flag"]}
        for item in excluded_items
    ]
    for item in calibration_aliases:
        item["source_record_index"] = item["record_index"]
        item["source_alias_of_record_index"] = item["alias_of_record_index"]
        item["record_index"] = index_map[item["record_index"]]
        item["alias_of_record_index"] = index_map[
            item["alias_of_record_index"]]
    binding["calibration_address_aliases"] = calibration_aliases
    additional_bindings: list[dict[str, Any] | None] = [
        None for _ in openj7_calibrations]
    used_compare_ids = {
        int(record["compare_id"], 16)
        for record in report["records"] if record.get("compare_id")
    }
    used_compare_ids.update(
        int(item["after"], 16)
        for item in binding.get("compare_id_rebindings", []))
    grouped_insertions: dict[int, dict[str, Any]] = {}
    for item_index, item in enumerate(openj7_calibrations):
        folder_name = item.get("parent_folder", "Датчики, механизмы")
        insert_offset, source_insert_index = calibration_group_insertion_point(
            filtered_report["records"], len(output), folder_name)
        old_length = len(output)
        if item.get("kind") == "scalar":
            appended, custom_binding = append_openj7_scalar(
                output, original, report, item, addresses[item["symbol"]],
                used_compare_ids)
        else:
            appended, custom_binding = append_openj7_map(
                output, original, report, item, addresses[item["symbol"]],
                used_compare_ids)
        encoded_record = appended[old_length:]
        group = grouped_insertions.setdefault(source_insert_index, {
            "offset": insert_offset,
            "folder": folder_name,
            "records": [],
        })
        if group["offset"] != insert_offset or group["folder"] != folder_name:
            raise ValueError("Неоднозначная точка вставки записей .j7")
        group["records"].append((item_index, encoded_record, custom_binding))

    insertion_shifts = [(index, len(group["records"]))
                        for index, group in grouped_insertions.items()]
    if insertion_shifts:
        binding = shift_record_indices_for_insertions(binding, insertion_shifts)
    records_before = 0
    custom_insertion_groups = []
    for source_insert_index in sorted(grouped_insertions):
        group = grouped_insertions[source_insert_index]
        target_insert_index = source_insert_index + records_before
        for ordinal, (item_index, _encoded, custom_binding) in enumerate(
                group["records"]):
            custom_binding["record_index"] = target_insert_index + ordinal
            additional_bindings[item_index] = custom_binding
        custom_insertion_groups.append({
            "source_record_index": source_insert_index,
            "target_record_index": target_insert_index,
            "record_count": len(group["records"]),
            "parent_folder": group["folder"],
        })
        records_before += len(group["records"])

    for group in sorted(grouped_insertions.values(),
                        key=lambda item: item["offset"], reverse=True):
        additions = b"".join(record for _index, record, _binding
                             in group["records"])
        insert_offset = group["offset"]
        output = output[:insert_offset] + additions + output[insert_offset:]

    if any(item is None for item in additional_bindings):
        raise ValueError("Не удалось сформировать все пользовательские записи .j7")
    binding["openj7_calibration_bindings"] = additional_bindings
    binding["custom_insertion_groups"] = custom_insertion_groups
    binding["record_count"] = (filtered_report["record_count"]
                                + len(openj7_calibrations))
    export_bin, export_details = build_ctp_bin(
        args.ihx, source_image, binding["flag_rebindings"], args.flag_base,
        dmrv_code_address, args.large_pcn_maps)
    export_details["excluded_compile_time_maps"] = [
        item["symbol"] for item in excluded_items
    ]
    atomic_write(args.output, output)
    atomic_write(args.export_bin, export_bin)
    out_report = j7_parser.parse_file(args.output)
    expected_record_count = (filtered_report["record_count"]
                             + len(openj7_calibrations))
    if (out_report.get("warnings")
            or out_report.get("record_count") != expected_record_count):
        raise ValueError("Сгенерированный .j7 не прошёл повторный структурный разбор")
    dmrv_output_index = index_map[DMRV_RECORD_INDEX]
    dmrv_record = out_report["records"][dmrv_output_index]
    if (dmrv_record.get("address_decoded") != f"0x{dmrv_code_address:08X}"
            or dmrv_record.get("const_type") != 2
            or dmrv_record.get("x_units") != "ADC"
            or dmrv_record.get("x_start") != 0.0
            or dmrv_record.get("x_end") != 255.0):
        raise ValueError("Проверка метаданных ДМРВ в итоговом .j7 не пройдена")
    dmrv_data = dmrv_source_table_bytes(source_image)
    if export_bin[dmrv_code_address:dmrv_code_address + len(dmrv_data)] != dmrv_data:
        raise ValueError("ДМРВ в экспортном BIN не совпадает с таблицей linked CODE")
    for item in binding["flag_rebindings"]:
        source_address = int(item["source_address"], 16)
        export_address = int(item["export_address"], 16)
        expected_flag = source_image[source_address]
        if source_address == 0x5F03:
            expected_flag &= ~(0x08 | 0x10 | 0x80)
        if export_bin[export_address] != expected_flag:
            raise ValueError(f"Флаг 0x{source_address:04X} не скопирован в экспортный BIN")
    for item, custom_binding in zip(openj7_calibrations,
                                    binding["openj7_calibration_bindings"]):
        record = out_report["records"][custom_binding["record_index"]]
        address = addresses[item["symbol"]]
        expected_parent = item.get("parent_folder", "Датчики, механизмы")
        if (record_parent_folder(out_report["records"],
                                 custom_binding["record_index"])
                != expected_parent):
            raise ValueError(
                f"Калибровка {item['symbol']} находится не в папке "
                f"«{expected_parent}»")
        expected_bytes = bytes(value & 0xFF for value in item["values"])
        if export_bin[address:address + int(item["size_bytes"])] != expected_bytes:
            raise ValueError("Пользовательская калибровка BIN не совпала с manifest")
        if item.get("kind") == "scalar":
            if (record.get("type") != 3
                    or record.get("name") != item["display_name"]
                    or record.get("address_decoded")
                    != f"0x{address:08X}"
                    or record.get("const_type") != 0
                    or record.get("units") != item["units"]
                    or record.get("lower_limit") != item["lower_limit"]
                    or record.get("upper_limit") != item["upper_limit"]):
                raise ValueError(
                    f"Проверка скалярного дескриптора {item['symbol']} не пройдена")
        else:
            expected_const_type = {"uint8_t": 0, "int8_t": 1}[item["c_type"]]
            expected_x_start = float(item.get("x_start", 1.0))
            expected_x_end = float(item.get("x_end", len(item["values"])))
            expected_y_start = float(item.get("lower_limit", 1.0))
            expected_y_end = float(item.get("upper_limit", len(item["values"])))
            if (record.get("type") != 1
                    or record.get("name") != item["display_name"]
                    or record.get("address_decoded") != f"0x{address:08X}"
                    or record.get("level") != item.get("level", 1)
                    or record.get("x_points") != len(item["values"])
                    or record.get("const_type") != expected_const_type
                    or record.get("x_units") != item["x_units"]
                    or record.get("y_units") != item["value_units"]
                    or record.get("x_start") != expected_x_start
                    or record.get("x_end") != expected_x_end
                    or record.get("y_start") != expected_y_start
                    or record.get("y_end") != expected_y_end):
                raise ValueError(
                    f"Проверка дескриптора {item['symbol']} не пройдена")

    details = {
        "schema": "openj7-compiler-bound-j7/v1",
        "profile": "ordinary-ctp-3.1",
        "template": str(args.template.resolve()),
        "template_sha256": sha256(original),
        "output": str(args.output.resolve()),
        "output_sha256": sha256(output),
        "identity_copy_sha256": sha256(original),
        "identity_copy_matches_template": True,
        "openolt_capture_metadata": {
            "source": str(args.openolt_capture_map.resolve()),
            "bound_records": len(capture_bindings),
            "firmware_capability_advertised": False,
        },
        "compiler_image": linked,
        "export_bin": str(args.export_bin.resolve()),
        "export_image": export_details,
        "warning": "Opaque Cs tails were copied unchanged; checksum validity after address changes is unknown and requires CTP 3.21 open/save validation.",
        **binding,
    }
    atomic_write(args.binding_report,
                 json.dumps(details, ensure_ascii=False, indent=2) + "\n")
    print(f"OK: {args.output}; {binding['bound_calibration_records']} descriptors bound "
          f"to linker symbols; {binding['addresses_changed']} data addresses changed; "
          f"{binding['axis_descriptors_rebased']} axis references rebased; "
          f"{len(binding['flag_rebindings'])} flag bytes relocated.")
    print(f"CTP BIN: {args.export_bin}; compiler IHX occupied "
          f"{export_details['compiler_ihx_occupied_bytes']} bytes; "
          f"export image non-FF bytes {export_details['export_bin_non_ff_bytes']}.")
    if additional_bindings:
        for item in additional_bindings:
            print(f"OpenJ7 calibration: {item['symbol']} at {item['address']} "
                  f"({item['size_bytes']} bytes), appended .j7 record "
                  f"{item['record_index']}.")
    if binding["axis_descriptor_unresolved_addresses"]:
        print("WARNING: unresolved source axis addresses: " + ", ".join(
            binding["axis_descriptor_unresolved_addresses"]))
    print(f"Template SHA-256: {details['template_sha256']}")
    print(f"Generated SHA-256: {details['output_sha256']} (expected to differ: compiler addresses)")
    print("WARNING: ordinary Cs copied unchanged; CTP 3.21 acceptance is not proven.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
