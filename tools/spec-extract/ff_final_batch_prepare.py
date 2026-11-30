#!/usr/bin/env python3
"""Готовит последний пакет по всем оставшимся Tier-A функциям."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from _common import GENERATED, atomic_write, read_disasm, read_json
from branch_probe_gen import generate


WORK = Path(__file__).resolve().parents[2]
SPEC = WORK / "docs/spec"
PREPARED = GENERATED / "ff-final"


def save(path: Path, document: dict[str, Any]) -> None:
    atomic_write(path, json.dumps(document, ensure_ascii=False, indent=2) + "\n")


def branches(function: dict[str, Any]) -> list[str]:
    return [
        str(block["instructions"][-1])
        for block in function.get("blocks", [])
        if block.get("instructions")
        and any(edge.get("kind") == "branch" for edge in block.get("successors", []))
    ]


def entry_scenarios(
    function: dict[str, Any],
    function_id: str,
    item_id: str,
    tier: str,
    disasm_by_pc: dict[int, dict[str, Any]],
) -> list[dict[str, Any]]:
    instruction_rows = [
        disasm_by_pc[int(pc, 16)]
        for block in function.get("blocks", [])
        for pc in block.get("instructions", [])
        if int(pc, 16) in disasm_by_pc
    ]
    return_pcs = [row["address"] for row in instruction_rows if row.get("flow") == "return"]
    if return_pcs:
        stop_pc = max(return_pcs)
    else:
        tail_rows = [row for row in instruction_rows if row.get("flow") == "jump" and row.get("targets")]
        if not tail_rows:
            raise ValueError(f"{function_id}: branchless function has neither RET nor a tail jump")
        stop_pc = int(tail_rows[-1]["targets"][0])

    count = 3 if tier == "A-core" else 1
    seeds = (
        ((0x11, 0x22, 0x33), (0x5A, 0x69, 0x78), (0xA5, 0xB4, 0xC3))
        if count == 3 else ((0x5A, 0x69, 0x78),)
    )
    scenarios = []
    for index, (r2, r3, r4) in enumerate(seeds, 1):
        set_ram = [{"space": "D", "address": "0x02", "bytes": [r2, r3, r4]}]
        set_sfr = [
            {"name": "PSW", "value": "0x00"},
            {"name": "ACC", "value": f"0x{(0x31 + index * 0x27) & 0xFF:02X}"},
            {"name": "B", "value": f"0x{(0x17 + index * 0x35) & 0xFF:02X}"},
        ]
        xdata_inputs = {
            "MOD00_FNE290": (0xF887, 0xF888),
            "MOD00_FNB497": (0xF9A7, 0xF9A8, 0xF806),
            "MOD00_FNB993": (0xF97A, 0xF97B, 0xFA94, 0xFA96),
        }.get(function_id)
        if xdata_inputs:
            for offset, address in enumerate(xdata_inputs):
                set_ram.append({
                    "space": "X",
                    "address": f"0x{address:04X}",
                    "bytes": [((index * 0x31) + offset * 0x17) & 0xFF],
                })
        snapshot_ram = [
            {"space": "D", "start": "0x00", "length": 8},
            {"space": "I", "start": "0xA9", "length": 2},
        ]
        if xdata_inputs:
            snapshot_ram.extend(
                {"space": "X", "start": f"0x{address:04X}", "length": 1}
                for address in xdata_inputs
            )
        scenarios.append({
            "id": f"FINAL-{function_id}-ENTRY-{index:02d}",
            "function_id": function_id,
            "spec_item": item_id,
            "start": "reset",
            "start_pc": function["entry"],
            "set_ram": set_ram,
            "set_sfr": set_sfr,
            "breakpoints": [f"0x{stop_pc:04X}"],
            "snapshot": {
                "pc": True,
                "cycle": True,
                "ram": snapshot_ram,
                "sfr": ["ACC", "B", "PSW", "SP"],
            },
            "selected_outcome": f"seeded-entry-checkpoint-{index:02d}",
        })
    return scenarios


def main() -> int:
    completeness = read_json(GENERATED / "completeness-current.json")
    roster_path = SPEC / "remaining-functions-roster.json"
    roster = read_json(roster_path)
    pending_rows = [row for row in roster["functions"] if row.get("status") == "pending"]
    if len(pending_rows) != 16:
        raise ValueError(f"ожидалось 16 открытых функций, обнаружено {len(pending_rows)}")
    if completeness["F"]["numerator"] != 162 or completeness["F"]["denominator"] != 178:
        raise ValueError("финальный batch ожидает подтверждённую базу F=162/178")

    cfg = read_json(GENERATED / "cfg.json")
    cfg_functions = {row["id"]: row for row in cfg["functions"]}
    disasm = read_disasm(GENERATED / "disasm.lst")
    disasm_by_pc = {row["address"]: row for row in disasm}
    tiers = {
        row["function_id"]: row["tier"]
        for row in read_json(GENERATED / "tier-assignment.json")["assignments"]
    }
    branch_by_module: dict[str, list[dict[str, Any]]] = {}
    entry_by_module: dict[str, list[dict[str, Any]]] = {}
    mapped = []
    total_branches = 0

    for row in pending_rows:
        function_id = row["function_id"]
        module = row["module"]
        function = cfg_functions[function_id]
        item_id = "SPEC-final-" + function_id.rsplit("FN", 1)[1]
        row["status"] = "scheduled"
        row["item_id"] = item_id
        row["cfg_conditional_sites"] = len(branches(function))
        mapped.append((function_id, module, item_id, tiers[function_id]))
        pcs = branches(function)
        if pcs:
            scope = {"functions": {function_id: [{
                "item_id": item_id,
                "branch_pcs": pcs,
                "register_bank": 0,
            }]}}
            generated, unsupported = generate(cfg, disasm, scope, function_id, item_id, True)
            if unsupported:
                raise ValueError(f"{function_id}: unsupported CFG branches {unsupported}")
            if len(generated["scenarios"]) != 2 * len(pcs):
                raise ValueError(f"{function_id}: incomplete taken/fallthrough branch set")
            branch_by_module.setdefault(module, []).extend(generated["scenarios"])
            total_branches += len(generated["scenarios"])
        else:
            entry_by_module.setdefault(module, []).extend(
                entry_scenarios(function, function_id, item_id, tiers[function_id], disasm_by_pc)
            )

    PREPARED.mkdir(parents=True, exist_ok=True)
    manifest = {
        "schema": "openj7-final-batch-roster/v1",
        "baseline_F": completeness["F"],
        "function_count": len(mapped),
        "branch_probe_count": total_branches,
        "entry_probe_count": sum(map(len, entry_by_module.values())),
        "functions": [
            {"function_id": fid, "module": module, "item_id": item_id, "tier": tier}
            for fid, module, item_id, tier in mapped
        ],
    }
    save(PREPARED / "roster.json", manifest)
    for module in sorted(set(branch_by_module) | set(entry_by_module)):
        branch_rows = branch_by_module.get(module, [])
        entry_rows = entry_by_module.get(module, [])
        save(PREPARED / f"{module}-branch.json", {
            "schema": "openj7-final-branch-scenarios/v1",
            "module": module,
            "scenarios": branch_rows,
        })
        save(PREPARED / f"{module}-entry.json", {
            "schema": "openj7-final-entry-scenarios/v1",
            "module": module,
            "scenarios": entry_rows,
        })
    roster["scheduled_count"] = len(mapped)
    roster["schedule_counts_by_module"] = {
        module: sum(1 for _, assigned, _, _ in mapped if assigned == module)
        for module in sorted({module for _, module, _, _ in mapped})
    }
    roster["final_batch"] = manifest
    save(roster_path, roster)
    print(
        f"scheduled={len(mapped)}; branch_probes={total_branches}; "
        f"entry_probes={manifest['entry_probe_count']}; "
        f"modules={json.dumps(roster['schedule_counts_by_module'], ensure_ascii=False)}"
    )
    print("functions=" + ", ".join(row["function_id"] for row in pending_rows))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
