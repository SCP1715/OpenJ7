#!/usr/bin/env python3
"""Подготавливает первые пять probes shared-runtime roster."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from _common import GENERATED, atomic_write, read_disasm, read_json
from branch_probe_gen import generate


def main() -> int:
    work = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--roster", type=Path, default=work / "docs/spec/shared-runtime-roster.json")
    parser.add_argument("--cfg", type=Path, default=GENERATED / "cfg.json")
    parser.add_argument("--disasm", type=Path, default=GENERATED / "disasm.lst")
    parser.add_argument("--branch-out", type=Path, default=GENERATED / "shared-runtime-branch-scenarios.json")
    parser.add_argument("--entry-out", type=Path, default=GENERATED / "shared-runtime-entry-scenarios.json")
    parser.add_argument("--batch", default="first_batch_target", help="Roster batch key")
    args = parser.parse_args()

    roster = read_json(args.roster)
    cfg_doc = read_json(args.cfg)
    functions = {row["id"]: row for row in cfg_doc.get("functions", [])}
    disasm_rows = read_disasm(args.disasm)
    disasm = {row["address"]: row for row in disasm_rows}
    target = roster[args.batch]
    target_ids = target["function_ids"]
    item_offset = int(target.get("item_id_offset", 0))
    branch_scenarios: list[dict[str, Any]] = []
    entry_scenarios: list[dict[str, Any]] = []
    item_map: list[dict[str, str]] = []

    for index, function_id in enumerate(target_ids, 1):
        fn = functions[function_id]
        item_id = f"SPEC-shared-runtime-{item_offset + index:03d}"
        item_map.append({"function_id": function_id, "item_id": item_id})
        branch_pcs = [
            block["instructions"][-1]
            for block in fn.get("blocks", [])
            if any(edge.get("kind") == "branch" for edge in block.get("successors", []))
        ]
        if branch_pcs:
            scopes = {"functions": {function_id: [{"item_id": item_id, "branch_pcs": branch_pcs}]}}
            generated, unsupported = generate(
                cfg_doc, disasm_rows, scopes, function_id, item_id, True
            )
            if unsupported:
                raise ValueError(f"{function_id}: unsupported CFG branches {unsupported}")
            branch_scenarios.extend(generated["scenarios"])
            continue

        return_pcs = [
            int(address, 16)
            for block in fn.get("blocks", [])
            for address in block.get("instructions", [])
            if disasm.get(int(address, 16), {}).get("flow") == "return"
        ]
        if not return_pcs:
            raise ValueError(f"{function_id}: branchless function has no return instruction")
        stop_pc = max(return_pcs)
        for scenario_index, values in enumerate(
            ((0x00, 0x00, 0x00, 0), (0xFF, 0xFF, 0x01, 0), (0x00, 0x01, 0xFE, 0x80)),
            1,
        ):
            r1, r2, r3, psw = values
            entry_scenarios.append({
                "id": f"SHARED-{function_id}-ENTRY-{scenario_index:02d}",
                "function_id": function_id,
                "spec_item": item_id,
                "start": "reset",
                "start_pc": fn["entry"],
                "set_ram": [{"space": "D", "address": "0x01", "bytes": [r1, r2, r3]}],
                "set_sfr": [{"name": "PSW", "value": f"0x{psw:02X}"}],
                "breakpoints": [f"0x{stop_pc:04X}"],
                "snapshot": {
                    "pc": True,
                    "cycle": True,
                    "ram": [{"space": "D", "start": "0x00", "length": 8}],
                    "sfr": ["ACC", "PSW", "SP"],
                },
                "selected_outcome": f"register-seed-{scenario_index:02d}-return-checkpoint",
            })

    atomic_write(args.branch_out, json.dumps({
        "schema": "openj7-shared-runtime-branch-scenarios/v1",
        "item_map": item_map,
        "scenarios": branch_scenarios,
    }, ensure_ascii=False, indent=2) + "\n")
    atomic_write(args.entry_out, json.dumps({
        "schema": "openj7-shared-runtime-entry-scenarios/v1",
        "item_map": item_map,
        "scenarios": entry_scenarios,
    }, ensure_ascii=False, indent=2) + "\n")
    print(
        f"functions={len(target_ids)} branch_probes={len(branch_scenarios)} "
        f"entry_probes={len(entry_scenarios)}"
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
