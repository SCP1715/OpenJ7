#!/usr/bin/env python3
"""Сопоставляет косвенные IDATA-операнды с CFG-контекстами reference BIN."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from _common import DEFAULT_BIN, GENERATED, atomic_write, read_disasm, read_json, sha256, write_json
from source_image_audit import (
    DEFAULT_ASEM_ROOT,
    DEFAULT_SOURCE_ROOT,
    assemble_candidate,
    parse_listing_instructions,
    parse_listing_symbols,
)
from source_indirect_audit import (
    DEFAULT_OVERRIDES,
    build as build_indirect,
    extract_macro_instruction_sequences,
)
from source_ram_owner_audit import (
    _call_graph_contexts,
    _instruction_byte_match,
    _nearest_label_sets,
    _number,
)
from source_xref import _split_arguments


DEFAULT_CFG = GENERATED / "cfg.json"
DEFAULT_DISASM = GENERATED / "disasm.lst"
DEFAULT_OUT = GENERATED / "source-indirect-owner-audit.json"
DEFAULT_MD = GENERATED / "source-indirect-owner-audit.md"
STATEMENT_RE = re.compile(r"^\s*([A-Za-z][A-Za-z0-9]*)\s*(.*?)\s*$")


def _normalize_operand(value: str) -> str:
    return re.sub(r"\s+", "", value).upper()


def _statement_signature(statement: str) -> tuple[str, tuple[str, ...]] | None:
    match = STATEMENT_RE.match(statement.split(";", 1)[0].strip())
    if not match:
        return None
    operands = _split_arguments(match.group(2))
    return match.group(1).lower(), tuple(_normalize_operand(op) for op in operands)


def _site_signature(site: dict[str, Any]) -> tuple[str, tuple[str, ...]]:
    return (
        str(site["mnemonic"]).lower(),
        tuple(_normalize_operand(str(op)) for op in site["operands"]),
    )


def _indirect_access_role(site: dict[str, Any]) -> str:
    """Отделяет очистку и сериализацию ответа от runtime-передачи данных."""
    file_name = str(site.get("file", "")).replace("\\", "/").lower()
    label = str(site.get("label") or "").lower()
    signature = _site_signature(site)
    if (
        file_name == "j7es.asm"
        and label in {"code_25f2", "code_25f8"}
        and signature == ("mov", ("@R0", "#0"))
    ):
        return "startup-clear"
    if (
        file_name == "j7es.asm"
        and label == "code_c2ad"
        and signature == ("mov", ("A", "@R0"))
    ):
        return "response-serialization"
    return "runtime-data-access"


def _subsequence_starts(
    listing_signatures: list[tuple[str, tuple[str, ...]] | None],
    macro_sequence: list[tuple[str, tuple[str, ...]]],
) -> list[int]:
    width = len(macro_sequence)
    if not width:
        return []
    return [
        start
        for start in range(len(listing_signatures) - width + 1)
        if listing_signatures[start:start + width] == macro_sequence
    ]


def _root_handoff_candidates(sites: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Сводит косвенные адреса к потенциальным межконтекстным R/W-парам."""
    cells: dict[int, dict[str, set[str]]] = defaultdict(
        lambda: {
            "reader_roots": set(),
            "writer_roots": set(),
            "reader_sites": set(),
            "writer_sites": set(),
        }
    )
    for site in sites:
        if (
            site.get("address_space") != "IDATA"
            or site.get("owner_status") not in {"unique-cfg-owner", "ambiguous-cfg-owner"}
            or site.get("indirect_access_role", "runtime-data-access") != "runtime-data-access"
        ):
            continue
        access = str(site.get("access", ""))
        if access not in {"read", "write", "read-write"}:
            continue
        site_ref = f"{site['file']}:{site['line']}"
        for start, end in site.get("target_ranges", []):
            for address in range(int(start), int(end) + 1):
                cell = cells[address]
                if access in {"read", "read-write"}:
                    cell["reader_sites"].add(site_ref)
                    cell["reader_roots"].update(site.get("root_contexts", []))
                if access in {"write", "read-write"}:
                    cell["writer_sites"].add(site_ref)
                    cell["writer_roots"].update(site.get("root_contexts", []))

    result = []
    for address, cell in sorted(cells.items()):
        flows = [
            {"writer_root": writer, "reader_root": reader}
            for writer in sorted(cell["writer_roots"])
            for reader in sorted(cell["reader_roots"])
            if writer != reader
        ]
        if not flows:
            continue
        result.append({
            "address": f"0x{address:02X}",
            "writer_roots": sorted(cell["writer_roots"]),
            "reader_roots": sorted(cell["reader_roots"]),
            "potential_flows": flows,
            "writer_sites": sorted(cell["writer_sites"]),
            "reader_sites": sorted(cell["reader_sites"]),
        })
    return result


