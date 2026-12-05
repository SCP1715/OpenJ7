#!/usr/bin/env python3
"""Строит A2L-карту C509 по SDCC addresses и CTM metadata."""

from __future__ import annotations

import argparse
import json
import math
import re
import struct
import sys
from pathlib import Path
from typing import Any

from calibration_export_common import (
    DEFAULT_IHX, DEFAULT_LINK_MAP, DEFAULT_MANIFEST, DEFAULT_REF,
    DEFAULT_SOURCE_BIN, DEFAULT_SYMBOLS, DMRV_CELL_COUNT,
    DMRV_RECORD_INDEX, DMRV_SOURCE_HIGH_BYTE, FLAG_STORAGE_BASE,
    DMRV_SOURCE_LOW_BYTE, atomic_write, collect_linked_image,
    parse_a2l_scopes, relocated_flag_addresses, sha256,
)


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/spec-extract"))
import j7_parser  # noqa: E402


# Физический PWM WGDC выведен на P5.2, поэтому его калибровки доступны.
A2L_HIDDEN_RECORD_INDICES = frozenset()

A2L_CONFIGURATION_FLAGS = (
    ("CFG_LAMBDA_CONTINUOUS_LEARNING", "Непрерывное самообучение по ДК", 0x5F01, 0x10),
    ("CFG_LAMBDA_PRESSURE_LEARNING", "Таблица самообучения по давлению", 0x5F01, 0x20),
    ("CFG_BOOST_SOLENOID", "Соленоид наддува", 0x6051, 0x04),
    ("CFG_REPEAT_START_NO_TWAT_CORRECTION", "Не применять коррекцию асинхронной подачи по ТОЖ", 0x6052, 0x04),
    ("CFG_ACCEL_ASYNC_ENRICHMENT", "Асинхронное обогащение при ускорении", 0x6052, 0x40),
)


