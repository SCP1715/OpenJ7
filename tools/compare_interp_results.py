#!/usr/bin/env python3
"""Сверяет ROM-reader, target C, SPEC-формулу и байты тестовой карты."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "spec-extract"))
from _common import DEFAULT_BIN, write_json  # noqa: E402


def load_map_cells() -> list[int]:
    source = (ROOT / "src/calibration_data.c").read_text(encoding="utf-8")
    match = re.search(
        r"Map_BCN_Throttle_16x16\[[^]]+\]\s*=\s*\{(.*?)\};",
        source,
        flags=re.DOTALL,
    )
    if not match:
        raise ValueError("Не найден массив Map_BCN_Throttle_16x16")
    return [int(value, 16) for value in re.findall(r"0x([0-9A-Fa-f]{2})u", match.group(1))]


def spec_value(cells: list[int], vector: dict) -> tuple[int, str]:
    x = vector["x_fraction"]
    y = vector["y_fraction"]
    base = vector["y_index"] * 16 + vector["x_index"]
    if x == 0 and y == 0:
        return cells[base], "exact-cell"

    z00 = cells[base]
    z10 = cells[base + 1] if x else 0
    z01 = cells[base + 16] if y else 0
    z11 = cells[base + 17] if x and y else 0
    weighted_sum = (
        z00 * (16 - x) * (16 - y)
        + z10 * x * (16 - y)
        + z01 * (16 - x) * y
        + z11 * x * y
    )
    return weighted_sum, "Q8-weighted-sum"


def main() -> int:
    vectors = json.loads((ROOT / "tools/interpolation_test_vectors.json").read_text(encoding="utf-8"))
    original = json.loads((ROOT / "tools/original_interp_results.json").read_text(encoding="utf-8"))
    c_result = json.loads((ROOT / "tools/c_interp_results.json").read_text(encoding="utf-8"))
    source_bin = DEFAULT_BIN.read_bytes()
    map_address = int(vectors["map_address"], 16)
    map_bytes = source_bin[map_address:map_address + 256]
    cells = load_map_cells()
    if len(cells) != 256 or bytes(cells) != map_bytes:
        raise ValueError("C-массив карты не совпадает с 256 байтами BIN по адресу 0x75EF")

    by_id = {
        "original": {row["id"]: row for row in original["rows"]},
        "c": {row["id"]: row for row in c_result["rows"]},
    }
    rows = []
    for vector in vectors["vectors"]:
        original_row = by_id["original"][vector["id"]]
        c_row = by_id["c"][vector["id"]]
        expected, mode = spec_value(cells, vector)
        if original_row["value"] != expected or c_row["value"] != expected:
            raise ValueError(
                f"{vector['id']}: SPEC={expected:#06x}, "
                f"original={original_row['value']:#06x}, C={c_row['value']:#06x}"
            )
        delta = abs(original_row["value"] - c_row["value"])
        percentage = 0.0 if expected == 0 else delta * 100.0 / abs(expected)
        status = "PASS" if percentage < 5.0 else "FAIL"
        rows.append({
            "id": vector["id"],
            "x_index": vector["x_index"],
            "x_fraction": vector["x_fraction"],
            "y_index": vector["y_index"],
            "y_fraction": vector["y_fraction"],
            "mode": mode,
            "spec_value": expected,
            "original_value": original_row["value"],
            "c_value": c_row["value"],
            "delta": delta,
            "delta_percent": percentage,
            "status": status,
        })

    output = ROOT / "tools/interp_comparison.json"
    write_json(output, {
        "map_bytes_match_reference_bin": True,
        "map_address": vectors["map_address"],
        "reader_address": vectors["function_address"],
        "rows": rows,
        "equivalent": all(row["status"] == "PASS" for row in rows),
    })
    print("ID | Q4 (x,y) | Original | C | delta% | Status")
    for row in rows:
        xq4 = (row["x_index"] << 4) | row["x_fraction"]
        yq4 = (row["y_index"] << 4) | row["y_fraction"]
        print(f"{row['id']} | ({xq4:02X},{yq4:02X}) | "
              f"0x{row['original_value']:04X} | 0x{row['c_value']:04X} | "
              f"{row['delta_percent']:.2f}% | {row['status']}")
    print(f"Map bytes match BIN: yes; saved: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
