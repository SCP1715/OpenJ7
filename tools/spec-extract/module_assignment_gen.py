#!/usr/bin/env python3
"""Назначает CFG-функциям модули по SPEC-ссылкам и именованным roster."""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from _common import GENERATED


ITEM_RE = re.compile(
    r"^### `(?P<item>SPEC-[^`]+)`[^\n]*\n(?P<body>.*?)(?=^### `SPEC-|\Z)",
    re.M | re.S,
)
FUNCTION_RE = re.compile(r"\bMOD\d+_FN[0-9A-F]+\b", re.I)
FUNCTION_FIELD_RE = re.compile(
    r"^\s*-\s*(?:CFG Functions|Function ID|Host CFG function):\s*(.*?)\s*$",
    re.M | re.I,
)
MODULE_PREFIXES = (
    ("SPEC-reset-and-startup-", "reset-and-startup"),
    ("SPEC-reset-", "reset-and-startup"),
    ("SPEC-timer-", "timer"),
    ("SPEC-sensors-", "sensors"),
    ("SPEC-crank-", "crank-sync"),
    ("SPEC-load-", "load-fuel"),
    ("SPEC-diagnostics-", "diagnostics"),
    ("SPEC-output-", "output-drivers"),
    ("SPEC-protection-", "protections"),
    ("SPEC-inj-", "injection-ignition"),
    ("SPEC-ign-", "injection-ignition"),
    ("SPEC-act-", "injection-ignition"),
    ("SPEC-adapt-", "mixture-adaptation"),
    ("SPEC-ram-", "ram-calibration"),
    ("SPEC-cal-", "calibration-formats"),
    ("SPEC-idle-", "start-idle"),
)
SOURCE_SYMBOL_MODULES = (
    (re.compile(r"^HIP_", re.I), ("protections",)),
    (re.compile(r"^(?:CALC_ETM|ETM_)", re.I), ("output-drivers",)),
    (re.compile(r"^(?:CALC_USSM|DEC_USSM|CLR_VARS_IDLE)", re.I), ("start-idle",)),
    (re.compile(r"^(?:GET_2D_MAP_VALUE|CALC_ALF|CALC_DAD|CALC_TABLE_GBC)", re.I), ("load-fuel",)),
    (re.compile(r"^CALC_SPEED_RPM_INDEX$", re.I), ("crank-sync",)),
    (re.compile(r"^(?:COPY_DALLAS_HASH_RAM|SwithToRAM|GET_2D_RAM)", re.I), ("ram-calibration",)),
    (re.compile(r"^(?:CALC_DUOZ|tcorr_uoz|no_corr_uoz)", re.I), ("injection-ignition",)),
    (re.compile(r"^(?:READ_DIAG|DIAG_|START_RPL|SET_RPL|FIND_ERROR|CLR_ERROR_STATUS|CHK_MSG|PROC_MSG|FMT_RPL|CLR_MSG|SEND_RPL)", re.I), ("diagnostics",)),
    (re.compile(r"^(?:COPY_XRAM|SET_RPL_(?:RAM|XRAM))", re.I), ("diagnostics", "ram-calibration")),
)


def _item_module(item_id: str, folder: str) -> str | None:
    for prefix, module in MODULE_PREFIXES:
        if item_id.startswith(prefix):
            return module
    if folder not in {"unassigned", "_generated"}:
        return folder
    return None


def _add(
    memberships: dict[str, set[str]],
    evidence: dict[str, set[str]],
    function_id: str,
    module: str,
    source: str,
) -> None:
    memberships[function_id].add(module)
    evidence[function_id].add(source)


