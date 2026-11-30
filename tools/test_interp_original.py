#!/usr/bin/env python3
"""Запускает оригинальный 16x16 ROM-reader на целых и Q4 координатах."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "spec-extract"))
from _common import DEFAULT_BIN, sha256, write_json  # noqa: E402
from emu import DEFAULT_HEADER, DEFAULT_UV4, execute_batch  # noqa: E402


DEFAULT_PROJECT = ROOT / "docs/spec/_generated/emu-runs/reset-device-package2-20261030/openj7_CFG-MOD00_FNDF24-BB_DF24-TAKEN.uvproj"
DEFAULT_WORK_DIR = Path(r"C:\OpenJ7RefSimProbe\iter7_5_interp_original")
VECTORS = ROOT / "tools/interpolation_test_vectors.json"
OUTPUT = ROOT / "tools/original_interp_results.json"


def read_byte(value: str | int) -> int:
    return value if isinstance(value, int) else int(value, 16)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bin", type=Path, default=DEFAULT_BIN)
    parser.add_argument("--project", type=Path, default=DEFAULT_PROJECT)
    parser.add_argument("--uv4", type=Path, default=DEFAULT_UV4)
    parser.add_argument("--header", type=Path, default=DEFAULT_HEADER)
    parser.add_argument("--work-dir", type=Path, default=DEFAULT_WORK_DIR)
    parser.add_argument("--out", type=Path, default=OUTPUT)
    args = parser.parse_args()

    actual_sha256 = sha256(args.bin)
    expected_sha256 = "64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B"
    if actual_sha256 != expected_sha256:
        raise ValueError(f"Неверный BIN: ожидался SHA-256 {expected_sha256}, получен {actual_sha256}")

    vector_doc = json.loads(VECTORS.read_text(encoding="utf-8"))
    scenarios = []
    for vector in vector_doc["vectors"]:
        x_q4 = (vector["x_index"] << 4) | vector["x_fraction"]
        y_q4 = (vector["y_index"] << 4) | vector["y_fraction"]
        exact = vector["x_fraction"] == 0 and vector["y_fraction"] == 0
        scenarios.append({
            "id": vector["id"],
            "function_id": "MOD00_FNB00A",
            "spec_item": "SPEC-load-013",
            "start": "reset",
            "start_pc": vector_doc["function_address"],
            "set_ram": [{
                "space": "D",
                "address": "0x00",
                "bytes": [0, 0, x_q4, y_q4, 0, 0],
            }],
            "set_sfr": [
                {"name": "PSW", "value": "0x00"},
                {"name": "DPL", "value": "0xEF"},
                {"name": "DPH", "value": "0x75"},
            ],
            "breakpoints": ["0xB023" if exact else "0xB06B"],
            "snapshot": {
                "pc": True,
                "cycle": True,
                "sfr": ["ACC", "PSW", "DPL", "DPH"],
                "ram": [{"space": "D", "start": "0x00", "length": 6}],
            },
        })

    results = execute_batch(
        args.bin, scenarios, args.project, args.uv4, args.work_dir,
        args.header, timeout=180,
    )
    rows = []
    for vector, result in zip(vector_doc["vectors"], results, strict=True):
        values = result["snapshot"]["values"]
        acc = read_byte(values["ACC"])
        r0 = read_byte(values["D_0000"])
        exact = vector["x_fraction"] == 0 and vector["y_fraction"] == 0
        value = acc if exact else (acc << 8) | r0
        rows.append({
            "id": vector["id"],
            "x_q4": (vector["x_index"] << 4) | vector["x_fraction"],
            "y_q4": (vector["y_index"] << 4) | vector["y_fraction"],
            "mode": "exact-cell" if exact else "Q8-weighted-sum",
            "acc": acc,
            "r0": r0,
            "value": value,
            "pc": values.get("PC"),
            "states": values.get("STATES"),
        })

    write_json(args.out, {
        "source": str(args.bin),
        "source_sha256": actual_sha256,
        "function": "GET_3D_VALUE",
        "function_address": "0xB00A",
        "map": "Map_BCN_Throttle_16x16",
        "map_address": "0x75EF",
        "rows": rows,
    })
    for row in rows:
        print(f"{row['id']}: ACC=0x{row['acc']:02X}, R0=0x{row['r0']:02X}, "
              f"value=0x{row['value']:04X}, PC={row['pc']}")
    print(f"Saved: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
