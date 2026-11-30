#!/usr/bin/env python3
"""Сводит byte/bit IDATA, @Ri-цели и элементы RAM-ответов по адресу."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from _common import GENERATED, atomic_write, read_json, sha256, write_json


DEFAULT_DIRECT = GENERATED / "source-ram-owner-audit.json"
DEFAULT_INDIRECT = GENERATED / "source-indirect-owner-audit.json"
DEFAULT_POINTERS = GENERATED / "ram-pointer-table-audit.json"
DEFAULT_OUT = GENERATED / "source-storage-identity-audit.json"
DEFAULT_MD = GENERATED / "source-storage-identity-audit.md"

DIRECT_SCHEMA = "openj7-source-ram-owner-audit/v5"
INDIRECT_SCHEMA = "openj7-source-indirect-owner-audit/v1"
POINTER_SCHEMA = "openj7-ram-pointer-table-audit/v1"
OUTPUT_SCHEMA = "openj7-source-storage-identity-audit/v1"


def _address(value: Any) -> int:
    if isinstance(value, int):
        return value
    return int(str(value), 0)


def _source_hashes(data: dict[str, Any], direct: bool) -> dict[str, str]:
    field = "source_file_fingerprints" if direct else "source_files"
    result: dict[str, str] = {}
    for row in data.get(field, []):
        name = row.get("path") if direct else row.get("file")
        digest = str(row.get("sha256", "")).upper()
        if not name or not digest:
            raise ValueError("Неполный fingerprint исходника")
        result[str(name).replace("\\", "/")] = digest
    return result


def _cell(cells: dict[int, dict[str, Any]], address: int) -> dict[str, Any]:
    return cells.setdefault(address, {
        "address": address,
        "address_hex": f"0x{address:02X}",
        "direct_symbols": [],
        "direct_byte_reference_count": 0,
        "direct_byte_access_counts": {},
        "direct_byte_roots": [],
        "direct_bit_reference_count": 0,
        "direct_bit_access_counts": {},
        "direct_bit_masks": {},
        "direct_bit_roots": [],
        "macro_reference_count": 0,
        "indirect_runtime_sites": [],
        "startup_clear_sites": [],
        "response_list_memberships": [],
    })


def _site(site: dict[str, Any], low: int, high: int) -> dict[str, Any]:
    return {
        "source": f"{site.get('file')}:{site.get('line')}",
        "mnemonic": site.get("mnemonic"),
        "operands": site.get("operands", []),
        "access": site.get("access"),
        "target_range": [low, high],
        "function_ids": site.get("cfg_function_ids", []),
        "root_contexts": site.get("root_contexts", []),
        "verified_pcs": site.get("byte_verified_pcs", []),
        "owner_status": site.get("owner_status"),
    }


def _classes(cell: dict[str, Any]) -> list[str]:
    classes = []
    if cell["direct_byte_reference_count"]:
        classes.append("direct-byte")
    if cell["direct_bit_reference_count"]:
        classes.append("direct-bit")
    if cell["indirect_runtime_sites"]:
        classes.append("fixed-indirect-runtime")
    if cell["response_list_memberships"]:
        classes.append("response-list-target")
    return classes


def build_audit(
    direct: dict[str, Any],
    indirect: dict[str, Any],
    pointers: dict[str, Any],
    direct_sha256: str = "",
    indirect_sha256: str = "",
    pointers_sha256: str = "",
) -> dict[str, Any]:
    if direct.get("schema") != DIRECT_SCHEMA:
        raise ValueError(f"Ожидалась схема прямого RAM-аудита {DIRECT_SCHEMA}")
    if indirect.get("schema") != INDIRECT_SCHEMA:
        raise ValueError(f"Ожидалась схема косвенного аудита {INDIRECT_SCHEMA}")
    if pointers.get("schema") != POINTER_SCHEMA:
        raise ValueError(f"Ожидалась схема pointer-table-аудита {POINTER_SCHEMA}")

    bin_hash = str(direct.get("reference_bin_sha256", "")).upper()
    if not bin_hash or bin_hash != str(indirect.get("reference_bin_sha256", "")).upper():
        raise ValueError("Прямой и косвенный аудиты относятся к разным reference BIN")
    if bin_hash != str(pointers.get("reference_bin_sha256", "")).upper():
        raise ValueError("RAM pointer audit относится к другому reference BIN")

    direct_sources = _source_hashes(direct, direct=True)
    indirect_sources = _source_hashes(indirect, direct=False)
    if direct_sources != indirect_sources:
        raise ValueError("Прямой и косвенный аудиты используют разные ASM closure")
    pointer_source = str(pointers.get("source_file", "")).replace("\\", "/")
    if not pointer_source or direct_sources.get(pointer_source) != str(
        pointers.get("source_sha256", "")
    ).upper():
        raise ValueError("RAM pointer audit использует другой исходник")
    if not pointers.get("all_source_bin_bytes_match"):
        raise ValueError("Не все RAM pointer lists сверены с reference BIN")
    if pointers.get("unresolved_call_sites"):
        raise ValueError("RAM pointer audit содержит неразрешённые call-sites")
    if any(not table.get("source_bin_match") for table in pointers.get("tables", [])):
        raise ValueError("Обнаружен RAM pointer list без source/BIN byte match")
    observed_call_sites = sum(len(table.get("call_sites", [])) for table in pointers.get("tables", []))
    if observed_call_sites != int(pointers.get("call_site_count", -1)):
        raise ValueError("Число pointer-table call-sites расходится с их списком")

    cells: dict[int, dict[str, Any]] = {}
    upper_direct: list[dict[str, Any]] = []
    direct_address_count = 0
    for direct_cell in direct.get("memory_cells", []):
        address = _address(direct_cell.get("storage_address"))
        if not 0 <= address <= 0xFF:
            raise ValueError(f"Direct RAM address вне байтового диапазона: {address}")
        # Прямая адресация 0x80..0xFF — пространство SFR, не верхняя IDATA.
        if address >= 0x80:
            upper_direct.append({
                "address": address,
                "symbols": direct_cell.get("symbol_aliases", []),
                "reason": "direct address >= 0x80 может быть SFR; не объединять с IDATA",
            })
            continue
        target = _cell(cells, address)
        direct_address_count += 1
        target["direct_symbols"] = sorted(set(
            target["direct_symbols"] + list(direct_cell.get("symbol_aliases", []))
        ))
        byte_accesses: Counter[str] = Counter()
        bit_accesses: Counter[str] = Counter()
        bit_masks: dict[int, Counter[str]] = defaultdict(Counter)
        byte_roots: set[str] = set()
        bit_roots: set[str] = set()
        for reference in direct_cell.get("references", []):
            access = str(reference.get("access", "unknown"))
            bit_index = reference.get("bit_index")
            roots = {str(root) for root in reference.get("root_contexts", [])}
            if bit_index is None:
                byte_accesses[access] += 1
                byte_roots.update(roots)
            else:
                bit = int(bit_index)
                if not 0 <= bit < 8:
                    raise ValueError(f"Bit index вне диапазона: {bit}")
                bit_accesses[access] += 1
                bit_masks[bit][access] += 1
                bit_roots.update(roots)
            if str(reference.get("provenance", "")).startswith("macro"):
                target["macro_reference_count"] += 1
        target["direct_byte_reference_count"] += sum(byte_accesses.values())
        target["direct_bit_reference_count"] += sum(bit_accesses.values())
        for access, count in byte_accesses.items():
            target["direct_byte_access_counts"][access] = (
                target["direct_byte_access_counts"].get(access, 0) + count
            )
        for access, count in bit_accesses.items():
            target["direct_bit_access_counts"][access] = (
                target["direct_bit_access_counts"].get(access, 0) + count
            )
        for bit, counts in bit_masks.items():
            key = str(bit)
            existing = target["direct_bit_masks"].setdefault(key, {})
            for access, count in counts.items():
                existing[access] = existing.get(access, 0) + count
        target["direct_byte_roots"] = sorted(set(target["direct_byte_roots"]) | byte_roots)
        target["direct_bit_roots"] = sorted(set(target["direct_bit_roots"]) | bit_roots)

    dynamic_pointer_sites: list[dict[str, Any]] = []
    for site in indirect.get("sites", []):
        if site.get("address_space") != "IDATA":
            continue
        role = str(site.get("indirect_access_role", "runtime-data-access"))
        ranges = site.get("target_ranges", [])
        parsed_ranges: list[tuple[int, int]] = []
        for raw in ranges:
            if not isinstance(raw, (list, tuple)) or len(raw) != 2:
                raise ValueError(f"Некорректный indirect target range: {raw!r}")
            low, high = _address(raw[0]), _address(raw[1])
            if low < 0 or high < low or high > 0xFF:
                raise ValueError(f"Indirect IDATA range вне 0..255: {raw!r}")
            parsed_ranges.append((low, high))
        if role == "response-serialization":
            dynamic_pointer_sites.append({
                "source": f"{site.get('file')}:{site.get('line')}",
                "target_ranges": [[low, high] for low, high in parsed_ranges],
                "reason": "фактические IDATA-адреса задаются выбранным CODE-списком",
            })
            continue
        key = "startup_clear_sites" if role == "startup-clear" else "indirect_runtime_sites"
        for low, high in parsed_ranges:
            for address in range(low, high + 1):
                target = _cell(cells, address)
                record = _site(site, low, high)
                identity = (record["source"], record["target_range"], record["access"])
                if all((row["source"], row["target_range"], row["access"]) != identity for row in target[key]):
                    target[key].append(record)

    response_memberships_by_address: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for table in pointers.get("tables", []):
        table_start = _address(table.get("start"))
        targets = [_address(value) for value in table.get("targets", [])]
        call_sites = sorted({
            f"{site.get('source_file')}:{site.get('source_line')}"
            for site in table.get("call_sites", [])
        })
        for target_index, address in enumerate(targets):
            if not 0 <= address <= 0xFF:
                raise ValueError(f"RAM response target вне байтового диапазона: {address}")
            response_memberships_by_address[address].append({
                "table_start": table_start,
                "table_start_hex": f"0x{table_start:04X}",
                "target_index": target_index,
                "call_sites": call_sites,
                "source_bin_match": bool(table.get("source_bin_match")),
            })
    for address, memberships in response_memberships_by_address.items():
        target = _cell(cells, address)
        target["response_list_memberships"] = sorted(
            memberships, key=lambda row: (row["table_start"], row["target_index"])
        )

    rows = []
    for address in sorted(cells):
        cell = cells[address]
        cell["indirect_runtime_sites"].sort(key=lambda row: row["source"])
        cell["startup_clear_sites"].sort(key=lambda row: row["source"])
        cell["identity_classes"] = _classes(cell)
        cell["physical_space_note"] = (
            "lower IDATA; direct byte and direct bit operands share this byte"
            if address < 0x80 else "upper IDATA; direct address of same number is SFR"
        )
        rows.append(cell)

    combinations = Counter()
    shared_rows = []
    for cell in rows:
        classes = cell["identity_classes"]
        if len(classes) > 1:
            shared_rows.append(cell)
        for left_index, left in enumerate(classes):
            for right in classes[left_index + 1:]:
                combinations[f"{left}+{right}"] += 1

    bit_cells = [cell for cell in rows if cell["direct_bit_reference_count"]]
    response_target_count = len(response_memberships_by_address)
    return {
        "schema": OUTPUT_SCHEMA,
        "reference_bin_sha256": bin_hash,
        "direct_audit_sha256": direct_sha256,
        "indirect_audit_sha256": indirect_sha256,
        "pointer_table_audit_sha256": pointers_sha256,
        "source_file_count": len(direct_sources),
        "direct_idata_storage_cells": direct_address_count,
        "direct_sfr_cells_not_joined": upper_direct,
        "fixed_indirect_runtime_site_count": sum(
            1 for site in indirect.get("sites", [])
            if site.get("address_space") == "IDATA"
            and site.get("indirect_access_role") not in {"startup-clear", "response-serialization"}
        ),
        "startup_clear_site_count": sum(
            1 for site in indirect.get("sites", [])
            if site.get("address_space") == "IDATA" and site.get("indirect_access_role") == "startup-clear"
        ),
        "dynamic_response_sites_not_joined": dynamic_pointer_sites,
        "response_list_count": len(pointers.get("tables", [])),
        "response_call_site_count": int(pointers.get("call_site_count", 0)),
        "response_target_membership_count": sum(len(rows) for rows in response_memberships_by_address.values()),
        "response_target_address_count": response_target_count,
        "direct_bit_byte_count": len(bit_cells),
        "direct_bit_reference_count": sum(cell["direct_bit_reference_count"] for cell in bit_cells),
        "shared_address_count": len(shared_rows),
        "overlap_counts": dict(sorted(combinations.items())),
        "shared_addresses": shared_rows,
        "storage_cells": rows,
        "limitations": [
            "Совпадение storage address объединяет режимы доступа, но не доказывает общую семантику значения, lifetime, порядок или гонку.",
            "Прямые адреса 0x80..0xFF оставлены в SFR-пространстве; они не объединяются с верхней IDATA.",
            "Caller-selected response lists сведены только по BIN-проверенным целевым адресам; естественный выбор списка и факт сериализации этим не доказаны.",
            "Битовые ссылки группируются с содержащим их байтом, но маски/поля остаются отдельными и не считаются whole-byte доступами.",
            "Стартап-очистка записана отдельным классом и не считается runtime producer/consumer.",
            "Корневые контексты CFG — статическая достижимость, не хронология и не одновременное исполнение.",
            "Регистр-операнды, вычисляемые адреса вне проверенных ranges и аппаратные эффекты портов не входят в этот address census.",
        ],
    }


def render_markdown(report: dict[str, Any]) -> str:
    overlaps = report["overlap_counts"]
    lines = [
        "# Объединённый индекс физических ячеек IDATA",
        "",
        "> Статическая адресная сводка direct byte/bit, `@Ri`, reset-clear и RAM response lists; не граф времени жизни.",
        "",
        f"Reference BIN SHA-256: `{report['reference_bin_sha256']}`.",
        f"Direct IDATA storage cells: {report['direct_idata_storage_cells']}; direct-bit bytes: {report['direct_bit_byte_count']} ",
        f"({report['direct_bit_reference_count']} bit references); fixed indirect runtime sites: {report['fixed_indirect_runtime_site_count']}.",
        f"Startup-clear sites kept separate: {report['startup_clear_site_count']}; response lists: ",
        f"{report['response_list_count']} lists / {report['response_call_site_count']} calls / ",
        f"{report['response_target_membership_count']} target memberships across {report['response_target_address_count']} addresses.",
        f"Addresses with more than one non-initialization access class: {report['shared_address_count']}.",
        "",
        "## Пересечения классов доступа",
        "",
        "| IDATA byte | Direct byte refs | Direct bit refs / bits | Fixed `@Ri` sites | Response lists | Direct/indirect CFG roots |",
        "|---:|---:|---|---:|---|---|",
    ]
    for cell in report["shared_addresses"]:
        bit_text = ", ".join(
            f".{bit}: {sum(counts.values())}"
            for bit, counts in sorted(cell["direct_bit_masks"].items(), key=lambda item: int(item[0]))
        ) or "—"
        lists = ", ".join(sorted({
            row["table_start_hex"] for row in cell["response_list_memberships"]
        })) or "—"
        roots = sorted(set(cell["direct_byte_roots"] + cell["direct_bit_roots"] + [
            str(root)
            for site in cell["indirect_runtime_sites"]
            for root in site["root_contexts"]
        ]))
        lines.append(
            f"| `{cell['address_hex']}` | {cell['direct_byte_reference_count']} | "
            f"{cell['direct_bit_reference_count']} / {bit_text} | "
            f"{len(cell['indirect_runtime_sites'])} | {lists} | {', '.join(roots) or '—'} |"
        )
    lines.extend(["", "## Пересечения классов", ""])
    if overlaps:
        lines.extend(f"- `{key}`: {value} byte addresses" for key, value in overlaps.items())
    else:
        lines.append("Нет адресов с пересечением классов.")
    lines.extend(["", "## Ограничения", ""])
    lines.extend(f"- {limitation}" for limitation in report["limitations"])
    lines.extend([
        "",
        "Полный per-address инвентарь, sites, roots и вызовы response lists находятся в JSON.",
        "",
    ])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--direct", type=Path, default=DEFAULT_DIRECT)
    parser.add_argument("--indirect", type=Path, default=DEFAULT_INDIRECT)
    parser.add_argument("--pointers", type=Path, default=DEFAULT_POINTERS)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--md", type=Path, default=DEFAULT_MD)
    args = parser.parse_args()
    try:
        report = build_audit(
            read_json(args.direct),
            read_json(args.indirect),
            read_json(args.pointers),
            direct_sha256=sha256(args.direct),
            indirect_sha256=sha256(args.indirect),
            pointers_sha256=sha256(args.pointers),
        )
    except (OSError, ValueError, TypeError) as exc:
        parser.error(str(exc))
    write_json(args.out, report)
    atomic_write(args.md, render_markdown(report))
    print(
        f"cells={len(report['storage_cells'])}; shared={report['shared_address_count']}; "
        f"response targets={report['response_target_address_count']}"
    )
    print(f"JSON: {args.out}\nMarkdown: {args.md}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
