#!/usr/bin/env python3
"""Готовит измеряемые branch и entry probes для остатка K-line roster."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

from _common import GENERATED, atomic_write, read_disasm, read_json
from branch_probe_gen import generate


def main() -> int:
    work = Path(__file__).resolve().parents[2]
    parser = __import__("argparse").ArgumentParser(description=__doc__)
    parser.add_argument("--roster", type=Path, default=work / "docs/spec/can-kline-roster.json")
    parser.add_argument("--spec", type=Path, default=work / "docs/spec/diagnostics/SPEC.md")
    parser.add_argument("--cfg", type=Path, default=GENERATED / "cfg.json")
    parser.add_argument("--disasm", type=Path, default=GENERATED / "disasm.lst")
    parser.add_argument("--branch-out", type=Path, default=GENERATED / "kline-finish-branch-scenarios.json")
    parser.add_argument("--entry-out", type=Path, default=GENERATED / "kline-finish-entry-scenarios.json")
    args = parser.parse_args()

    roster = read_json(args.roster)
    cfg_rows = {row["id"]: row for row in read_json(args.cfg).get("functions", [])}
    disasm_rows = read_disasm(args.disasm)
    disasm = {row["address"]: row for row in disasm_rows}
    pending = [row["function_id"] for row in roster["functions"] if row["status"] == "pending"]
    if not pending:
        raise ValueError("K-line roster не содержит pending функций")

    spec = args.spec.read_text(encoding="utf-8")
    existing = [int(value) for value in re.findall(r"^id: SPEC-diagnostics-(\d+)\s*$", spec, re.M)]
    first_item = max(existing, default=0) + 1
    branch_scenarios: list[dict[str, Any]] = []
    entry_scenarios: list[dict[str, Any]] = []
    item_map: list[dict[str, str]] = []

    for offset, function_id in enumerate(pending):
        fn = cfg_rows.get(function_id)
        if fn is None:
            raise ValueError(f"CFG-функция отсутствует: {function_id}")
        item_id = f"SPEC-diagnostics-{first_item + offset:03d}"
        branch_pcs = [
            block["instructions"][-1]
            for block in fn.get("blocks", [])
            if any(edge.get("kind") == "branch" for edge in block.get("successors", []))
        ]
        item_map.append({"function_id": function_id, "item_id": item_id})
        if branch_pcs:
            scopes = {"functions": {function_id: [{"item_id": item_id, "branch_pcs": branch_pcs}]}}
            generated, unsupported = generate(
                read_json(args.cfg), disasm_rows, scopes, function_id, item_id, True
            )
            if unsupported:
                raise ValueError(f"{function_id}: unsupported branch probes: {unsupported}")
            scenarios = generated["scenarios"]
            if len(branch_pcs) == 1:
                # Третий замер — повтор taken-edge с изменением нечитуемого
                # scratch byte; он подтверждает воспроизводимость, не новую дугу.
                repeated = next(row for row in scenarios if row["stimulus"]["selected_outcome"] == "taken")
                repeated = json.loads(json.dumps(repeated))
                repeated["id"] += "-REPEAT-03"
                touched = {
                    int(row["address"], 16)
                    for row in repeated.get("set_ram", [])
                }
                branch_pc = int(repeated["start_pc"], 16)
                touched.update(
                    int(item["address"], 16)
                    if isinstance(item["address"], str)
                    else int(item["address"])
                    for item in disasm[branch_pc].get("direct_access", [])
                )
                scratch = next((address for address in range(0x7F, 0x5F, -1) if address not in touched), None)
                if scratch is None:
                    raise ValueError(f"{function_id}: не найден независимый scratch byte")
                repeated.setdefault("set_ram", []).append(
                    {"space": "D", "address": f"0x{scratch:02X}", "bytes": [0x5A]}
                )
                repeated["stimulus"]["interpretation"] += "; повторяемый taken-edge с изменённым посторонним scratch byte"
                repeated["snapshot"]["ram"].append(
                    {"space": "D", "start": f"0x{scratch:02X}", "length": 1}
                )
                scenarios.append(repeated)
            branch_scenarios.extend(scenarios)
        else:
            returns = [
                int(address, 16)
                for block in fn.get("blocks", [])
                for address in block.get("instructions", [])
                if disasm.get(int(address, 16), {}).get("flow") == "return"
            ]
            if not returns:
                raise ValueError(f"{function_id}: branchless-функция не имеет CFG return")
            stop_pc = max(returns)
            for index, values in enumerate(((0x11, 0x22, 0x33, 0x44, 0x55), (0x5A, 0x69, 0x78, 0x87, 0x96), (0xA5, 0xB4, 0xC3, 0xD2, 0xE1)), 1):
                a9, aa, r2, r3, r4 = values
                entry_scenarios.append({
                    "id": f"KLINE-{function_id}-ENTRY-SEEDED-{index:02d}",
                    "function_id": function_id,
                    "spec_item": item_id,
                    "start": "reset",
                    "start_pc": fn["entry"],
                    "set_ram": [
                        {"space": "I", "address": "0xA9", "bytes": [a9, aa]},
                        {"space": "D", "address": "0x02", "bytes": [r2, r3, r4]},
                    ],
                    "breakpoints": [f"0x{stop_pc:04X}"],
                    "snapshot": {
                        "pc": True,
                        "cycle": True,
                        "ram": [
                            {"space": "X", "start": "0xF600", "length": 16},
                            {"space": "I", "start": "0xA9", "length": 2},
                            {"space": "D", "start": "0x02", "length": 5},
                            {"space": "D", "start": "0x51", "length": 1},
                        ],
                        "sfr": ["PSW", "DPH", "DPL", "SP"],
                    },
                    "selected_outcome": f"seed-{index:02d}-return-checkpoint",
                })

    branch_doc = {"schema": "openj7-kline-finish-branch-scenarios/v1", "item_map": item_map, "scenarios": branch_scenarios}
    entry_doc = {"schema": "openj7-kline-finish-entry-scenarios/v1", "item_map": item_map, "scenarios": entry_scenarios}
    atomic_write(args.branch_out, json.dumps(branch_doc, ensure_ascii=False, indent=2) + "\n")
    atomic_write(args.entry_out, json.dumps(entry_doc, ensure_ascii=False, indent=2) + "\n")
    print(f"functions={len(pending)} branch_probes={len(branch_scenarios)} branchless_functions={len(entry_scenarios) // 3} entry_probes={len(entry_scenarios)} items={first_item:03d}..{first_item + len(pending) - 1:03d}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
