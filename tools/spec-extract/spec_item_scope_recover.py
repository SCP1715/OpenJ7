#!/usr/bin/env python3
"""Восстанавливает split-config по index-only SPEC строкам и векторам."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

from _common import GENERATED, atomic_write, read_json
from spec_completeness_check import parse_cfg_branch_scope


ITEM_RE = re.compile(
    r"^### `(?P<item>SPEC-[^`]+)`[^\n]*\n(?P<body>.*?)(?=^### `SPEC-|\Z)",
    re.MULTILINE | re.DOTALL,
)
FUNCTION_RE = re.compile(r"\bMOD\d+_FN[0-9A-F]+\b", re.IGNORECASE)
INDEX_ID_RE = re.compile(r"`(?P<item>SPEC-[^`]+)`")


def parse_index_rows(text: str) -> dict[str, dict[str, str]]:
    """Return table rows explicitly marked as unanchored index entries."""
    result: dict[str, dict[str, str]] = {}
    for line in text.splitlines():
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 5:
            continue
        match = INDEX_ID_RE.search(cells[0])
        if not match or cells[-2].strip("`").casefold() != "index only":
            continue
        result[match.group("item")] = {
            "title": cells[1],
            "tier": cells[-1].strip("`").upper(),
        }
    return result


def branch_pcs_by_function(cfg: dict[str, Any]) -> dict[str, set[int]]:
    result: dict[str, set[int]] = {}
    for function in cfg.get("functions", []):
        pcs = set()
        for block in function.get("blocks", []):
            if not any(edge.get("kind") == "branch" for edge in block.get("successors", [])):
                continue
            instructions = block.get("instructions") or [block.get("start")]
            if not instructions or not instructions[-1]:
                continue
            try:
                pcs.add(int(instructions[-1], 16))
            except (TypeError, ValueError):
                continue
        result[function["id"]] = pcs
    return result


def formal_scopes(text: str, branch_pcs: dict[str, set[int]]) -> dict[str, dict[int, set[str]]]:
    """Index existing checker-visible scopes by function and branch PC."""
    owners: dict[str, dict[int, set[str]]] = defaultdict(lambda: defaultdict(set))
    for match in ITEM_RE.finditer(text):
        body = match.group("body")
        link = re.search(r"^-\s*(?:CFG Functions|Function ID):\s*(.*?)\s*$", body, re.M)
        if not link:
            continue
        function_ids = FUNCTION_RE.findall(link.group(1))
        scope = parse_cfg_branch_scope(body)
        if not scope["declared"]:
            continue
        for function_id in function_ids:
            for pc in branch_pcs.get(function_id, set()):
                if pc in scope["sources"] or any(start <= pc < end for start, end in scope["ranges"]):
                    owners[function_id][pc].add(match.group("item"))
    return owners


def _instruction_pc(vector: dict[str, Any]) -> int | None:
    value = vector.get("stimulus", {}).get("instruction_pc")
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        try:
            return int(value, 16)
        except ValueError:
            return None
    return None


def recover_scope_config(
    spec_text: str,
    vectors: list[dict[str, Any]],
    cfg: dict[str, Any],
    function_ids: set[str],
    preferred_owners: dict[tuple[str, int], str] | None = None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Build deterministic split-config and its evidence audit."""
    preferred_owners = preferred_owners or {}
    index_rows = parse_index_rows(spec_text)
    branch_pcs = branch_pcs_by_function(cfg)
    existing = formal_scopes(spec_text, branch_pcs)
    function_map = {fn["id"]: fn for fn in cfg.get("functions", [])}
    for function_id in function_ids:
        if function_id not in function_map:
            raise ValueError(f"CFG function not found: {function_id}")

    candidates: dict[tuple[str, int], set[str]] = defaultdict(set)
    evidence: dict[tuple[str, int, str], list[dict[str, Any]]] = defaultdict(list)
    invalid_pc: list[dict[str, str]] = []
    for vector in vectors:
        function_id = vector.get("function_id")
        if function_id not in function_ids:
            continue
        item_ids = set(vector.get("spec_items", []))
        if vector.get("spec_item"):
            item_ids.add(vector["spec_item"])
        item_ids.intersection_update(index_rows)
        if not item_ids:
            continue
        pc = _instruction_pc(vector)
        if pc is None:
            continue
        if pc not in branch_pcs.get(function_id, set()):
            invalid_pc.append({"function_id": function_id, "vector_id": vector.get("id", ""), "pc": f"0x{pc:04X}"})
            continue
        for item_id in item_ids:
            candidates[(function_id, pc)].add(item_id)
            evidence[(function_id, pc, item_id)].append(vector)

    if invalid_pc:
        raise ValueError(f"vector instruction_pc is not a CFG branch PC: {invalid_pc[:5]}")

    unscoped = {
        (function_id, pc)
        for function_id in function_ids
        for pc in branch_pcs.get(function_id, set())
        if pc not in existing.get(function_id, {})
    }
    assignments: dict[str, dict[str, set[int]]] = defaultdict(lambda: defaultdict(set))
    audit_rows: list[dict[str, Any]] = []
    unresolved: list[dict[str, Any]] = []
    for function_id, pc in sorted(unscoped):
        item_candidates = sorted(candidates.get((function_id, pc), set()))
        owner = None
        if len(item_candidates) == 1:
            owner = item_candidates[0]
        elif len(item_candidates) > 1:
            owner = preferred_owners.get((function_id, pc))
            if owner not in item_candidates:
                unresolved.append({
                    "function_id": function_id,
                    "branch_pc": f"0x{pc:04X}",
                    "candidate_spec_items": item_candidates,
                })
                continue
        else:
            unresolved.append({
                "function_id": function_id,
                "branch_pc": f"0x{pc:04X}",
                "candidate_spec_items": [],
            })
            continue
        assignments[function_id][owner].add(pc)
        matching = evidence[(function_id, pc, owner)]
        audit_rows.append({
            "function_id": function_id,
            "branch_pc": f"0x{pc:04X}",
            "candidate_spec_items": item_candidates,
            "assigned_spec_item": owner,
            "matching_vector_count": len(matching),
            "measured_matching_vector_count": sum(
                vector.get("oracle_status") == "measured"
                and vector.get("branch_validation", {}).get("matches") is True
                for vector in matching
            ),
        })

    missing_index_rows = sorted({item for by_item in assignments.values() for item in by_item} - set(index_rows))
    if missing_index_rows:
        raise ValueError(f"recovered IDs lack an index row: {missing_index_rows}")

    scopes: dict[str, list[dict[str, Any]]] = {}
    for function_id, by_item in sorted(assignments.items()):
        scopes[function_id] = []
        for item_id, pcs in sorted(by_item.items()):
            row = index_rows[item_id]
            scopes[function_id].append({
                "item_id": item_id,
                "title": row["title"],
                "tier": row["tier"],
                "branch_pcs": [f"0x{pc:04X}" for pc in sorted(pcs)],
            })
    config = {"schema": "openj7-recovered-split-config/v1", "functions": scopes}
    report = {
        "schema": "openj7-spec-item-scope-recovery/v1",
        "target_functions": sorted(function_ids),
        "formal_scope_count_before": sum(len(value) for value in existing.values()),
        "unscoped_branch_pc_count": len(unscoped),
        "recovered_branch_pc_count": len(audit_rows),
        "unresolved_branch_pcs": unresolved,
        "items": {
            item_id: {
                "title": index_rows[item_id]["title"],
                "branch_pc_count": len(pcs),
                "branch_pcs": [f"0x{pc:04X}" for pc in sorted(pcs)],
            }
            for by_item in assignments.values()
            for item_id, pcs in by_item.items()
        },
        "assignments": audit_rows,
    }
    return config, report


