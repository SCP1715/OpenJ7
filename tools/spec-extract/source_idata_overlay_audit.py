#!/usr/bin/env python3
"""Сводит именованные прямые RAM-байты с адресными целями `@Ri`."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from _common import GENERATED, read_json, sha256, write_json, atomic_write


DEFAULT_DIRECT = GENERATED / "source-ram-owner-audit.json"
DEFAULT_INDIRECT = GENERATED / "source-indirect-owner-audit.json"
DEFAULT_OUT = GENERATED / "source-idata-overlay-audit.json"
DEFAULT_MD = GENERATED / "source-idata-overlay-audit.md"
DIRECT_SCHEMA = "openj7-source-ram-owner-audit/v5"
INDIRECT_SCHEMA = "openj7-source-indirect-owner-audit/v1"
OUTPUT_SCHEMA = "openj7-source-idata-overlay-audit/v1"


def _parse_address(value: Any) -> int:
    if isinstance(value, int):
        return value
    return int(str(value), 0)


def _source_hashes(data: dict[str, Any], direct: bool) -> dict[str, str]:
    entries = data.get("source_file_fingerprints" if direct else "source_files", [])
    result: dict[str, str] = {}
    for entry in entries:
        name = str(entry.get("path") if direct else entry.get("file"))
        digest = str(entry.get("sha256", "")).upper()
        if not name or not digest:
            raise ValueError("Неполный source fingerprint в аудите")
        result[name.replace("\\", "/")] = digest
    return result


def _checked_ranges(site: dict[str, Any]) -> list[tuple[int, int]]:
    ranges: list[tuple[int, int]] = []
    for raw in site.get("target_ranges", []):
        if not isinstance(raw, (list, tuple)) or len(raw) != 2:
            raise ValueError(f"Некорректный target range: {raw!r}")
        low, high = _parse_address(raw[0]), _parse_address(raw[1])
        if low < 0 or high < low or high > 0xFF:
            raise ValueError(f"IDATA target range вне байтового диапазона: {raw!r}")
        ranges.append((low, high))
    return ranges


def _site_summary(site: dict[str, Any], low: int, high: int) -> dict[str, Any]:
    return {
        "source": f"{site.get('file')}:{site.get('line')}",
        "label": site.get("label"),
        "mnemonic": site.get("mnemonic"),
        "operands": site.get("operands", []),
        "access": site.get("access"),
        "matched_address_range": [low, high],
        "resolution": site.get("resolution"),
        "owner_status": site.get("owner_status"),
        "function_ids": site.get("cfg_function_ids", []),
        "root_contexts": site.get("root_contexts", []),
        "verified_pcs": site.get("byte_verified_pcs", []),
        "role": site.get("indirect_access_role", "runtime-data-access"),
    }


def _statement_key(file_name: Any, line: Any, mnemonic: Any) -> tuple[str, int, str]:
    return (
        str(file_name).replace("\\", "/").lower(),
        int(line),
        str(mnemonic).strip().lower(),
    )


def _operand_key(value: Any) -> str:
    return "".join(str(value).upper().split())


def _instruction_transfer_edges(
    site: dict[str, Any],
    ranges: list[tuple[int, int]],
    direct_refs: dict[tuple[str, int, str], list[tuple[int, dict[str, Any]]]],
) -> list[dict[str, Any]]:
    """Извлекает только прямую передачу между двумя операндами одной инструкции."""
    operands = site.get("operands", [])
    try:
        indirect_index = int(site.get("operand_index"))
    except (TypeError, ValueError):
        return []
    if not 0 <= indirect_index < len(operands):
        return []
    key = _statement_key(site.get("file"), site.get("line"), site.get("mnemonic"))
    other_operands = {
        _operand_key(value)
        for index, value in enumerate(operands)
        if index != indirect_index
    }
    access = str(site.get("access", ""))
    edges: list[dict[str, Any]] = []
    for direct_address, reference in direct_refs.get(key, []):
        if direct_address >= 0x80:
            continue
        source = reference.get("source", {})
        direct_operand = str(source.get("operand", ""))
        if _operand_key(direct_operand) not in other_operands:
            continue
        direct_access = str(reference.get("access", ""))
        if access == "read" and direct_access == "write":
            direction = "indirect-to-direct"
            source_endpoint = {"space": "IDATA", "range_is_inclusive": True}
            destination_endpoint = {"space": "IDATA", "address": direct_address}
        elif access == "write" and direct_access == "read":
            direction = "direct-to-indirect"
            source_endpoint = {"space": "IDATA", "address": direct_address}
            destination_endpoint = {"space": "IDATA", "range_is_inclusive": True}
        else:
            continue
        for low, high in ranges:
            edge = {
                "source_site": f"{site.get('file')}:{site.get('line')}",
                "mnemonic": site.get("mnemonic"),
                "operands": operands,
                "direction": direction,
                "source_operand": direct_operand if direction == "direct-to-indirect" else str(operands[indirect_index]),
                "destination_operand": str(operands[indirect_index]) if direction == "direct-to-indirect" else direct_operand,
                "direct_storage_address": direct_address,
                "direct_symbol": reference.get("symbol"),
                "indirect_address_range": [low, high],
                "source": source_endpoint,
                "destination": destination_endpoint,
                "root_contexts": sorted({
                    *(str(root) for root in site.get("root_contexts", [])),
                    *(str(root) for root in reference.get("root_contexts", [])),
                }),
                "verified_pcs": site.get("byte_verified_pcs", []),
                "owner_status": site.get("owner_status"),
                "is_lifetime_proven": False,
            }
            if direction == "indirect-to-direct":
                edge["source"]["range"] = [low, high]
                edge["destination"].pop("range_is_inclusive", None)
            else:
                edge["destination"]["range"] = [low, high]
                edge["source"].pop("range_is_inclusive", None)
            edges.append(edge)
    return edges


def _access_roots(references: list[dict[str, Any]], wanted: set[str]) -> set[str]:
    roots: set[str] = set()
    for reference in references:
        access = str(reference.get("access", ""))
        if access not in wanted:
            continue
        roots.update(str(root) for root in reference.get("root_contexts", []))
    return roots


def _cross_root_rw_candidate(
    direct_references: list[dict[str, Any]], indirect_sites: list[dict[str, Any]],
) -> bool:
    direct_writers = _access_roots(direct_references, {"write", "read-write"})
    direct_readers = _access_roots(direct_references, {"read", "read-write"})
    indirect_writers: set[str] = set()
    indirect_readers: set[str] = set()
    for site in indirect_sites:
        roots = {str(root) for root in site.get("root_contexts", [])}
        access = str(site.get("access", ""))
        if access in {"write", "read-write"}:
            indirect_writers.update(roots)
        if access in {"read", "read-write"}:
            indirect_readers.update(roots)

    reset = "reset"
    direct_to_vector = (
        reset in direct_writers and any(root != reset for root in indirect_readers)
    ) or (
        reset in indirect_writers and any(root != reset for root in direct_readers)
    )
    vector_to_reset = (
        any(root != reset for root in direct_writers) and reset in indirect_readers
    ) or (
        any(root != reset for root in indirect_writers) and reset in direct_readers
    )
    return direct_to_vector or vector_to_reset


def build_audit(
    direct: dict[str, Any], indirect: dict[str, Any],
    direct_sha256: str = "", indirect_sha256: str = "",
) -> dict[str, Any]:
    if direct.get("schema") != DIRECT_SCHEMA:
        raise ValueError(f"Ожидалась схема прямого RAM-аудита {DIRECT_SCHEMA}")
    if indirect.get("schema") != INDIRECT_SCHEMA:
        raise ValueError(f"Ожидалась схема косвенного аудита {INDIRECT_SCHEMA}")
    direct_bin = str(direct.get("reference_bin_sha256", "")).upper()
    indirect_bin = str(indirect.get("reference_bin_sha256", "")).upper()
    if not direct_bin or direct_bin != indirect_bin:
        raise ValueError("Прямой и косвенный аудиты относятся к разным reference BIN")
    direct_sources = _source_hashes(direct, direct=True)
    indirect_sources = _source_hashes(indirect, direct=False)
    if direct_sources != indirect_sources:
        raise ValueError("Прямой и косвенный аудиты используют разные ASM closure")

    direct_cells: dict[int, dict[str, Any]] = {}
    direct_refs_by_statement: dict[
        tuple[str, int, str], list[tuple[int, dict[str, Any]]]
    ] = defaultdict(list)
    upper_direct: list[dict[str, Any]] = []
    for cell in direct.get("memory_cells", []):
        address = _parse_address(cell.get("storage_address"))
        if not 0 <= address <= 0xFF:
            raise ValueError(f"Прямой RAM address вне байтового диапазона: {address}")
        # Прямая адресация 0x80..0xFF выбирает SFR, а @Ri — upper IDATA.
        if address >= 0x80:
            upper_direct.append({
                "address": address,
                "symbols": cell.get("symbol_aliases", []),
                "reason": "direct address >= 0x80 может быть SFR; не алиас upper IDATA",
            })
            continue
        if address in direct_cells:
            raise ValueError(f"Повторная прямая ячейка 0x{address:02X}")
        direct_cells[address] = cell
        for reference in cell.get("references", []):
            if reference.get("provenance") != "direct-source-reference":
                continue
            source = reference.get("source", {})
            try:
                key = _statement_key(source.get("file"), source.get("line"), source.get("mnemonic"))
            except (TypeError, ValueError):
                continue
            direct_refs_by_statement[key].append((address, reference))

    runtime_by_address: dict[int, list[dict[str, Any]]] = defaultdict(list)
    init_by_address: dict[int, list[dict[str, Any]]] = defaultdict(list)
    separated_sites: list[dict[str, Any]] = []
    transfer_edges: list[dict[str, Any]] = []
    for site in indirect.get("sites", []):
        if site.get("address_space") != "IDATA":
            continue
        role = str(site.get("indirect_access_role", "runtime-data-access"))
        ranges = _checked_ranges(site)
        if role == "response-serialization":
            separated_sites.append({
                "source": f"{site.get('file')}:{site.get('line')}",
                "role": role,
                "target_ranges": [[low, high] for low, high in ranges],
                "reason": "адрес выбирается из caller-supplied CODE list; это не фиксированный alias",
            })
            continue
        if role != "startup-clear":
            transfer_edges.extend(
                _instruction_transfer_edges(site, ranges, direct_refs_by_statement)
            )
        target = init_by_address if role == "startup-clear" else runtime_by_address
        for address in direct_cells:
            for low, high in ranges:
                if low <= address <= high:
                    target[address].append(_site_summary(site, low, high))

    cells: list[dict[str, Any]] = []
    for address in sorted(direct_cells):
        direct_cell = direct_cells[address]
        runtime_sites = runtime_by_address.get(address, [])
        if not runtime_sites:
            continue
        references = direct_cell.get("references", [])
        direct_accesses = Counter(str(ref.get("access", "unknown")) for ref in references)
        direct_roots = sorted({
            str(root)
            for ref in references
            for root in ref.get("root_contexts", [])
        })
        indirect_roots = sorted({
            str(root)
            for site in runtime_sites
            for root in site.get("root_contexts", [])
        })
        cells.append({
            "address": address,
            "address_hex": f"0x{address:02X}",
            "source_symbols": direct_cell.get("symbol_aliases", []),
            "direct_reference_count": len(references),
            "direct_access_counts": dict(sorted(direct_accesses.items())),
            "direct_root_contexts": direct_roots,
            "indirect_site_count": len(runtime_sites),
            "indirect_sites": runtime_sites,
            "initialization_sites": init_by_address.get(address, []),
            "cross_root_rw_candidate": _cross_root_rw_candidate(references, runtime_sites),
            "lifetime_proven": False,
        })

    return {
        "schema": OUTPUT_SCHEMA,
        "reference_bin_sha256": direct_bin,
        "direct_audit_sha256": direct_sha256,
        "indirect_audit_sha256": indirect_sha256,
        "source_file_count": len(direct_sources),
        "direct_lower_idata_cell_count": len(direct_cells),
        "upper_direct_cells_not_joined": upper_direct,
        "joined_cell_count": len(cells),
        "cross_root_rw_candidate_count": sum(
            bool(cell["cross_root_rw_candidate"]) for cell in cells
        ),
        "dynamic_pointer_sites_not_joined": separated_sites,
        "direct_indirect_instruction_flow_count": len(transfer_edges),
        "direct_indirect_instruction_flows": transfer_edges,
        "cells": cells,
        "limitations": [
            "Одинаковый lower-IDATA byte address подтверждает физическую адресную идентичность, но не lifetime, хронологию, естественную достижимость или гонку.",
            "Прямые адреса 0x80..0xFF не объединяются с upper IDATA: direct addressing в этом диапазоне выбирает SFR.",
            "Сериализатор с caller-selected CODE lists сохранён отдельно; его широкий target range не трактуется как фиксированный runtime alias.",
            "Битовые алиасы, операнды register-mode и аппаратные SFR не объединяются этим byte-level отчётом.",
            "Same-instruction direct/@Ri copy edges report explicit data movement only; they do not establish value-generation continuity or lifetime.",
            "Root contexts — статическая достижимость CFG; reset root содержит foreground loop и не означает только startup.",
            "Пересечение root-contexts — кандидат на анализ, не доказательство совместного выполнения.",
        ],
    }


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# Сведение прямых IDATA-ячеек и косвенных переходов",
        "",
        "> Статическое объединение address inventories; не временной граф выполнения.",
        "",
        f"Reference BIN SHA-256: `{report['reference_bin_sha256']}`.",
        f"Direct lower-IDATA cells: {report['direct_lower_idata_cell_count']}; "
        f"cells with indirect runtime sites: {report['joined_cell_count']}; "
        f"cross-root R/W candidates: {report['cross_root_rw_candidate_count']}.",
        f"Upper direct cells kept separate: {len(report['upper_direct_cells_not_joined'])}; "
        f"dynamic pointer-list sites kept separate: {len(report['dynamic_pointer_sites_not_joined'])}.",
        f"Same-instruction direct/@Ri data transfers: {report['direct_indirect_instruction_flow_count']}.",
        "",
        "| IDATA byte | Direct source symbols | Direct refs / roots | Indirect sites / roots | Cross-root R/W candidate |",
        "|---:|---|---|---|---|",
    ]
    for cell in report["cells"]:
        symbols = ", ".join(f"`{value}`" for value in cell["source_symbols"]) or "—"
        direct_roots = ", ".join(cell["direct_root_contexts"]) or "—"
        indirect_roots = sorted({
            root for site in cell["indirect_sites"] for root in site["root_contexts"]
        })
        lines.append(
            f"| `{cell['address_hex']}` | {symbols} | "
            f"{cell['direct_reference_count']} / {direct_roots} | "
            f"{cell['indirect_site_count']} / {', '.join(indirect_roots) or '—'} | "
            f"{'yes' if cell['cross_root_rw_candidate'] else 'no'} |"
        )
    lines.extend(["", "## Переносы между операндами одной инструкции", ""])
    lines.extend([
        "| Source site | Direction | Direct byte | Indirect target | Roots |",
        "|---|---|---:|---:|---|",
    ])
    for edge in report["direct_indirect_instruction_flows"]:
        lines.append(
            f"| `{edge['source_site']}` | `{edge['direction']}` | "
            f"`0x{edge['direct_storage_address']:02X}` (`{edge['direct_symbol']}`) | "
            f"`{edge['indirect_address_range'][0]:#04x}..{edge['indirect_address_range'][1]:#04x}` | "
            f"{', '.join(edge['root_contexts']) or '—'} |"
        )
    lines.extend(["", "## Ограничения", ""])
    lines.extend(f"- {limitation}" for limitation in report["limitations"])
    lines.extend([
        "",
        "Детали каждой инструкции, target range, root и byte-verified PC находятся в JSON.",
        "",
    ])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--direct", type=Path, default=DEFAULT_DIRECT)
    parser.add_argument("--indirect", type=Path, default=DEFAULT_INDIRECT)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--md", type=Path, default=DEFAULT_MD)
    args = parser.parse_args()
    try:
        direct = read_json(args.direct)
        indirect = read_json(args.indirect)
        report = build_audit(
            direct,
            indirect,
            direct_sha256=sha256(args.direct),
            indirect_sha256=sha256(args.indirect),
        )
    except (OSError, ValueError, TypeError) as exc:
        parser.error(str(exc))
    write_json(args.out, report)
    atomic_write(args.md, render_markdown(report))
    print(
        f"lower IDATA cells={report['direct_lower_idata_cell_count']}; "
        f"joined={report['joined_cell_count']}; "
        f"cross-root candidates={report['cross_root_rw_candidate_count']}"
    )
    print(f"JSON: {args.out}\nMarkdown: {args.md}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
