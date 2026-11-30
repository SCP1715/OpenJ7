#!/usr/bin/env python3
"""Сравнение измеренных выходов OpenJ7 и reference J7ESA без подмены данных."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


DEFAULT_VECTORS = Path(__file__).with_name("test_vectors.json")
DEFAULT_ORIGINAL = Path(__file__).with_name("original_results.json")
DEFAULT_CANDIDATE = Path(__file__).with_name("c_results.json")
DEFAULT_OUTPUT = Path(__file__).with_name("comparison_results.json")
OUTPUTS = ("injector_ticks", "ignition_ticks")
PASS_LIMIT_PERCENT = 5.0


def read_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8-sig") as stream:
        value = json.load(stream)
    if not isinstance(value, dict):
        raise ValueError(f"Ожидался JSON-объект: {path}")
    return value


def compare_value(original: Any, candidate: Any) -> dict[str, Any]:
    if not isinstance(original, (int, float)) or not isinstance(candidate, (int, float)):
        return {"status": "BLOCKED", "original": original, "candidate": candidate, "delta_percent": None}
    if original == 0:
        if candidate == 0:
            return {"status": "PASS", "original": original, "candidate": candidate, "delta_percent": 0.0}
        return {"status": "FAIL", "original": original, "candidate": candidate, "delta_percent": None}
    delta = abs(candidate - original) * 100.0 / abs(original)
    # Ровно 5% считается FAIL: PASS требует строго меньшей дельты.
    status = "PASS" if delta < PASS_LIMIT_PERCENT else "FAIL"
    return {"status": status, "original": original, "candidate": candidate, "delta_percent": round(delta, 4)}


def compare(vectors: dict[str, Any], original: dict[str, Any], candidate: dict[str, Any]) -> dict[str, Any]:
    original_rows = original.get("scenarios", {})
    candidate_rows = candidate.get("scenarios", {})
    rows = []
    for vector in vectors.get("scenarios", []):
        scenario_id = vector["id"]
        left = original_rows.get(scenario_id, {})
        right = candidate_rows.get(scenario_id, {})
        outputs = {}
        for output in OUTPUTS:
            left_value = left.get("outputs", {}).get(output)
            right_value = right.get("outputs", {}).get(output)
            if left.get("status") != "measured" or right.get("status") != "measured":
                outputs[output] = {
                    "status": "BLOCKED",
                    "original": left_value,
                    "candidate": right_value,
                    "delta_percent": None,
                }
            else:
                outputs[output] = compare_value(left_value, right_value)
        statuses = {item["status"] for item in outputs.values()}
        row_status = "FAIL" if "FAIL" in statuses else "BLOCKED" if "BLOCKED" in statuses else "PASS"
        rows.append({"scenario": scenario_id, "outputs": outputs, "status": row_status})
    statuses = [row["status"] for row in rows]
    overall = "FAIL" if "FAIL" in statuses else "BLOCKED" if "BLOCKED" in statuses else "PASS"
    return {
        "schema": "openj7-result-comparison/v1",
        "status": overall,
        "pass_limit_percent_exclusive": PASS_LIMIT_PERCENT,
        "rows": rows,
        "note": "BLOCKED means at least one side lacks a measured numeric output; it is never treated as PASS.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vectors", type=Path, default=DEFAULT_VECTORS)
    parser.add_argument("--original", type=Path, default=DEFAULT_ORIGINAL)
    parser.add_argument("--candidate", type=Path, default=DEFAULT_CANDIDATE)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    result = compare(read_json(args.vectors), read_json(args.original), read_json(args.candidate))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Scenario | Injector | Ignition | Overall")
    for row in result["rows"]:
        print(f"{row['scenario']} | {row['outputs']['injector_ticks']['status']} | {row['outputs']['ignition_ticks']['status']} | {row['status']}")
    print(f"Overall: {result['status']}; report: {args.out}")
    return 0 if result["status"] == "PASS" else 1 if result["status"] == "FAIL" else 2


if __name__ == "__main__":
    raise SystemExit(main())
