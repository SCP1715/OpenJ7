#!/usr/bin/env python3
"""Сверяет roster FF batch с итоговым completeness snapshot."""

from __future__ import annotations

import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from _common import GENERATED, atomic_write, read_json


WORK = Path(__file__).resolve().parents[2]
SPEC = WORK / "docs/spec"
ROSTER = SPEC / "remaining-functions-roster.json"
FOLLOWUP = SPEC / "output-driver-followup-roster.json"


def save(path: Path, data: dict[str, Any]) -> None:
    atomic_write(path, json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def main() -> int:
    completeness = read_json(GENERATED / "completeness-current.json")
    roster = read_json(ROSTER)
    full = set(completeness["f_numerator_function_ids"])
    excluded = set(completeness["g2_excluded_function_ids"])
    tier_rows = {
        row["function_id"]: row
        for row in read_json(GENERATED / "tier-assignment.json")["assignments"]
    }
    batch_ids = {
        row["function_id"]
        for row in roster["functions"]
        if row.get("status") in {"scheduled", "scheduled-not-complete"}
    }
    for row in roster["functions"]:
        fid = row["function_id"]
        if fid in full:
            row["status"] = "closed"
        elif fid in excluded:
            row["status"] = "accepted-G2-exclusion"
        elif fid in batch_ids:
            row["status"] = "scheduled-not-complete"
        else:
            row["status"] = "pending"

    remaining = [row for row in roster["functions"] if row["status"] == "pending"]
    roster["final_F"] = completeness["F"]
    roster["closed_this_batch"] = sorted(batch_ids & full)
    roster["remaining_count"] = len(remaining)
    roster["remaining_by_tier"] = dict(Counter(tier_rows[row["function_id"]]["tier"] for row in remaining))
    roster["remaining_by_module"] = dict(Counter(row["module"] for row in remaining))
    roster["draft_count"] = 0
    roster["finalized_at_utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    save(ROSTER, roster)

    followup = read_json(FOLLOWUP)
    for row in followup.get("functions", []):
        if row.get("function_id") == "MOD00_FN49DC" and "MOD00_FN49DC" in full:
            row["status"] = "closed_SPEC-ff-49DC"
    followup["status"] = "completed" if all(
        row.get("status", "").startswith("closed")
        for row in followup.get("functions", [])
    ) else "in_progress"
    followup["completion"] = {
        "closed": sum(row.get("status", "").startswith("closed") for row in followup.get("functions", [])),
        "pending": sum(row.get("status") == "pending" for row in followup.get("functions", [])),
        "draft": 0,
    }
    followup["last_batch"] = {
        "function_id": "MOD00_FN49DC",
        "spec_item": "SPEC-ff-49DC",
        "measured_branch_probes": "18/18",
        "status": "closed" if "MOD00_FN49DC" in full else "not-complete",
    }
    save(FOLLOWUP, followup)

    print(
        f"F={completeness['F']['numerator']}/{completeness['F']['denominator']} "
        f"({completeness['F']['percent']:.1f}%); "
        f"closed_batch={len(batch_ids & full)}/{len(batch_ids)}; "
        f"remaining={len(remaining)}; tiers={json.dumps(roster['remaining_by_tier'], ensure_ascii=False)}; "
        f"modules={json.dumps(roster['remaining_by_module'], ensure_ascii=False)}"
    )
    print("remaining_ids=" + ", ".join(row["function_id"] for row in remaining))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