def select_a2l_items(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [item for item in items
            if int(item["record_index"]) not in A2L_HIDDEN_RECORD_INDICES]


def fixed_string(data: bytes, pos: int, width: int) -> tuple[str, int]:
    if pos + width + 1 > len(data):
        raise ValueError("Обрезано фиксированное текстовое поле CTM")
    size = data[pos]
    if size > width:
        raise ValueError("Длина текстового поля превышает профиль CTM")
    value = data[pos + 1:pos + 1 + size].decode("cp1251", errors="strict")
    return value.strip("\x00 "), pos + width + 1


def f64(data: bytes, pos: int) -> float:
    value = struct.unpack_from("<d", data, pos)[0]
    if not math.isfinite(value):
        raise ValueError("CTM содержит нечисловое поле оси/преобразования")
    return value


def record_metadata(template: Path) -> tuple[dict[str, Any], bytes]:
    report = j7_parser.parse_file(template)
    data = template.read_bytes()
    if (not report.get("supported_container") or report.get("warnings")
            or report.get("trailing_bytes") != 0
            or report.get("version") != {"major": 3, "minor": 1}):
        raise ValueError("Ожидался полностью разобранный ordinary CTP CTM 3.1")
    return report, data


def decode_ctm_item(data: bytes, record: dict[str, Any]) -> dict[str, Any]:
    start = int(record["payload_offset"], 16)
    payload = data[start:start + int(record["record_length"])]
    if len(payload) != int(record["record_length"]):
        raise ValueError("Усечённый payload карты")
    base = 16  # compare ID + encoded address + обычный 8-байтовый prefix
    kind = int(record["type"])
    result: dict[str, Any] = {"kind": kind, "conversion": None,
                              "axes": [], "unit": "raw",
                              "lower": None, "upper": None}
    if kind == 3:
        unit, pos = fixed_string(payload, base, 16)
        lower, upper = f64(payload, pos), f64(payload, pos + 8)
        conversion_pos = pos + 18
        result.update({"unit": unit, "lower": lower, "upper": upper,
                       "storage_code": payload[pos + 16],
                       "precision": payload[pos + 17]})
    elif kind == 1:
        x_unit, pos = fixed_string(payload, base, 32)
        value_unit, pos = fixed_string(payload, pos, 32)
        x_desc, pos = fixed_string(payload, pos, 255)
        points = int.from_bytes(payload[pos:pos + 2], "little")
        axis_start, axis_end = f64(payload, pos + 4), f64(payload, pos + 12)
        lower, upper = f64(payload, pos + 21), f64(payload, pos + 30)
        storage_pos = pos + 38
        conversion_pos = storage_pos + 4
        result.update({"unit": value_unit, "lower": lower, "upper": upper,
                       "storage_code": payload[storage_pos],
                       "axes": [{"unit": x_unit, "descriptor": x_desc,
                                 "start": axis_start, "end": axis_end,
                                 "points": points}]})
    elif kind == 2:
        x_unit, pos = fixed_string(payload, base, 32)
        value_unit, pos = fixed_string(payload, pos, 32)
        second_unit, pos = fixed_string(payload, pos, 32)
        x_desc, pos = fixed_string(payload, pos, 255)
        second_desc, pos = fixed_string(payload, pos, 255)
        x_points = int.from_bytes(payload[pos:pos + 2], "little")
        second_points = payload[pos + 4]
        x_start, x_end = f64(payload, pos + 5), f64(payload, pos + 13)
        lower, upper = f64(payload, pos + 22), f64(payload, pos + 30)
        second_start, second_end = f64(payload, pos + 39), f64(payload, pos + 47)
        storage_pos = pos + 56
        conversion_pos = storage_pos + 5
        result.update({"unit": value_unit, "lower": lower, "upper": upper,
                       "storage_code": payload[storage_pos],
                       "axes": [
                           {"unit": x_unit, "descriptor": x_desc,
                            "start": x_start, "end": x_end, "points": x_points},
                           {"unit": second_unit, "descriptor": second_desc,
                            "start": second_start, "end": second_end,
                            "points": second_points},
                       ]})
    else:
        raise ValueError(f"Неизвестный калибровочный тип записи {kind}")

    if conversion_pos + 48 > len(payload) - 2:
        raise ValueError("В CTM нет полного conversion block перед opaque Cs")
    result["conversion"] = struct.unpack_from("<5d", payload, conversion_pos)
    result["cs_tail"] = payload[-2:].hex().upper()
    return result


def quote(value: Any) -> str:
    text = " ".join(str(value).replace("\x00", " ").split())
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def identifier(value: str, prefix: str = "CAL") -> str:
    safe = re.sub(r"[^A-Za-z0-9_]", "_", value)
    if not safe or not re.match(r"[A-Za-z_]", safe[0]):
        safe = prefix + "_" + safe
    return safe


def number(value: float | int) -> str:
    if isinstance(value, int):
        return str(value)
    return format(value, ".15g")


def calibration_storage_type(item: dict[str, Any]) -> str:
    if (item.get("shape") == "scalar"
            and item.get("encoding") == "uint16-le"
            and item.get("size_bytes") == 2):
        return "uint16_t"
    return item["c_type"]


def raw_limits(item: dict[str, Any]) -> tuple[float, float]:
    storage = calibration_storage_type(item)
    limits = {"uint8_t": (0, 255), "int8_t": (-128, 127),
              "uint16_t": (0, 65535), "int16_t": (-32768, 32767)}
    if storage not in limits:
        raise ValueError(f"Неизвестный тип C массива: {storage}")
    return limits[storage]


def a2l_storage(item: dict[str, Any]) -> str:
    return {"uint8_t": "UBYTE", "int8_t": "SBYTE",
            "uint16_t": "UWORD", "int16_t": "SWORD"}[
                calibration_storage_type(item)]


def compu_coefficients(info: dict[str, Any]) -> tuple[list[float], str, bool]:
    """Возвращает A2L обратное raw(physical) преобразование.

    Для invalid/неподдержанного CTM conversion используется identity и
    соответствующая пометка попадает в long identifier.
    """
    d, o2, inverse, scale, o1 = info["conversion"]
    if inverse == 0.0 and d != 0.0 and scale != 0.0:
        return [0.0, d / scale, o2 * d / scale + o1, 0.0, 0.0, 1.0], info["unit"], True
    if inverse != 0.0 and d != 0.0:
        return [0.0, 0.0, inverse, 0.0, d, 0.0], info["unit"], True
    return [0.0, 1.0, 0.0, 0.0, 0.0, 1.0], "raw", False


def physical_value(raw: float, info: dict[str, Any]) -> float:
    d, o2, inverse, scale, o1 = info["conversion"]
    if inverse == 0.0:
        if d == 0.0:
            return raw
        return (raw - o1) * scale / d - o2
    if d == 0.0 or raw == 0.0:
        return raw
    return inverse / (raw * d)


def bounds(item: dict[str, Any], info: dict[str, Any]) -> tuple[float, float]:
    raw_low, raw_high = raw_limits(item)
    if info["lower"] is not None and info["upper"] is not None:
        if info["lower"] < info["upper"]:
            return float(info["lower"]), float(info["upper"])
    values = [physical_value(raw_low, info), physical_value(raw_high, info)]
    values = [value for value in values if math.isfinite(value)]
    if len(values) == 2 and values[0] != values[1]:
        return min(values), max(values)
    return float(raw_low), float(raw_high)


def generate_a2l(template: Path, manifest: dict[str, Any],
                 items: list[dict[str, Any]], addresses: dict[str, int],
                 details: dict[str, Any],
                 flag_base: int = FLAG_STORAGE_BASE
                 ) -> tuple[str, dict[str, int]]:
    report, template_bytes = record_metadata(template)
    records = {int(record["index"]): record for record in report["records"]}
    flag_addresses = relocated_flag_addresses(report["records"], flag_base)
    export_items = select_a2l_items(items)
    output_lines = [
        "/* OPENJ7_IMAGE",
        f"   SOURCE_J7_SHA256={j7_parser.parse_file(template)['sha256']}",
        f"   LINKED_IHX_SHA256={details['image_sha256']}",
        f"   LINKED_BIN_SHA256={details['bin_sha256']}",
        f"   CTP_EXPORT_BIN_SHA256={details['export_bin_sha256']}",
        f"   FLAG_STORAGE_BASE=0x{flag_base:04X}",
        "   ADDRESS_SOURCE=SDCC linker map + calibration_data.sym",
        "   AXIS_NOTE=Non-empty CTM axis handles are retained as annotations;",
        "   their runtime breakpoint vectors are not present in this C image.",
        "*/",
        "ASAP2_VERSION 1 71",
        "A2ML_VERSION 1 71",
        "/begin PROJECT OpenJ7_C509 \"OpenJ7 C509 calibration export\"",
        "  /begin HEADER \"Generated from SDCC compiler metadata and CTM 3.1\"",
        "    VERSION \"0.1\"",
        "  /end HEADER",
        "  /begin MODULE OpenJ7_C509 \"OpenJ7 target J7.2 / C509\"",
        "    /begin MOD_COMMON \"\"",
        "      DEPOSIT ABSOLUTE",
        "      BYTE_ORDER MSB_LAST",
        "      ALIGNMENT_BYTE 1",
        "      ALIGNMENT_WORD 2",
        "      ALIGNMENT_LONG 4",
        "      ALIGNMENT_FLOAT32_IEEE 4",
        "    /end MOD_COMMON",
        "    /begin MOD_PAR \"No transport description; address-only export\"",
        "    /end MOD_PAR",
        "    /begin COMPU_METHOD CM_AXIS_RAW \"Raw axis coordinates\" IDENTICAL \"%12.5\" \"raw\"",
        "    /end COMPU_METHOD",
    ]
    record_layouts: set[str] = set()
    conversion_blocks: list[str] = []
    object_blocks: list[str] = []
    object_names: set[str] = set()
    counts = {"maps": 0, "scalar_characteristics": 0, "scalar_measurements": 0,
              "configuration_flags": 0,
              "axis_descriptors": 0, "unresolved_axes": 0,
              "conversion_fallbacks": 0}

    for item in export_items:
        record_index = int(item["record_index"])
        record = records.get(record_index)
        if record is None or record.get("type") not in (1, 2, 3):
            raise ValueError(f"CTM record {record_index} does not match calibration manifest")
        try:
            info = decode_ctm_item(template_bytes, record)
        except ValueError as exc:
            raise ValueError(f"record_index={record_index}: {exc}") from exc
        address = addresses[item["symbol"]]
        if record_index == DMRV_RECORD_INDEX:
            info["axes"][0].update({
                "unit": "ADC",
                "descriptor": "",
                "start": 0.0,
                "end": 255.0,
            })
        if address > 0xFFFF:
            raise ValueError(f"A2L target address exceeds C509 CODE: {item['symbol']}")
        compu_name = f"CM_{record_index:03d}_{identifier(item['symbol'])[:72]}"
        if compu_name in object_names:
            raise ValueError(f"A2L identifier collision: {compu_name}")
        object_names.add(compu_name)
        coeffs, physical_unit, conversion_valid = compu_coefficients(info)
        if not conversion_valid:
            counts["conversion_fallbacks"] += 1
        lower, upper = bounds(item, info)
        if lower > upper:
            raise ValueError(f"Invalid physical limits for {item['symbol']}")
        conversion_blocks.extend([
            f"    /begin COMPU_METHOD {compu_name} {quote(item['name'])} RAT_FUNC \"%12.5\" {quote(physical_unit)}",
            "      COEFFS " + " ".join(number(value) for value in coeffs),
            "    /end COMPU_METHOD",
        ])
        record_name = f"RL_{a2l_storage(item)}"
        record_layouts.add(record_name)
        base_identifier = identifier(item["symbol"])
        label = str(item["name"])
        if not conversion_valid:
            label += " [CTM conversion unavailable; identity/raw display]"

        if record["type"] == 3:
            measurement_name = f"MEAS_{record_index:03d}_{base_identifier[:72]}"
            characteristic_name = f"CAL_{record_index:03d}_{base_identifier[:72]}"
            for name in (measurement_name, characteristic_name):
                if name in object_names:
                    raise ValueError(f"A2L identifier collision: {name}")
                object_names.add(name)
            object_blocks.extend([
                f"    /begin MEASUREMENT {measurement_name} {quote(label)} {a2l_storage(item)} {compu_name} 0 0 {number(lower)} {number(upper)}",
                f"      ECU_ADDRESS 0x{address:04X}",
                "    /end MEASUREMENT",
                f"    /begin CHARACTERISTIC {characteristic_name} {quote(label)} VALUE 0x{address:04X} {record_name} 0 {compu_name} {number(lower)} {number(upper)}",
                "    /end CHARACTERISTIC",
            ])
            counts["scalar_characteristics"] += 1
            counts["scalar_measurements"] += 1
            continue

        characteristic_name = f"CAL_{record_index:03d}_{base_identifier[:72]}"
        if characteristic_name in object_names:
            raise ValueError(f"A2L identifier collision: {characteristic_name}")
        object_names.add(characteristic_name)
        characteristic_type = "CURVE" if record["type"] == 1 else "MAP"
        object_blocks.append(
            f"    /begin CHARACTERISTIC {characteristic_name} {quote(label)} {characteristic_type} 0x{address:04X} {record_name} 0 {compu_name} {number(lower)} {number(upper)}"
        )
        for axis_index, axis in enumerate(info["axes"]):
            points = int(axis["points"])
            if points <= 0:
                raise ValueError(f"Нулевая ось в записи {record_index}")
            start, end = float(axis["start"]), float(axis["end"])
            step = 0.0 if points == 1 else (end - start) / (points - 1)
            descriptor = axis.get("descriptor", "")
            if descriptor:
                counts["unresolved_axes"] += 1
            counts["axis_descriptors"] += 1
            object_blocks.extend([
                f"      /begin AXIS_DESCR FIX_AXIS NO_INPUT_QUANTITY CM_AXIS_RAW {points} {number(min(start, end))} {number(max(start, end))}",
                f"        PHYS_UNIT {quote(axis['unit'])}",
                f"        FIX_AXIS_PAR_DIST {number(start)} {number(step)} {points}",
            ])
            if descriptor:
                object_blocks.extend([
                    "        /begin ANNOTATION",
                    "          /begin ANNOTATION_TEXT",
                    f"            {quote('Opaque .j7 runtime-axis handle: ' + descriptor)}",
                    "          /end ANNOTATION_TEXT",
                    "        /end ANNOTATION",
                ])
            object_blocks.append("      /end AXIS_DESCR")
        object_blocks.append("    /end CHARACTERISTIC")
        counts["maps"] += 1

    conversion_blocks.extend([
        '    /begin COMPU_VTAB VT_OPENJ7_BOOLEAN "Состояние флага" TAB_VERB 2 0 "Отключено" 1 "Включено"',
        "    /end COMPU_VTAB",
        '    /begin COMPU_METHOD CM_OPENJ7_BOOLEAN "Флаг комплектации" TAB_VERB "%1.0" ""',
        "      COMPU_TAB_REF VT_OPENJ7_BOOLEAN",
        "    /end COMPU_METHOD",
    ])
    output_lines.extend(conversion_blocks)
    if A2L_CONFIGURATION_FLAGS:
        record_layouts.add("RL_UBYTE")
    for record_name in sorted(record_layouts):
        dtype = record_name.removeprefix("RL_")
        output_lines.extend([
            f"    /begin RECORD_LAYOUT {record_name}",
            f"      FNC_VALUES 1 {dtype} ROW_DIR DIRECT",
            "    /end RECORD_LAYOUT",
        ])
    for identifier_name, label, address, bit_mask in A2L_CONFIGURATION_FLAGS:
        if address not in flag_addresses:
            raise ValueError(f"CTM не содержит байт флагов CODE[0x{address:04X}]")
        export_address = flag_addresses[address]
        object_blocks.extend([
            f'    /begin CHARACTERISTIC {identifier_name} {quote(label)} VALUE '
            f'0x{export_address:04X} RL_UBYTE 0 CM_OPENJ7_BOOLEAN 0 1',
            f"      BIT_MASK 0x{bit_mask:02X}",
            "    /end CHARACTERISTIC",
        ])
        counts["configuration_flags"] += 1
    output_lines.extend(object_blocks)
    output_lines.extend(["  /end MODULE", "/end PROJECT", ""])
    text = "\n".join(output_lines)
    parse_a2l_scopes(text)
    expected_characteristics = sum(
        2 if records[int(item["record_index"])].get("type") == 3 else 1
        for item in export_items) + len(A2L_CONFIGURATION_FLAGS)
    expected_measurements = sum(
        1 for item in export_items
        if records[int(item["record_index"])].get("type") == 3)
    if len(re.findall(r"^\s*/begin CHARACTERISTIC\b", text, re.M)) != expected_characteristics:
        raise ValueError(
            f"A2L должна содержать {expected_characteristics} калибровочных characteristics")
    if len(re.findall(r"^\s*/begin MEASUREMENT\b", text, re.M)) != expected_measurements:
        raise ValueError(
            f"A2L должна содержать {expected_measurements} scalar measurements")
    expected_layouts = len({a2l_storage(item) for item in export_items}
                           | ({"UBYTE"} if A2L_CONFIGURATION_FLAGS else set()))
    if len(record_layouts) != expected_layouts:
        raise ValueError(f"RECORD_LAYOUT count {len(record_layouts)} != {expected_layouts}")
    return text, counts


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--template", type=Path, default=DEFAULT_REF)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--link-map", type=Path, default=DEFAULT_LINK_MAP)
    parser.add_argument("--symbols", type=Path, default=DEFAULT_SYMBOLS)
    parser.add_argument("--ihx", type=Path, default=DEFAULT_IHX)
    parser.add_argument("--source-bin", type=Path, default=DEFAULT_SOURCE_BIN,
                        help="Закреплённый BIN-источник для проверки ДМРВ")
    parser.add_argument("--export-bin", type=Path,
                        default=ROOT / "build-stage3/openj7_v0.1_final.bin",
                        help="Финальный CTP BIN, с которым связывается A2L")
    parser.add_argument("--flag-base", type=lambda value: int(value, 0),
                        default=FLAG_STORAGE_BASE,
                        help="База relocated-флагов; должна совпадать с gen_j7.py")
    parser.add_argument("--output", type=Path,
                        default=ROOT / "build-stage3/openj7_v0.1_final.a2l")
    args = parser.parse_args()
    manifest, items, addresses, details = collect_linked_image(
        args.manifest, args.template, args.link_map, args.symbols, args.ihx,
        args.flag_base)
    export_bin = args.export_bin.read_bytes()
    source_bin = args.source_bin.read_bytes()
    if len(export_bin) != 0x10000 or len(source_bin) != 0x10000:
        raise ValueError("CTP export BIN и исходный BIN должны иметь размер 64 КиБ")
    if sha256(source_bin) != manifest["reference_bin"]["sha256"].upper():
        raise ValueError("SHA-256 исходного BIN не совпадает с calibration_manifest")
    template_report, _ = record_metadata(args.template)
    flag_addresses = relocated_flag_addresses(
        template_report["records"], args.flag_base)
    for source_address in {entry[2] for entry in A2L_CONFIGURATION_FLAGS}:
        export_address = flag_addresses[source_address]
        if export_bin[export_address] != source_bin[source_address]:
            raise ValueError(
                f"Флаг CODE[0x{source_address:04X}] не перенесён в "
                f"CODE[0x{export_address:04X}] с исходным значением")
    dmrv = bytearray()
    for index in range(DMRV_CELL_COUNT):
        low = source_bin[DMRV_SOURCE_LOW_BYTE + index]
        high = source_bin[DMRV_SOURCE_HIGH_BYTE + index]
        dmrv.extend(((high << 8) | low).to_bytes(2, "little"))
    dmrv_code_address = int(details["dmrv_code_address"], 16)
    if export_bin[dmrv_code_address:dmrv_code_address + len(dmrv)] != dmrv:
        raise ValueError("ДМРВ в CTP export BIN не совпадает с linked CODE")
    details["export_bin_sha256"] = sha256(export_bin)
    text, counts = generate_a2l(args.template, manifest, items, addresses,
                                details, args.flag_base)
    atomic_write(args.output, text, encoding="utf-8-sig")
    reloaded = args.output.read_text(encoding="utf-8-sig")
    parse_a2l_scopes(reloaded)
    print(f"OK: {args.output}; characteristics="
          f"{counts['maps'] + counts['scalar_characteristics'] + counts['configuration_flags']} "
          f"({counts['maps']} maps + {counts['scalar_characteristics']} scalars + "
          f"{counts['configuration_flags']} flags); "
          f"measurements={counts['scalar_measurements']}; "
          f"axis handles unresolved={counts['unresolved_axes']}; "
          f"identity conversions={counts['conversion_fallbacks']}.")
    print("A2L check: balanced block scopes and object counts; no vendor parser installed.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, json.JSONDecodeError,
            struct.error, UnicodeDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