def build(
    indirect_model: dict[str, Any],
    cfg: dict[str, Any],
    listing_instructions: list[dict[str, Any]],
    listing_symbols: list[dict[str, Any]],
    candidate: dict[int, int],
    reference_disasm: list[dict[str, Any]],
    reference_bin: bytes,
    macro_sequences: dict[tuple[str, str], list[tuple[str, tuple[str, ...]]]] | None = None,
) -> dict[str, Any]:
    """Назначает только byte-verified статические CFG-кандидаты."""
    instruction_owners = cfg.get("instruction_owner", {})
    reference_rows = {_number(row["address"]): row for row in reference_disasm}
    listing_rows = {_number(row["address"]): row for row in listing_instructions}
    active_labels = _nearest_label_sets(listing_instructions, listing_symbols)
    root_contexts = _call_graph_contexts(cfg)
    listing_signatures = [
        _statement_signature(str(row.get("source_statement", "")))
        for row in listing_instructions
    ]
    macro_sequences = macro_sequences or {}
    macro_starts = {
        key: _subsequence_starts(listing_signatures, sequence)
        for key, sequence in macro_sequences.items()
    }
    sites: list[dict[str, Any]] = []

    for source_site in indirect_model.get("sites", []):
        site = dict(source_site)
        site["listing_candidate_pcs"] = []
        site["byte_verified_pcs"] = []
        site["cfg_function_ids"] = []
        site["root_contexts"] = []
        site["mapping_basis"] = None
        site["indirect_access_role"] = _indirect_access_role(site)

        if site.get("macro_definition"):
            macro_key = (
                str(site["file"]), str(site.get("macro_name") or "").upper()
            )
            sequence = macro_sequences.get(macro_key)
            instruction_index = site.get("macro_instruction_index")
            if (
                sequence is None
                or instruction_index is None
                or instruction_index >= len(sequence)
                or sequence[instruction_index] != _site_signature(site)
            ):
                site["owner_status"] = "macro-template-needs-expansion-context"
                sites.append(site)
                continue
            starts = macro_starts.get(macro_key, [])
            if not starts:
                site["owner_status"] = "macro-template-no-active-expansion"
                sites.append(site)
                continue
            matching_rows = [
                listing_instructions[start + instruction_index]
                for start in starts
            ]
            site["mapping_basis"] = "exact-full-macro-body-expansion"
        else:
            label = str(site.get("label") or "").upper()
            signature = _site_signature(site)
            matching_rows = [
                row
                for row in listing_instructions
                if label in active_labels.get(_number(row["address"]), set())
                and _statement_signature(str(row.get("source_statement", ""))) == signature
            ]
            site["mapping_basis"] = "active-label-context+instruction"
        site["listing_candidate_pcs"] = [
            f"0x{_number(row['address']):04X}" for row in matching_rows
        ]

        verified = [
            _number(row["address"])
            for row in matching_rows
            if _instruction_byte_match(
                _number(row["address"]), candidate, reference_rows,
                listing_rows, reference_bin,
            )
        ]
        site["byte_verified_pcs"] = [f"0x{pc:04X}" for pc in sorted(set(verified))]
        function_ids = sorted({
            function_id
            for pc in verified
            for function_id in instruction_owners.get(f"0x{pc:04X}", [])
        })
        site["cfg_function_ids"] = function_ids
        site["root_contexts"] = sorted({
            context
            for function_id in function_ids
            for context in root_contexts.get(function_id, [])
        })

        if not matching_rows:
            status = "source-statement-not-in-active-listing"
        elif not verified:
            status = "source-bin-byte-mismatch"
        elif not function_ids:
            status = "byte-verified-without-cfg-owner"
        elif len(function_ids) == 1:
            status = "unique-cfg-owner"
        else:
            status = "ambiguous-cfg-owner"
        site["owner_status"] = status
        sites.append(site)

    counts = Counter(site["owner_status"] for site in sites)
    root_site_counts = Counter(
        context
        for site in sites
        if site["owner_status"] in {"unique-cfg-owner", "ambiguous-cfg-owner"}
        for context in site["root_contexts"]
    )
    handoff_candidates = _root_handoff_candidates(sites)
    return {
        "schema": "openj7-source-indirect-owner-audit/v1",
        "source_indirect_schema": indirect_model["schema"],
        "reference_bin_sha256": indirect_model["reference_bin_sha256"],
        "source_files": indirect_model["source_files"],
        "site_count": len(sites),
        "owner_status_counts": dict(sorted(counts.items())),
        "root_context_site_counts": dict(sorted(root_site_counts.items())),
        "indirect_access_role_counts": dict(sorted(Counter(
            site["indirect_access_role"] for site in sites
        ).items())),
        "indirect_root_handoff_candidates": handoff_candidates,
        "indirect_root_handoff_candidate_count": len(handoff_candidates),
        "sites": sites,
        "limitations": [
            "A CFG owner is assigned only when source label context, normalized instruction statement, ASEM candidate bytes, and raw reference-BIN bytes all match.",
            "The mapping is a static address candidate. A CFG root context does not establish natural reachability, temporal overlap, or a live value lifetime.",
            "Macro sites are mapped only when their complete ordered instruction body occurs in the active ASEM listing; this identifies an expansion, not proof that its call is naturally reached.",
            "A source statement may resolve to multiple CFG functions; all candidates are retained rather than selecting one.",
            "A byte-matching address without a CFG owner is not treated as a byte mismatch or as proof of runtime execution.",
        ],
    }


