#!/usr/bin/env python3
"""Готовит измеряемый FF-пакет и roster оставшихся функций."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from _common import GENERATED, atomic_write, read_disasm, read_json
from branch_probe_gen import generate


WORK = Path(__file__).resolve().parents[2]
SPEC = WORK / "docs/spec"
PREPARED = GENERATED / "ff-batch"

# Пакет покрывает все условные дуги выбранных функций; список намеренно
# ограничен функциями с коротким и измеримым CFG, кроме FN49DC.
BATCH: tuple[tuple[str, str, str], ...] = (
    ("MOD00_FN49DC", "output-drivers", "Выходной обработчик 0x49DC"),
    ("MOD00_FNAC11", "start-idle", "Контракт управления 0xAC11"),
    ("MOD00_FNAC7E", "start-idle", "Контракт управления 0xAC7E"),
    ("MOD00_FNB940", "crank-sync", "Контракт синхронизации 0xB940"),
    ("MOD00_FNE57B", "reset-and-startup", "Контракт запуска 0xE57B"),
    ("MOD00_FNADAB", "reset-and-startup", "Контракт запуска 0xADAB"),
    ("MOD00_FNAECA", "reset-and-startup", "Контракт запуска 0xAECA"),
    ("MOD00_FNAEFC", "reset-and-startup", "Контракт запуска 0xAEFC"),
    ("MOD00_FNB148", "reset-and-startup", "Контракт запуска 0xB148"),
    ("MOD00_FNB507", "reset-and-startup", "Контракт запуска 0xB507"),
    ("MOD00_FND0FF", "reset-and-startup", "Контракт запуска 0xD0FF"),
    ("MOD00_FNDB5F", "ram-calibration", "Контракт RAM-калибровки 0xDB5F"),
    ("MOD00_FNE156", "reset-and-startup", "Контракт запуска 0xE156"),
    ("MOD00_FNE7C5", "reset-and-startup", "Контракт запуска 0xE7C5"),
    ("MOD00_FNDDF4", "sensors", "Контракт входного сигнала 0xDDF4"),
    ("MOD00_FNE72E", "ram-calibration", "Контракт RAM-калибровки 0xE72E"),
    ("MOD00_FNE74A", "ram-calibration", "Контракт RAM-калибровки 0xE74A"),
)


def function_branch_pcs(function: dict[str, Any]) -> list[str]:
    return [
        str(block["instructions"][-1])
        for block in function.get("blocks", [])
        if block.get("instructions")
        and any(edge.get("kind") == "branch" for edge in block.get("successors", []))
    ]


def function_id_to_item(function_id: str) -> str:
    return "SPEC-ff-" + function_id.rsplit("FN", 1)[1]


def load_pending() -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    completeness = read_json(GENERATED / "completeness-current.json")
    tiers = read_json(GENERATED / "tier-assignment.json")
    cfg = read_json(GENERATED / "cfg.json")
    excluded = set(completeness["g2_excluded_function_ids"])
    full = set(completeness["f_numerator_function_ids"])
    assignments = {row["function_id"]: row for row in tiers["assignments"]}
    pending_ids = set(assignments) - excluded - full
    return (
        {"completeness": completeness, "pending_ids": pending_ids},
        assignments,
        {row["id"]: row for row in cfg["functions"]},
    )


def write_json(path: Path, document: dict[str, Any]) -> None:
    atomic_write(path, json.dumps(document, ensure_ascii=False, indent=2) + "\n")


def main() -> int:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from _common import read_json

    loaded, assignments, cfg_functions = load_pending()
    completeness = loaded["completeness"]
    pending_ids = loaded["pending_ids"]
    if len(pending_ids) != 33:
        raise ValueError(f"ожидалось 33 открытых функции, обнаружено {len(pending_ids)}")

    selected_ids = [function_id for function_id, _module, _title in BATCH]
    if len(selected_ids) != len(set(selected_ids)):
        raise ValueError("повторяющийся ID в batch roster")
    missing = sorted(set(selected_ids) - pending_ids)
    if missing:
        raise ValueError("batch содержит неоткрытые функции: " + ", ".join(missing))

    cfg = read_json(GENERATED / "cfg.json")
    disasm = read_disasm(GENERATED / "disasm.lst")
    disasm_by_address = {row["address"]: row for row in disasm}
    tier_rows = assignments
    module_counts: dict[str, int] = {}
    selected_by_id = {row[0]: (row[1], row[2]) for row in BATCH}
    functions = []
    all_scenarios: list[dict[str, Any]] = []
    scenarios_by_module: dict[str, list[dict[str, Any]]] = {}
    unsupported_rows: list[dict[str, str]] = []

    for function_id in sorted(pending_ids):
        assignment = tier_rows[function_id]
        function = cfg_functions[function_id]
        pcs = function_branch_pcs(function)
        module = selected_by_id.get(function_id, (assignment.get("module", "UNASSIGNED"), ""))[0]
        item_id = function_id_to_item(function_id) if function_id in selected_by_id else None
        functions.append({
            "function_id": function_id,
            "module": module,
            "tier": assignment["tier"],
            "status": "scheduled" if item_id else "pending",
            "item_id": item_id,
            "cfg_conditional_sites": len(pcs),
            "instruction_count": function.get("instruction_count"),
        })

    for function_id, module, _title in BATCH:
        function = cfg_functions[function_id]
        pcs = function_branch_pcs(function)
        if not pcs:
            raise ValueError(f"{function_id}: CHM batch требует именованные ветви")
        item_id = function_id_to_item(function_id)
        scope = {
            "functions": {
                function_id: [{
                    "item_id": item_id,
                    "branch_pcs": pcs,
                    "register_bank": 0,
                }]
            }
        }
        generated, unsupported = generate(
            cfg, disasm, scope, function_id, item_id,
            include_fallthrough=True,
        )
        if unsupported:
            unsupported_rows.extend(
                {"function_id": function_id, "detail": detail}
                for detail in unsupported
            )
        supported_pcs = {
            row["stimulus"]["instruction_pc"]
            for row in generated["scenarios"]
        }
        expected_pcs = set(pcs)
        omitted = sorted(expected_pcs - supported_pcs)
        if omitted:
            unsupported_rows.extend(
                {"function_id": function_id, "detail": f"нет branch-сценариев для {pc}"}
                for pc in omitted
            )
        if len(generated["scenarios"]) != len(pcs) * 2:
            raise ValueError(
                f"{function_id}: ожидалось {len(pcs) * 2} taken/fallthrough сценариев, "
                f"получено {len(generated['scenarios'])}"
            )
        all_scenarios.extend(generated["scenarios"])
        scenarios_by_module.setdefault(module, []).extend(generated["scenarios"])
        module_counts[module] = module_counts.get(module, 0) + 1

    if unsupported_rows:
        details = "; ".join(
            f"{row['function_id']}: {row['detail']}" for row in unsupported_rows
        )
        raise ValueError("неполное branch-покрытие: " + details)

    batch_roster = {
        "schema": "openj7-ff-remaining-roster/v1",
        "captured_at_utc": completeness.get("generated_at_utc", "нет данных"),
        "baseline_F": completeness["F"],
        "g2_denominator": completeness["F"]["denominator"],
        "remaining_count_at_baseline": len(functions),
        "scheduled_count": len(selected_ids),
        "schedule_counts_by_module": dict(sorted(module_counts.items())),
        "functions": functions,
        "measurement_limit": (
            "Векторы direct-entry устанавливают debugger state перед branch PC; "
            "они проверяют reference-BIN CFG edge, но не естественную достижимость."
        ),
    }
    write_json(SPEC / "remaining-functions-roster.json", batch_roster)

    PREPARED.mkdir(parents=True, exist_ok=True)
    write_json(PREPARED / "scenarios.json", {
        "schema": "openj7-ff-batch-scenarios/v1",
        "batch_size": len(BATCH),
        "scenario_count": len(all_scenarios),
        "scenarios": all_scenarios,
    })
    for module, scenarios in sorted(scenarios_by_module.items()):
        module_path = PREPARED / f"{module}-scenarios.json"
        write_json(module_path, {
            "schema": "openj7-ff-batch-scenarios/v1",
            "module": module,
            "scenarios": scenarios,
        })
        vectors_path = SPEC / module / "vectors.json"
        if not vectors_path.exists():
            write_json(vectors_path, {"schema": "openj7-reference-bin-vectors/v1", "vectors": []})

    print(
        f"roster={len(functions)}; scheduled={len(BATCH)}; "
        f"scenarios={len(all_scenarios)}; modules={json.dumps(module_counts, ensure_ascii=False)}"
    )
    print("scheduled=" + ", ".join(selected_ids))
    print("remaining=" + ", ".join(row["function_id"] for row in functions if row["status"] == "pending"))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
