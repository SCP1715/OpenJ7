#!/usr/bin/env python3
"""Строит индекс eligible-функций по сквозным сценариям из SPEC linkage."""

from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict, deque
from pathlib import Path


SCENARIO_ORDER = ("Пуск", "Холостой ход", "Разгон", "Отсечка", "Диагностика")
SCENARIO_STEP_PREFIX = {
    "Пуск": "START",
    "Холостой ход": "IDLE",
    "Разгон": "ACCEL",
    "Отсечка": "FUEL-CUT",
    "Диагностика": "DIAG",
}

MODULE_SCENARIOS = {
    "reset-and-startup": SCENARIO_ORDER,
    "shared-runtime": SCENARIO_ORDER,
    "timer": SCENARIO_ORDER,
    "diagnostics": ("Диагностика",),
    "ram-calibration": ("Диагностика",),
    "format": ("Диагностика",),
    "crank-sync": ("Пуск", "Холостой ход", "Разгон", "Отсечка"),
    "sensors": SCENARIO_ORDER,
    "load-fuel": ("Пуск", "Холостой ход", "Разгон", "Отсечка"),
    "start-idle": ("Пуск", "Холостой ход"),
    "mixture-adaptation": ("Холостой ход", "Разгон"),
    "injection-ignition": ("Пуск", "Холостой ход", "Разгон", "Отсечка"),
    "output-drivers": ("Пуск", "Холостой ход", "Отсечка", "Диагностика"),
    "output-drivers-followup": ("Пуск", "Холостой ход", "Отсечка", "Диагностика"),
    "protections": ("Отсечка",),
}

MODULE_ROLES = {
    "reset-and-startup": "startup initialization / shared mainline",
    "shared-runtime": "shared runtime helper",
    "timer": "periodic timer service",
    "diagnostics": "diagnostic receive / dispatch / response",
    "ram-calibration": "RAM calibration access",
    "format": "diagnostic data formatting",
    "crank-sync": "crank event capture / synchronization",
    "sensors": "sensor acquisition / filtering / publication",
    "load-fuel": "engine-load / fuel calculation",
    "start-idle": "start / idle state control",
    "mixture-adaptation": "mixture adaptation",
    "injection-ignition": "injection / ignition scheduling",
    "output-drivers": "output driver / publication",
    "output-drivers-followup": "output-driver follow-up",
    "protections": "fuel-cut / protection decision",
}


