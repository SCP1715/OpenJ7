#!/usr/bin/env python3
"""Сверяет RAM-таблицы ответов OpenOLT между исходником и reference BIN."""

from __future__ import annotations

import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

from _common import DEFAULT_BIN, GENERATED, atomic_write, read_json, sha256, write_json
from source_image_audit import DEFAULT_SOURCE_ROOT
from source_xref import _split_arguments


DEFAULT_RAM_AUDIT = GENERATED / "source-ram-owner-audit.json"
DEFAULT_OUT = GENERATED / "ram-pointer-table-audit.json"
DEFAULT_MD = GENERATED / "ram-pointer-table-audit.md"
HELPER_NAME = "SET_RPL_RAM_PTR"
INIT_TARGET_RE = re.compile(r"^%?([0-9A-F]+)H\s*-\s*\$\s*$", re.IGNORECASE)
LABEL_RE = re.compile(r"^([A-Z_.$][A-Z0-9_.$]*):\s*(.*)$", re.IGNORECASE)
STATEMENT_RE = re.compile(r"^([A-Z_][A-Z0-9_]*)\s*(.*?)\s*$", re.IGNORECASE)


class AuditError(ValueError):
    """Ошибка при разборе исходной таблицы или ссылок на неё."""


def _code(line: str) -> str:
    return line.split(";", 1)[0].strip()


def _parse_number(token: str) -> int | None:
    value = token.strip().lstrip("#").strip()
    if value.startswith("%"):
        value = value[1:]
    if value.lower().startswith("0x"):
        try:
            return int(value, 16)
        except ValueError:
            return None
    if value.lower().endswith("h"):
        try:
            return int(value[:-1], 16)
        except ValueError:
            return None
    if value.isdecimal():
        return int(value, 10)
    return None


def _symbol_values(ram_audit: dict[str, Any]) -> dict[str, set[int]]:
    values: dict[str, set[int]] = defaultdict(set)
    for cell in ram_audit.get("memory_cells", []):
        try:
            address = int(str(cell["storage_address"]), 16)
        except (KeyError, TypeError, ValueError):
            continue
        for symbol in cell.get("symbol_aliases", []):
            values[str(symbol).upper()].add(address)
    return values


def _resolve_byte(token: str, symbols: dict[str, set[int]], context: str) -> int:
    value = _parse_number(token)
    if value is None:
        choices = symbols.get(token.strip().upper(), set())
        if len(choices) != 1:
            raise AuditError(
                f"{context}: невозможно однозначно разрешить DB-операнд {token!r}"
            )
        value = next(iter(choices))
    if not 0 <= value <= 0xFF:
        raise AuditError(f"{context}: значение DB вне диапазона байта: {token!r}")
    return value


def parse_olt_data(source_file: Path, ram_audit: dict[str, Any]) -> dict[int, dict[str, Any]]:
    """Строит адресную карту DB-байтов блока OLT_DIAG_REQUEST."""
    text = source_file.read_text(encoding="cp1251", errors="replace")
    lines = text.splitlines()
    marker = next(
        (index for index, line in enumerate(lines)
         if line.split(";", 1)[-1].strip().upper() == "OLT_DIAG_REQUEST"),
        None,
    )
    if marker is None:
        raise AuditError(f"В {source_file} не найден блок OLT_DIAG_REQUEST")

    symbols = _symbol_values(ram_audit)
    data: dict[int, dict[str, Any]] = {}
    cursor: int | None = None
    for line_number, raw_line in enumerate(lines[marker + 1 :], marker + 2):
        statement = _code(raw_line)
        if not statement:
            continue
        parsed = STATEMENT_RE.match(statement)
        if not parsed:
            continue
        mnemonic, operands_text = parsed.group(1).upper(), parsed.group(2).strip()
        if mnemonic == "INIT_DB_ZERO":
            target_match = INIT_TARGET_RE.fullmatch(operands_text)
            if target_match is None:
                break
            target = int(target_match.group(1), 16)
            if cursor is not None:
                if target < cursor:
                    raise AuditError(
                        f"{source_file}:{line_number}: INIT_DB_ZERO назад к {target:04X}"
                    )
                for address in range(cursor, target):
                    data[address] = {
                        "value": 0,
                        "operand": "INIT_DB_ZERO padding",
                        "source_line": line_number,
                    }
            cursor = target
            continue

        if mnemonic not in {"DB", "DW"}:
            continue
        if cursor is None:
            raise AuditError(
                f"{source_file}:{line_number}: DB/DW до начального INIT_DB_ZERO"
            )
        operands = _split_arguments(operands_text)
        if not operands:
            continue
        if mnemonic == "DW":
            cursor += 2 * len(operands)
            continue

        for operand in operands:
            value = _resolve_byte(operand, symbols, f"{source_file}:{line_number}")
            if cursor in data:
                raise AuditError(
                    f"{source_file}:{line_number}: повторное назначение DB-адреса {cursor:04X}"
                )
            data[cursor] = {
                "value": value,
                "operand": operand.strip(),
                "source_line": line_number,
            }
            cursor += 1
    return data


