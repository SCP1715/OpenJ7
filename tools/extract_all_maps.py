#!/usr/bin/env python3
"""Экспортирует карты и скалярные калибровки из закреплённого J7ESA BIN."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import sys
import tempfile
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "spec-extract"))
from j7_parser import parse_file  # noqa: E402
from calibration_export_common import (
    CALIBRATION_EXCLUSION_REASONS, EXCLUDED_CALIBRATION_RECORD_INDICES)


J7_TYPES = {
    0: ("uint8_t", "uint8"),
    1: ("int8_t", "int8"),
    2: ("uint16_t", "uint16-le"),
    3: ("int16_t", "int16-le"),
    4: ("uint16_t", "uint16-be"),
    5: ("int16_t", "int16-be"),
    6: ("uint16_t", "uint16-separated"),
}

DMRV_MAP_NAME = "Тарировка ДМРВ"
DMRV_LOW_BYTE_BASE = 0xA358
DMRV_HIGH_BYTE_BASE = 0xA458

TRANSLITERATION = str.maketrans({
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d",
    "е": "e", "ё": "e", "ж": "zh", "з": "z", "и": "i",
    "й": "y", "к": "k", "л": "l", "м": "m", "н": "n",
    "о": "o", "п": "p", "р": "r", "с": "s", "т": "t",
    "у": "u", "ф": "f", "х": "kh", "ц": "ts", "ч": "ch",
    "ш": "sh", "щ": "sch", "ъ": "", "ы": "y", "ь": "",
    "э": "e", "ю": "yu", "я": "ya",
})


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def write_atomic(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary_name = tempfile.mkstemp(prefix=f".{path.name}.",
                                           suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
        os.replace(temporary_name, path)
    except Exception:
        try:
            os.unlink(temporary_name)
        except FileNotFoundError:
            pass
        raise


def write_json(path: Path, data: dict[str, Any]) -> None:
    payload = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    write_atomic(path, payload.encode("utf-8"))


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def address_value(record: dict[str, Any]) -> int | None:
    address = record.get("address_decoded")
    if not isinstance(address, str):
        return None
    try:
        return int(address, 16)
    except ValueError:
        return None


def slug(text: str) -> str:
    value = unicodedata.normalize("NFKD", text.lower().translate(TRANSLITERATION))
    value = "".join(char for char in value if not unicodedata.combining(char))
    value = re.sub(r"[^a-z0-9]+", "_", value).strip("_")
    return value[:64] or "unnamed"


def finite_or_none(value: Any) -> float | None:
    if isinstance(value, (int, float)) and math.isfinite(value):
        return value
    return None


def type_description(record: dict[str, Any]) -> tuple[str, str, int]:
    code = int(record.get("const_type", -1))
    if code not in J7_TYPES:
        raise ValueError(f"Неизвестный .j7 const_type={code}")
    c_type, encoding = J7_TYPES[code]
    size = int(record.get("element_size_bytes_candidate") or 0)
    if size not in (1, 2):
        raise ValueError(f"Некорректный размер ячейки для const_type={code}")
    return c_type, encoding, size


def load_legacy_symbols(path: Path) -> dict[tuple[int, str], dict[str, Any]]:
    if not path.exists():
        return {}
    manifest = read_json(path)
    result: dict[tuple[int, str], dict[str, Any]] = {}
    for item in manifest.get("maps", []):
        address = int(item["address"], 16)
        key = (address, item.get("j7_name", ""))
        if key in result:
            raise ValueError(f"В пилотном manifest повторяется ресурс {key}")
        result[key] = item
    return result


def make_entry(record: dict[str, Any], image: bytes,
               output_dir: Path,
               legacy: dict[tuple[int, str], dict[str, Any]],
               kind: str) -> tuple[dict[str, Any], bytes | None]:
    address = address_value(record)
    if address is None:
        address_text = None
    else:
        address_text = f"0x{address:08X}"

    c_type, encoding, element_size = type_description(record)
    name = str(record.get("name", "")).strip()
    legacy_item = legacy.get((address, name)) if address is not None else None
    if legacy_item is None and address is not None:
        candidates = [item for (legacy_address, legacy_name), item
                      in legacy.items()
                      if legacy_address == address
                      and name.startswith(legacy_name + " (")]
        if len(candidates) > 1:
            raise ValueError(f"Неоднозначная legacy-калибровка по адресу {address_text}")
        if candidates:
            legacy_item = candidates[0]

    if kind == "map":
        declared_width = int(record.get("x_points") or 0)
        declared_height = int(record.get("z_points") or 1)
        width = declared_width
        height = declared_height
        count = width * height
        declared_size = count * element_size
        shape = "1D" if record.get("type_name") == "1d-map" else "2D"
    else:
        width = height = count = 1
        declared_size = element_size
        shape = "scalar"

    storage_width = width
    storage_height = height
    storage_count = count
    storage_size = declared_size
    storage_type = c_type
    symbol_prefix = "Map" if kind == "map" else "Calibration_Scalar"
    if legacy_item is not None:
        symbol = str(legacy_item["symbol"])
        file_name = str(legacy_item["file"])
        storage_type = str(legacy_item["c_type"])
        storage_width = int(legacy_item["width"])
        storage_height = int(legacy_item["height"])
        storage_count = storage_width * storage_height
        storage_size = int(legacy_item["size_bytes"])
        # Пилотный код намеренно читает ещё одну ячейку за границей
        # описанной 32-точечной таблицы тарировки ДТОЖ.
        if storage_size != declared_size:
            if (kind != "map" or name != "Тарировка ДТОЖ"
                    or storage_size != declared_size + element_size):
                raise ValueError(f"Неожиданный дополнительный размер для {name}")
    else:
        prefix = f"{symbol_prefix}_J7_{int(record['index']):03d}"
        symbol = f"{prefix}_{slug(name)}"
        address_slug = f"{address:04X}" if address is not None else "noaddr"
        file_name = f"{int(record['index']):03d}_{address_slug}_{slug(name)}.bin"

    entry: dict[str, Any] = {
        "record_index": int(record["index"]),
        "name": name,
        "address": address_text,
        "shape": shape,
        "width": storage_width,
        "height": storage_height,
        "cell_count": storage_count,
        "declared_cell_count": count,
        "size_bytes": storage_size,
        "declared_size_bytes": declared_size,
        "element_size_bytes": element_size,
        "j7_const_type": int(record["const_type"]),
        "j7_type": c_type,
        "c_type": storage_type,
        "encoding": encoding,
        "status": "not-extracted",
    }

    if kind == "map":
        entry["axes"] = {
            "x": {
                "points": declared_width,
                "units": record.get("x_units", ""),
                "start": finite_or_none(record.get("x_start")),
                "end": finite_or_none(record.get("x_end")),
                "descriptor": record.get("x_axis_table", ""),
            },
            "y": {
                "points": declared_height,
                "units": record.get("z_units", "") if height > 1 else
                         record.get("y_units", ""),
                "descriptor": record.get("z_axis_table", "") if height > 1 else "",
            },
            "value_units": record.get("y_units", ""),
        }
    else:
        entry["units"] = record.get("units", "")
        entry["precision"] = record.get("precision")
        entry["axes"] = None

    if kind == "map" and name == DMRV_MAP_NAME:
        if (c_type != "uint16_t" or encoding != "uint16-separated"
                or count != 256 or element_size != 2):
            raise ValueError("Метаданные карты ДМРВ не совпадают с проверенным профилем")
        end = DMRV_HIGH_BYTE_BASE + count
        if end > min(len(image), 0x10000):
            raise ValueError("В BIN нет обеих 256-байтовых плоскостей тарировки ДМРВ")
        values = [
            (image[DMRV_HIGH_BYTE_BASE + index] << 8)
            | image[DMRV_LOW_BYTE_BASE + index]
            for index in range(count)
        ]
        payload = b"".join(value.to_bytes(2, "little") for value in values)
        entry["encoding"] = "uint16-le"
        entry["source_encoding"] = "uint16-separated"
        entry["source_addresses"] = [
            f"0x{DMRV_LOW_BYTE_BASE:04X}",
            f"0x{DMRV_HIGH_BYTE_BASE:04X}",
        ]
        entry["source_ranges"] = [
            {"address": f"0x{DMRV_LOW_BYTE_BASE:04X}",
             "size_bytes": count, "role": "low-byte plane"},
            {"address": f"0x{DMRV_HIGH_BYTE_BASE:04X}",
             "size_bytes": count, "role": "high-byte plane"},
        ]
        entry["source_note"] = (
            "В коде J7ESA значение собирается как "
            "256 * CODE[0xA458+x] + CODE[0xA358+x]."
        )
    else:
        if (address is None or address > 0xFFFF
                or address + storage_size > min(len(image), 0x10000)):
            entry["status"] = "TODO: address not found in 64KiB CODE image"
            entry["reason"] = "No extractable CODE range at the .j7 address"
            return entry, None
        if encoding == "uint16-separated":
            entry["status"] = "TODO: separated-word storage layout not verified"
            entry["reason"] = "No verified separated-word image mapping for this record"
            return entry, None

        payload = image[address:address + storage_size]
        if len(payload) != storage_size:
            raise ValueError(f"Короткий BIN-диапазон для {name} @ {address_text}")
        entry["source_ranges"] = [
            {"address": f"0x{address:04X}",
             "size_bytes": storage_size, "role": "contiguous"},
        ]

    if storage_count * (2 if storage_type in ("uint16_t", "int16_t") else 1) != storage_size:
        raise ValueError(f"Тип/размер C-массива расходится для {name}")
    entry.update({
        "file": file_name,
        "symbol": symbol,
        "sha256": sha256(payload),
        "status": "extracted",
    })
    if storage_size != declared_size:
        entry["note"] = "C-reader uses one extra interpolation endpoint beyond .j7 point count"
    return entry, payload


def markdown_inventory(manifest: dict[str, Any]) -> str:
    summary = manifest["summary"]
    lines = [
        "# Инвентаризация калибровок J7ESA",
        "",
        f"Источник .j7 SHA-256: `{manifest['j7']['sha256']}`.",
        f"Источник калибровочных байтов: `{manifest['reference_bin']['path']}`; "
        f"SHA-256 `{manifest['reference_bin']['sha256']}`.",
        "",
        f"Карт: {summary['map_records']} (извлечено {summary['map_extracted']}, "
        f"пропущено {summary['map_skipped']}); скаляров: {summary['scalar_records']} "
        f"(извлечено {summary['scalar_extracted']}).",
        f"Байты массивов в C-выгрузке: {summary['generated_array_bytes']}; "
        f"логические карты по размерностям: {summary['declared_map_bytes']}; "
        f"покрытие уникальных CODE-адресов карт: {summary['unique_map_address_bytes']}.",
        "",
        "Размеры описывают логические C-массивы. Совпадающие адреса в .j7 "
        "сохранены отдельными записями, поскольку это могут быть варианты "
        "представления/комплектации.",
        "",
        "| Запись | Адрес .j7 | Источник в BIN | Размер | Тип | Оси / размерность | Статус |",
        "|---|---:|---|---:|---|---|---|",
    ]
    for item in manifest.get("excluded_calibration_records", []):
        lines.append(
            f"В OpenJ7 исключена запись {item['record_index']} "
            f"«{item['name']}»: {item['reason']}")
    if manifest.get("excluded_calibration_records"):
        lines.append("")
    for item in manifest["maps"]:
        axes = item.get("axes") or {}
        x = axes.get("x", {})
        y = axes.get("y", {})
        axis_text = (f"{x.get('points', '?')}×{y.get('points', '?')}; "
                     f"X={x.get('units', '')}; Y={y.get('units', '')}")
        source_text = "; ".join(
            f"{part['address']} ({part.get('role', '')})"
            for part in item.get("source_ranges", [])
        ) or "не установлен"
        name = item["name"].replace("|", "\\|").replace("\n", " ")
        lines.append(
            f"| {name} | `{item.get('address') or 'нет'}` | "
            f"{source_text} | {item['declared_size_bytes']} B | `{item['j7_type']}` "
            f"(code {item['j7_const_type']}) | {axis_text} | {item['status']} |"
        )
    lines.extend(["", "Подробные скалярные записи находятся в `calibration_manifest.json`.", ""])
    return "\n".join(lines)


def extract(args: argparse.Namespace) -> dict[str, Any]:
    j7 = parse_file(args.j7)
    if not j7.get("supported_container") or j7.get("warnings"):
        raise ValueError(".j7 не прошёл полный разбор CTM")

    name_index = read_json(args.name_index)
    expected_j7_sha = name_index.get("reference", {}).get("j7_file_sha256", "").upper()
    if j7["sha256"] != expected_j7_sha:
        raise ValueError("SHA-256 .j7 не совпадает с закреплённым name-index")

    structure = read_json(args.structure)
    structure_files = structure.get("files", [])
    structure_match = next((entry for entry in structure_files
                            if entry.get("sha256", "").upper() == j7["sha256"]), None)
    if structure_match is None or int(structure_match.get("record_count", -1)) != len(j7["records"]):
        raise ValueError("j7_structure.json не соответствует закреплённому .j7")

    image = args.bin.read_bytes()
    vectors = read_json(args.bin_pin)
    expected_bin_sha = (args.bin_sha256 or
                        vectors["reference_image"]["bin_sha256"]).upper()
    actual_bin_sha = sha256(image)
    if actual_bin_sha != expected_bin_sha or len(image) != 0x10000:
        raise ValueError("BIN не совпадает с ожидаемым SHA-256 или размером 64 КиБ")

    legacy = load_legacy_symbols(args.legacy_manifest)
    args.output.mkdir(parents=True, exist_ok=True)
    previous_manifest_path = args.output / "manifest_all.json"
    previous_manifest = (read_json(previous_manifest_path)
                         if previous_manifest_path.exists() else {})
    calibration_overrides = read_json(args.calibration_overrides)
    record_overrides = calibration_overrides.get("record_overrides", {})
    custom_calibrations = calibration_overrides.get("openj7_calibrations", [])
    if not isinstance(record_overrides, dict) or not isinstance(custom_calibrations, list):
        raise ValueError("Некорректный файл переопределений калибровок")
    maps: list[dict[str, Any]] = []
    parameters: list[dict[str, Any]] = []
    written_payloads: list[bytes] = []

    for record in j7["records"]:
        if int(record["index"]) in EXCLUDED_CALIBRATION_RECORD_INDICES:
            continue
        kind = record.get("type_name")
        if kind not in ("1d-map", "2d-map", "scalar"):
            continue
        entry, payload = make_entry(record, image, args.output, legacy,
                                    "map" if kind in ("1d-map", "2d-map") else "scalar")
        override = record_overrides.get(str(record["index"]), {})
        if not isinstance(override, dict) or set(override) - {
                "compile_flag", "axes_y"}:
            raise ValueError(f"Недопустимое переопределение записи {record['index']}")
        axes_y_override = override.get("axes_y")
        if axes_y_override is not None:
            if (entry["shape"] != "2D"
                    or not isinstance(axes_y_override, dict)
                    or set(axes_y_override) - {"units", "descriptor"}
                    or any(not isinstance(value, str)
                           for value in axes_y_override.values())):
                raise ValueError(
                    f"Некорректная ось Y для записи {record['index']}"
                )
            entry["axes"]["y"].update(axes_y_override)
        if "compile_flag" in override:
            entry["compile_flag"] = override["compile_flag"]
        if payload is not None:
            write_atomic(args.output / entry["file"], payload)
            written_payloads.append(payload)
        if kind in ("1d-map", "2d-map"):
            maps.append(entry)
        else:
            parameters.append(entry)

    extracted_maps = [entry for entry in maps if entry["status"] == "extracted"]
    extracted_scalars = [entry for entry in parameters if entry["status"] == "extracted"]
    intervals = []
    for entry in extracted_maps:
        sources = entry.get("source_ranges") or [{
            "address": entry["address"], "size_bytes": entry["size_bytes"]
        }]
        intervals.extend(
            (int(source["address"], 16),
             int(source["address"], 16) + int(source["size_bytes"]))
            for source in sources
        )
    intervals.sort()
    unique_bytes = 0
    last_end = -1
    for start, end in intervals:
        if end <= last_end:
            continue
        unique_bytes += end - max(start, last_end)
        last_end = max(last_end, end)

    summary = {
        "j7_records": len(j7["records"]),
        "map_records": len(maps),
        "map_extracted": len(extracted_maps),
        "map_skipped": len(maps) - len(extracted_maps),
        "scalar_records": len(parameters),
        "scalar_extracted": len(extracted_scalars),
        "excluded_calibration_records": sum(
            int(record["index"]) in EXCLUDED_CALIBRATION_RECORD_INDICES
            for record in j7["records"]),
        "other_record_types": dict(Counter(record.get("type_name", "unknown")
                                            for record in j7["records"]
                                            if record.get("type_name") not in
                                            ("1d-map", "2d-map", "scalar"))),
        "declared_map_bytes": sum(int(item["declared_size_bytes"]) for item in maps),
        "extractable_map_bytes": sum(int(item["declared_size_bytes"])
                                      for item in extracted_maps),
        "unique_map_address_bytes": unique_bytes,
        "scalar_bytes": sum(int(item["size_bytes"]) for item in extracted_scalars),
        "generated_map_array_bytes": sum(int(item["size_bytes"])
                                          for item in extracted_maps),
        "generated_scalar_array_bytes": sum(int(item["size_bytes"])
                                             for item in extracted_scalars),
        "generated_array_bytes": sum(len(payload) for payload in written_payloads),
        "cell_types": dict(Counter(item["j7_type"] for item in maps)),
    }
    manifest = {
        "schema": "openj7-calibration-complete-export/v1",
        "j7": {"path": str(args.j7), "sha256": j7["sha256"]},
        "reference_bin": {"path": str(args.bin), "sha256": actual_bin_sha,
                          "size_bytes": len(image), "address_base": "0x0000"},
        "excluded_calibration_records": [
            {"record_index": int(record["index"]),
             "name": str(record.get("name", "")).strip(),
             "reason": CALIBRATION_EXCLUSION_REASONS[int(record["index"])]}
            for record in j7["records"]
            if int(record["index"]) in EXCLUDED_CALIBRATION_RECORD_INDICES
        ],
        "openj7_calibrations": custom_calibrations,
        "limitations": [
            ("OpenJ7 merges record 325 into the 16-bit record 324 at 0x5F24; "
             "record 428 is omitted because 0x5FE6 holds a RET trampoline."),
            "The .j7 contains descriptors; cell bytes are read from the SHA-pinned reference BIN.",
            "The signed/word C types follow .j7 const_type metadata; no floating-point data is generated.",
            "The .j7 DMRV address 0xFFFFFF96 is a non-CODE sentinel; its table is reconstructed from source-derived planes at 0xA358/0xA458.",
            "The generated DMRV uint16 array is a normalized C representation, not proof of CTP type-6 serialization.",
            "Duplicate/overlapping .j7 addresses are retained as separate logical calibrations.",
        ],
        "summary": summary,
        "maps": maps,
        "parameters": parameters,
    }
    current_files = {str(item["file"]) for item in maps + parameters
                     if item.get("file")}
    for previous_item in (previous_manifest.get("maps", [])
                          + previous_manifest.get("parameters", [])):
        stale_name = Path(str(previous_item.get("file", ""))).name
        if not stale_name or stale_name in current_files:
            continue
        stale_path = (args.output / stale_name).resolve()
        if (stale_name and stale_name not in current_files
                and stale_path.parent == args.output.resolve()
                and stale_path.is_file()):
            stale_path.unlink()
    write_json(args.output / "manifest_all.json", manifest)
    write_json(args.manifest_doc, manifest)
    write_atomic(args.inventory, markdown_inventory(manifest).encode("utf-8"))
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--j7", type=Path, default=(
        ROOT.parent / "j7esa-v0.4.9-git" / "source" / "map" /
        "j7esa_v0.4.9.j7"))
    parser.add_argument("--bin", type=Path, default=(
        ROOT / "build-verification-current" / "reference-analysis" /
        "reference.bin"))
    parser.add_argument("--bin-sha256", type=str, default=None,
                        help="Явный SHA-256 отдельного 64-КиБ образа калибровок")
    parser.add_argument("--bin-pin", type=Path, default=(
        ROOT / "docs" / "spec" / "crank-sync" / "vectors.json"))
    parser.add_argument("--name-index", type=Path, default=(
        ROOT / "docs" / "spec" / "_generated" / "j7esa-name-index.json"))
    parser.add_argument("--structure", type=Path, default=(
        ROOT / "docs" / "spec" / "_generated" / "j7_structure.json"))
    parser.add_argument("--legacy-manifest", type=Path, default=(
        ROOT / "calibration_data" / "manifest.json"))
    parser.add_argument("--calibration-overrides", type=Path, default=(
        ROOT / "calibration_data" / "openj7_calibration_overrides.json"))
    parser.add_argument("--output", type=Path, default=(
        ROOT / "calibration_data" / "all_maps"))
    parser.add_argument("--manifest-doc", type=Path, default=(
        ROOT / "docs" / "spec" / "_generated" / "calibration_manifest.json"))
    parser.add_argument("--inventory", type=Path, default=(
        ROOT / "docs" / "spec" / "_generated" / "calibration_inventory.md"))
    args = parser.parse_args()
    try:
        manifest = extract(args)
    except (KeyError, OSError, TypeError, ValueError) as exc:
        print(f"Ошибка полного извлечения калибровок: {exc}", file=sys.stderr)
        return 2

    summary = manifest["summary"]
    print("Тип | записей | извлечено | размер .j7 | байт C-массивов")
    for kind, count_key, extracted_key, bytes_key in (
        ("Карты 1D/2D", "map_records", "map_extracted", "declared_map_bytes"),
        ("Скалярные параметры", "scalar_records", "scalar_extracted", "scalar_bytes"),
    ):
        emitted_key = ("generated_map_array_bytes" if kind.startswith("Карты")
                       else "generated_scalar_array_bytes")
        print(f"{kind} | {summary[count_key]} | {summary[extracted_key]} | "
              f"{summary[bytes_key]} | {summary[emitted_key]}")
    print(f"Файл полного списка: {args.inventory}")
    print(f"JSON manifest: {args.manifest_doc}")
    for item in manifest["maps"]:
        print(f"{item['name']} | {item['address'] or 'TODO'} | "
              f"{item['declared_size_bytes']} B | {item['j7_type']} | "
              f"{item['status']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