def _coverage_modules(path: Path) -> dict[str, str]:
    result: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| `MOD"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 2:
            continue
        module_match = re.fullmatch(r"`MOD\d+`\s+(.+)", cells[0])
        item_match = re.fullmatch(r"`(SPEC-[^`]+)`", cells[1])
        if module_match and item_match:
            result[item_match.group(1)] = module_match.group(1)
    return result


def _spec_item_titles(spec_root: Path) -> dict[str, str]:
    result: dict[str, str] = {}
    for path in sorted(spec_root.glob("*/SPEC.md")):
        for line in path.read_text(encoding="utf-8").splitlines():
            match = re.match(r"^###\s+`(SPEC-[^`]+)`\s+[—-]\s+(.+)$", line)
            if not match:
                continue
            item_id, title = match.groups()
            if item_id in result and result[item_id] != title.strip():
                raise ValueError(f"conflicting SPEC titles for {item_id}")
            result[item_id] = title.strip()
    return result


def _vector_root_paths(
    cfg_path: Path | None,
    eligible: set[str],
) -> dict[str, tuple[list[str], list[str]]]:
    if cfg_path is None:
        return {}

    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    entry_to_id = {item["entry"]: item["id"] for item in cfg.get("functions", [])}
    adjacency: dict[str, set[str]] = defaultdict(set)
    for edge in cfg.get("call_graph", {}).get("edges", []):
        adjacency[edge["from"]].add(edge["to"])

    paths_by_function: dict[str, list[tuple[str, list[str]]]] = defaultdict(list)
    for root in cfg.get("vector_roots", []):
        root_id = entry_to_id.get(root.get("entry"))
        if root_id is None:
            continue
        parent: dict[str, str | None] = {root_id: None}
        pending = deque([root_id])
        while pending:
            function_id = pending.popleft()
            for successor in sorted(adjacency.get(function_id, set())):
                if successor in parent:
                    continue
                parent[successor] = function_id
                pending.append(successor)

        for function_id in set(parent) & eligible:
            path = [function_id]
            predecessor = parent[function_id]
            while predecessor is not None:
                path.append(predecessor)
                predecessor = parent[predecessor]
            paths_by_function[function_id].append((root["name"], list(reversed(path))))

    result: dict[str, tuple[list[str], list[str]]] = {}
    for function_id, root_paths in paths_by_function.items():
        root_paths.sort(key=lambda item: (len(item[1]), item[0], item[1]))
        result[function_id] = (
            sorted(root for root, _ in root_paths),
            root_paths[0][1],
        )
    return result


def generate(
    completeness_path: Path,
    coverage_path: Path,
    output_path: Path,
    cfg_path: Path | None = None,
    spec_root: Path | None = None,
) -> int:
    completeness = json.loads(completeness_path.read_text(encoding="utf-8"))
    item_modules = _coverage_modules(coverage_path)
    if spec_root is None:
        spec_root = (
            completeness_path.parent.parent
            if completeness_path.parent.name == "_generated"
            else completeness_path.parent
        )
    item_titles = _spec_item_titles(spec_root)
    linked = completeness.get("module_linked_functions", {})
    eligible = sorted(set(completeness.get("f_numerator_function_ids", [])))
    vector_paths = _vector_root_paths(cfg_path, set(eligible))
    rows: list[tuple[str, list[str], list[str], list[str], list[str], list[str], list[str], str, str]] = []
    scenario_counts = {scenario: 0 for scenario in SCENARIO_ORDER}

    for function_id in eligible:
        item_ids = linked.get(function_id, [])
        if isinstance(item_ids, str):
            item_ids = [item_ids]
        if not item_ids:
            raise ValueError(f"eligible function has no SPEC linkage: {function_id}")
        modules = sorted({item_modules[item_id] for item_id in item_ids if item_id in item_modules})
        missing_items = sorted(set(item_ids) - set(item_modules))
        if missing_items:
            raise ValueError(f"SPEC item is absent from coverage: {function_id}: {missing_items}")
        missing_titles = sorted(set(item_ids) - set(item_titles))
        if missing_titles:
            raise ValueError(f"SPEC item has no title heading: {function_id}: {missing_titles}")
        unknown_modules = sorted(set(modules) - MODULE_SCENARIOS.keys())
        if unknown_modules:
            raise ValueError(f"scenario mapping missing for module(s): {unknown_modules}")
        scenarios = sorted(
            {scenario for module in modules for scenario in MODULE_SCENARIOS[module]},
            key=SCENARIO_ORDER.index,
        )
        if not scenarios:
            raise ValueError(f"function has no scenario assignment: {function_id}")
        for scenario in scenarios:
            scenario_counts[scenario] += 1
        roots, path = vector_paths.get(function_id, ([], []))
        if cfg_path is not None and not path:
            raise ValueError(f"eligible function has no vector-root call path: {function_id}")
        roles = sorted({MODULE_ROLES[module] for module in modules})
        if not roles:
            raise ValueError(f"function has no static role classification: {function_id}")
        primary_scenario = scenarios[0]
        step_id = f"{SCENARIO_STEP_PREFIX[primary_scenario]}-AUX-{function_id}"
        rows.append(
            (function_id, sorted(set(item_ids)), modules, scenarios, roles, roots, path,
             primary_scenario, step_id)
        )

    lines = [
        "# Function → scenario crosswalk",
        "",
        f"Eligible functions: {len(rows)}. Scenario counts overlap because shared functions appear in multiple flows.",
        "",
        "## Mapping rule",
        "",
        "This index joins `F` function IDs to module SPEC items and assigns every eligible function one stable auxiliary scenario-step ID. The primary scenario is selected from the module-derived candidates; other candidates remain listed. A step is a source-derived function-entry/caller-path reference, not a claim that the conditional call was dynamically executed in a full engine scenario. The vector-root column is transitive reachability in the direct call/tail-call graph. The shortest-path column gives one concrete caller chain from a vector root. Computed transfers, runtime gates, and writer precedence remain outside this static mapping; see `END-TO-END.md` for scenario-specific source-linked paths.",
        "Static role classifications: {} / {} eligible functions.".format(
            sum(bool(row[4]) for row in rows), len(rows)
        ),
        "",
        "| Scenario | Eligible functions assigned |",
        "|---|---:|",
    ]
    lines.extend(f"| {scenario} | {scenario_counts[scenario]} |" for scenario in SCENARIO_ORDER)
    lines.extend(
        [
            "",
            "## Per-function placement",
            "",
            "| Function ID | Auxiliary scenario step | Primary scenario | Module SPEC item(s) and title | Module domain(s) | Static role (module-derived) | Scenario candidates (module-derived) | CFG vector-root reachability | Shortest direct caller path |",
            "|---|---|---|---|---|---|---|",
        ]
    )
    lines.extend(
        "| `{}` | `{}` | {} | {} | {} | {} | {} | {} | {} |".format(
            function_id,
            step_id,
            primary_scenario,
            ", ".join(
                f"`{item_id}` — {item_titles[item_id]}" for item_id in item_ids
            ),
            ", ".join(modules),
            ", ".join(roles),
            ", ".join(scenarios),
            ", ".join(vector_roots) if vector_roots else "—",
            " → ".join(f"`{function}`" for function in path) if path else "—",
        )
        for function_id, item_ids, modules, scenarios, roles, vector_roots, path,
        primary_scenario, step_id in rows
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return len(rows)


def main() -> int:
    repository = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--completeness", type=Path, default=repository / "docs/spec/_generated/spec-completeness.json")
    parser.add_argument("--coverage", type=Path, default=repository / "docs/spec/COVERAGE.md")
    parser.add_argument("--cfg", type=Path, default=repository / "docs/spec/_generated/cfg.json")
    parser.add_argument("--out", type=Path, default=repository / "docs/spec/FUNCTION-SCENARIO-CROSSWALK.md")
    args = parser.parse_args()
    count = generate(args.completeness, args.coverage, args.out, args.cfg)
    print(f"OK: {count} eligible functions -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
