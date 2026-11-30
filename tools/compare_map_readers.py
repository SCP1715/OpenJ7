#!/usr/bin/env python3
"""Compare original BIN and target-C readers plus pinned map bytes."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "spec-extract"))
from _common import write_json  # noqa: E402
from map_reader_vectors import MAPS  # noqa: E402

DEFAULT_BIN = ROOT.parents[2] / "ref/j7esa_v0.4.9_ram.bin"
ORIGINAL = ROOT / "tools/original_map_reader_results.json"
C_RESULT = ROOT / "tools/c_map_reader_results.json"
OUTPUT = ROOT / "tools/map_reader_comparison.json"


def load_map_data(symbol: str) -> list[int]:
    source = (ROOT / "src/calibration_data.c").read_text(encoding="utf-8")
    match = re.search(
        rf"{re.escape(symbol)}\[[^]]+\]\s*=\s*\{{(.*?)\}};",
        source,
        flags=re.DOTALL,
    )
    if not match:
        raise ValueError(f"C data array not found: {symbol}")
    tokens = re.findall(
        r"(?<![A-Za-z_])(-?0x[0-9A-Fa-f]+|-?\d+)(?:u|U)?",
        match.group(1),
    )
    return [int(value, 0) & 0xFF for value in tokens]


def reference_value(cells: list[int], case: dict) -> int:
    mode = int(case["mode"])
    x = int(case["x"])
    y = int(case["y"])
    if mode == 3:
        index, fraction = x, y
        base, next_value = cells[index], cells[index + 1]
        if next_value >= base:
            return base + (((next_value - base) * fraction + 128) >> 8)
        return base - (((base - next_value) * fraction) >> 8)

    if mode == 0:
        x_index, x_fraction = x >> 4, x & 0x0F
        y_index, y_fraction = y >> 4, y & 0x0F
        width = 16
    elif mode == 1:
        x_index, x_fraction = (x & 0xF8) >> 3, (x & 7) << 1
        y_index, y_fraction = y >> 4, y & 0x0F
        width = 32
    else:
        x_index, x_fraction = (x & 0xF8) >> 3, (x & 7) << 1
        y_index, y_fraction = (y & 0xF8) >> 3, (y & 7) << 1
        width = 32

    base = y_index * width + x_index
    z00 = cells[base]
    z10 = cells[base + 1] if x_fraction else 0
    z01 = cells[base + width] if y_fraction else 0
    z11 = cells[base + width + 1] if x_fraction and y_fraction else 0
    total = (
        z00 * (16 - x_fraction) * (16 - y_fraction)
        + z10 * x_fraction * (16 - y_fraction)
        + z01 * (16 - x_fraction) * y_fraction
        + z11 * x_fraction * y_fraction
    )
    return total


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bin", type=Path, default=DEFAULT_BIN)
    args = parser.parse_args()
    original_doc = json.loads(ORIGINAL.read_text(encoding="utf-8"))
    c_doc = json.loads(C_RESULT.read_text(encoding="utf-8"))
    original = {row["id"]: row for row in original_doc["rows"]}
    c_rows = {row["id"]: row for row in c_doc["rows"]}
    image = args.bin.read_bytes()
    map_bytes_match = {}
    for _, mode, address_text, symbol in MAPS:
        address = int(address_text, 16)
        size = {0: 256, 1: 512, 2: 1024, 3: 39}[mode]
        extracted = load_map_data(symbol)
        reference = list(image[address:address + size])
        if len(extracted) != size or extracted != reference:
            raise ValueError(f"Calibration bytes differ from BIN for {symbol}")
        map_bytes_match[symbol] = True

    rows = []
    for case in c_doc["rows"]:
        original_row = original[case["id"]]
        c_row = c_rows[case["id"]]
        map_id = int(case["map_id"])
        _, mode, address_text, symbol = MAPS[map_id]
        address = int(address_text, 16)
        cells = list(image[address:address + {0: 256, 1: 512, 2: 1024, 3: 39}[mode]])
        expected = reference_value(cells, case)
        original_value = int(original_row["value"])
        c_value = int(c_row["value"])
        if original_value != expected or c_value != expected:
            status = "FAIL"
        else:
            status = "PASS"
        delta = abs(original_value - c_value)
        percent = (0.0 if delta == 0 else
                   (float("inf") if expected == 0 else delta * 100.0 / abs(expected)))
        rows.append({
            "id": case["id"],
            "map": case["map"],
            "reader_mode": mode,
            "expected": expected,
            "original": original_value,
            "c": c_value,
            "delta": delta,
            "delta_percent": percent,
            "status": status,
        })

    by_map = {}
    for row in rows:
        summary = by_map.setdefault(row["map"], {"passed": 0, "total": 0})
        summary["total"] += 1
        summary["passed"] += row["status"] == "PASS"
    all_pass = all(row["status"] == "PASS" for row in rows)
    write_json(OUTPUT, {
        "map_bytes_match_pinned_bin": map_bytes_match,
        "map_summaries": by_map,
        "rows": rows,
        "all_pass": all_pass,
    })
    print("Map | Passed | Total | Max delta")
    for map_name, summary in by_map.items():
        map_rows = [row for row in rows if row["map"] == map_name]
        max_delta = max(row["delta"] for row in map_rows)
        print(f"{map_name} | {summary['passed']} | {summary['total']} | {max_delta}")
    print(f"Overall: {'PASS' if all_pass else 'FAIL'} ({len(rows)} vectors)")
    print(f"Saved: {OUTPUT}")
    return 0 if all_pass else 1


if __name__ == "__main__":
    raise SystemExit(main())