def _calls_to_helper(source_root: Path) -> list[dict[str, Any]]:
    calls: list[dict[str, Any]] = []
    for source_file in sorted(
        path for path in source_root.rglob("*")
        if path.is_file() and path.suffix.lower() == ".asm"
    ):
        text = source_file.read_text(encoding="cp1251", errors="replace")
        r3: int | None = None
        r4: int | None = None
        for line_number, raw_line in enumerate(text.splitlines(), 1):
            statement = _code(raw_line)
            if not statement:
                continue
            label = LABEL_RE.match(statement)
            if label:
                r3 = r4 = None
                statement = label.group(2).strip()
                if not statement:
                    continue
            match = STATEMENT_RE.match(statement)
            if not match:
                continue
            mnemonic = match.group(1).lower()
            operands = _split_arguments(match.group(2).strip())
            if mnemonic == "mov" and len(operands) == 2:
                destination = operands[0].strip().upper()
                if destination in {"R3", "R4"}:
                    value = _parse_number(operands[1])
                    if destination == "R3":
                        r3 = value
                    else:
                        r4 = value
                    continue
            elif mnemonic in {
                "inc", "dec", "pop", "add", "addc", "subb", "anl", "orl",
                "xrl", "xch", "xchd",
            } and operands:
                destination = operands[0].strip().upper()
                if destination == "R3":
                    r3 = None
                elif destination == "R4":
                    r4 = None

            if mnemonic in {"call", "lcall", "acall"}:
                target = operands[0].strip().upper() if operands else ""
                if target == HELPER_NAME:
                    start = None if r3 is None or r4 is None else (r3 << 8) | r4
                    calls.append({
                        "source_file": source_file.relative_to(source_root).as_posix(),
                        "source_line": line_number,
                        "table_start": start,
                        "r3": r3,
                        "r4": r4,
                    })
                r3 = r4 = None
                continue
            if mnemonic in {
                "ajmp", "ljmp", "sjmp", "jmp", "jc", "jnc", "jz", "jnz",
                "jb", "jnb", "jbc", "cjne", "djnz", "ret", "reti",
            }:
                r3 = r4 = None
    return calls


def _read_source_table(
    start: int,
    source_bytes: dict[int, dict[str, Any]],
    bin_bytes: bytes,
) -> dict[str, Any]:
    entries: list[dict[str, Any]] = []
    address = start
    while len(entries) <= 256:
        source_entry = source_bytes.get(address)
        if source_entry is None:
            raise AuditError(
                f"Таблица {start:04X}: в исходном DB-блоке нет адреса {address:04X}"
            )
        if address >= len(bin_bytes):
            raise AuditError(f"Таблица {start:04X}: адрес выходит за пределы BIN")
        entries.append({
            "address": address,
            "value": source_entry["value"],
            "operand": source_entry["operand"],
            "source_line": source_entry["source_line"],
        })
        if source_entry["value"] == 0:
            break
        address += 1
    else:
        raise AuditError(f"Таблица {start:04X}: не найдена нулевая оконцовка")

    source_values = bytes(entry["value"] for entry in entries)
    binary_values = bin_bytes[start : start + len(entries)]
    return {
        "start": start,
        "length_including_terminator": len(entries),
        "entries": entries,
        "source_bytes_hex": source_values.hex(" ").upper(),
        "bin_bytes_hex": binary_values.hex(" ").upper(),
        "source_bin_match": source_values == binary_values,
        "targets": [entry["value"] for entry in entries if entry["value"] != 0],
    }


