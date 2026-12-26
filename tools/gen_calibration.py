#!/usr/bin/env python3
"""Создаёт C-массивы ROM из проверенных извлечённых raw-карт."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import tempfile
from pathlib import Path
from typing import Any

from injection_phase_calibration import (
    convert_start_soi_to_eoi,
    convert_soi_map_to_eoi,
    read_byte_include,
)


ROOT = Path(__file__).resolve().parents[1]


def read_manifest(path: Path) -> dict[str, Any]:
    manifest = json.loads(path.read_text(encoding="utf-8"))
    if manifest.get("schema") not in (
            "openj7-calibration-map-export/v1",
            "openj7-calibration-complete-export/v1"):
        raise ValueError("Неизвестная версия manifest.json")
    if not manifest.get("reference_bin", {}).get("sha256"):
        raise ValueError("В manifest нет SHA-256 исходного BIN")
    maps = manifest.get("maps")
    if not isinstance(maps, list) or not maps:
        raise ValueError("В manifest нет извлечённых карт")
    arrays = [item for item in maps if item.get("status", "extracted") == "extracted"]
    if manifest.get("schema") == "openj7-calibration-complete-export/v1":
        parameters = manifest.get("parameters")
        if not isinstance(parameters, list):
            raise ValueError("В manifest нет списка скалярных калибровок")
        arrays.extend(item for item in parameters if item.get("status") == "extracted")
    if not arrays:
        raise ValueError("В manifest нет извлекаемых массивов")
    if len({item.get("symbol") for item in arrays}) != len(arrays):
        raise ValueError("В manifest повторяются имена C-массивов")
    custom_arrays = manifest.get("openj7_calibrations", [])
    if not isinstance(custom_arrays, list):
        raise ValueError("openj7_calibrations должен быть списком")
    symbols = {item.get("symbol") for item in arrays}
    for item in custom_arrays:
        values = item.get("values")
        c_type = item.get("c_type")
        limits = {"uint8_t": (0, 0xFF), "int8_t": (-0x80, 0x7F)}
        if (c_type not in limits or not isinstance(values, list)
                or len(values) != int(item.get("size_bytes", 0))
                or len(values) != int(item.get("width", 0))
                * int(item.get("height", 0))):
            raise ValueError(f"Некорректная пользовательская калибровка: {item.get('name')}")
        if item.get("symbol") in symbols:
            raise ValueError(f"Повторяется символ калибровки: {item.get('symbol')}")
        minimum, maximum = limits[c_type]
        if any(not isinstance(value, int) or value < minimum or value > maximum
               for value in values):
            raise ValueError(
                f"Значения {item.get('symbol')} не помещаются в {c_type}")
        symbols.add(item["symbol"])
    return manifest


def write_atomic(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary_name = tempfile.mkstemp(prefix=f".{path.name}.",
                                           suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(text)
        os.replace(temporary_name, path)
    except Exception:
        try:
            os.unlink(temporary_name)
        except FileNotFoundError:
            pass
        raise


def load_arrays(manifest: dict[str, Any], data_dir: Path) -> list[dict[str, Any]]:
    arrays = []
    unsigned_api_signed_surfaces = {
        "Map_Ignition_Throttle_16x16",
        "Map_Ignition_Pressure_16x16",
        "Map_Ignition_Emergency_16x16",
    }
    records = [item for item in manifest["maps"]
               if item.get("status", "extracted") == "extracted"]
    if manifest.get("schema") == "openj7-calibration-complete-export/v1":
        records.extend(item for item in manifest.get("parameters", [])
                       if item.get("status") == "extracted")
    for item in records:
        path = data_dir / item["file"]
        raw = path.read_bytes()
        if len(raw) != int(item["size_bytes"]):
            raise ValueError(f"Размер {path.name} не совпадает с manifest")
        if hashlib.sha256(raw).hexdigest().upper() != item["sha256"].upper():
            raise ValueError(f"SHA-256 {path.name} не совпадает с manifest")
        cell_count = int(item.get("cell_count",
                                 int(item["width"]) * int(item["height"])))
        cell_sizes = {"uint8_t": 1, "int8_t": 1,
                      "uint16_t": 2, "int16_t": 2}
        c_type = item["c_type"]
        if c_type not in cell_sizes:
            raise ValueError(f"Неподдерживаемый тип ячеек: {item['c_type']}")
        if len(raw) != cell_count * cell_sizes[c_type]:
            raise ValueError(f"Геометрия/тип {path.name} не совпадают с размером данных")
        encoding = item.get("encoding", c_type)
        values = decode_cells(raw, cell_count, c_type, encoding)
        if (item["symbol"] in unsigned_api_signed_surfaces
                and any(value >= 0x80 for value in raw)):
            raise ValueError(
                f"{item['symbol']} содержит отрицательные signed cells; "
                "текущий API интерполяции читает unsigned raw bytes"
            )
        arrays.append({**item, "values": values})
    return alias_shared_source_ranges(arrays)


def alias_shared_source_ranges(arrays: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Объединяет дубликаты, указывающие на одну непрерывную область BIN."""
    groups: dict[tuple[str, str, Any], list[dict[str, Any]]] = {}
    for item in arrays:
        ranges = item.get("source_ranges", [])
        if len(ranges) != 1 or ranges[0].get("role") != "contiguous":
            continue
        key = (str(ranges[0]["address"]).lower(), item["c_type"],
               item.get("compile_flag"))
        groups.setdefault(key, []).append(item)

    for group in groups.values():
        if len(group) < 2:
            continue
        canonical = max(group, key=lambda item: len(item["values"]))
        values = canonical["values"]
        for item in group:
            if item is canonical:
                continue
            alias_values = item["values"]
            if alias_values != values[:len(alias_values)]:
                raise ValueError(
                    f"Разные значения для общей области BIN: "
                    f"{canonical['symbol']} и {item['symbol']}"
                )
            item["alias_of"] = canonical["symbol"]
    return arrays