def _read_rosters(spec_root: Path) -> list[tuple[str, set[str], str]]:
    result: list[tuple[str, set[str], str]] = []
    candidates = (
        ("reset-and-startup", spec_root / "reset-and-startup" / "reset-roster.json"),
        ("timer", spec_root / "timer" / "timer-roster.json"),
        ("sensors", spec_root / "sensors" / "sensors-roster.json"),
        ("load-fuel", spec_root / "load-fuel" / "load-fuel-roster.json"),
    )
    for module, path in candidates:
        if not path.is_file():
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        if module == "reset-and-startup":
            ids = {key for key in data if FUNCTION_RE.fullmatch(key)}
        else:
            functions = data.get("functions", {})
            ids = (
                {key for key in functions if FUNCTION_RE.fullmatch(key)}
                if isinstance(functions, dict)
                else {
                    row.get("function_id")
                    for row in functions
                    if isinstance(row, dict) and FUNCTION_RE.fullmatch(row.get("function_id", ""))
                }
            )
        result.append((module, ids, f"roster:{path.relative_to(spec_root).as_posix()}"))

    crank_path = spec_root / "crank-sync" / "scope-audit.json"
    if crank_path.is_file():
        data = json.loads(crank_path.read_text(encoding="utf-8"))
        ids = set()
        for key in (
            "confirmed_crank_specific_ids",
            "confirmed_new_a_core_ids",
            "confirmed_reset_timer_overlap_ids",
        ):
            ids.update(value for value in data.get(key, []) if FUNCTION_RE.fullmatch(value))
        result.append(("crank-sync", ids, f"roster:{crank_path.relative_to(spec_root).as_posix()}"))
    return result


def _source_symbol_memberships(
    source_linkage: dict[str, Any], known_ids: set[str]
) -> tuple[dict[str, set[str]], dict[str, set[str]]]:
    memberships: dict[str, set[str]] = defaultdict(set)
    evidence: dict[str, set[str]] = defaultdict(set)
    for function in source_linkage.get("functions", []):
        function_id = function.get("function_id")
        if function_id not in known_ids:
            continue
        for record in function.get("records", []):
            symbol = record.get("nearest_source_symbol")
            if not symbol or re.fullmatch(r"(?:code|CODE)_[0-9A-F]+", symbol):
                continue
            for pattern, modules in SOURCE_SYMBOL_MODULES:
                if pattern.search(symbol):
                    memberships[function_id].update(modules)
                    evidence[function_id].add(f"source-symbol:{symbol}")
    return memberships, evidence


