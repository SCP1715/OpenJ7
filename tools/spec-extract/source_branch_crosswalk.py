#!/usr/bin/env python3
"""Связывает условные дуги BIN CFG с исходными строками ASEM listing."""

from __future__ import annotations

import argparse
from bisect import bisect_right
import json
import re
import sys
from pathlib import Path
from typing import Any

from _common import GENERATED, atomic_write, read_disasm, read_json
from source_xref import MNEMONICS, read_source_text
from source_image_audit import (
    DEFAULT_ASEM_ROOT,
    DEFAULT_SOURCE_ROOT,
    assemble_candidate,
    parse_listing_instructions,
    parse_listing_symbols,
)

SOURCE_LABEL_RE = re.compile(r"^\s*([A-Za-z_][A-Za-z0-9_.$]*):(?:\s*(.*))?$")


def normalize_statement(statement: str) -> str:
    return "".join(statement.lower().split())


def source_statement_index(source_root: Path) -> dict[tuple[str, str], list[dict[str, Any]]]:
    """Индексирует реальные ASM-строки по активной метке и тексту команды."""
    index: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for path in sorted(source_root.glob("*.asm")):
        text, _encoding = read_source_text(path)
        current_label = ""
        for line_number, raw_line in enumerate(text.splitlines(), 1):
            code = raw_line.split(";", 1)[0].strip()
            if not code:
                continue
            label_match = SOURCE_LABEL_RE.match(code)
            if label_match:
                current_label = label_match.group(1)
                code = label_match.group(2) or ""
            if not code:
                continue
            parts = code.split(None, 1)
            mnemonic = parts[0].lower()
            if mnemonic not in MNEMONICS:
                continue
            operands = parts[1] if len(parts) > 1 else ""
            statement = f"{mnemonic} {operands}".strip()
            key = (current_label.upper(), normalize_statement(statement))
            index.setdefault(key, []).append(
                {"file": path.name, "line": line_number, "statement": statement}
            )
    return index


def build_instruction_source_records(
    cfg: dict[str, Any], disasm: list[dict[str, Any]],
    listing_instructions: list[dict[str, Any]], symbols: list[dict[str, Any]],
    source_index: dict[tuple[str, str], list[dict[str, Any]]], function_id: str,
) -> list[dict[str, Any]]:
    """Сопоставляет инструкции CFG-функции с физическими строками ASM."""
    functions = {item["id"]: item for item in cfg.get("functions", [])}
    if function_id not in functions:
        raise ValueError(f"CFG function not found: {function_id}")

    bin_by_pc = {row["address"]: row for row in disasm}
    listing_by_pc: dict[int, dict[str, Any]] = {}
    for row in listing_instructions:
        existing = listing_by_pc.get(row["address"])
        if existing and existing["bytes"] != row["bytes"]:
            raise ValueError(f"conflicting ASEM instruction rows at 0x{row['address']:04X}")
        listing_by_pc[row["address"]] = row

    ordered_symbols = sorted(
        symbols, key=lambda row: (row["assembled_address"], row["listing_line"])
    )
    symbol_addresses = [symbol["assembled_address"] for symbol in ordered_symbols]
    addresses = sorted({
        int(address, 16)
        for block in functions[function_id].get("blocks", [])
        for address in block.get("instructions", [])
    })
    records = []
    for address in addresses:
        listing_row = listing_by_pc.get(address)
        bin_row = bin_by_pc.get(address)
        symbol_index = bisect_right(symbol_addresses, address) - 1
        symbol = ordered_symbols[symbol_index] if symbol_index >= 0 else None
        source_matches = []
        if listing_row and symbol:
            key = (
                symbol["label"].upper(),
                normalize_statement(listing_row["source_statement"]),
            )
            source_matches = source_index.get(key, [])
        records.append({
            "pc": f"0x{address:04X}",
            "source_statement": listing_row["source_statement"] if listing_row else None,
            "nearest_source_symbol": symbol["label"] if symbol else None,
            "byte_match": bool(
                listing_row and bin_row
                and listing_row["bytes"] == bytes(bin_row["bytes"])
            ),
            "source_file_matches": source_matches,
            "source_file_match_status": (
                "UNIQUE" if len(source_matches) == 1
                else "AMBIGUOUS" if source_matches else "NOT_FOUND"
            ),
        })
    return records