def decode_cells(raw: bytes, count: int, c_type: str,
                 encoding: str) -> list[int]:
    if c_type == "uint8_t":
        return list(raw)
    if c_type == "int8_t":
        return [value if value < 0x80 else value - 0x100 for value in raw]
    if encoding in ("uint16-le", "int16-le"):
        byteorder = "little"
    elif encoding in ("uint16-be", "int16-be"):
        byteorder = "big"
    else:
        raise ValueError(f"Неподдерживаемая раскладка ячеек: {encoding}")
    signed = c_type == "int16_t"
    return [int.from_bytes(raw[offset:offset + 2], byteorder,
                           signed=signed)
            for offset in range(0, count * 2, 2)]


def generate_header(arrays: list[dict[str, Any]],
                    custom_arrays: list[dict[str, Any]]) -> str:
    lines = [
        "#ifndef OPENJ7_CALIBRATION_DATA_H",
        "#define OPENJ7_CALIBRATION_DATA_H",
        "",
        "#if defined(OPENJ7_FIXED_LAYOUT)",
        '#include "calibration_fixed.h"',
        "#else",
        '#include "common.h"',
        "",
        "#if defined(__SDCC)",
        "#define OPENJ7_CALIBRATION_ROM __code",
        "#else",
        "#define OPENJ7_CALIBRATION_ROM",
        "#endif",
        "",
        "/* Данные карт находятся в ROM; источник каждой записи указан ниже. */",
    ]
    for item in arrays:
        compile_flag = item.get("compile_flag")
        if compile_flag:
            lines.append(f"#if defined({compile_flag})")
        lines.append(f"#define {item['symbol']}_COUNT {len(item['values'])}u")
        if item.get("alias_of"):
            lines.append(f"#define {item['symbol']} {item['alias_of']}")
        else:
            lines.append(
                f"extern OPENJ7_CALIBRATION_ROM const {item['c_type']} "
                f"{item['symbol']}[{item['symbol']}_COUNT];"
            )
        if compile_flag:
            lines.append("#endif")
    for item in custom_arrays:
        if item.get("values_by_cylinder_count"):
            lines.append(
                f"#define {item['symbol']}_COUNT OPENJ7_CYLINDER_COUNT")
        else:
            lines.append(f"#define {item['symbol']}_COUNT {len(item['values'])}u")
        lines.append(
            f"extern OPENJ7_CALIBRATION_ROM const {item['c_type']} "
            f"{item['symbol']}[{item['symbol']}_COUNT];"
        )
    lines.extend(["", "#endif /* !OPENJ7_FIXED_LAYOUT */",
                  "#endif /* OPENJ7_CALIBRATION_DATA_H */", ""])
    return "\n".join(lines)


def format_value(value: int, c_type: str) -> str:
    if c_type == "uint8_t":
        return f"0x{value:02X}u"
    if c_type == "int8_t":
        return str(value)
    if c_type == "uint16_t":
        return f"0x{value:04X}u"
    if c_type == "int16_t":
        return str(value)
    raise ValueError(f"Неизвестный C-тип {c_type}")


