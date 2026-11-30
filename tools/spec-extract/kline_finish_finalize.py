#!/usr/bin/env python3
"""Связывает измеренный K-line batch с его roster-записями."""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

from _common import atomic_write, read_json, write_json


def main() -> int:
    work = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kline-roster", type=Path, default=work / "docs/spec/can-kline-roster.json")
    parser.add_argument("--diagnostics-roster", type=Path, default=work / "docs/spec/diagnostics/diagnostics-roster.json")
    parser.add_argument("--items", type=Path, default=work / "docs/spec/_generated/kline-finish-branch-scenarios.json")
    parser.add_argument("--vectors", type=Path, default=work / "docs/spec/diagnostics/vectors.json")
    args = parser.parse_args()

    kline = read_json(args.kline_roster)
    diagnostics = read_json(args.diagnostics_roster)
    item_map = read_json(args.items)["item_map"]
    vectors = [row for row in read_json(args.vectors)["vectors"] if row.get("oracle_status") == "measured"]
    by_function: dict[str, list[dict[str, Any]]] = {}
    for row in vectors:
        by_function.setdefault(str(row.get("function_id")), []).append(row)
    id_by_function = {row["function_id"]: row["item_id"] for row in item_map}

    roster_rows = {row["function_id"]: row for row in kline["functions"]}
    for function_id, item_id in id_by_function.items():
        linked = [row for row in by_function.get(function_id, []) if row.get("spec_item") == item_id]
        branch_rows = [row for row in linked if row.get("branch")]
        branchless_rows = [row for row in linked if row.get("path_kind") == "seeded direct-entry function outcome"]
        if len(linked) < 3:
            raise ValueError(f"{function_id}: {len(linked)}/3 measured item-linked vectors")
        if not branch_rows and len(branchless_rows) < 3:
            raise ValueError(f"{function_id}: branchless entry batch lacks three measured checkpoints")
        kline_row = roster_rows[function_id]
        kline_row["status"] = f"closed_{item_id}"

        diagnostic_row = diagnostics["functions"].get(function_id)
        if diagnostic_row is None:
            raise ValueError(f"diagnostics roster misses {function_id}")
        diagnostic_row["status"] = "reviewed"
        diagnostic_row["spec_status"] = "locked"
        diagnostic_row["spec_linked"] = True
        diagnostic_row["spec_items"] = sorted(set(diagnostic_row.get("spec_items", [])) | {item_id})
        diagnostic_row["vector_profiles"] = {
            "reset_started": 0,
            "reset_started_seeded": 0,
            "entry_seeded": len(linked),
            "unclassified": 0,
        }
        diagnostic_row["branch_probe_vector_count"] = len(branch_rows)

    kline_counts = Counter(row["status"].split("_", 1)[0] if row["status"].startswith("closed_") else row["status"] for row in kline["functions"])
    kline["status"] = "reviewed" if kline_counts["closed"] == kline["total_functions"] else "in_progress"
    kline["first_batch_target"]["current_closed"] = kline_counts["closed"]
    kline["first_batch_target"]["draft_at_iteration_end"] = kline_counts["draft"]
    kline["completion"] = {
        "closed": kline_counts["closed"],
        "pending": kline_counts["pending"],
        "draft": kline_counts["draft"],
        "new_spec_ids": sorted(id_by_function.values()),
    }
    counts = diagnostics["counts"]
    counts["reviewed_or_locked"] = sum(
        row.get("status") in {"reviewed", "locked"}
        for row in diagnostics["functions"].values()
    )
    counts["pending"] = sum(row.get("status") == "pending" for row in diagnostics["functions"].values())
    counts["spec_linked"] = sum(row.get("spec_linked") is True for row in diagnostics["functions"].values())
    diagnostics["status"] = "reviewed" if counts["pending"] == 0 else "in_progress"

    write_json(args.kline_roster, kline)
    write_json(args.diagnostics_roster, diagnostics)
    print(
        f"K-line {kline_counts['closed']}/{kline['total_functions']} closed; "
        f"diagnostics {counts['reviewed_or_locked']}/{counts['identified_cfg_functions']} reviewed/locked; "
        f"pending={counts['pending']}, draft={kline_counts['draft']}"
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