def build_crosswalk(
    cfg: dict[str, Any], disasm: list[dict[str, Any]],
    listing_instructions: list[dict[str, Any]], symbols: list[dict[str, Any]],
    source_index: dict[tuple[str, str], list[dict[str, Any]]], function_id: str,
) -> dict[str, Any]:
    functions = {item["id"]: item for item in cfg.get("functions", [])}
    if function_id not in functions:
        raise ValueError(f"CFG function not found: {function_id}")
    bin_instructions = {row["address"]: row for row in disasm}
    listing_by_pc: dict[int, dict[str, Any]] = {}
    for row in listing_instructions:
        existing = listing_by_pc.get(row["address"])
        if existing and existing["bytes"] != row["bytes"]:
            raise ValueError(f"conflicting ASEM instruction rows at 0x{row['address']:04X}")
        listing_by_pc[row["address"]] = row

    listing_pcs = sorted(listing_by_pc)

    ordered_symbols = sorted(symbols, key=lambda row: (row["assembled_address"], row["listing_line"]))
    records = []
    branch_edge_count = 0
    for block in sorted(functions[function_id].get("blocks", []), key=lambda row: int(row["start"], 16)):
        successors = block.get("successors", [])
        branch_edges = [edge for edge in successors if edge.get("kind") == "branch"]
        if not branch_edges:
            continue
        branch_edge_count += len(branch_edges)
        pc = int(block["instructions"][-1], 16)
        bin_row = bin_instructions.get(pc)
        asm_row = listing_by_pc.get(pc)
        nearby_symbols = [symbol for symbol in ordered_symbols if symbol["assembled_address"] <= pc]
        source_symbol = nearby_symbols[-1] if nearby_symbols else None
        source_bytes = asm_row["bytes"] if asm_row else None
        bin_bytes = bytes(bin_row["bytes"]) if bin_row else None
        previous = listing_by_pc.get(pc - 1)
        if previous is None:
            previous = next(
                (
                    listing_by_pc[previous_pc]
                    for previous_pc in reversed(listing_pcs)
                    if previous_pc < pc
                    and previous_pc + len(listing_by_pc[previous_pc]["bytes"]) == pc
                ),
                None,
            )
        source_matches = []
        if asm_row and source_symbol:
            source_key = (source_symbol["label"].upper(), normalize_statement(asm_row["source_statement"]))
            source_matches = source_index.get(source_key, [])
        records.append(
            {
                "block_id": block["id"],
                "pc": f"0x{pc:04X}",
                "mnemonic": bin_row["mnemonic"] if bin_row else None,
                "bin_operands": bin_row["operands"] if bin_row else None,
                "branch_targets": [edge["to"] for edge in branch_edges],
                "fallthrough_targets": [
                    edge["to"] for edge in successors if edge.get("kind") == "fallthrough"
                ],
                "source_listing_line": asm_row["listing_line"] if asm_row else None,
                "asem_source_line": asm_row["asem_source_line"] if asm_row else None,
                "source_expansion_index": asm_row["expansion_index"] if asm_row else None,
                "source_statement": asm_row["source_statement"] if asm_row else None,
                "previous_instruction": (
                    {
                        "pc": f"0x{previous['address']:04X}",
                        "bytes": previous["bytes"].hex(" ").upper(),
                        "source_statement": previous["source_statement"],
                    }
                    if previous else None
                ),
                "nearest_source_symbol": source_symbol["label"] if source_symbol else None,
                "nearest_source_symbol_pc": (
                    f"0x{source_symbol['assembled_address']:04X}" if source_symbol else None
                ),
                "bin_bytes": bin_bytes.hex(" ").upper() if bin_bytes is not None else None,
                "asem_bytes": source_bytes.hex(" ").upper() if source_bytes is not None else None,
                "byte_match": bin_bytes == source_bytes if bin_bytes is not None and source_bytes is not None else False,
                "source_file_matches": source_matches,
                "source_file_match_status": (
                    "UNIQUE" if len(source_matches) == 1 else "AMBIGUOUS" if source_matches else "NOT_FOUND"
                ),
            }
        )

    matched = sum(record["byte_match"] for record in records)
    missing = sum(record["source_statement"] is None for record in records)
    unique_source_lines = sum(record["source_file_match_status"] == "UNIQUE" for record in records)
    ambiguous_source_lines = sum(record["source_file_match_status"] == "AMBIGUOUS" for record in records)
    return {
        "schema": "openj7-source-branch-crosswalk/v1",
        "function_id": function_id,
        "branch_site_count": len(records),
        "branch_edge_count": branch_edge_count,
        "source_rows_found": len(records) - missing,
        "exact_instruction_byte_matches": matched,
        "instruction_byte_mismatches": len(records) - missing - matched,
        "unmapped_sites": missing,
        "unique_physical_source_lines": unique_source_lines,
        "ambiguous_physical_source_lines": ambiguous_source_lines,
        "records": records,
    }