def build_audit(
    source_root: Path,
    bin_path: Path,
    ram_audit_path: Path,
) -> dict[str, Any]:
    source_file = source_root / "j7es.asm"
    ram_audit = read_json(ram_audit_path)
    bin_bytes = bin_path.read_bytes()
    bin_hash = sha256(bin_path)
    source_hash = sha256(source_file)
    audited_bin_hash = str(ram_audit.get("reference_bin_sha256", "")).upper()
    if audited_bin_hash and audited_bin_hash != bin_hash:
        raise AuditError("source-ram-owner-audit.json создан для другого reference BIN")
    source_fingerprints = ram_audit.get("source_file_fingerprints", [])
    audited_source_hash = next(
        (
            str(item.get("sha256", "")).upper()
            for item in source_fingerprints
            if str(item.get("path", "")).replace("\\", "/").lower() == "j7es.asm"
        ),
        "",
    )
    if audited_source_hash and audited_source_hash != source_hash:
        raise AuditError("source-ram-owner-audit.json создан для другой версии j7es.asm")

    source_bytes = parse_olt_data(source_file, ram_audit)
    calls = _calls_to_helper(source_root)
    tables_by_start: dict[int, list[dict[str, Any]]] = defaultdict(list)
    unresolved = []
    for call in calls:
        start = call.get("table_start")
        if start is None:
            unresolved.append(call)
        else:
            tables_by_start[start].append(call)

    tables = []
    membership: dict[int, set[int]] = defaultdict(set)
    for start, call_sites in sorted(tables_by_start.items()):
        table = _read_source_table(start, source_bytes, bin_bytes)
        table["call_sites"] = call_sites
        table["max_idata_target"] = max(table["targets"], default=None)
        table["stack_window_targets"] = [
            target for target in table["targets"] if 0xC4 <= target <= 0xFF
        ]
        tables.append(table)
        for target in table["targets"]:
            membership[target].add(start)

    aliases: dict[int, set[str]] = defaultdict(set)
    for cell in ram_audit.get("memory_cells", []):
        try:
            address = int(str(cell["storage_address"]), 16)
        except (KeyError, TypeError, ValueError):
            continue
        if 0 <= address <= 0xFF:
            aliases[address].update(str(name) for name in cell.get("symbol_aliases", []))

    address_membership = [
        {
            "idata_address": address,
            "aliases": sorted(aliases.get(address, set())),
            "tables": [f"0x{start:04X}" for start in sorted(starts)],
        }
        for address, starts in sorted(membership.items())
    ]
    stack_window_targets = sorted({
        target
        for table in tables
        for target in table["stack_window_targets"]
    })
    all_list_targets_below_stack = all(
        target < 0xC4 for table in tables for target in table["targets"]
    )
    all_matched = all(table["source_bin_match"] for table in tables)
    result = {
        "schema": "openj7-ram-pointer-table-audit/v1",
        "source_file": source_file.name,
        "source_sha256": source_hash,
        "reference_bin_sha256": bin_hash,
        "ram_owner_audit_sha256": sha256(ram_audit_path),
        "helper": HELPER_NAME,
        "call_site_count": len(calls),
        "resolved_call_site_count": len(calls) - len(unresolved),
        "unresolved_call_sites": unresolved,
        "table_count": len(tables),
        "all_source_bin_bytes_match": all_matched,
        "initial_stack_pointer": 0xC3,
        "stack_window_start": 0xC4,
        "stack_window_targets": stack_window_targets,
        "all_list_targets_below_stack": all_list_targets_below_stack,
        "tables": tables,
        "idata_membership": address_membership,
        "limitations": [
            "This audit resolves literal R3:R4 table pointers at source call sites and compares their NUL-terminated DB lists with the selected BIN.",
            "It proves source/listing consistency for the pinned inputs, not natural request reachability, external wire delivery, or the meaning of every returned RAM byte.",
            "Only the six statically selected OLT_DIAG_REQUEST RAM lists are inventoried; computed or dynamically generated pointer lists require separate evidence.",
        ],
    }
    result["status"] = (
        "PASS" if calls and not unresolved and tables and all_matched else "FAIL"
    )
    return result


