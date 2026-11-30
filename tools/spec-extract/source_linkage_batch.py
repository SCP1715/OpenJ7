#!/usr/bin/env python3
"""Пакетно связывает CFG PCs с ASEM listing и байтами reference BIN."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

from _common import GENERATED, atomic_write, read_disasm, read_json
from source_branch_crosswalk import build_instruction_source_records, source_statement_index
from source_image_audit import (
    DEFAULT_SOURCE_ROOT,
    parse_listing_instructions,
    parse_listing_symbols,
)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def enrich_instruction_records(
    records: list[dict[str, Any]],
    listing_by_pc: dict[int, dict[str, Any]],
    bin_by_pc: dict[int, dict[str, Any]],
) -> list[dict[str, Any]]:
    """Добавляет обе стороны байтового сравнения к каждой записи CFG PC."""
    enriched = []
    for record in records:
        pc = int(record["pc"], 16)
        listing = listing_by_pc.get(pc)
        reference = bin_by_pc.get(pc)
        listing_bytes = listing.get("bytes") if listing else None
        reference_bytes = reference.get("bytes") if reference else None
        enriched.append({
            **record,
            "asem_listing_line": listing.get("listing_line") if listing else None,
            "asem_bytes": listing_bytes.hex(" ").upper() if listing_bytes is not None else None,
            "reference_bin_bytes": reference_bytes.hex(" ").upper() if reference_bytes is not None else None,
            "byte_match": (
                listing_bytes == reference_bytes
                if listing_bytes is not None and reference_bytes is not None
                else None
            ),
        })
    return enriched


def build_batch(
    cfg: dict[str, Any], disasm: list[dict[str, Any]],
    listing_text: str, source_root: Path,
) -> dict[str, Any]:
    listing_rows = parse_listing_instructions(listing_text)
    listing_by_pc: dict[int, dict[str, Any]] = {}
    for row in listing_rows:
        previous = listing_by_pc.get(row["address"])
        if previous and previous["bytes"] != row["bytes"]:
            raise ValueError(f"conflicting ASEM bytes at 0x{row['address']:04X}")
        listing_by_pc[row["address"]] = row
    bin_by_pc = {row["address"]: row for row in disasm}
    symbols = parse_listing_symbols(listing_text)
    source_index = source_statement_index(source_root)

    function_rows = []
    totals: Counter[str] = Counter()
    for function in cfg.get("functions", []):
        function_id = function["id"]
        records = build_instruction_source_records(
            cfg, disasm, listing_rows, symbols, source_index, function_id
        )
        enriched = enrich_instruction_records(records, listing_by_pc, bin_by_pc)
        status_counts = Counter(
            row.get("source_file_match_status", "NOT_FOUND") for row in enriched
        )
        exact = sum(row.get("byte_match") is True for row in enriched)
        mismatches = [row["pc"] for row in enriched if row.get("byte_match") is False]
        missing_listing = [row["pc"] for row in enriched if row["asem_bytes"] is None]
        missing_bin = [row["pc"] for row in enriched if row["reference_bin_bytes"] is None]
        missing_statement = [row["pc"] for row in enriched if not row.get("source_statement")]
        chain_complete = not (missing_listing or missing_bin or missing_statement)
        totals["functions"] += 1
        totals["instructions"] += len(enriched)
        totals["byte_matches"] += exact
        totals["byte_mismatches"] += len(mismatches)
        totals["unique_source_lines"] += status_counts["UNIQUE"]
        totals["ambiguous_source_lines"] += status_counts["AMBIGUOUS"]
        totals["unmatched_source_lines"] += status_counts["NOT_FOUND"]
        totals["functions_with_complete_address_chain"] += int(chain_complete)
        totals["functions_byte_exact"] += int(not mismatches and chain_complete)
        function_rows.append({
            "function_id": function_id,
            "instruction_count": len(enriched),
            "source_line_match_counts": {
                name: status_counts.get(name, 0)
                for name in ("UNIQUE", "AMBIGUOUS", "NOT_FOUND")
            },
            "byte_match_count": exact,
            "byte_mismatch_pcs": mismatches,
            "missing_listing_pcs": missing_listing,
            "missing_reference_bin_pcs": missing_bin,
            "missing_source_statement_pcs": missing_statement,
            "address_chain_complete": chain_complete,
            "byte_exact": not mismatches and chain_complete,
            "records": enriched,
        })

    return {
        "schema": "openj7-source-linkage-batch/v1",
        "method": "CFG instruction PC → ASEM listing row/source statement → reference BIN PC/bytes",
        "summary": dict(totals),
        "semantic_spec_linkage": {
            "status": "not recalculated by this mechanical audit",
            "current_ledger": "OQ-LINK-001 remains the source of normative SPEC linkage count",
        },
        "limitations": [
            "Physical source-statement matches may be ambiguous or absent; these counts are retained per instruction.",
            "The reference BIN contains a known EX1 vector difference at 0x0013 (ASEM LJMP versus BIN RETI); it remains visible as a byte mismatch, not silently normalized.",
            "Address-chain coverage does not establish algorithm semantics or a normative SPEC contract.",
        ],
        "functions": function_rows,
    }


def render_report(result: dict[str, Any], cfg_path: Path, listing_path: Path, disasm_path: Path, bin_path: Path) -> str:
    summary = result["summary"]
    lines = [
        "# Пакетный source/listing/BIN crosswalk",
        "",
        f"CFG-функций: {summary['functions']}; инструкций: {summary['instructions']}; полные адресные цепочки: {summary['functions_with_complete_address_chain']}/{summary['functions']}; побайтно точные функции: {summary['functions_byte_exact']}/{summary['functions']}.",
        f"Сопоставление физических source-строк: уникальные {summary['unique_source_lines']}, неоднозначные {summary['ambiguous_source_lines']}, отсутствующие {summary['unmatched_source_lines']}; байты BIN/listing совпали {summary['byte_matches']}, расходятся {summary['byte_mismatches']}.",
        "",
        f"Входы: `{cfg_path}`, `{listing_path}`, `{disasm_path}`, `{bin_path}`.",
        "Нормативное SPEC-сопоставление не пересчитывается этим отчётом; `OQ-LINK-001` остаётся отдельным gate.",
        "",
        "| CFG function | Instructions | Unique source | Ambiguous | Not found | Byte mismatch PCs | Address chain |",
        "|---|---:|---:|---:|---:|---|---|",
    ]
    for function in result["functions"]:
        source = function["source_line_match_counts"]
        mismatches = ", ".join(function["byte_mismatch_pcs"]) or "—"
        lines.append(
            f"| `{function['function_id']}` | {function['instruction_count']} | {source['UNIQUE']} | {source['AMBIGUOUS']} | {source['NOT_FOUND']} | {mismatches} | {'complete' if function['address_chain_complete'] else 'partial'} |"
        )
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cfg", type=Path, default=GENERATED / "cfg.json")
    parser.add_argument("--disasm", type=Path, default=GENERATED / "disasm.lst")
    parser.add_argument("--listing", type=Path, default=GENERATED / "asem-candidate.lst")
    parser.add_argument("--source-root", type=Path, default=DEFAULT_SOURCE_ROOT)
    parser.add_argument("--bin", type=Path, default=Path(read_json(GENERATED / "source-image-audit.json")["reference_bin"]))
    parser.add_argument("--json-out", type=Path, default=GENERATED / "source-linkage-batch.json")
    parser.add_argument("--report-out", type=Path, default=GENERATED / "source-linkage-batch.md")
    args = parser.parse_args()

    cfg = read_json(args.cfg)
    disasm = read_disasm(args.disasm)
    listing_text = args.listing.read_text(encoding="cp1252", errors="replace")
    result = build_batch(cfg, disasm, listing_text, args.source_root)
    result["inputs"] = {
        "cfg_sha256": _sha256(args.cfg),
        "disasm_sha256": _sha256(args.disasm),
        "listing_sha256": _sha256(args.listing),
        "reference_bin_sha256": _sha256(args.bin),
        "source_files": [
            {"path": path.name, "sha256": _sha256(path)}
            for path in sorted(args.source_root.glob("*.asm"))
        ],
    }
    atomic_write(args.json_out, json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    atomic_write(args.report_out, render_report(result, args.cfg, args.listing, args.disasm, args.bin))
    summary = result["summary"]
    print(
        f"OK: functions={summary['functions']} address-chain="
        f"{summary['functions_with_complete_address_chain']}/{summary['functions']} "
        f"byte-exact={summary['functions_byte_exact']}/{summary['functions']} "
        f"mismatches={summary['byte_mismatches']}"
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
