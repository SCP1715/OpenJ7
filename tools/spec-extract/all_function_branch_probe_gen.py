#!/usr/bin/env python3
"""Создаёт проверочные исходы всех ветвей выбранных CFG-функций."""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

from _common import GENERATED, atomic_write, read_disasm, read_json
from branch_probe_gen import generate


def build(
    cfg: dict[str, Any],
    disasm: list[dict[str, Any]],
    tiers: set[str],
    include_fallthrough: bool = True,
) -> dict[str, Any]:
    """Строит пары исходов для каждой условной точки выбранного Tier."""
    instruction_by_address = {row["address"]: row for row in disasm}
    scenarios: list[dict[str, Any]] = []
    branchless: list[dict[str, str]] = []
    unsupported: list[str] = []
    function_count = 0
    branch_site_count = 0
    branch_sites_by_function: dict[str, int] = {}
    expected_sites: set[tuple[str, int]] = set()

    for function in cfg.get("functions", []):
        if function.get("tier", "A") not in tiers:
            continue

        function_id = function["id"]
        item_id = f"SPEC-auto-{function['entry'][2:].upper()}"
        branch_pcs = [
            block["instructions"][-1]
            for block in function.get("blocks", [])
            if any(edge.get("kind") == "branch" for edge in block.get("successors", []))
        ]
        if not branch_pcs:
            branchless.append({
                "function_id": function_id,
                "item_id": item_id,
                "entry": function["entry"],
            })
            continue

        function_count += 1
        branch_site_count += len(branch_pcs)
        branch_sites_by_function[function_id] = len(branch_pcs)
        expected_sites.update((function_id, int(pc, 16)) for pc in branch_pcs)
        scopes = {
            "functions": {
                function_id: [{
                    "item_id": item_id,
                    "branch_pcs": branch_pcs,
                }]
            }
        }
        result, function_unsupported = generate(
            cfg,
            disasm,
            scopes,
            function_id,
            item_id,
            include_fallthrough,
        )
        scenarios.extend(result["scenarios"])
        unsupported.extend(
            f"{function_id}/{item_id}: {entry}" for entry in function_unsupported
        )

    expected_per_site = 2 if include_fallthrough else 1
    observed_per_site = Counter(
        (
            row["function_id"],
            int(row["stimulus"]["instruction_pc"], 16),
        )
        for row in scenarios
    )
    missing = [
        f"{function_id}: 0x{pc:04X} emitted {observed_per_site.get((function_id, pc), 0)}/"
        f"{expected_per_site} outcomes"
        for function_id, pc in sorted(expected_sites)
        if observed_per_site.get((function_id, pc), 0) != expected_per_site
    ]
    unsupported.extend(missing)

    return {
        "schema": "openj7-all-function-branch-probes/v1",
        "tiers": sorted(tiers),
        "function_count": function_count,
        "branch_site_count": branch_site_count,
        "scenario_count": len(scenarios),
        "branch_sites_by_function": branch_sites_by_function,
        "branchless_functions": branchless,
        "unsupported": unsupported,
        "scenarios": scenarios,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cfg", type=Path, default=GENERATED / "cfg.json")
    parser.add_argument("--disasm", type=Path, default=GENERATED / "disasm.lst")
    parser.add_argument(
        "--tier",
        action="append",
        choices=("A", "B", "C"),
        help="Tier для охвата; по умолчанию только обязательный Tier A",
    )
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument(
        "--taken-only",
        action="store_true",
        help="не генерировать отдельную проверку fallthrough исхода",
    )
    args = parser.parse_args()

    result = build(
        read_json(args.cfg),
        read_disasm(args.disasm),
        set(args.tier or ["A"]),
        include_fallthrough=not args.taken_only,
    )
    atomic_write(args.out, json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(
        f"OK: functions={result['function_count']} "
        f"branches={result['branch_site_count']} "
        f"scenarios={result['scenario_count']} "
        f"branchless={len(result['branchless_functions'])} "
        f"unsupported={len(result['unsupported'])} -> {args.out}"
    )
    for row in result["unsupported"]:
        print(f"UNSUPPORTED: {row}")
    return 1 if result["unsupported"] else 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
