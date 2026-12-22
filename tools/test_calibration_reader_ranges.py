#!/usr/bin/env python3
"""Проверяет размещение всех CTP-читателей калибровок в BIN/Intel HEX."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "spec-extract"))
from mcs51 import reachable_disassembly  # noqa: E402

from calibration_export_common import parse_ihx  # noqa: E402


# Окна Ctps1.dll зафиксированы в docs/j7-format-notes.md по SHA-256 DLL.
# Для записей без доказанного отдельного класса проверяются все приведённые
# там окна, подходящие соответствующей записи.
# В рабочем OJ7C10k обращения расположены в нижнем и верхнем блоках
# кода. Запрещаем промежутки внутри основного массива калибровок.
# Это ограничение раскладки OpenJ7, а не утверждение о границах DLL.
AXIS_WINDOWS = ((0x1000, 0x5000), (0x0B00, 0x1100), (0x0C00, 0x2000))
CODE_WINDOWS = ((0x0100, 0x5CAE), (0x9394, 0xFFF0))
EXPECTED_READER_WINDOWS = {
    336: ((0x1000, 0x5000),),
    434: ((0x1000, 0x5000),),
    463: ((0x0C00, 0x2000),),
    464: ((0x0C00, 0x2000),),
    32: ((0x0B00, 0x1100), (0x0C00, 0x2000)),
    48: ((0x1000, 0x5000), (0x0C00, 0x2000)),
    49: ((0x1000, 0x5000), (0x0C00, 0x2000)),
    95: ((0x0B00, 0x1100), (0x0C00, 0x2000)),
    176: ((0x0B00, 0x1100), (0x0C00, 0x2000)),
    332: ((0x0B00, 0x1100), (0x0C00, 0x2000)),
}

MOV_DPTR_RE = re.compile(r"^DPTR,#0x([0-9A-Fa-f]{4})$")


def load_image(path: Path) -> bytes:
    if path.suffix.lower() == ".ihx":
        memory = parse_ihx(path)
        if any(not 0 <= address < 0x10000 for address in memory):
            raise ValueError(f"адрес вне CODE в {path}")
        image = bytearray(b"\xFF" * 0x10000)
        for address, value in memory.items():
            image[address] = value
        return bytes(image)

    image = path.read_bytes()
    if len(image) != 0x10000:
        raise ValueError(f"ожидался BIN размером 65536 байт: {path} ({len(image)})")
    return image


def calibration_reader_sites(image: bytes, bases: set[int]) -> dict[int, list[int]]:
    instructions, _ = reachable_disassembly(image)
    sites = {base: [] for base in bases}
    for instruction in instructions:
        if not instruction["bytes"] or instruction["bytes"][0] != 0x90:
            continue
        match = MOV_DPTR_RE.fullmatch(instruction["operands"])
        if match is None:
            continue
        base = int(match.group(1), 16)
        # MOVX использует XDATA. В РПД dtc_conditions совпадает с CODE 0xF900.
        if image[instruction["address"] + 3:instruction["address"] + 4] in (b"\xe0", b"\xf0"):
            continue
        if base in sites:
            sites[base].append(instruction["address"])
    return sites


def check_image(path: Path, manifest_path: Path, *, expected_count: int | None = None,
                counts: dict | None = None) -> list[str]:
    image = load_image(path)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    items = manifest["maps"] + manifest["parameters"]
    records = {int(item["record_index"]): item for item in items}
    if len(records) != len(items) or not EXPECTED_READER_WINDOWS.keys() <= records.keys():
        raise ValueError("Неполный manifest или повтор номера записи")
    custom = manifest.get("openj7_calibrations", [])
    bases = {}
    if custom or any(item.get("compile_flag") for item in items):
        # В .j7 номера после вставки карт OpenJ7 отличаются от source_record.
        export = json.loads(path.with_suffix(".addresses.json").read_text(encoding="utf-8"))
        layout = json.loads((path.parent / "fixed-layout.json").read_text(encoding="utf-8"))
        records = {k: v for k, v in records.items()
                   if not v.get("compile_flag") or layout["large_pcn_maps"]}
        exported = {item["source_record"]: item for item in export["bindings"]}
        if exported.keys() != records.keys() or len(exported) != len(export["bindings"]):
            raise ValueError(f"Состав .j7 расходится с manifest: {records.keys() ^ exported.keys()}")
        for k, item in records.items():
            binding = exported[k]
            if (binding["symbol"] != item["symbol"]
                    or int(binding["address"], 16) != int(item["address"], 16)):
                raise ValueError(f"J7 {k}: неверная привязка .j7")
        extra = {item["symbol"]: item for item in export["custom_bindings"]}
        if (extra.keys() != {item["symbol"] for item in custom}
                or len(extra) != len(custom) or len(extra) != len(export["custom_bindings"])):
            raise ValueError("Состав калибровок OpenJ7 расходится с manifest")
        records.update(extra)
    if expected_count is not None and len(records) != expected_count:
        raise ValueError(f"В профиле {len(records)} калибровок, ожидается {expected_count}")
    for k, item in records.items():
        base = int(item["address"], 16)
        # Виртуальный адрес ДМРВ в .j7 разрешается через младшую плоскость.
        if k == 452 and base == 0xFFFFFF96:
            base = int(item["source_ranges"][0]["address"], 16)
        if not 0 <= base <= 0xFFFF:
            raise ValueError(f"J7 {k}: адрес вне CODE")
        bases[k] = base
    sites_by_base = calibration_reader_sites(image, set(bases.values()))
    if counts is not None:
        # Каждый ID считается один раз, даже если на него ссылаются несколько функций.
        counts["calibration_expected_count"] = len(records)
        counts["ctps1_axis_window_count"] = sum(
            any(lo <= pc < hi for pc in sites_by_base[base] for lo, hi in AXIS_WINDOWS)
            for base in bases.values()
        )
    report = []
    errors = []
    for record_index, item in records.items():
        base = bases[record_index]
        windows = EXPECTED_READER_WINDOWS.get(record_index, CODE_WINDOWS)
        if record_index == 452:
            windows = ((0x0200 - 3, 0x6001 - 3),)
        sites = sites_by_base[base]
        if not sites:
            errors.append(
                f"J7 {record_index} {item['symbol']} (0x{base:04X}): "
                "не найден достижимый MOV DPTR,#адрес калибровки"
            )
            continue

        valid = [pc for pc in sites
                   if any(start <= pc < end for start, end in windows)]
        if not valid:
            policy = "Ctps1.dll" if record_index in (32, 48, 49, 95, 176, 332) else "OpenJ7"
            allowed = ", ".join(f"0x{start:04X}..0x{end - 1:04X}"
                                 for start, end in windows)
            bad = ", ".join(f"0x{pc:04X}" for pc in sites)
            errors.append(
                f"J7 {record_index} {item['symbol']} (0x{base:04X}): "
                f"читатель {bad} вне окон {policy} ({allowed})"
            )
            continue
        report.append(
            f"{record_index}: " + ", ".join(f"0x{pc:04X}" for pc in valid)
        )

    if counts is not None:
        counts["calibration_reader_count"] = len(report)
    if errors or len(report) != len(records):
        raise ValueError(f"{len(report)}/{len(records)} калибровок с ридером в диапазоне\n"
                         + "\n".join(errors))
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bin", type=Path, action="append", required=True,
                        help="64-КиБ BIN или Intel HEX; укажите для каждого профиля")
    parser.add_argument(
        "--manifest", type=Path,
        default=ROOT / "docs/spec/_generated/calibration_manifest.json",
    )
    parser.add_argument("--expected-count", type=int)
    args = parser.parse_args()

    failed = False
    for image_path in args.bin:
        try:
            counts = {}
            check_image(image_path, args.manifest, expected_count=args.expected_count, counts=counts)
        except (OSError, ValueError, KeyError, json.JSONDecodeError) as error:
            print(f"FAIL {image_path}: {error}", file=sys.stderr)
            failed = True
            continue
        print(f"PASS {image_path}: {counts['calibration_reader_count']}/"
              f"{counts['calibration_expected_count']} калибровок с ридером в диапазоне, "
              f"из них в окнах осей Ctps1.dll: {counts['ctps1_axis_window_count']}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
