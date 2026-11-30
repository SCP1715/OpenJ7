#!/usr/bin/env python3
"""Строит оценку максимального кандидата глубины стека в прямом CFG."""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

from _common import GENERATED, instruction_map, read_disasm, read_json, sha256, write_json


# Группы следуют за таблицами приоритетов C509-L и профилем IP1/IP0 из MOD02.
_C509_PRIORITY_LEVEL_ROOTS = {
    0: ("external-0", "timer-0", "external-2", "adc", "serial-1"),
    1: ("serial-0", "compare-set", "external-5"),
    2: ("timer-1", "compare-timer-0", "external-4", "compare-timer-1"),
    3: (
        "external-1",
        "compare-0-7",
        "external-3",
        "capture-10-17",
        "timer-2",
        "compare-clear",
        "external-6",
    ),
}


def _address(value: str | int) -> int:
    return int(value, 16) if isinstance(value, str) else value


def _disasm_metadata(path: Path) -> dict[str, Any]:
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if line.startswith("# {"):
            return json.loads(line[2:])
    raise ValueError(f"В {path} отсутствует JSON-метадата дизассемблирования")


def analyze(cfg: dict[str, Any], rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Оценивает глубину только по известным прямым путям и вызовам."""
    instructions = instruction_map(rows)
    functions = {row["id"]: row for row in cfg["functions"]}
    entry_to_id = {_address(row["entry"]): row["id"] for row in cfg["functions"]}
    profiles: dict[str, dict[str, Any]] = {}
    active: set[str] = set()

    def profile(function_id: str) -> dict[str, Any]:
        if function_id in profiles:
            return profiles[function_id]
        function = functions[function_id]
        if function_id in active:
            return {
                "direct_cfg_peak_candidate_bytes": 0,
                "peak_at": None,
                "call_chain": [function_id],
                "call_edges": [],
                "recursive": True,
                "unbounded_stack_cycle": True,
                "incomplete": True,
                "notes": ["Обнаружен рекурсивный прямой вызов; глубина не ограничена анализом."],
            }
        active.add(function_id)

        blocks = function["blocks"]
        block_by_address: dict[int, str] = {}
        block_by_id: dict[str, dict[str, Any]] = {}
        for block in blocks:
            block_by_id[block["id"]] = block
            for address in block["instructions"]:
                block_by_address[_address(address)] = block["id"]

        summaries: dict[str, dict[str, Any]] = {}
        successors: dict[str, list[str]] = defaultdict(list)
        unresolved_successors: list[dict[str, str]] = []
        direct_cycle = False
        recursive = False
        child_incomplete = False
        child_unbounded = False
        unresolved_calls: list[dict[str, Any]] = []
        unresolved_tail_calls: list[dict[str, Any]] = []
        unresolved_instructions: list[dict[str, str]] = []
        for block_id, block in block_by_id.items():
            depth = 0
            local_peak = 0
            local_peak_at: str | None = None
            calls: list[dict[str, Any]] = []
            tail_calls: list[dict[str, Any]] = []
            for address_text in block["instructions"]:
                pc = _address(address_text)
                row = instructions.get(pc)
                if row is None:
                    unresolved_instructions.append({
                        "block": block_id,
                        "address": f"0x{pc:04X}",
                    })
                    continue
                mnemonic = row["mnemonic"].upper()
                if mnemonic == "PUSH":
                    depth += 1
                    if depth > local_peak:
                        local_peak, local_peak_at = depth, f"0x{pc:04X}"
                elif mnemonic == "POP":
                    depth -= 1
                elif row["flow"] == "call":
                    targets = row["targets"]
                    for target in targets:
                        calls.append({"pc": f"0x{pc:04X}", "target": target, "depth": depth})
                elif row["flow"] == "jump":
                    for edge in block["successors"]:
                        if edge["kind"] == "tail-call" and _address(edge["to"]) in row["targets"]:
                            tail_calls.append({"pc": f"0x{pc:04X}", "target": _address(edge["to"]), "depth": depth})
            summaries[block_id] = {
                "delta": depth,
                "peak": local_peak,
                "peak_at": local_peak_at,
                "calls": calls,
                "tail_calls": tail_calls,
            }
            for edge in block["successors"]:
                kind = edge["kind"]
                target_pc = _address(edge["to"])
                if kind in ("call", "tail-call"):
                    if kind == "tail-call" and target_pc not in entry_to_id:
                        unresolved_tail_calls.append({
                            "from": block_id,
                            "to": edge["to"],
                            "kind": kind,
                        })
                    continue
                target_block = block_by_address.get(target_pc)
                if target_block is None:
                    unresolved_successors.append({"from": block_id, "to": edge["to"], "kind": kind})
                elif target_block not in successors[block_id]:
                    successors[block_id].append(target_block)

        entry_block = block_by_address.get(_address(function["entry"]))
        distances: dict[str, int] = {block_id: -10**9 for block_id in block_by_id}
        if entry_block is not None:
            distances[entry_block] = 0
        else:
            unresolved_successors.append({"from": function_id, "to": function["entry"], "kind": "missing-entry-block"})

        best_peak = 0
        best_pc: str | None = None
        best_chain = [function_id]
        best_edges: list[dict[str, Any]] = []
        for _ in range(max(1, len(block_by_id) - 1)):
            changed = False
            for block_id, base_depth in distances.items():
                if base_depth < -10**8:
                    continue
                summary = summaries[block_id]
                candidate = base_depth + summary["peak"]
                if candidate > best_peak:
                    best_peak = candidate
                    best_pc = summary["peak_at"]
                    best_chain = [function_id]
                    best_edges = []
                for call in summary["calls"]:
                    target_id = entry_to_id.get(call["target"])
                    if target_id is None:
                        unresolved_calls.append(call)
                        candidate = base_depth + call["depth"] + 2
                        if candidate > best_peak:
                            best_peak, best_pc = candidate, call["pc"]
                            best_chain = [function_id, f"unresolved:{call['target']:04X}"]
                            best_edges = [{
                                "caller": function_id,
                                "call_site": call["pc"],
                                "target": f"0x{call['target']:04X}",
                                "kind": "call",
                                "return_frame_bytes": 2,
                            }]
                        continue
                    child = profile(target_id)
                    recursive = recursive or child["recursive"]
                    child_incomplete = child_incomplete or child["incomplete"]
                    child_unbounded = child_unbounded or child["unbounded_stack_cycle"]
                    candidate = base_depth + call["depth"] + 2 + child["direct_cfg_peak_candidate_bytes"]
                    if candidate > best_peak:
                        best_peak = candidate
                        best_pc = child["peak_at"] or call["pc"]
                        best_chain = [function_id, *child["call_chain"]]
                        best_edges = [{
                            "caller": function_id,
                            "call_site": call["pc"],
                            "target": f"0x{call['target']:04X}",
                            "kind": "call",
                            "return_frame_bytes": 2,
                        }, *child["call_edges"]]
                for tail in summary["tail_calls"]:
                    target_id = entry_to_id.get(tail["target"])
                    if target_id is None:
                        continue
                    child = profile(target_id)
                    recursive = recursive or child["recursive"]
                    child_incomplete = child_incomplete or child["incomplete"]
                    child_unbounded = child_unbounded or child["unbounded_stack_cycle"]
                    candidate = base_depth + tail["depth"] + child["direct_cfg_peak_candidate_bytes"]
                    if candidate > best_peak:
                        best_peak = candidate
                        best_pc = child["peak_at"] or tail["pc"]
                        best_chain = [function_id, *child["call_chain"]]
                        best_edges = [{
                            "caller": function_id,
                            "call_site": tail["pc"],
                            "target": f"0x{tail['target']:04X}",
                            "kind": "tail-call",
                            "return_frame_bytes": 0,
                        }, *child["call_edges"]]
                for target_block in successors[block_id]:
                    candidate_depth = base_depth + summary["delta"]
                    if candidate_depth > distances[target_block]:
                        distances[target_block] = candidate_depth
                        changed = True
            if not changed:
                break
        # Ещё одно улучшение после |V|-1 проходов означает положительный цикл.
        if len(block_by_id) > 0:
            direct_cycle = any(
                base_depth > -10**8
                and base_depth + summaries[block_id]["delta"] > distances[target]
                for block_id, base_depth in distances.items()
                for target in successors[block_id]
            )

        notes: list[str] = []
        incomplete = (
            bool(function.get("computed_control_flow"))
            or bool(unresolved_successors)
            or bool(unresolved_calls)
            or bool(unresolved_tail_calls)
            or bool(unresolved_instructions)
            or child_incomplete
            or recursive
        )
        if function.get("computed_control_flow"):
            notes.append("Есть вычисляемый переход, не включённый в прямой CFG.")
        if unresolved_successors:
            notes.append("Есть выходы CFG без внутреннего адресного владельца.")
        if unresolved_calls:
            notes.append("Есть прямые вызовы без анализируемой функции-цели.")
        if unresolved_tail_calls:
            notes.append("Есть хвостовые переходы без анализируемой функции-цели.")
        if unresolved_instructions:
            notes.append("В CFG есть адреса без соответствующей декодированной инструкции.")
        if child_incomplete:
            notes.append("В одной из вложенных функций остаются неизвестные пути.")
        if recursive:
            notes.append("В цепочке найден рекурсивный прямой вызов; конечная глубина не выведена.")
        if direct_cycle:
            notes.append("Найден достижимый цикл с положительным чистым изменением SP.")
        result = {
            "direct_cfg_peak_candidate_bytes": best_peak,
            "peak_at": best_pc,
            "call_chain": best_chain,
            "call_edges": best_edges,
            "unresolved_tail_calls": unresolved_tail_calls,
            "unresolved_instructions": unresolved_instructions,
            "recursive": recursive,
            "unbounded_stack_cycle": direct_cycle or child_unbounded or recursive,
            "incomplete": incomplete,
            "notes": notes,
        }
        active.remove(function_id)
        profiles[function_id] = result
        return result

    for function_id in functions:
        profile(function_id)

    roots = []
    for root in cfg["vector_roots"]:
        entry = _address(root["entry"])
        function_id = entry_to_id.get(entry)
        if function_id is None:
            continue
        row = profiles[function_id]
        frame_bytes = 0 if root["name"] == "reset" else 2
        roots.append({
            "name": root["name"],
            "entry": root["entry"],
            "function": function_id,
            "vector_frame_bytes": frame_bytes,
            "direct_cfg_peak_candidate_bytes": row["direct_cfg_peak_candidate_bytes"] + frame_bytes,
            "peak_at": row["peak_at"],
            "call_chain": row["call_chain"],
            "call_edges": row["call_edges"],
            "incomplete": row["incomplete"],
            "unbounded_stack_cycle": row["unbounded_stack_cycle"],
        })

    stack_pointer_writes = [
        {
            "pc": f"0x{row['address']:04X}",
            "operands": row["operands"],
        }
        for row in rows
        if any(
            access.get("address") == 0x81
            and "W" in access.get("mode", "")
            and access.get("kind") == "byte"
            for access in row["direct_access"]
        )
    ]

    reset_root = next(
        (row for row in cfg["vector_roots"] if row["name"] == "reset"),
        None,
    )
    reset_function_id = (
        entry_to_id.get(_address(reset_root["entry"])) if reset_root is not None else None
    )
    reset_function = functions.get(reset_function_id) if reset_function_id is not None else None
    reset_instruction_addresses = {
        _address(address)
        for block in (reset_function or {}).get("blocks", [])
        for address in block["instructions"]
    }
    literal_sp_write_addresses = {
        _address(row["pc"])
        for row in stack_pointer_writes
        if row.get("operands", "").replace(" ", "").upper() == "0X81,#0XC3"
    }
    reset_root_has_literal_sp_write = bool(
        reset_instruction_addresses & literal_sp_write_addresses
    )
    stack_pointer_writes_are_literal_c3 = bool(stack_pointer_writes) and all(
        row.get("operands", "").replace(" ", "").upper() == "0X81,#0XC3"
        for row in stack_pointer_writes
    )
    stack_pointer_profile_complete = (
        stack_pointer_writes_are_literal_c3 and reset_root_has_literal_sp_write
    )
    priority_nesting = _priority_nesting_candidate(
        roots,
        stack_pointer_profile_supported=stack_pointer_profile_complete,
    )

    return {
        "schema": "openj7-stack-audit/v2",
        "method": "Longest known stack-growth path over direct CFG blocks; LCALL/ACALL contributes two bytes plus the callee's known peak; tail-call contributes no new return frame.",
        "interpretation": "Maximum candidate among modeled direct-CFG paths. Branch feasibility and source-to-image identity are not proven; this is not a measured runtime maximum or target safety certificate.",
        "instruction_count": len(rows),
        "function_count": len(functions),
        "stack_pointer_write_sites": stack_pointer_writes,
        "stack_pointer_writes_are_literal_c3": stack_pointer_writes_are_literal_c3,
        "reset_root_has_literal_sp_write": reset_root_has_literal_sp_write,
        "stack_pointer_profile_complete": stack_pointer_profile_complete,
        "recursive_functions": [
            function_id for function_id, row in profiles.items() if row["recursive"]
        ],
        "roots": roots,
        "priority_nesting_candidate": priority_nesting,
        "functions": [
            {"id": function_id, "entry": functions[function_id]["entry"], **profiles[function_id]}
            for function_id in sorted(functions, key=lambda key: _address(functions[key]["entry"]))
        ],
        "limits": [
            "The priority sum assumes one active ISR per configured level and combines independent maxima; exact EAL windows, live data aliases and source-to-image identity are not composed.",
            "The priority candidate fails closed for missing decoded instructions, unresolved call/tail-call targets, computed control flow, recursion, positive-SP cycles, or an unsupported SP-write profile.",
            "SP writes are inventoried; only the pinned image's literal SP=0xC3 writes are classified, not generalized as arbitrary stack resets.",
            "The input CFG is inferred from the pinned disassembly and is not a proof of source-to-image identity.",
            "A profile marked complete covers only its decoded direct CFG; it is not proof of natural runtime reachability.",
        ],
    }


def _priority_nesting_candidate(
    roots: list[dict[str, Any]], *, stack_pointer_profile_supported: bool
) -> dict[str, Any]:
    """Builds a conservative sum of one ISR root maximum per C509 priority level."""
    roots_by_name = {root["name"]: root for root in roots}
    expected = {name for names in _C509_PRIORITY_LEVEL_ROOTS.values() for name in names}
    missing = sorted(expected - roots_by_name.keys())
    unmapped = sorted(roots_by_name.keys() - expected - {"reset"})
    incomplete = sorted(
        name
        for name in expected
        if name in roots_by_name
        and (
            roots_by_name[name]["incomplete"]
            or roots_by_name[name]["unbounded_stack_cycle"]
        )
    )
    reset = roots_by_name.get("reset")
    if reset is None or reset["incomplete"] or reset["unbounded_stack_cycle"]:
        incomplete.append("reset")

    levels: list[dict[str, Any]] = []
    for level, names in _C509_PRIORITY_LEVEL_ROOTS.items():
        candidates = [roots_by_name[name] for name in names if name in roots_by_name]
        selected = max(
            candidates,
            key=lambda root: root["direct_cfg_peak_candidate_bytes"],
            default=None,
        )
        levels.append({
            "level": level,
            "roots": list(names),
            "max_root": selected["name"] if selected else None,
            "max_stack_bytes_including_vector_frame": (
                selected["direct_cfg_peak_candidate_bytes"] if selected else None
            ),
        })

    roots_complete = not missing and not unmapped and not incomplete and all(
        level["max_stack_bytes_including_vector_frame"] is not None
        for level in levels
    )
    complete = roots_complete and stack_pointer_profile_supported
    reset_bytes = (
        reset["direct_cfg_peak_candidate_bytes"]
        if reset is not None and not reset["incomplete"] and not reset["unbounded_stack_cycle"]
        else None
    )
    level_bytes = [
        level["max_stack_bytes_including_vector_frame"] for level in levels
    ]
    candidate = reset_bytes + sum(level_bytes) if complete and reset_bytes is not None else None
    capacity = 0xFF - 0xC3
    return {
        "profile": {"IP1": "0x2C", "IP0": "0x34"},
        "reset_root_max_bytes": reset_bytes,
        "levels": levels,
        "conservative_sum_candidate_bytes": candidate,
        "stack_window_from_SP_0xC3_bytes": capacity,
        "candidate_headroom_bytes": capacity - candidate if candidate is not None else None,
        "missing_roots": missing,
        "unmapped_roots": unmapped,
        "incomplete_roots": sorted(set(incomplete)),
        "stack_pointer_profile_supported": stack_pointer_profile_supported,
        "complete": complete,
        "note": "Сумма максимальных CFG-глубин по уровням; она допускает несовместимые ветви/EAL-окна. Полнота требует полного набора CFG-корней и только учтённых записей SP=0xC3; это кандидат модели для данного образа, не измеренный runtime high-water и не гарантия безопасности исходников/платы.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cfg", type=Path, default=GENERATED / "cfg.json")
    parser.add_argument("--disasm", type=Path, default=GENERATED / "disasm.lst")
    parser.add_argument("--out", type=Path, default=GENERATED / "stack-audit.json")
    args = parser.parse_args()
    cfg = read_json(args.cfg)
    rows = read_disasm(args.disasm)
    disasm_metadata = _disasm_metadata(args.disasm)
    result = analyze(cfg, rows)
    result["cfg_sha256"] = sha256(args.cfg)
    result["disasm_sha256"] = sha256(args.disasm)
    result["binary_sha256"] = disasm_metadata.get("binary_sha256")
    result["binary_size"] = disasm_metadata.get("binary_size")
    write_json(args.out, result)
    reset = next((row for row in result["roots"] if row["name"] == "reset"), None)
    if reset is None:
        raise ValueError("CFG не содержит reset-root")
    print(
        f"OK: {result['function_count']} functions; "
        f"reset direct-CFG candidate {reset['direct_cfg_peak_candidate_bytes']} B -> {args.out}"
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
