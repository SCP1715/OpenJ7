#!/usr/bin/env python3
"""Строит roster ещё не закрытых функций из shared assignment-кластера."""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

from _common import atomic_write, read_json


def main() -> int:
    work = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tiers", type=Path, default=work / "docs/spec/_generated/tier-assignment.json")
    parser.add_argument("--completeness", type=Path, default=work / "docs/spec/_generated/completeness-current.json")
    parser.add_argument("--cfg", type=Path, default=work / "docs/spec/_generated/cfg.json")
    parser.add_argument("--out", type=Path, default=work / "docs/spec/shared-runtime-roster.json")
    args = parser.parse_args()

    tiers = read_json(args.tiers)
    completeness = read_json(args.completeness)
    cfg = {row["id"]: row for row in read_json(args.cfg).get("functions", [])}
    excluded = set(completeness.get("g2_excluded_function_ids", []))
    complete = set(completeness.get("f_numerator_function_ids", []))
    assignments = {
        row["function_id"]: row
        for row in tiers.get("assignments", [])
        if row.get("tier") in {"A-core", "A-helper"}
    }
    selected = [
        row for row in assignments.values()
        if row.get("module") == "shared"
        and row["function_id"] not in excluded
        and row["function_id"] not in complete
    ]
    selected.sort(key=lambda row: row["function_id"])
    functions = []
    for row in selected:
        function = cfg[row["function_id"]]
        branch_count = sum(
            edge.get("kind") == "branch"
            for block in function.get("blocks", [])
            for edge in block.get("successors", [])
        )
        functions.append({
            "function_id": row["function_id"],
            "category": row["tier"],
            "status": "pending",
            "already_in": [name for name in row.get("modules", []) if name != "shared"],
            "branch_sites": branch_count,
            "module_assignment_evidence": row.get("module_assignment_evidence", []),
        })

    result = {
        "schema": "openj7-shared-runtime-roster/v1",
        "date": "2026-11-03",
        "status": "prepared",
        "module": "shared-runtime",
        "scope_note": "Cross-module CFG functions whose current module assignment is shared; membership comes from the pinned assignment evidence, not a guessed EEPROM or CAN subsystem.",
        "generated_from": [
            "docs/spec/_generated/tier-assignment.json",
            "docs/spec/_generated/completeness-current.json",
            "docs/spec/_generated/cfg.json",
        ],
        "total_functions": len(functions),
        "category_counts": dict(Counter(row["category"] for row in functions)),
        "split": len(functions) > 20,
        "functions": functions,
        "first_batch_target": {
            "function_ids": [
                "MOD00_FNAEF0",
                "MOD00_FNAFE2",
                "MOD00_FNB123",
                "MOD00_FNB7D1",
                "MOD00_FNB7ED",
            ],
            "closed_functions_minimum": 5,
            "draft_at_iteration_end": 0,
        },
    }
    if not functions:
        raise ValueError("нет незакрытых shared CFG-функций для roster")
    atomic_write(args.out, json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(
        f"shared-runtime roster: {len(functions)} functions; "
        f"A-core={result['category_counts'].get('A-core', 0)}, "
        f"A-helper={result['category_counts'].get('A-helper', 0)}, "
        f"split={'yes' if result['split'] else 'no'}"
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
