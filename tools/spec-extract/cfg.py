#!/usr/bin/env python3
"""Строит блоки, функции и межпроцедурный граф из disasm.lst."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import defaultdict, deque
from pathlib import Path
from typing import Any

from _common import GENERATED, read_disasm, read_json, write_json
from mcs51 import C509_VECTOR_SLOTS


def build(rows: list[dict[str, Any]]) -> dict[str, Any]:
    by_pc = {row["address"]: row for row in rows}
    if not by_pc:
        raise ValueError("disasm.lst не содержит инструкций")
    calls = {target for row in rows if row["flow"] == "call" for target in row["targets"] if target in by_pc}
    vector_roots = {}
    for address, _name in C509_VECTOR_SLOTS:
        ins = by_pc.get(address)
        if not ins:
            continue
        vector_roots[address] = ins["targets"][0] if ins["flow"] in ("call", "jump") and ins["targets"] else address
    entries = set(calls) | set(vector_roots.values())
    entries &= set(by_pc)
    entry_order = sorted(entries)
    # Address-derived identifiers do not renumber when a new call target appears.
    entry_ids = {entry: f"MOD00_FN{entry:04X}" for entry in entry_order}
    function_records: list[dict[str, Any]] = []
    all_edges: set[tuple[int, int, str]] = set()
    instruction_owners: dict[int, list[str]] = defaultdict(list)

    for entry in entry_order:
        seen: set[int] = set()
        pending = deque([entry])
        local_calls: set[int] = set()
        local_tails: set[int] = set()
        while pending:
            pc = pending.popleft()
            if pc in seen or pc not in by_pc:
                continue
            if pc != entry and pc in entries:
                continue
            seen.add(pc)
            ins = by_pc[pc]
            next_pc = (pc + len(ins["bytes"])) & 0xFFFF
            flow = ins["flow"]
            if flow == "call":
                for target in ins["targets"]:
                    if target in by_pc:
                        local_calls.add(target)
                        all_edges.add((entry, target, "call"))
                if next_pc in by_pc:
                    pending.append(next_pc)
            elif flow == "conditional":
                pending.extend(target for target in ins["targets"] if target in by_pc)
                if next_pc in by_pc:
                    pending.append(next_pc)
            elif flow == "jump":
                target = ins["targets"][0] if ins["targets"] else None
                if target is not None and target in by_pc:
                    if target in entries and target != entry:
                        local_tails.add(target)
                        all_edges.add((entry, target, "tail"))
                    else:
                        pending.append(target)
            elif flow not in ("return", "indirect") and next_pc in by_pc:
                pending.append(next_pc)

        for pc in seen:
            instruction_owners[pc].append(entry_ids[entry])
        successors: dict[int, list[tuple[int, str]]] = {}
        for pc in seen:
            ins = by_pc[pc]
            next_pc = (pc + len(ins["bytes"])) & 0xFFFF
            flow = ins["flow"]
            result: list[tuple[int, str]] = []
            if flow == "conditional":
                result.extend((t, "branch") for t in ins["targets"] if t in seen)
                if next_pc in seen:
                    result.append((next_pc, "fallthrough"))
            elif flow == "call":
                if next_pc in seen:
                    result.append((next_pc, "fallthrough"))
                result.extend((t, "call") for t in ins["targets"] if t in by_pc)
            elif flow == "jump":
                result.extend((t, "jump") for t in ins["targets"] if t in seen)
                result.extend((t, "tail-call") for t in ins["targets"] if t in local_tails)
            elif flow not in ("return", "indirect") and next_pc in seen:
                result.append((next_pc, "fallthrough"))
            successors[pc] = result

        leaders = {entry}
        for pc, edges in successors.items():
            for dest, kind in edges:
                if kind != "fallthrough":
                    leaders.add(dest)
            next_pc = (pc + len(by_pc[pc]["bytes"])) & 0xFFFF
            if any(kind != "fallthrough" for _, kind in edges) and next_pc in seen:
                leaders.add(next_pc)
        leaders |= {pc for pc in seen if any(owner == entry for owner in [pc]) and pc == entry}
        block_starts = sorted(leaders & seen)
        blocks = []
        assigned: set[int] = set()
        for start in block_starts:
            if start in assigned:
                continue
            pcs = []
            pc = start
            while pc in seen and pc not in assigned:
                assigned.add(pc)
                pcs.append(pc)
                edges = successors.get(pc, [])
                if len(edges) != 1 or edges[0][1] != "fallthrough":
                    break
                nxt = edges[0][0]
                if nxt in leaders:
                    break
                pc = nxt
            last = by_pc[pcs[-1]]
            block_edges = [
                {"to": f"0x{dest:04X}", "kind": kind}
                for dest, kind in successors.get(pcs[-1], [])
            ]
            blocks.append({
                "id": f"BB_{start:04X}", "start": f"0x{start:04X}",
                "end_exclusive": f"0x{(pcs[-1] + len(last['bytes'])) & 0xFFFF:04X}",
                "instructions": [f"0x{x:04X}" for x in pcs], "successors": block_edges,
            })
        function_records.append({
            "id": entry_ids[entry], "entry": f"0x{entry:04X}",
            "tier": "A", "reachability_basis": "directly reachable from reset/vector call graph",
            "vector_roots": [f"0x{v:04X}" for v, target in vector_roots.items() if target == entry],
            "blocks": blocks,
            "calls": [f"0x{x:04X}" for x in sorted(local_calls)],
            "tail_calls": [f"0x{x:04X}" for x in sorted(local_tails)],
            "computed_control_flow": any(by_pc[pc]["flow"] == "indirect" for pc in seen),
            "instruction_count": len(seen),
        })

    # Объединённая блочная картина: лидер — любой вход, ветвление или возврат.
    call_edges = [
        {"from": entry_ids[src], "to": entry_ids[dst], "kind": kind}
        for src, dst, kind in sorted(all_edges)
        if src in entry_ids and dst in entry_ids
    ]
    return {
        "schema": "openj7-control-flow/v1",
        "architecture": "Infineon C509 / MCS-51 base ISA",
        "vector_roots": [
            {"slot": f"0x{slot:04X}", "name": name, "entry": f"0x{target:04X}"}
            for slot, name, target in _vector_names(rows)
        ],
        "function_count": len(function_records),
        "functions": function_records,
        "call_graph": {"nodes": [{"id": entry_ids[x], "entry": f"0x{x:04X}"} for x in entry_order], "edges": call_edges},
        "instruction_owner": {f"0x{pc:04X}": owners for pc, owners in sorted(instruction_owners.items())},
        "analysis_limits": [
            "Only direct control flow was followed; computed JMP @A+DPTR edges are unresolved.",
            "Function boundaries inferred from reset/vector slots and direct call targets.",
            "Tier A marks the static function reachability class, not behavioral review status.",
        ],
    }


def _vector_names(rows: list[dict[str, Any]]) -> list[tuple[int, str, int]]:
    by_pc = {r["address"]: r for r in rows}
    out=[]
    for slot,name in C509_VECTOR_SLOTS:
        ins=by_pc.get(slot)
        target=ins["targets"][0] if ins and ins["flow"] in ("call","jump") and ins["targets"] else slot
        out.append((slot,name,target))
    return out


def build_tier_a_manifest(model: dict[str, Any], cfg_sha256: str) -> dict[str, Any]:
    """Возвращает хеш-связанный список Tier-A функций из CFG."""
    functions = model.get("functions")
    if not isinstance(functions, list):
        raise ValueError("cfg.json: отсутствует список functions")
    ids = []
    for function in functions:
        if not isinstance(function, dict):
            raise ValueError("cfg.json: запись функции должна быть объектом")
        if function.get("tier") != "A":
            continue
        function_id = function.get("id")
        if not isinstance(function_id, str) or not function_id:
            raise ValueError("cfg.json: Tier-A функция без непустого id")
        ids.append(function_id)
    if len(ids) != len(set(ids)):
        raise ValueError("cfg.json: повторяется Tier-A function id")
    return {
        "schema": "openj7-tier-a-manifest/v1",
        "cfg_sha256": cfg_sha256.upper(),
        "function_count": len(ids),
        "function_ids": sorted(ids),
    }


def write_tier_a_manifest(cfg_path: Path, manifest_path: Path) -> dict[str, Any]:
    """Создаёт manifest и связывает его с точными байтами cfg.json."""
    try:
        cfg_bytes = cfg_path.read_bytes()
    except OSError as exc:
        raise ValueError(f"не удалось прочитать {cfg_path}: {exc}") from exc
    try:
        model = json.loads(cfg_bytes.decode("utf-8-sig"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"некорректный cfg JSON {cfg_path}: {exc}") from exc
    digest = hashlib.sha256(cfg_bytes).hexdigest().upper()
    manifest = build_tier_a_manifest(model, digest)
    write_json(manifest_path, manifest)
    return manifest


def main() -> int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--disasm",type=Path,default=GENERATED/"disasm.lst")
    parser.add_argument("--out",type=Path,default=GENERATED/"cfg.json")
    parser.add_argument("--tier-a-out",type=Path,help="путь manifest; по умолчанию соседний tier-a.json")
    args=parser.parse_args()
    model=build(read_disasm(args.disasm))
    write_json(args.out,model)
    manifest_path = args.tier_a_out or args.out.with_name("tier-a.json")
    manifest = write_tier_a_manifest(args.out, manifest_path)
    print(f"OK: {model['function_count']} inferred functions -> {args.out}")
    print(f"OK: {manifest['function_count']} Tier-A IDs -> {manifest_path}")
    return 0


if __name__=="__main__":
    try: raise SystemExit(main())
    except (OSError,ValueError,json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}",file=sys.stderr); raise SystemExit(2)