def assign_modules(
    tiers: dict[str, Any],
    spec_root: Path,
    cfg: dict[str, Any] | None = None,
    source_linkage: dict[str, Any] | None = None,
    resolution_audit: dict[str, Any] | None = None,
) -> dict[str, Any]:
    rows = tiers.get("assignments", [])
    ids = [row.get("function_id") for row in rows]
    if len(ids) != len(set(ids)) or not all(FUNCTION_RE.fullmatch(value or "") for value in ids):
        raise ValueError("tier-assignment.json must contain unique CFG function IDs")
    known_ids = set(ids)
    memberships: dict[str, set[str]] = defaultdict(set)
    evidence: dict[str, set[str]] = defaultdict(set)
    mention_only: set[str] = set()
    explicit_or_rostered: set[str] = set()
    source_symbol_only: set[str] = set()
    callgraph_only: set[str] = set()
    preserved_ids: set[str] = set()

    # Existing reviewed memberships are an incremental baseline: a refresh
    # may add new evidence, but generic text mentions must not silently
    # reclassify already assigned functions as shared.
    for row in rows:
        function_id = row["function_id"]
        modules = row.get("modules", [])
        if not modules:
            continue
        if (
            not isinstance(modules, list)
            or sorted(set(modules)) != modules
            or not all(isinstance(module, str) and module for module in modules)
        ):
            raise ValueError(f"invalid existing module memberships for {function_id}")
        for module in modules:
            _add(memberships, evidence, function_id, module, "existing-assignment-baseline")
        preserved_ids.add(function_id)

    for path in sorted(spec_root.glob("*/SPEC.md")):
        if path.parent.name in {"unassigned", "_generated"}:
            continue
        text = path.read_text(encoding="utf-8")
        file_module = _item_module("", path.parent.name)
        if file_module:
            for function_id in set(FUNCTION_RE.findall(text)) & known_ids:
                if function_id not in preserved_ids and file_module not in memberships[function_id]:
                    _add(
                        memberships,
                        evidence,
                        function_id,
                        file_module,
                        f"mention:{path.parent.name}/SPEC.md",
                    )
                    mention_only.add(function_id)
        for match in ITEM_RE.finditer(text):
            module = _item_module(match.group("item"), path.parent.name)
            if not module:
                continue
            body = match.group("body")
            explicit_ids = {
                function_id
                for field in FUNCTION_FIELD_RE.findall(body)
                for function_id in FUNCTION_RE.findall(field)
                if function_id in known_ids
            }
            for function_id in explicit_ids:
                _add(memberships, evidence, function_id, module, match.group("item"))
                explicit_or_rostered.add(function_id)

    for module, function_ids, source in _read_rosters(spec_root):
        for function_id in function_ids & known_ids:
            _add(memberships, evidence, function_id, module, source)
            explicit_or_rostered.add(function_id)

    if source_linkage is not None:
        source_modules, source_evidence = _source_symbol_memberships(
            source_linkage, known_ids
        )
        for function_id, modules in source_modules.items():
            if memberships.get(function_id):
                continue
            memberships[function_id].update(modules)
            evidence[function_id].update(source_evidence[function_id])
            source_symbol_only.add(function_id)

    if cfg is not None:
        incoming: dict[str, set[str]] = defaultdict(set)
        outgoing_count: Counter[str] = Counter()
        for edge in cfg.get("call_graph", {}).get("edges", []):
            if edge.get("kind") == "call":
                caller = edge.get("from")
                callee = edge.get("to")
                if caller in known_ids and callee in known_ids:
                    incoming[callee].add(caller)
                    outgoing_count[caller] += 1

        # A callee inherits a module only when every direct caller is already
        # assigned to that same single module. Ambiguous/shared callers and
        # incomplete caller sets deliberately leave the function unassigned.
        while True:
            pending: list[tuple[str, str, list[str]]] = []
            for function_id in sorted(known_ids - memberships.keys()):
                callers = sorted(incoming.get(function_id, set()))
                if not callers or not all(
                    caller in memberships
                    and len(memberships[caller]) == 1
                    and outgoing_count[caller] <= 4
                    for caller in callers
                ):
                    continue
                caller_modules = {
                    next(iter(memberships[caller])) for caller in callers
                }
                if len(caller_modules) == 1:
                    module = next(iter(caller_modules))
                    pending.append((function_id, module, callers))
            if not pending:
                break
            for function_id, module, callers in pending:
                _add(
                    memberships,
                    evidence,
                    function_id,
                    module,
                    "callgraph:all-direct-callers-same-module:" + ",".join(callers),
                )
                callgraph_only.add(function_id)

    resolution_count = 0
    if resolution_audit is not None:
        resolved_by_module = resolution_audit.get("resolved_ids", {})
        resolved_ids = {
            function_id
            for function_ids in resolved_by_module.values()
            for function_id in function_ids
        }
        evidence_by_id = resolution_audit.get("evidence_by_id", {})
        if resolved_ids != set(evidence_by_id):
            raise ValueError("module assignment audit IDs and evidence IDs differ")
        if resolution_audit.get("resolved_function_count") != len(resolved_ids):
            raise ValueError("module assignment audit count does not match its IDs")
        unknown_ids = resolved_ids - known_ids
        if unknown_ids:
            raise ValueError(
                "module assignment audit contains unknown CFG IDs: "
                + ", ".join(sorted(unknown_ids))
            )
        for function_id in sorted(resolved_ids):
            record = evidence_by_id[function_id]
            modules = record.get("modules", [])
            if not modules or not all(
                isinstance(module, str) and module and module != "shared"
                for module in modules
            ):
                raise ValueError(
                    f"module assignment audit has invalid memberships for {function_id}"
                )
            if sorted(set(modules)) != modules:
                raise ValueError(
                    f"module assignment audit memberships are not unique/sorted for {function_id}"
                )
            expected_label = modules[0] if len(modules) == 1 else "shared"
            if record.get("module") != expected_label:
                raise ValueError(
                    f"module assignment audit label disagrees with memberships for {function_id}"
                )
            for module in modules:
                _add(memberships, evidence, function_id, module, "resolution-audit")
            for item in record.get("assignment_evidence", []):
                evidence[function_id].add("resolution:" + item)
            resolution_count += 1

    counts: Counter[str] = Counter()
    by_module: Counter[str] = Counter()
    for row in rows:
        function_id = row["function_id"]
        modules = sorted(memberships.get(function_id, set()))
        row["modules"] = modules
        row["module"] = modules[0] if len(modules) == 1 else "shared" if modules else "UNASSIGNED"
        row["module_assignment_evidence"] = sorted(evidence.get(function_id, set()))
        if modules:
            counts["assigned"] += 1
            by_module.update(modules)
            if len(modules) > 1:
                counts["shared"] += 1
        else:
            counts["unassigned"] += 1

    tiers["module_assignment"] = {
        "status": "audited-first-pass" if resolution_count else "provisional-first-pass",
        "basis": "Explicit function fields and named rosters are primary. Exact CFG-ID mentions and curated semantic source-symbol families add provisional membership; cross-module references become shared. Direct-call propagation is allowed only when every direct caller is singly assigned to one module and has at most four direct callees; broad dispatchers, shared callers and functions with no supported evidence remain UNASSIGNED.",
        "assigned_function_count": counts["assigned"],
        "shared_function_count": counts["shared"],
        "unassigned_function_count": counts["unassigned"],
        "spec_mention_only_function_count": len(
            mention_only - explicit_or_rostered - source_symbol_only - callgraph_only
        ),
        "source_symbol_classified_function_count": len(source_symbol_only),
        "callgraph_propagated_function_count": len(callgraph_only),
        "resolution_audit_function_count": resolution_count,
        "preserved_baseline_function_count": len(preserved_ids),
        "counts_by_module": dict(sorted(by_module.items())),
    }
    return tiers


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tiers", type=Path, default=GENERATED / "tier-assignment.json")
    parser.add_argument("--cfg", type=Path, default=GENERATED / "cfg.json")
    parser.add_argument("--source-linkage", type=Path, default=GENERATED / "source-linkage-batch.json")
    parser.add_argument(
        "--resolution-audit",
        type=Path,
        default=GENERATED / "module-assignment-audit-2026-11-03.json",
        help="Проверенные per-ID назначения для функций без автоматической классификации",
    )
    parser.add_argument("--spec-root", type=Path, default=GENERATED.parent)
    parser.add_argument("--out", type=Path, help="по умолчанию обновляет --tiers")
    args = parser.parse_args()
    data = json.loads(args.tiers.read_text(encoding="utf-8"))
    cfg = json.loads(args.cfg.read_text(encoding="utf-8")) if args.cfg.is_file() else None
    source_linkage = (
        json.loads(args.source_linkage.read_text(encoding="utf-8"))
        if args.source_linkage.is_file()
        else None
    )
    resolution_audit = (
        json.loads(args.resolution_audit.read_text(encoding="utf-8"))
        if args.resolution_audit.is_file()
        else None
    )
    result = assign_modules(data, args.spec_root, cfg, source_linkage, resolution_audit)
    output = args.out or args.tiers
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    summary = result["module_assignment"]
    print(
        "CFG functions: {}; module-assigned: {}; shared: {}; unassigned: {}".format(
            result["function_count"], summary["assigned_function_count"],
            summary["shared_function_count"], summary["unassigned_function_count"],
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
