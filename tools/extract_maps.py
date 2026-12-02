#!/usr/bin/env python3
"""Извлекает привязанные calibration cells из проверенного J7ESA BIN."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import tempfile
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "spec-extract"))
from j7_parser import parse_file  # noqa: E402


MAPS = (
    ("bcn_throttle_16x16", "Map_BCN_Throttle_16x16", 0x75EF,
     "БЦН по дросселю"),
    ("bcn_pressure_16x16", "Map_BCN_Pressure_16x16", 0x99A7,
     "БЦН по давлению"),
    ("additive_throttle_16x16", "Map_Additive_Throttle_16x16", 0x76EF,
     "Аддитивная коррекция ЦН по шагам РХХ (без ДМРВ)"),
    ("pcn_throttle_16x16", "Map_PCN_Throttle_16x16", 0x7CF7,
     "Поправка ЦН по дросселю"),
    ("pcn_throttle_32x16", "Map_PCN_Throttle_32x16", 0x7CF7,
     "Поправка ЦН 32х16 по дросселю"),
    ("pcn_pressure_16x16", "Map_PCN_Pressure_16x16", 0x9294,
     "Поправка ЦН по давлению"),
    ("pcn_pressure_32x32", "Map_PCN_Pressure_32x32", 0x9294,
     "Поправка ЦН 32х32 по давлению"),
    ("fuel_temperature_coolant_39", "Map_Fuel_Temperature_Coolant_39",
     0x63AC, "Мультипликативная коррекция БЦН по ТОЖ"),
    ("fuel_temperature_throttle_select_16x16",
     "Map_Fuel_Temperature_Throttle_Select_16x16", 0x6613,
     "Коэффициент выбора Тз по дросселю"),
    ("throttle_quantizer_101", "Map_Throttle_Quantizer_101", 0x7208,
     "Таблица квантования ДПДЗ"),
    ("fuel_coolant_correction_39", "Map_Fuel_Coolant_Correction_39",
     0x866F, "Коррекция ЦН по ТОЖ"),
    ("fuel_coolant_charge_correction_39",
     "Map_Fuel_Coolant_Charge_Correction_39", 0x8C27,
     "Коррекция ЦН по Тзаряда"),
    ("fuel_temperature_pressure_select_16x16",
     "Map_Fuel_Temperature_Pressure_Select_16x16", 0x9AA7,
     "Коэффициент выбора Тз по давлению"),
    ("ignition_throttle_16x16", "Map_Ignition_Throttle_16x16", 0x6DC8,
     "УОЗ от дросселя"),
    ("ignition_pressure_16x16", "Map_Ignition_Pressure_16x16", 0x6AC8,
     "УОЗ от давления"),
    ("ignition_emergency_16x16", "Map_Ignition_Emergency_16x16", 0x7877,
     "УОЗ при аварии ДПДЗ или ДМРВ"),
    ("ignition_temperature_coolant_39",
     "Map_Ignition_Temperature_Coolant_39", 0x6EC8,
     "Коррекция УОЗ по температуре ОЖ"),
    ("ignition_temperature_air_39", "Map_Ignition_Temperature_Air_39",
     0x84BA, "Коррекция УОЗ по температуре воздуха"),
    ("target_afr_throttle_16x16", "Map_Target_AFR_Throttle_16x16",
     0x6953, "Состав смеси от оборотов и дросселя"),
    ("target_afr_pressure_16x16", "Map_Target_AFR_Pressure_16x16",
     0x83BA, "Состав смеси от оборотов и давления"),
    ("injector_voltage_correction_16", "Map_Injector_Voltage_Correction_16",
     0x71D8, "Динамическая производительность форсунки"),
    ("injector_pressure_surface_16x16", "Map_Injector_Pressure_Surface_16x16",
     0xA071, "Расчетное разряжение в ресивере"),
    ("injector_time_correction_32", "Map_Injector_Time_Correction_32",
     0xA051, "Коэффициент коррекции времени впрыска"),
    ("ignition_dwell_16x16", "Map_Ignition_Dwell_16x16",
     0x8B00, "Время накопления"),
    ("ignition_dwell_paired_16x16", "Map_Ignition_Dwell_Paired_16x16",
     0x9194, "Время накопления для попарно-параллельного режима"),
    ("coolant_adc_calibration_33", "Map_Coolant_ADC_Calibration_33",
     0x6104, "Тарировка ДТОЖ"),
    ("rpm_quantizer_256", "Map_Rpm_Quantizer_256", 0x613C,
     "Квантование оборотов"),
    ("idle_desired_steps_16x16", "Map_Idle_Desired_Steps_16x16",
     0x9E5C, "Желаемое положение РХХ"),
    ("idle_coolant_correction_39", "Map_Idle_Coolant_Correction_39",
     0x75A2, "Коррекция по температуре ОЖ"),
)

RAW_PARAMETERS = (
    ("injector_static_coefficient_bytes", "Calibration_Injector_Static_Coefficient_Bytes",
     0x5F24, 2, "Статическая производительность форсунок"),
    ("injector_minimum_time_bytes", "Calibration_Injector_Minimum_Time_Bytes",
     0x5FA8, 2, "Минимальное время впрыска"),
    ("injector_paired_addition", "Calibration_Injector_Paired_Addition",
     0x60D9, 1, "Добавка при работе в попарно-паралельном режиме"),
    ("cutoff_resume_threshold", "Calibration_Cutoff_Resume_Threshold",
     0x60E9, 1, "Граница включения подачи топлива"),
    ("cutoff_entry_threshold", "Calibration_Cutoff_Entry_Threshold",
     0x60EA, 1, "Граница отключения подачи топлива"),
    ("idle_max_steps", "Calibration_Idle_Max_Steps",
     0x6082, 1, "Максимальное положение РХХ"),
)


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


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def index_pairs(index: dict[str, Any]) -> set[tuple[int, str]]:
    pairs: set[tuple[int, str]] = set()
    for resource in index.get("resource_tables", []):
        for entry in resource.get("j7_entries", []):
            address = entry.get("address")
            name = entry.get("name")
            if isinstance(address, str) and isinstance(name, str):
                pairs.add((int(address, 16), name))
    for entry in index.get("code_references", []):
        address = entry.get("address")
        names = entry.get("j7_names", [])
        if isinstance(address, str) and isinstance(names, list):
            for name in names:
                if isinstance(name, str):
                    pairs.add((int(address, 16), name))
    return pairs


def expected_dimensions(file_stem: str) -> tuple[int, int]:
    for suffix, dimensions in (
        ("_32x32", (32, 32)),
        ("_32x16", (32, 16)),
        ("_16x16", (16, 16)),
        ("_256", (256, 1)),
        ("_33", (32, 1)),
        ("_101", (101, 1)),
        ("_39", (39, 1)),
        ("_32", (32, 1)),
        ("_16", (16, 1)),
    ):
        if file_stem.endswith(suffix):
            return dimensions
    raise ValueError(f"Не заданы размеры для карты {file_stem}")


def extract(args: argparse.Namespace) -> list[dict[str, Any]]:
    index = load_json(args.index)
    reference = index.get("reference", {})
    j7_sha = reference.get("j7_file_sha256", "").upper()
    j7 = parse_file(args.j7)
    if not j7.get("supported_container") or j7.get("warnings"):
        raise ValueError(".j7 не прошёл полный разбор CTM")
    if j7["sha256"] != j7_sha:
        raise ValueError("SHA-256 .j7 не совпадает с j7esa-name-index.json")

    vectors = load_json(args.bin_pin)
    expected_bin_sha = vectors["reference_image"]["bin_sha256"].upper()
    image = args.bin.read_bytes()
    actual_bin_sha = sha256(image)
    if actual_bin_sha != expected_bin_sha:
        raise ValueError("SHA-256 BIN не совпадает с закреплённым reference image")
    if len(image) != 0x10000:
        raise ValueError(f"Ожидался плоский 64-КиБ CODE-образ, получено {len(image)} байт")

    records = j7["records"]
    extracted: list[dict[str, Any]] = []
    for file_stem, symbol, address, j7_name in MAPS:
        expected_width, expected_height = expected_dimensions(file_stem)
        matches = [record for record in records
                   if record.get("address_decoded") == f"0x{address:08X}"
                   and record.get("name") == j7_name
                   and record.get("type_name") in ("1d-map", "2d-map")
                   and int(record.get("x_points") or 0) == expected_width
                   and int(record.get("z_points") or 1) == expected_height]
        if len(matches) != 1:
            raise ValueError(f"Ожидалась одна запись .j7 для {j7_name} @ 0x{address:04X}")
        record = matches[0]
        if record.get("type_name") == "2d-map":
            width = int(record["x_points"])
            height = int(record["z_points"])
            count = width * height
        elif record.get("type_name") == "1d-map":
            width = int(record["x_points"])
            height = 1
            count = width + (1 if symbol == "Map_Coolant_ADC_Calibration_33" else 0)
            width = count
        else:
            raise ValueError(f"Неподдерживаемый тип карты: {j7_name}")

        cell_type = int(record["const_type"])
        element_size = int(record["element_size_bytes_candidate"])
        if cell_type not in (0, 1) or element_size != 1:
            raise ValueError(
                f"Неподтверждённый формат ячеек у {j7_name}: "
                f"type={cell_type}, size={element_size}"
            )
        start = address
        end = start + count
        if end > len(image):
            raise ValueError(f"Диапазон {j7_name} выходит за границы BIN")
        payload = image[start:end]
        extracted.append({
            "file": f"{file_stem}.bin",
            "symbol": symbol,
            "address": f"0x{address:04X}",
            "j7_name": j7_name,
            "shape": "1D" if record["type_name"] == "1d-map" else "2D",
            "width": width,
            "height": height,
            "cell_type_code": cell_type,
            "c_type": "uint8_t" if cell_type == 0 else "int8_t",
            "size_bytes": len(payload),
            "sha256": sha256(payload),
            "record_length_bytes": int(record["record_length"]),
        })
        extracted[-1]["payload"] = payload

    for file_stem, symbol, address, byte_count, j7_name in RAW_PARAMETERS:
        matches = [record for record in records
                   if record.get("address_decoded") == f"0x{address:08X}"]
        if (len(matches) != 1 or matches[0].get("type_name") != "scalar"
                or matches[0].get("name") != j7_name):
            raise ValueError(f"Ожидалась одна скалярная запись .j7 @ 0x{address:04X}")
        record = matches[0]
        element_size = int(record.get("element_size_bytes_candidate", 0))
        if element_size != byte_count:
            raise ValueError(
                f"Размер scalar {j7_name} не совпадает: .j7={element_size}, "
                f"BIN-диапазон={byte_count}"
            )
        payload = image[address:address + byte_count]
        if len(payload) != byte_count:
            raise ValueError(f"Диапазон {j7_name} выходит за границы BIN")
        extracted.append({
            "file": f"{file_stem}.bin",
            "symbol": symbol,
            "address": f"0x{address:04X}",
            "j7_name": j7_name,
            "shape": "raw-parameter",
            "width": byte_count,
            "height": 1,
            "cell_type_code": 0,
            "c_type": "uint8_t",
            "size_bytes": len(payload),
            "sha256": sha256(payload),
            "record_length_bytes": int(record["record_length"]),
        })
        extracted[-1]["payload"] = payload

    args.output.mkdir(parents=True, exist_ok=True)
    manifest_maps = []
    for item in extracted:
        write_atomic(args.output / item["file"], item.pop("payload"))
        manifest_maps.append(item)
    manifest = {
        "schema": "openj7-calibration-map-export/v1",
        "j7": {
            "path": str(args.j7.resolve()),
            "sha256": j7["sha256"],
        },
        "reference_bin": {
            "path": str(args.bin.resolve()),
            "sha256": actual_bin_sha,
            "size_bytes": len(image),
            "address_base": "0x0000",
        },
        "maps": manifest_maps,
    }
    write_atomic(args.output / "manifest.json",
                 (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
                 .encode("utf-8"))
    return manifest_maps


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--j7", type=Path, default=(
        ROOT.parent / "j7esa-v0.4.9-git" / "source" / "map" /
        "j7esa_v0.4.9.j7"))
    parser.add_argument("--bin", dest="bin", type=Path, default=(
        ROOT / "build-verification-current" / "reference-analysis" /
        "reference.bin"))
    parser.add_argument("--index", type=Path, default=(
        ROOT / "docs" / "spec" / "_generated" /
        "j7esa-name-index.json"))
    parser.add_argument("--bin-pin", type=Path, default=(
        ROOT / "docs" / "spec" / "crank-sync" / "vectors.json"))
    parser.add_argument("--output", type=Path,
                        default=ROOT / "calibration_data")
    args = parser.parse_args()
    try:
        maps = extract(args)
    except (KeyError, OSError, TypeError, ValueError) as exc:
        print(f"Ошибка извлечения карт: {exc}", file=sys.stderr)
        return 2
    for item in maps:
        print(f"{item['symbol']}: {item['size_bytes']} байт "
              f"из {item['address']} ({item['j7_name']})")
    manifest = load_json(args.output / "manifest.json")
    print(f"Извлечено карт: {len(maps)}; source BIN SHA-256: "
          f"{manifest['reference_bin']['sha256']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