def generate_source(arrays: list[dict[str, Any]], manifest: dict[str, Any],
                    custom_arrays: list[dict[str, Any]]) -> str:
    bin_sha = manifest["reference_bin"]["sha256"].upper()
    j7_sha = manifest["j7"]["sha256"].upper()
    lines = [
        '#include "calibration_data.h"',
        "",
        "#if !defined(OPENJ7_FIXED_LAYOUT)",
        "/* Данные извлечены без изменения raw-ячеек из закреплённого образа.",
        f" * J7ESA BIN SHA-256: {bin_sha}.",
        f" * J7ESA .j7 SHA-256: {j7_sha}.",
        " */",
    ]
    rpm_quantizer_10200 = next(
        item["values"] for item in arrays
        if item["symbol"] == "Map_Rpm_Quantizer_256")
    rpm_quantizer_7650 = read_byte_include(
        ROOT / "calibration_data/rpm_quantizer_7650.inc")
    rpm_quantizer_7470 = read_byte_include(
        ROOT / "calibration_data/rpm_quantizer_7470.inc")
    calibrations = {item["symbol"]: item["values"] for item in arrays}

    def append_values(values: list[int], c_type: str) -> None:
        formatted = [format_value(value, c_type) for value in values]
        for offset in range(0, len(formatted), 12):
            lines.append("    " + ", ".join(formatted[offset:offset + 12]) + ",")

    for item in arrays:
        if item.get("alias_of"):
            continue
        compile_flag = item.get("compile_flag")
        if compile_flag:
            lines.extend(["", f"#if defined({compile_flag})"])
        display_name = item.get("j7_name", item.get("name", "calibration"))
        source_ranges = item.get("source_ranges", [])
        source_text = ", ".join(
            f"CODE[{part['address']}]"
            for part in source_ranges
        ) or item["address"]
        lines.extend([
            "",
            f"/* {display_name}; .j7 {item['address']}; BIN {source_text}; "
            f"{item['width']}x{item['height']}; {item['c_type']}. */",
            f"OPENJ7_CALIBRATION_ROM const {item['c_type']} "
            f"{item['symbol']}[{item['symbol']}_COUNT] = {{",
        ])
        if item["symbol"] == "Map_Ignition_Dwell_Paired_16x16":
            lines.extend([
                "#if defined(ROTARY_ENGINE)",
                '#include "../calibration_data/rpd_trailing_delay.inc"',
                "#else",
            ])
        if item["symbol"] == "Calibration_Scalar_J7_020_faza_vpryska_na_puske":
            values = item["values"]
            start_7650, _ = convert_start_soi_to_eoi(
                values[0], 7650, rpm_quantizer_7650, calibrations)
            start_7470, _ = convert_start_soi_to_eoi(
                values[0], 7470, rpm_quantizer_7470, calibrations)
            start_10200, _ = convert_start_soi_to_eoi(
                values[0], 10200, rpm_quantizer_10200, calibrations)
            lines.extend([
                "#if defined(OPENJ7_INJECTION_CONVENTION_EOI)",
                "/* Пусковая фаза EOI: холодный первый такт, 200 RPM, 14 В. */",
                "#if defined(OPENJ7_MAP_7650_RPM)",
            ])
            append_values([start_7650], item["c_type"])
            lines.append("#elif defined(OPENJ7_MAP_7470_RPM)")
            append_values([start_7470], item["c_type"])
            lines.append("#else")
            append_values([start_10200], item["c_type"])
            lines.extend(["#endif", "#else"])
            append_values(values, item["c_type"])
            lines.extend(["#endif", "};"])
            if compile_flag:
                lines.append("#endif")
            continue
        if item["symbol"] == "Map_J7_195_faza_vpryska":
            values = item["values"]
            eoi_7650, _ = convert_soi_map_to_eoi(
                values, 7650, rpm_quantizer_7650, calibrations)
            eoi_7470, _ = convert_soi_map_to_eoi(
                values, 7470, rpm_quantizer_7470, calibrations)
            eoi_10200, _ = convert_soi_map_to_eoi(
                values, 10200, rpm_quantizer_10200, calibrations)
            lines.extend([
                "#if defined(OPENJ7_INJECTION_CONVENTION_EOI)",
                "/* EOI-карта рассчитана по RPM, GBC и калибровкам форсунки. */",
                "#if defined(OPENJ7_MAP_7650_RPM)",
            ])
            append_values(eoi_7650, item["c_type"])
            lines.extend(["#elif defined(OPENJ7_MAP_7470_RPM)"])
            append_values(eoi_7470, item["c_type"])
            lines.append("#else")
            append_values(eoi_10200, item["c_type"])
            lines.extend(["#endif", "#else"])
            append_values(values, item["c_type"])
            lines.extend(["#endif", "};"])
            if compile_flag:
                lines.append("#endif")
            continue
        values = [format_value(value, item["c_type"])
                  for value in item["values"]]
        if item["symbol"] == "Map_Rpm_Quantizer_256":
            lines.extend(['#if defined(OPENJ7_MAP_7650_RPM)',
                          '#include "../calibration_data/rpm_quantizer_7650.inc"',
                          '#elif defined(OPENJ7_MAP_7470_RPM)',
                          '#include "../calibration_data/rpm_quantizer_7470.inc"',
                          '#else'])
        for offset in range(0, len(values), 12):
            lines.append("    " + ", ".join(values[offset:offset + 12]) + ",")
        if item["symbol"] == "Map_Rpm_Quantizer_256":
            lines.append("#endif")
        if item["symbol"] == "Map_Ignition_Dwell_Paired_16x16":
            lines.append("#endif")
        lines.append("};")
        if compile_flag:
            lines.append("#endif")
    for item in custom_arrays:
        variants = item.get("values_by_cylinder_count")
        if variants:
            if item["symbol"] == "Map_Firing_Order":
                lines.extend(["", "#if defined(OPENJ7_8_CYLINDERS)"])
                branch_values = variants["8"]
                lines.extend([
                    f"/* {item['name']}; порядок задаётся номерами цилиндров. */",
                    f"OPENJ7_CALIBRATION_ROM const {item['c_type']} "
                    f"{item['symbol']}[{item['symbol']}_COUNT] = {{",
                ])
                for offset in range(0, len(branch_values), 12):
                    lines.append("    " + ", ".join(
                        format_value(value, item["c_type"])
                        for value in branch_values[offset:offset + 12]) + ",")
                lines.extend(["};", "#elif defined(ROTARY_ENGINE)"])
                lines.extend([
                    f"/* {item['name']}; каналы для профиля РПД. */",
                    f"OPENJ7_CALIBRATION_ROM const {item['c_type']} "
                    f"{item['symbol']}[{item['symbol']}_COUNT] = {{",
                    "    1u, 2u, 3u, 4u,",
                    "};",
                    "#else",
                ])
                branch_values = variants["4"]
                lines.extend([
                    f"/* {item['name']}; порядок задаётся номерами цилиндров. */",
                    f"OPENJ7_CALIBRATION_ROM const {item['c_type']} "
                    f"{item['symbol']}[{item['symbol']}_COUNT] = {{",
                ])
                for offset in range(0, len(branch_values), 12):
                    lines.append("    " + ", ".join(
                        format_value(value, item["c_type"])
                        for value in branch_values[offset:offset + 12]) + ",")
                lines.extend(["};", "#endif"])
                continue
            for cylinder_count in (8, 4):
                lines.extend(["", "#if defined(OPENJ7_8_CYLINDERS)"
                              if cylinder_count == 8 else "#else"])
                lines.extend([
                    f"/* {item['name']}; порядок задаётся номерами цилиндров. */",
                    f"OPENJ7_CALIBRATION_ROM const {item['c_type']} "
                    f"{item['symbol']}[{item['symbol']}_COUNT] = {{",
                ])
                values = [format_value(value, item["c_type"])
                          for value in variants[str(cylinder_count)]]
                for offset in range(0, len(values), 12):
                    lines.append("    " + ", ".join(
                        values[offset:offset + 12]) + ",")
                lines.append("};")
            lines.append("#endif")
            continue
        lines.extend([
            "",
            f"/* {item['name']}; архитектурная калибровка OpenJ7, не извлечена из J7ESA. */",
            f"OPENJ7_CALIBRATION_ROM const {item['c_type']} "
            f"{item['symbol']}[{item['symbol']}_COUNT] = {{",
        ])
        values = [format_value(value, item["c_type"])
                  for value in item["values"]]
        for offset in range(0, len(values), 12):
            lines.append("    " + ", ".join(values[offset:offset + 12]) + ",")
        lines.append("};")
    lines.extend(["#endif /* !OPENJ7_FIXED_LAYOUT */", ""])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path,
                        default=ROOT / "calibration_data" / "all_maps")
    parser.add_argument("--manifest", type=Path,
                        default=ROOT / "docs/spec/_generated/calibration_manifest.json")
    parser.add_argument("--header", type=Path,
                        default=ROOT / "inc" / "calibration_data.h")
    parser.add_argument("--source", type=Path,
                        default=ROOT / "src" / "calibration_data.c")
    args = parser.parse_args()
    manifest = read_manifest(args.manifest)
    arrays = load_arrays(manifest, args.data_dir)
    custom_arrays = manifest.get("openj7_calibrations", [])
    write_atomic(args.header, generate_header(arrays, custom_arrays))
    write_atomic(args.source,
                 generate_source(arrays, manifest, custom_arrays))
    total = sum(int(item["size_bytes"]) for item in arrays + custom_arrays)
    print(f"Сгенерировано массивов: {len(arrays) + len(custom_arrays)}; "
          f"raw-данных: {total} байт")
    print(f"Header: {args.header}")
    print(f"Source: {args.source}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