def markdown(model: dict[str, Any]) -> str:
    lines = [
        "# CFG-владельцы косвенных обращений к IDATA",
        "",
        "> Статический source/ASEM/BIN crosswalk; не доказывает естественное исполнение или lifetime.",
        "",
        f"Operand sites: {model['site_count']}; owner statuses: `{model['owner_status_counts']}`.",
        f"Reference BIN SHA-256: `{model['reference_bin_sha256']}`.",
        "",
        "| Файл:строка | Label / инструкция | Доступ / адресация | Target | CFG-функции | Root-контексты | Роль | Статус |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for site in model["sites"]:
        operands = ",".join(site["operands"])
        ranges = ", ".join(
            f"0x{start:02X}" if start == end else f"0x{start:02X}..0x{end:02X}"
            for start, end in site["target_ranges"]
        ) or "unresolved"
        lines.append(
            f"| `{site['file']}:{site['line']}` | `{site.get('label') or '—'}` / "
            f"`{site['mnemonic']} {operands}` | `{site['access']}` / `{site['address_space']}` | "
            f"{ranges} | {', '.join(site['cfg_function_ids']) or '—'} | "
            f"{', '.join(site['root_contexts']) or '—'} | `{site['indirect_access_role']}` | "
            f"`{site['owner_status']}` |"
        )
    lines.extend([
        "",
        "## Роли обращений",
        "",
        "| Роль | Число sites |",
        "|---|---:|",
    ])
    for role, count in sorted(model["indirect_access_role_counts"].items()):
        lines.append(f"| `{role}` | {count} |")
    lines.extend([
        "",
        "## Косвенные адреса с межконтекстными read/write-кандидатами",
        "",
        f"Runtime-кандидатов адреса: {model['indirect_root_handoff_candidate_count']}. "
        "Очистка при старте и чтение сериализатором ответа здесь исключены; "
        "направления — пересечение root-наборов, не временная или причинная связь.",
        "",
        "| IDATA | Пишущие roots | Читающие roots | Возможные направления | Write sites | Read sites |",
        "|---|---|---|---|---|---|",
    ])
    for item in model["indirect_root_handoff_candidates"]:
        flows = ", ".join(
            f"{edge['writer_root']}→{edge['reader_root']}"
            for edge in item["potential_flows"]
        )
        lines.append(
            f"| `{item['address']}` | {', '.join(item['writer_roots'])} | "
            f"{', '.join(item['reader_roots'])} | {flows} | "
            f"{', '.join(item['writer_sites'])} | {', '.join(item['reader_sites'])} |"
        )
    lines.extend(["", "## Ограничения", "", *[f"- {item}" for item in model["limitations"]], ""])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cfg", type=Path, default=DEFAULT_CFG)
    parser.add_argument("--disasm", type=Path, default=DEFAULT_DISASM)
    parser.add_argument("--source-root", type=Path, default=DEFAULT_SOURCE_ROOT)
    parser.add_argument("--asem-root", type=Path, default=DEFAULT_ASEM_ROOT)
    parser.add_argument("--bin", type=Path, default=DEFAULT_BIN)
    parser.add_argument("--overrides", type=Path, default=DEFAULT_OVERRIDES)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--md", type=Path, default=DEFAULT_MD)
    args = parser.parse_args()

    overrides = json.loads(args.overrides.read_text(encoding="utf-8"))
    indirect = build_indirect(args.source_root, args.bin, overrides)
    candidate, _labels, assembler_inputs, listing_text = assemble_candidate(
        args.source_root, args.asem_root
    )
    model = build(
        indirect,
        read_json(args.cfg),
        parse_listing_instructions(listing_text),
        parse_listing_symbols(listing_text),
        candidate,
        read_disasm(args.disasm),
        args.bin.read_bytes(),
        extract_macro_instruction_sequences(args.source_root),
    )
    model["assembler_inputs"] = assembler_inputs
    model["cfg_sha256"] = sha256(args.cfg)
    model["disasm_sha256"] = sha256(args.disasm)
    write_json(args.out, model)
    atomic_write(args.md, markdown(model))
    print(f"sites={model['site_count']}; owner_status={model['owner_status_counts']}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
