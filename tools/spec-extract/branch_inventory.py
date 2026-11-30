#!/usr/bin/env python3
"""Строит машинный перечень условных дуг одной функции CFG."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

from _common import GENERATED, atomic_write, read_disasm, read_json


def render(cfg: dict[str, Any], disasm: list[dict[str, Any]], function_id: str) -> str:
    functions = {item["id"]: item for item in cfg.get("functions", [])}
    if function_id not in functions:
        raise ValueError(f"CFG function not found: {function_id}")

    function = functions[function_id]
    instructions = {item["address"]: item for item in disasm}
    lines = [
        f"# Условные дуги `{function_id}`",
        "",
        "> Автоматический структурный индекс из CFG и дизассемблирования. Он не подтверждает семантику, достижимость условия или прохождение сценария.",
        "",
        f"Вход CFG: `{function.get('entry', 'unknown')}`. Основных блоков: {len(function.get('blocks', []))}.",
        "",
        "| Блок | Инструкция решения | Условие | Дуга перехода | Дуга продолжения |",
        "|---|---|---|---|---|",
    ]
    count = 0
    for block in sorted(function.get("blocks", []), key=lambda item: int(item["start"], 16)):
        successors = block.get("successors", [])
        branch_edges = [edge for edge in successors if edge.get("kind") == "branch"]
        if not branch_edges:
            continue

        instruction_address = int(block["instructions"][-1], 16)
        instruction = instructions.get(instruction_address)
        if instruction is None:
            raise ValueError(f"Missing disassembly row at 0x{instruction_address:04X}")
        fallthrough = [edge["to"] for edge in successors if edge.get("kind") == "fallthrough"]
        mnemonic = instruction.get("mnemonic", "?")
        operands = instruction.get("operands", "")
        condition = f"`{mnemonic} {operands}`".strip()
        target = ", ".join(f"`{edge['to']}`" for edge in branch_edges)
        continuation = ", ".join(f"`{item}`" for item in fallthrough) or "—"
        lines.append(
            f"| `{block['id']}` | `0x{instruction_address:04X}` | {condition} | {target} | {continuation} |"
        )
        count += len(branch_edges)

    lines.extend(["", f"Число явных условных дуг перехода: **{count}**.", ""])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("function_id", help="ID функции из cfg.json")
    parser.add_argument("--cfg", type=Path, default=GENERATED / "cfg.json")
    parser.add_argument("--disasm", type=Path, default=GENERATED / "disasm.lst")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()

    result = render(read_json(args.cfg), read_disasm(args.disasm), args.function_id)
    output = args.out or GENERATED / f"branch-inventory-{args.function_id}.md"
    atomic_write(output, result)
    print(f"OK: {args.function_id} branch inventory -> {output}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
