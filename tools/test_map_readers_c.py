#!/usr/bin/env python3
"""Build and run the target C map readers in the Keil C509 simulator."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "spec-extract"))
from _common import write_json  # noqa: E402
from emu import DEFAULT_HEADER, DEFAULT_UV4, execute  # noqa: E402
from ihx_to_bin import convert  # noqa: E402
from map_reader_vectors import cases  # noqa: E402

DEFAULT_PROJECT = ROOT / "docs/spec/_generated/emu-runs/reset-device-package2-20261030/openj7_CFG-MOD00_FNDF24-BB_DF24-TAKEN.uvproj"
DEFAULT_WORK_DIR = Path(r"C:\OpenJ7RefSimProbe\iter7_6_map_readers_c")
BUILD_DIR = ROOT / "build-iter7_6-map-readers"
OUTPUT = ROOT / "tools/c_map_reader_results.json"


def read_byte(value: str | int) -> int:
    return value if isinstance(value, int) else int(value, 16)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdcc", type=Path, default=Path(shutil.which("sdcc") or r"C:\Program Files\SDCC\bin\sdcc.exe"))
    parser.add_argument("--project", type=Path, default=DEFAULT_PROJECT)
    parser.add_argument("--uv4", type=Path, default=DEFAULT_UV4)
    parser.add_argument("--header", type=Path, default=DEFAULT_HEADER)
    parser.add_argument("--work-dir", type=Path, default=DEFAULT_WORK_DIR)
    parser.add_argument("--out", type=Path, default=OUTPUT)
    args = parser.parse_args()

    test_cases = cases()
    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    ihx = BUILD_DIR / "map-reader-test.ihx"
    image = BUILD_DIR / "map-reader-test.bin"
    flags = [
        str(args.sdcc), "-mmcs51", "--model-small", "--std-c99",
        "--opt-code-size", "--code-size", "65536", "-Iinc", "-Icfg",
        "-DTRIGGER_60_2", "-DOPENJ7_LARGE_PCN_MAPS",
        "-DOPENJ7_TEST_BENCH",
    ]
    objects = []
    for source in ("tools/map_reader_test_main.c", "src/calibration.c",
                   "src/calibration_data.c"):
        obj = BUILD_DIR / (Path(source).stem + ".rel")
        subprocess.run(flags + ["-c", "-o", str(obj), source],
                       cwd=ROOT, check=True)
        objects.append(obj)
    subprocess.run(flags + ["-o", str(ihx), *(str(obj) for obj in objects)],
                   cwd=ROOT, check=True)
    occupied, image_sha256 = convert(ihx, image)

    input_bytes = []
    for case in test_cases:
        input_bytes.extend((int(case["map_id"]), int(case["x"]), int(case["y"])))
    scenario = {
        "id": "C-MAP-READER-HARNESS",
        "start": "reset",
        "single_step": 50000,
        "set_ram": [{"space": "X", "address": "0xE000", "bytes": input_bytes}],
        "snapshot": {"pc": True, "cycle": True, "ram": [
            {"space": "X", "start": "0xE200", "length": len(test_cases) * 3 + 1},
        ]},
    }
    sim = execute(image, scenario, args.project, args.uv4, args.work_dir,
                  args.header, timeout=240)
    values = sim["snapshot"]["values"]
    marker = read_byte(values[f"X_{0xE200 + len(test_cases) * 3:04X}"])
    if marker != 0xA5:
        raise RuntimeError(f"C map-reader harness did not finish: marker={marker:#04x}")

    rows = []
    for index, case in enumerate(test_cases):
        offset = 0xE200 + index * 3
        valid = read_byte(values[f"X_{offset:04X}"])
        high = read_byte(values[f"X_{offset + 1:04X}"])
        low = read_byte(values[f"X_{offset + 2:04X}"])
        rows.append({**case, "valid": valid, "value": (high << 8) | low})

    write_json(args.out, {
        "binary": str(image),
        "binary_sha256": image_sha256,
        "occupied_rom_bytes": occupied,
        "simulator_states": values.get("CYCLE"),
        "rows": rows,
    })
    print(f"C reader harness: {occupied} ROM bytes; {len(rows)} vectors; "
          f"{args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