def merge_split_configs(recovered: dict[str, Any], base: dict[str, Any]) -> dict[str, Any]:
    """Add recovered scopes to an existing split config without dropping regions."""
    merged = dict(base)
    merged_functions = {
        function_id: list(scopes)
        for function_id, scopes in base.get("functions", {}).items()
    }
    for function_id, scopes in recovered.get("functions", {}).items():
        existing = merged_functions.setdefault(function_id, [])
        existing_ids = {scope["item_id"] for scope in existing}
        duplicates = sorted(existing_ids & {scope["item_id"] for scope in scopes})
        if duplicates:
            raise ValueError(f"split config has duplicate item IDs: {duplicates}")
        merged_functions[function_id] = list(scopes) + existing
    merged["functions"] = merged_functions
    return merged


def _parse_preferred_owner(values: list[str]) -> dict[tuple[str, int], str]:
    result: dict[tuple[str, int], str] = {}
    for value in values:
        try:
            address, item = value.split("=", 1)
            pc = int(address, 0)
        except (ValueError, TypeError) as exc:
            raise ValueError(f"invalid preferred owner {value!r}; expected PC=SPEC-item") from exc
        result[("MOD00_FNDF24", pc)] = item
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", type=Path, default=Path("docs/spec/reset-and-startup/SPEC.md"))
    parser.add_argument("--vectors", type=Path, default=Path("docs/spec/reset-and-startup/vectors.json"))
    parser.add_argument("--cfg", type=Path, default=GENERATED / "cfg.json")
    parser.add_argument("--function-id", action="append", required=True)
    parser.add_argument("--prefer-owner", action="append", default=[], metavar="PC=SPEC-item")
    parser.add_argument("--base-config", type=Path, help="include existing scopes in the output")
    parser.add_argument("--out", type=Path, default=GENERATED / "recovered-reset-split-config.json")
    parser.add_argument("--report", type=Path, default=GENERATED / "recovered-reset-scope-audit.json")
    args = parser.parse_args()

    config, report = recover_scope_config(
        args.spec.read_text(encoding="utf-8"),
        read_json(args.vectors).get("vectors", []),
        read_json(args.cfg),
        set(args.function_id),
        _parse_preferred_owner(args.prefer_owner),
    )
    if args.base_config:
        base = read_json(args.base_config)
        config = merge_split_configs(config, base)
        partition = base.get("source_flow_partition")
        if partition:
            partition_path = (args.base_config.parent / partition).resolve()
            config["source_flow_partition"] = os.path.relpath(
                partition_path, args.out.parent.resolve()
            ).replace(os.sep, "/")
    if report["unresolved_branch_pcs"]:
        report["complete"] = False
        atomic_write(args.report, json.dumps(report, ensure_ascii=False, indent=2) + "\n")
        print(f"ERROR: unresolved={len(report['unresolved_branch_pcs'])} -> {args.report}")
        return 1
    report["complete"] = report["recovered_branch_pc_count"] == report["unscoped_branch_pc_count"]
    atomic_write(args.out, json.dumps(config, ensure_ascii=False, indent=2) + "\n")
    atomic_write(args.report, json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(
        f"OK: recovered={report['recovered_branch_pc_count']}/"
        f"{report['unscoped_branch_pc_count']} branch PCs; "
        f"items={len(report['items'])} -> {args.out}"
    )
    return 0 if report["complete"] else 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
