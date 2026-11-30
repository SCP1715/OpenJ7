#!/usr/bin/env python3
"""Готовит instruction-level сценарии для условных дуг выбранного CFG scope."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

from _common import GENERATED, atomic_write, read_disasm, read_json
from _scope import resolve_scope, scope_contains


def _as_int(value: str) -> int:
    return int(value, 0)


def _put_byte(writes: dict[int, int], address: int, value: int) -> None:
    writes[address] = value & 0xFF


def _put_bit(writes: dict[int, int], bit_address: int, value: int) -> None:
    if bit_address < 0x80:
        byte_address = 0x20 + (bit_address >> 3)
        bit = bit_address & 7
    else:
        byte_address = bit_address & 0xF8
        bit = bit_address & 7
    mask = 1 << bit
    current = writes.get(byte_address, 0)
    writes[byte_address] = (current | mask) if value else (current & ~mask)


def _seed(
    mnemonic: str,
    operands: str,
    taken: bool,
    register_bank: int = 0,
) -> tuple[dict[int, int], dict[str, int]]:
    """Возвращает начальные значения direct RAM и именованных SFR."""
    writes: dict[int, int] = {}
    sfr_writes: dict[str, int] = {}
    op = operands.replace(" ", "")
    if mnemonic in {"JZ", "JNZ"}:
        is_zero = (mnemonic == "JZ") == taken
        return writes, {"ACC": 0 if is_zero else 1}
    if mnemonic in {"JB", "JNB", "JBC"}:
        match = re.match(r"bit(0x[0-9A-Fa-f]+),", op)
        if match:
            bit = _as_int(match.group(1))
            bit_value = taken if mnemonic in {"JB", "JBC"} else not taken
            if 0xD0 <= bit <= 0xD7:
                psw = register_bank << 3
                if bit_value:
                    psw |= 1 << (bit & 7)
                else:
                    psw &= ~(1 << (bit & 7))
                return writes, {"PSW": psw}
            _put_bit(writes, bit, int(bit_value))
            return writes, sfr_writes
        acc_match = re.match(r"(?:ACC|A)\.([0-7]),", op, re.IGNORECASE)
        if acc_match:
            bit = int(acc_match.group(1))
            bit_value = taken if mnemonic in {"JB", "JBC"} else not taken
            return writes, {"ACC": (1 << bit) if bit_value else 0}
        raise ValueError(f"не удалось разобрать битовый операнд {mnemonic} {operands}")
    if mnemonic in {"JC", "JNC"}:
        carry = (mnemonic == "JC") == taken
        if register_bank:
            return writes, {"PSW": (register_bank << 3) | (int(carry) << 7)}
        _put_bit(writes, 0xD7, int(carry))
        return writes, sfr_writes
    if mnemonic == "DJNZ":
        match = re.match(r"(0x[0-9A-Fa-f]+),", op)
        if match:
            direct = _as_int(match.group(1))
        else:
            register = re.match(r"R([0-7]),", op)
            if register:
                direct = register_bank * 8 + int(register.group(1))
            elif re.match(r"B,", op, re.IGNORECASE):
                return writes, {"B": 2 if taken else 1}
            else:
                raise ValueError(f"не удалось разобрать DJNZ operand: {operands}")
        _put_byte(writes, direct, 2 if taken else 1)
        return writes, sfr_writes
    if mnemonic == "CJNE":
        parts = op.split(",")
        if len(parts) != 3:
            raise ValueError(f"неподдерживаемая форма CJNE: {operands}")
        left = parts[0].upper()
        compare = parts[1]
        if left == "A" and compare.startswith("#"):
            constant = _as_int(compare[1:])
            accumulator = ((constant + 1) & 0xFF) if taken else constant
            return writes, {"ACC": accumulator}
        if left == "A":
            direct = _as_int(compare)
            value = 0
            _put_byte(writes, direct, value)
            return writes, {"ACC": 1 if taken else value}
        register = re.fullmatch(r"R([0-7])", left)
        if register and compare.startswith("#"):
            constant = _as_int(compare[1:])
            value = ((constant + 1) & 0xFF) if taken else constant
            _put_byte(writes, register_bank * 8 + int(register.group(1)), value)
            return writes, sfr_writes
        indirect = re.fullmatch(r"@R([01])", left)
        if indirect and compare.startswith("#"):
            constant = _as_int(compare[1:])
            pointer_register = int(indirect.group(1))
            indirect_address = 0x60
            value = ((constant + 1) & 0xFF) if taken else constant
            _put_byte(
                writes, register_bank * 8 + pointer_register, indirect_address
            )
            _put_byte(writes, indirect_address, value)
            return writes, sfr_writes
        raise ValueError(f"неподдерживаемая форма CJNE: {operands}")
    raise ValueError(f"неподдерживаемая условная инструкция: {mnemonic} {operands}")


def generate(
    cfg: dict[str, Any],
    disasm: list[dict[str, Any]],
    scopes: dict[str, Any],
    function_id: str,
    item_id: str,
    include_fallthrough: bool,
    source_flow_partition: dict[str, Any] | None = None,
) -> tuple[dict[str, Any], list[str]]:
    functions = {item["id"]: item for item in cfg.get("functions", [])}
    function = functions.get(function_id)
    if function is None:
        raise ValueError(f"CFG function not found: {function_id}")
    scope = next(
        (
            row
            for row in scopes.get("functions", {}).get(function_id, [])
            if row.get("item_id") == item_id
        ),
        None,
    )
    if scope is None:
        raise ValueError(f"scope not found: {function_id}/{item_id}")
    ranges, points = resolve_scope(scope, source_flow_partition)
    if not ranges and not points:
        raise ValueError(f"scope {item_id} has an empty or invalid address range")
    instructions = {row["address"]: row for row in disasm}
    scenarios: list[dict[str, Any]] = []
    unsupported: list[str] = []

    for block in sorted(function.get("blocks", []), key=lambda row: int(row["start"], 16)):
        branches = [edge for edge in block.get("successors", []) if edge.get("kind") == "branch"]
        if not branches:
            continue
        address = int(block["instructions"][-1], 16)
        if not scope_contains(address, ranges, points):
            continue
        excluded_branch_pcs = {
            _as_int(value) for value in scope.get("excluded_branch_pcs", [])
        }
        if address in excluded_branch_pcs:
            continue
        instruction = instructions.get(address)
        if instruction is None:
            raise ValueError(f"нет дизассемблирования для 0x{address:04X}")
        mnemonic = instruction["mnemonic"].upper()
        operands = instruction["operands"]
        fallthrough = [edge["to"] for edge in block.get("successors", []) if edge.get("kind") == "fallthrough"]
        if len(branches) != 1 or len(fallthrough) != 1:
            unsupported.append(f"{block['id']}: нет единственной branch/fallthrough дуги")
            continue
        outcomes = [(True, branches[0]["to"])]
        if include_fallthrough:
            outcomes.append((False, fallthrough[0]))
        register_bank = int(scope.get("register_bank", 0))
        if not 0 <= register_bank <= 3:
            raise ValueError(
                f"register_bank вне диапазона 0..3 для {function_id}/{item_id}"
            )
        single_step_branches = scope.get("single_step_branches", False)
        if not isinstance(single_step_branches, bool):
            raise ValueError(
                f"single_step_branches должен быть bool для {function_id}/{item_id}"
            )
        for taken, successor in outcomes:
            single_step = single_step_branches or (
                taken and int(successor, 16) == address
            )
            try:
                writes, sfr_writes = _seed(
                    mnemonic, operands, taken, register_bank
                )
            except ValueError as exc:
                unsupported.append(f"{block['id']}: {exc}")
                continue
            set_ram = [
                {"space": "D", "address": f"0x{direct:02X}", "bytes": [value]}
                for direct, value in sorted(writes.items())
            ]
            if register_bank:
                sfr_writes.setdefault("PSW", register_bank << 3)
            set_sfr = [
                {"name": name, "value": f"0x{value:02X}"}
                for name, value in sorted(sfr_writes.items())
            ]
            snapshot_sfr = sorted(sfr_writes)
            if single_step:
                override = scope.get("single_step_preconditions", {}).get(f"0x{address:04X}")
                if override:
                    set_ram = override.get("set_ram", set_ram)
                    set_sfr = override.get("set_sfr", set_sfr)
                    snapshot_sfr = override.get("snapshot_sfr", [])
            suffix = "TAKEN" if taken else "FALLTHROUGH"
            label = f"{block['id']}->{successor}"
            snapshot_ram = [
                {"space": "D", "start": f"0x{direct:02X}", "length": 1}
                for direct in sorted(writes)
            ]
            scenarios.append({
                "id": f"CFG-{function_id}-{block['id']}-{suffix}",
                "function_id": function_id,
                "spec_item": item_id,
                "branch": label,
                "start": "reset",
                "start_pc": f"0x{address:04X}",
                    "single_step": 1 if single_step else 0,
                "set_ram": set_ram,
                "set_sfr": set_sfr,
                    "breakpoints": [] if single_step else [f"0x{int(successor, 16):04X}"],
                "snapshot": {
                    "pc": True,
                    "cycle": True,
                    "sfr": sorted({"ACC", "PSW", *snapshot_sfr}),
                    "ram": snapshot_ram,
                },
                "stimulus": {
                    "profile": "isolated conditional-instruction probe",
                    "instruction_pc": f"0x{address:04X}",
                    "instruction": f"{mnemonic} {operands}",
                    "selected_outcome": suffix.lower(),
                    "branch_successor": branches[0]["to"],
                    "fallthrough_successor": fallthrough[0],
                    "debugger_seed": {"direct_bytes": set_ram, "sfr": set_sfr},
                    "interpretation": (
                        "single-steps exactly one conditional instruction, avoiding an unbounded run if the seeded edge is not taken"
                        if single_step_branches else
                        "single-steps one self-loop instruction to distinguish it from the initial PC stop"
                        if single_step else
                        "checks one reference-BIN instruction edge; it is not a natural system-path test"
                    ),
                },
            })

    if not scenarios:
        raise ValueError(f"scope {function_id}/{item_id} contains no supported conditional branches")
    return {"schema": "openj7-branch-probe-scenarios/v1", "scenarios": scenarios}, unsupported


def generate_many(
    cfg: dict[str, Any],
    disasm: list[dict[str, Any]],
    scopes: dict[str, Any],
    function_id: str,
    item_ids: list[str],
    include_fallthrough: bool,
    source_flow_partition: dict[str, Any] | None = None,
) -> tuple[dict[str, Any], list[str]]:
    """Combine several disjoint SPEC scopes without losing per-item IDs."""
    scenarios: list[dict[str, Any]] = []
    unsupported: list[str] = []
    for item_id in item_ids:
        result, item_unsupported = generate(
            cfg, disasm, scopes, function_id, item_id, include_fallthrough,
            source_flow_partition,
        )
        scenarios.extend(result["scenarios"])
        unsupported.extend(f"{item_id}: {row}" for row in item_unsupported)
    ids = [row["id"] for row in scenarios]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate scenario IDs across requested SPEC scopes")
    return {"schema": "openj7-branch-probe-scenarios/v1", "scenarios": scenarios}, unsupported


def generate_many_functions(
    cfg: dict[str, Any],
    disasm: list[dict[str, Any]],
    scopes: dict[str, Any],
    function_ids: list[str],
    item_ids: list[str],
    include_fallthrough: bool,
    source_flow_partition: dict[str, Any] | None = None,
) -> tuple[dict[str, Any], list[str]]:
    """Объединяет ветви одного контракта из нескольких CFG-функций."""
    scenarios: list[dict[str, Any]] = []
    unsupported: list[str] = []
    for function_id in function_ids:
        result, function_unsupported = generate_many(
            cfg, disasm, scopes, function_id, item_ids, include_fallthrough,
            source_flow_partition,
        )
        scenarios.extend(result["scenarios"])
        unsupported.extend(
            f"{function_id}: {row}" for row in function_unsupported
        )
    ids = [row["id"] for row in scenarios]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate scenario IDs across requested CFG functions")
    return {"schema": "openj7-branch-probe-scenarios/v1", "scenarios": scenarios}, unsupported


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--function-id", required=True, action="append",
        help="CFG function; repeat for one SPEC item spanning helper functions",
    )
    parser.add_argument(
        "--item-id", required=True, action="append",
        help="SPEC item to probe; repeat the option to combine several scopes",
    )
    parser.add_argument("--cfg", type=Path, default=GENERATED / "cfg.json")
    parser.add_argument("--disasm", type=Path, default=GENERATED / "disasm.lst")
    parser.add_argument("--scopes", type=Path, default=Path(__file__).with_name("top-level-scopes.json"))
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--include-fallthrough", action="store_true")
    parser.add_argument(
        "--only-single-step", action="store_true",
        help="emit only taken self-loop probes executed with one Tstep",
    )
    args = parser.parse_args()
    cfg = read_json(args.cfg)
    disasm = read_disasm(args.disasm)
    scopes = read_json(args.scopes)
    source_flow_partition = None
    if scopes.get("source_flow_partition"):
        source_path = (args.scopes.parent / scopes["source_flow_partition"]).resolve()
        source_flow_partition = read_json(source_path)
    if len(args.function_id) == 1:
        result, unsupported = generate_many(
            cfg, disasm, scopes, args.function_id[0], args.item_id,
            args.include_fallthrough, source_flow_partition,
        )
    else:
        result, unsupported = generate_many_functions(
            cfg, disasm, scopes, args.function_id, args.item_id,
            args.include_fallthrough, source_flow_partition,
        )
    if args.only_single_step:
        result["scenarios"] = [
            row for row in result["scenarios"] if row.get("single_step", 0)
        ]
        if not result["scenarios"]:
            raise ValueError("requested scopes contain no single-step self-loop probes")
    atomic_write(args.out, json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(f"OK: {len(result['scenarios'])} scenarios -> {args.out}; unsupported={len(unsupported)}")
    for row in unsupported:
        print(f"UNSUPPORTED: {row}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
