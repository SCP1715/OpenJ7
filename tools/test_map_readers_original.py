#!/usr/bin/env python3
"""Run the pinned J7ESA map readers on the same seeded coordinates."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "spec-extract"))
from _common import sha256, write_json  # noqa: E402
from emu import DEFAULT_HEADER, DEFAULT_UV4, execute_batch  # noqa: E402
from map_reader_vectors import cases  # noqa: E402

DEFAULT_PROJECT = ROOT / "docs/spec/_generated/emu-runs/reset-device-package2-20261030/openj7_CFG-MOD00_FNDF24-BB_DF24-TAKEN.uvproj"
DEFAULT_WORK_DIR = Path(r"C:\OpenJ7RefSimProbe\iter7_6_map_readers_original")
DEFAULT_BIN = ROOT.parents[2] / "ref/j7esa_v0.4.9_ram.bin"
OUTPUT = ROOT / "tools/original_map_reader_results.json"
EXPECTED_BIN_SHA256 = "B0CEA0265AED7471374BAE38C04D4A3067C2592463F823006CAB22FD94E85390"


def read_byte(value: str | int) -> int:
    return value if isinstance(value, int) else int(value, 16)


def reader_start(mode: int) -> str:
    return {0: "0xB00A", 1: "0xADD4", 2: "0xAE05", 3: "0xB08E"}[mode]


def exact_point(case: dict) -> bool:
    mode = int(case["mode"])
    x = int(case["x"])
    y = int(case["y"])
    if mode == 0:
        return (x & 0x0F) == 0 and (y & 0x0F) == 0
    if mode == 1:
        return (x & 0x07) == 0 and (y & 0x0F) == 0
    if mode == 2:
        return (x & 0x07) == 0 and (y & 0x07) == 0
    return False


def breakpoint(case: dict, image: bytes) -> str:
    mode = int(case["mode"])
    x = int(case["x"])
    y = int(case["y"])
    if mode == 0:
        return "0xB023" if exact_point(case) else "0xB06B"
    if mode == 1:
        return "0xAE04" if exact_point(case) else "0xAE82"
    if mode == 2:
        return "0xAE39" if exact_point(case) else "0xAE82"

    table_index = int(case["address"], 16) + x
    return "0xB09F" if image[table_index + 1] >= image[table_index] else "0xB0A9"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bin", type=Path, default=DEFAULT_BIN)
    parser.add_argument("--project", type=Path, default=DEFAULT_PROJECT)
    parser.add_argument("--uv4", type=Path, default=DEFAULT_UV4)
    parser.add_argument("--header", type=Path, default=DEFAULT_HEADER)
    parser.add_argument("--work-dir", type=Path, default=DEFAULT_WORK_DIR)
    parser.add_argument("--out", type=Path, default=OUTPUT)
    args = parser.parse_args()

    bin_sha256 = sha256(args.bin)
    if bin_sha256 != EXPECTED_BIN_SHA256:
        raise ValueError(f"Reference BIN hash mismatch: {bin_sha256}")
    image = args.bin.read_bytes()
    test_cases = cases()
    scenarios = []
    for case in test_cases:
        mode = int(case["mode"])
        x = int(case["x"])
        y = int(case["y"])
        address = int(case["address"], 16)
        scenarios.append({
            "id": case["id"],
            "function_id": {
                0: "MOD00_FNB00A",
                1: "MOD00_FNADD4",
                2: "MOD00_FNAE05",
                3: "MOD00_FNB08E",
            }[mode],
            "spec_item": {
                0: "SPEC-load-013",
                1: "SPEC-load-011",
                2: "SPEC-load-012",
                3: "SPEC-load-009",
            }[mode],
            "start": "reset",
            "start_pc": reader_start(mode),
            "set_ram": [{"space": "D", "address": "0x00",
                         "bytes": [0, 0, x, y]}],
            "set_sfr": [
                {"name": "PSW", "value": "0x00"},
                {"name": "DPL", "value": f"0x{address & 0xFF:02X}"},
                {"name": "DPH", "value": f"0x{address >> 8:02X}"},
            ],
            "breakpoints": [breakpoint(case, image)],
            "snapshot": {"pc": True, "cycle": True,
                         "sfr": ["ACC", "DPH", "DPL"],
                         "ram": [{"space": "D", "start": "0x00",
                                  "length": 1}]},
        })

    results = execute_batch(args.bin, scenarios, args.project, args.uv4,
                            args.work_dir, args.header, timeout=240)
    rows = []
    for case, result in zip(test_cases, results, strict=True):
        values = result["snapshot"]["values"]
        acc = read_byte(values["ACC"])
        r0 = read_byte(values["D_0000"])
        mode = int(case["mode"])
        if mode == 3:
            value = acc
        elif exact_point(case):
            value = acc << 8
        else:
            value = (acc << 8) | r0
        rows.append({**case, "acc": acc, "r0": r0, "value": value,
                     "pc": values.get("PC"), "states": values.get("STATES")})

    write_json(args.out, {
        "source": str(args.bin),
        "source_sha256": bin_sha256,
        "reader_functions": {
            "16x16": "0xB00A", "32x16": "0xADD4",
            "32x32": "0xAE05", "1d": "0xB08E",
        },
        "rows": rows,
    })
    print(f"Original BIN readers: {len(rows)} vectors; saved: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