def render_markdown(result: dict[str, Any]) -> str:
    lines = [
        "# RAM response pointer-table audit",
        "",
        f"Status: **{result['status']}**; call sites: {result['resolved_call_site_count']}/{result['call_site_count']}; "
        f"tables: {result['table_count']}; source/BIN matches: {result['all_source_bin_bytes_match']}.",
        f"Initial `SP=0x{result['initial_stack_pointer']:02X}`; stack-window start: "
        f"`0x{result['stack_window_start']:02X}`; selected-list targets in that window: "
        f"{', '.join(f'`0x{value:02X}`' for value in result['stack_window_targets']) or 'none'}; "
        f"all targets below stack: {result['all_list_targets_below_stack']}.",
        "",
        f"Source SHA-256: `{result['source_sha256']}`  ",
        f"Reference BIN SHA-256: `{result['reference_bin_sha256']}`  ",
        f"RAM-owner audit SHA-256: `{result['ram_owner_audit_sha256']}`",
        "",
        "## Tables",
        "",
        "| Table | Length incl. NUL | Source/BIN | Max IDATA target | Stack-window targets | Caller sites |",
        "|---:|---:|---|---:|---|---|",
    ]
    for table in result["tables"]:
        callers = ", ".join(
            f"`{site['source_file']}:{site['source_line']}`"
            for site in table["call_sites"]
        )
        maximum = table["max_idata_target"]
        maximum_text = f"`0x{maximum:02X}`" if maximum is not None else "—"
        stack_targets = ", ".join(
            f"`0x{value:02X}`" for value in table["stack_window_targets"]
        ) or "none"
        lines.append(
            f"| `0x{table['start']:04X}` | {table['length_including_terminator']} | "
            f"{'match' if table['source_bin_match'] else '**MISMATCH**'} | "
            f"{maximum_text} | {stack_targets} | {callers} |"
        )
        lines.append(
            f"|  |  | source `{table['source_bytes_hex']}`<br>"
            f"BIN `{table['bin_bytes_hex']}` |  |  |  |"
        )
    lines.extend([
        "",
        "## IDATA byte membership",
        "",
        "| IDATA byte | Source aliases | Lists containing byte |",
        "|---:|---|---|",
    ])
    for entry in result["idata_membership"]:
        aliases = ", ".join(f"`{name}`" for name in entry["aliases"]) or "—"
        tables = ", ".join(f"`{name}`" for name in entry["tables"])
        lines.append(f"| `0x{entry['idata_address']:02X}` | {aliases} | {tables} |")
    lines.extend(["", "## Ограничения", ""])
    lines.extend(f"- {item}" for item in result["limitations"])
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path, default=DEFAULT_SOURCE_ROOT)
    parser.add_argument("--bin", type=Path, default=DEFAULT_BIN)
    parser.add_argument("--ram-audit", type=Path, default=DEFAULT_RAM_AUDIT)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--md", type=Path, default=DEFAULT_MD)
    args = parser.parse_args()
    try:
        result = build_audit(args.source_root, args.bin, args.ram_audit)
    except (AuditError, OSError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    write_json(args.out, result)
    atomic_write(args.md, render_markdown(result))
    print(
        f"{result['status']}: {result['resolved_call_site_count']}/"
        f"{result['call_site_count']} calls; {result['table_count']} tables; "
        f"source/BIN match={result['all_source_bin_bytes_match']}"
    )
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
