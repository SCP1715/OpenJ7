#!/usr/bin/env python3
"""Пересчитывает закреплённый CHM-prep cohort по нормативным SPEC."""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

from _common import read_json, write_json
from spec_completeness_check import algorithm_step_blocks, named_branch_is_explicit


def main() -> int:
    work = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec-root", type=Path, default=work / "docs/spec")
    parser.add_argument("--baseline", type=Path, default=work / "docs/spec/chm-prep-baseline.json")
    parser.add_argument("--add", action="append", default=[], help="SPEC-ID для включения в cohort")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()

    baseline = read_json(args.baseline)
    old_cohort = set(baseline["cohort_item_ids"])
    new_ids = sorted(set(args.add) - old_cohort)
    cohort = old_cohort | set(new_ids)
    items: dict[str, str] = {}
    for path in sorted(args.spec_root.glob("*/SPEC.md")):
        if path.parent.name == "unassigned":
            continue
        text = path.read_text(encoding="utf-8")
        markers = list(re.finditer(r"^### `(SPEC-[^`]+)`", text, re.M))
        for index, match in enumerate(markers):
            item_id = match.group(1)
            end = markers[index + 1].start() if index + 1 < len(markers) else len(text)
            if item_id in items:
                raise ValueError(f"SPEC-ID duplicate: {item_id}")
            items[item_id] = text[match.start():end]

    missing = sorted(cohort - items.keys())
    if missing:
        raise ValueError(f"cohort IDs missing from SPEC: {missing}")

    linear_rows = baseline.get("linear_dispositions", [])
    if not isinstance(linear_rows, list):
        raise ValueError("linear_dispositions must be a list")
    linear_ids: set[str] = set()
    for row in linear_rows:
        if not isinstance(row, dict) or row.get("linear") is not True:
            raise ValueError("each linear disposition must explicitly set linear=true")
        item_id = row.get("item_id")
        if not isinstance(item_id, str) or not item_id:
            raise ValueError("each linear disposition requires item_id")
        if item_id in linear_ids:
            raise ValueError(f"duplicate linear disposition: {item_id}")
        if item_id not in cohort:
            raise ValueError(f"linear disposition outside baseline cohort: {item_id}")
        linear_ids.add(item_id)

    ready_ids: list[str] = []
    component_counts = {
        "numbered_steps": 0,
        "explicit_branches": 0,
        "all_step_side_effects": 0,
        "prose_only": 0,
    }
    for item_id in sorted(cohort):
        item = items[item_id]
        algorithm_match = re.search(
            r"<!-- SEMANTIC:algorithm:BEGIN -->(.*?)<!-- SEMANTIC:algorithm:END -->",
            item,
            re.S,
        )
        algorithm = algorithm_match.group(1) if algorithm_match else ""
        steps = algorithm_step_blocks(algorithm)
        branch_ids = sorted(set(re.findall(r"BR-([0-9]{3})", algorithm)))
        numbered = bool(steps)
        branches = bool(branch_ids) and all(
            named_branch_is_explicit(algorithm, branch_id)
            for branch_id in branch_ids
        )
        side_effects = numbered and all(
            "Побочные эффекты:" in step for step in steps
        )
        component_counts["numbered_steps"] += int(numbered)
        component_counts["explicit_branches"] += int(branches)
        component_counts["all_step_side_effects"] += int(side_effects)
        component_counts["prose_only"] += int(bool(algorithm.strip()) and not numbered)
        if numbered and branches and side_effects:
            ready_ids.append(item_id)

    structural_ready_ids = set(ready_ids)
    overlap = sorted(structural_ready_ids & linear_ids)
    if overlap:
        raise ValueError(f"items cannot be both structurally ready and linear: {overlap}")
    for item_id in sorted(linear_ids):
        item = items[item_id]
        algorithm_match = re.search(
            r"<!-- SEMANTIC:algorithm:BEGIN -->(.*?)<!-- SEMANTIC:algorithm:END -->",
            item,
            re.S,
        )
        algorithm = algorithm_match.group(1) if algorithm_match else ""
        steps = algorithm_step_blocks(algorithm)
        if not steps or re.search(r"\bBR-[0-9]{3}\b", algorithm):
            raise ValueError(
                f"{item_id}: linear=true requires numbered steps and no named branches"
            )
        if not all("Побочные эффекты:" in step for step in steps):
            raise ValueError(f"{item_id}: linear=true requires side effects on every step")

    denominator = len(cohort)
    ready_count = len(ready_ids)
    effective_ready_ids = sorted(structural_ready_ids | linear_ids)
    effective_ready_count = len(effective_ready_ids)
    baseline.update(
        baseline_date=date.today().isoformat(),
        denominator=denominator,
        observed_ready_count=ready_count,
        observed_ready_percent=round(ready_count * 100 / denominator, 2) if denominator else 0,
        accepted_linear_count=len(linear_ids),
        accepted_linear_percent=round(len(linear_ids) * 100 / denominator, 2) if denominator else 0,
        effective_chm_ready_count=effective_ready_count,
        effective_chm_ready_percent=round(effective_ready_count * 100 / denominator, 2) if denominator else 0,
        cohort_item_ids=sorted(cohort),
        ready_item_ids=sorted(ready_ids),
        accepted_linear_item_ids=sorted(linear_ids),
        effective_chm_ready_item_ids=effective_ready_ids,
        observed_component_counts=component_counts,
    )
    if new_ids:
        prior = str(baseline.get("reconciliation", "")).rstrip()
        note = (
            f"{date.today().isoformat()}: batch добавил {len(new_ids)} новых SPEC-ID "
            f"в неизменный predicate; из них ready {len(set(new_ids) & set(ready_ids))}. "
            f"Cohort расширен {len(old_cohort)}→{len(cohort)}; текущий результат "
            f"{ready_count}/{denominator}."
        )
        baseline["reconciliation"] = (prior + " " + note).strip()
    if args.apply:
        write_json(args.baseline, baseline)
    print(
        f"CHM-ready {effective_ready_count}/{denominator} "
        f"({baseline['effective_chm_ready_percent']:.2f}%); "
        f"structural={ready_count}, linear={len(linear_ids)}; added={len(new_ids)}"
    )
    print("new_ready=" + ",".join(sorted(set(new_ids) & set(ready_ids))))
    print("new_not_ready=" + ",".join(sorted(set(new_ids) - set(ready_ids))))
    print("components=" + json.dumps(component_counts, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