def render_report(result: dict[str, Any]) -> str:
    instruction_records = result.get("instruction_source_records", [])
    instruction_statuses = {
        status: sum(
            record.get("source_file_match_status") == status
            for record in instruction_records
        )
        for status in ("UNIQUE", "AMBIGUOUS", "NOT_FOUND")
    }
    lines = [
        f"# Исходные строки для условных ветвей `{result['function_id']}`",
        "",
        "> Адреса взяты из ASEM listing и соединены с reference-BIN CFG по PC и байтам. Это индекс для исследования, не готовая семантическая спецификация.",
        "",
        f"Условных точек: {result['branch_site_count']}; дуг перехода: {result['branch_edge_count']}; строки ASEM найдены для {result['source_rows_found']}; побайтно совпали {result['exact_instruction_byte_matches']}; несовпадений {result['instruction_byte_mismatches']}; не сопоставлено {result['unmapped_sites']}. Точные физические строки ASM найдены для {result['unique_physical_source_lines']} точек, неоднозначны для {result['ambiguous_physical_source_lines']}, не имеют буквального совпадения для {result['branch_site_count'] - result['unique_physical_source_lines'] - result['ambiguous_physical_source_lines']}.",
        "ASEM source-line index — номер строки в листинге после раскрытия include/macro, не физический номер строки в ASM-файле. Метка рядом с адресом нужна только для навигации и сама по себе не задаёт подсистему или режим.",
        "Десять строк с `jnz ??NNNN` используют локальные метки, созданные ASEM при раскрытии RAM-capture macro. Предшествующая команда `xrl A,#CAPTURE_*_MODE` сохраняется в таблице для привязки ветви к режиму.",
        "",
    ]
    lines.insert(
        5,
        f"Карта всех инструкций CFG-функции: {len(instruction_records)}; "
        f"уникальное source-line соответствие: {instruction_statuses['UNIQUE']}; "
        f"неоднозначное: {instruction_statuses['AMBIGUOUS']}; "
        f"буквальное соответствие не найдено: {instruction_statuses['NOT_FOUND']}.",
    )
    current_page = None
    for row in result["records"]:
        page = int(row["pc"], 16) >> 12
        if page != current_page:
            current_page = page
            lines.extend(
                [f"## Область `0x{page:X}000..0x{page:X}FFF`", "", "| PC / CFG block | Условие из BIN | Предыдущая ASM-команда | Дуги | Listing row | ASEM line idx | Source location / symbol | Bytes |", "|---|---|---|---|---:|---:|---|---|"]
            )
        targets = ", ".join(row["branch_targets"])
        fallthrough = ", ".join(row["fallthrough_targets"]) or "—"
        condition = f"{row['mnemonic']} {row['bin_operands']}" if row["mnemonic"] else "—"
        source = row["source_statement"] or "UNMAPPED"
        label = row["nearest_source_symbol"] or "—"
        asm_bytes = row["asem_bytes"] or "—"
        source_line = str(row["asem_source_line"] or "—")
        if row["source_expansion_index"] is not None:
            source_line += f"+{row['source_expansion_index']}"
        source_file_match = row["source_file_matches"]
        physical_source = (
            f"{source_file_match[0]['file']}:{source_file_match[0]['line']}"
            if len(source_file_match) == 1 else "ambiguous" if source_file_match else "—"
        )
        previous = row["previous_instruction"]
        previous_text = (
            f"`{previous['pc']}` `{previous['source_statement']}` [{previous['bytes']}]"
            if previous else "—"
        )
        lines.append(
            f"| `{row['pc']}` / `{row['block_id']}` | `{condition}` | {previous_text} | branch `{targets}`; next `{fallthrough}` | {row['source_listing_line'] or '—'} | {source_line} | `{physical_source}` via `{label}` | `{asm_bytes}` / {'match' if row['byte_match'] else 'NO MATCH'} |"
        )
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("function_id", nargs="?", default="MOD00_FNDF24")
    parser.add_argument("--cfg", type=Path, default=GENERATED / "cfg.json")
    parser.add_argument("--disasm", type=Path, default=GENERATED / "disasm.lst")
    parser.add_argument("--source-root", type=Path, default=DEFAULT_SOURCE_ROOT)
    parser.add_argument("--asem-root", type=Path, default=DEFAULT_ASEM_ROOT)
    parser.add_argument("--json-out", type=Path)
    parser.add_argument("--report-out", type=Path)
    args = parser.parse_args()

    _candidate, _labels, _hashes, listing_text = assemble_candidate(args.source_root, args.asem_root)
    cfg = read_json(args.cfg)
    disasm = read_disasm(args.disasm)
    listing_instructions = parse_listing_instructions(listing_text)
    symbols = parse_listing_symbols(listing_text)
    source_index = source_statement_index(args.source_root)
    result = build_crosswalk(
        cfg, disasm, listing_instructions, symbols, source_index, args.function_id,
    )
    result["instruction_source_records"] = build_instruction_source_records(
        cfg, disasm, listing_instructions, symbols, source_index, args.function_id,
    )
    output = args.json_out or GENERATED / f"source-branch-crosswalk-{args.function_id}.json"
    report = args.report_out or GENERATED / f"source-branch-crosswalk-{args.function_id}.md"
    atomic_write(output, json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    atomic_write(report, render_report(result))
    print(
        f"OK: {args.function_id} branches={result['branch_site_count']} "
        f"matched={result['exact_instruction_byte_matches']} "
        f"unmapped={result['unmapped_sites']} report={report}"
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
