#!/usr/bin/env python3
"""Связывает именованные RAM-операнды ASM с CFG-владельцами BIN."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

from _common import (
    DEFAULT_BIN,
    GENERATED,
    atomic_write,
    read_disasm,
    read_json,
    sha256,
    write_json,
)
from source_image_audit import (
    DEFAULT_ASEM_ROOT,
    DEFAULT_SOURCE_ROOT,
    assemble_candidate,
    parse_listing_instructions,
    parse_listing_symbols,
)


ACCESS_ROLES = {
    "read": {"read"},
    "write": {"write"},
    "read-write": {"read", "write"},
}


def _number(value: Any) -> int:
    return int(value, 16) if isinstance(value, str) and value.lower().startswith("0x") else int(value)


def _symbol_token(name: str, bit_index: int | None) -> str:
    return name.upper() + (f".{bit_index}" if bit_index is not None else "")


def _statement_uses_symbol(
    statement: str,
    mnemonic: str,
    token: str,
) -> bool:
    parts = statement.strip().split(None, 1)
    if not parts or parts[0].rstrip(":").lower() != mnemonic.lower():
        return False
    if not token or token.startswith("#"):
        return False
    expected = token.upper()

    return re.search(
        rf"(?<![A-Z0-9_.$]){re.escape(expected)}(?![A-Z0-9_.$])",
        statement.upper(),
    ) is not None


def _instruction_access_matches(
    address: int,
    value: int,
    bit_index: int | None,
    access: str,
    reference_rows: dict[int, dict[str, Any]],
) -> bool:
    row = reference_rows.get(address)
    if row is None or "direct_access" not in row:
        return True

    if bit_index is None:
        expected_address = value
        expected_kind = "byte"
    elif 0x20 <= value <= 0x2F:
        expected_address = (value - 0x20) * 8 + bit_index
        expected_kind = "bit"
    elif 0x80 <= value <= 0xF8 and value % 8 == 0:
        expected_address = value + bit_index
        expected_kind = "bit"
    else:
        return False

    observed_roles: set[str] = set()
    for operand in row.get("direct_access", []):
        if _number(operand.get("address", -1)) != expected_address:
            continue
        if operand.get("kind") != expected_kind:
            continue
        mode = str(operand.get("mode", "")).upper().replace("/", "")
        if "R" in mode:
            observed_roles.add("read")
        if "W" in mode:
            observed_roles.add("write")
    return ACCESS_ROLES[access].issubset(observed_roles)


def _nearest_label_sets(
    listing_instructions: list[dict[str, Any]],
    listing_symbols: list[dict[str, Any]],
) -> dict[int, set[str]]:
    symbols_by_pc: dict[int, set[str]] = defaultdict(set)
    for symbol in listing_symbols:
        symbols_by_pc[_number(symbol["assembled_address"])].add(
            str(symbol["label"]).upper()
        )
    ordered_pcs = sorted(symbols_by_pc)
    result: dict[int, set[str]] = {}
    symbol_index = -1
    active_pc: int | None = None
    for row in sorted(listing_instructions, key=lambda item: _number(item["address"])):
        address = _number(row["address"])
        while symbol_index + 1 < len(ordered_pcs) and ordered_pcs[symbol_index + 1] <= address:
            symbol_index += 1
            active_pc = ordered_pcs[symbol_index]
        result[address] = symbols_by_pc.get(active_pc, set()) if active_pc is not None else set()
    return result


def _instruction_byte_match(
    address: int,
    candidate: dict[int, int],
    reference_rows: dict[int, dict[str, Any]],
    listing_rows: dict[int, dict[str, Any]],
    reference_bin: bytes | None,
) -> bool:
    source_row = listing_rows.get(address)
    decoded_row = reference_rows.get(address)
    expected_row = source_row or decoded_row
    if expected_row is None:
        return False
    expected = bytes(expected_row.get("bytes", []))
    if not expected or any(address + offset not in candidate for offset in range(len(expected))):
        return False
    candidate_bytes = bytes(candidate[address + offset] for offset in range(len(expected)))
    if candidate_bytes != expected:
        return False
    if reference_bin is not None:
        actual = reference_bin[address:address + len(expected)]
        if actual != expected:
            return False
        return decoded_row is None or bytes(decoded_row.get("bytes", [])) == actual
    return decoded_row is not None and bytes(decoded_row.get("bytes", [])) == expected


def _call_graph_contexts(cfg: dict[str, Any]) -> dict[str, list[str]]:
    functions = cfg.get("functions", [])
    entry_to_id = {
        _number(function["entry"]): function["id"]
        for function in functions
        if function.get("entry") is not None and function.get("id")
    }
    calls: dict[str, set[str]] = {function["id"]: set() for function in functions if function.get("id")}
    roots: dict[str, set[str]] = defaultdict(set)
    for function in functions:
        function_id = function.get("id")
        if not function_id:
            continue
        # Tail jumps still transfer control to the destination function, so
        # they must carry the caller's root context just like CALL edges.
        for target in function.get("calls", []) + function.get("tail_calls", []):
            callee = entry_to_id.get(_number(target))
            if callee:
                calls[function_id].add(callee)
        for vector in function.get("vector_roots", []):
            vector_address = _number(vector)
            roots[function_id].add(
                "reset" if vector_address == 0 else f"vector:0x{vector_address:04X}"
            )

    contexts: dict[str, set[str]] = defaultdict(set)
    for root_function, root_names in roots.items():
        pending = [root_function]
        visited: set[str] = set()
        while pending:
            function_id = pending.pop()
            if function_id in visited:
                continue
            visited.add(function_id)
            contexts[function_id].update(root_names)
            pending.extend(calls.get(function_id, set()) - visited)
    return {function_id: sorted(items) for function_id, items in contexts.items()}


def _root_call_graph_summary(
    cfg: dict[str, Any], contexts: dict[str, list[str]]
) -> dict[str, Any]:
    """Summarize static membership without presenting it as runtime order."""
    function_ids = {
        function["id"] for function in cfg.get("functions", [])
        if function.get("id")
    }
    root_names = sorted({
        root for function_roots in contexts.values() for root in function_roots
    })
    reset_functions = {
        function_id for function_id in function_ids
        if "reset" in contexts.get(function_id, [])
    }
    vector_roots = [root for root in root_names if root != "reset"]
    vector_functions = {
        function_id for function_id in function_ids
        if any(root in contexts.get(function_id, []) for root in vector_roots)
    }
    return {
        "function_count": len(function_ids),
        "vector_root_count": len(vector_roots),
        "reachable_function_count_by_root": {
            root: sum(root in contexts.get(function_id, []) for function_id in function_ids)
            for root in root_names
        },
        "reset_reachable_function_count": len(reset_functions),
        "vector_reachable_function_count": len(vector_functions),
        "shared_reset_vector_function_count": len(reset_functions & vector_functions),
        "reset_only_function_count": len(reset_functions - vector_functions),
        "vector_only_function_count": len(vector_functions - reset_functions),
        "unreachable_function_count": len(function_ids - reset_functions - vector_functions),
    }


def _owners_at_label(
    label: str,
    symbols_by_label: dict[str, list[int]],
    instruction_owners: dict[str, list[str]],
    reference_rows: dict[int, dict[str, Any]],
    listing_rows: dict[int, dict[str, Any]],
    candidate: dict[int, int],
    reference_bin: bytes | None,
) -> tuple[list[str], list[int]]:
    addresses = symbols_by_label.get(label.upper(), [])
    functions: set[str] = set()
    valid_addresses: list[int] = []
    for address in addresses:
        if not _instruction_byte_match(
            address, candidate, reference_rows, listing_rows, reference_bin
        ):
            continue
        valid_addresses.append(address)
        functions.update(instruction_owners.get(f"0x{address:04X}", []))
    return sorted(functions), sorted(set(valid_addresses))


def _access_event(
    *,
    symbol: str,
    value: int,
    access: str,
    bit_index: int | None,
    provenance: str,
    source: dict[str, Any],
    label_candidate_pcs: list[int],
    listing_candidate_pcs: list[int],
    candidate_pcs: list[int],
    function_ids: set[str],
    root_contexts: dict[str, list[str]],
    mapping_status: str,
    mapping_basis: str | None = None,
) -> dict[str, Any]:
    token = _symbol_token(symbol, bit_index)
    return {
        "symbol": symbol,
        "storage_address": f"0x{value:02X}",
        "bit_index": bit_index,
        "bit_address": (value - 0x20) * 8 + bit_index
        if bit_index is not None and 0x20 <= value <= 0x2F else None,
        "token": token,
        "access": access,
        "provenance": provenance,
        "source": source,
        "label_candidate_pcs": [
            f"0x{address:04X}" for address in sorted(set(label_candidate_pcs))
        ],
        "listing_candidate_pcs": [
            f"0x{address:04X}" for address in sorted(set(listing_candidate_pcs))
        ],
        "candidate_pcs": [f"0x{address:04X}" for address in sorted(set(candidate_pcs))],
        "function_ids": sorted(function_ids),
        "mapping_basis": mapping_basis,
        "root_contexts": sorted({
            context
            for function_id in function_ids
            for context in root_contexts.get(function_id, [])
        }),
        "mapping_status": mapping_status,
        "unmapped_reason": (
            None if function_ids
            else "no-active-listing-label" if not label_candidate_pcs
            else "active-label-no-statement-match" if not listing_candidate_pcs
            else "instruction-byte-mismatch" if not candidate_pcs
            else "cfg-owner-not-found"
        ),
    }


def build(
    cfg: dict[str, Any],
    xref: dict[str, Any],
    listing_instructions: list[dict[str, Any]],
    listing_symbols: list[dict[str, Any]],
    candidate: dict[int, int],
    reference_disasm: list[dict[str, Any]],
    reference_bin: bytes | None = None,
) -> dict[str, Any]:
    """Build conservative per-cell source-reference and CFG-owner candidates."""
    instruction_owners = cfg.get("instruction_owner", {})
    reference_rows = {row["address"]: row for row in reference_disasm}
    listing_rows = {_number(row["address"]): row for row in listing_instructions}
    label_contexts = _nearest_label_sets(listing_instructions, listing_symbols)
    symbols_by_label: dict[str, list[int]] = defaultdict(list)
    for symbol in listing_symbols:
        symbols_by_label[str(symbol["label"]).upper()].append(
            _number(symbol["assembled_address"])
        )
    for label in symbols_by_label:
        symbols_by_label[label] = sorted(set(symbols_by_label[label]))

    root_contexts = _call_graph_contexts(cfg)
    root_call_graph_summary = _root_call_graph_summary(cfg, root_contexts)
    events: list[dict[str, Any]] = []
    ignored_nonmemory_references = 0

    for symbol_entry in xref.get("symbols", []):
        name = str(symbol_entry["name"])
        value = _number(symbol_entry["value"])
        for reference in symbol_entry.get("references", []):
            if reference.get("macro_definition"):
                continue
            access = str(reference.get("access", "unknown"))
            operand = str(reference.get("operand", ""))
            if access not in ACCESS_ROLES or operand.lstrip().startswith("#"):
                ignored_nonmemory_references += 1
                continue
            label = str(reference.get("label", "")).upper()
            mnemonic = str(reference.get("mnemonic", ""))
            bit_index = reference.get("bit_index")
            token = _symbol_token(name, bit_index)
            label_candidate_pcs = symbols_by_label.get(label, [])
            matching_rows = [
                row for row in listing_instructions
                if label in label_contexts.get(_number(row["address"]), set())
                and _statement_uses_symbol(
                    row["source_statement"], mnemonic, token
                )
                and _instruction_access_matches(
                    _number(row["address"]), value, bit_index, access, reference_rows
                )
            ]
            mapping_basis = "active-label-context+statement" if matching_rows else None
            if not matching_rows and label_candidate_pcs:
                label_function_ids = {
                    function_id
                    for pc in label_candidate_pcs
                    if _instruction_byte_match(
                        pc, candidate, reference_rows, listing_rows, reference_bin
                    )
                    for function_id in instruction_owners.get(f"0x{pc:04X}", [])
                }
                if label_function_ids:
                    matching_rows = [
                        row for row in listing_instructions
                        if _statement_uses_symbol(
                            row["source_statement"], mnemonic, token
                        )
                        and _instruction_access_matches(
                            _number(row["address"]), value, bit_index,
                            access, reference_rows,
                        )
                        and set(instruction_owners.get(
                            f"0x{_number(row['address']):04X}", []
                        )).intersection(label_function_ids)
                    ]
                    if matching_rows:
                        mapping_basis = "label-function+statement"
            listing_candidate_pcs = [_number(row["address"]) for row in matching_rows]
            matched_pcs = [
                _number(row["address"])
                for row in matching_rows
                if _instruction_byte_match(
                    _number(row["address"]), candidate, reference_rows,
                    listing_rows, reference_bin,
                )
            ]
            functions = {
                function_id
                for pc in matched_pcs
                for function_id in instruction_owners.get(f"0x{pc:04X}", [])
            }
            status = (
                "unmapped" if not functions
                else "function-mapped" if len(functions) == 1
                else "multi-function-ambiguous"
            )
            events.append(_access_event(
                symbol=name,
                value=value,
                access=access,
                bit_index=bit_index,
                provenance="direct-source-reference",
                source={
                    "file": reference.get("file"),
                    "line": reference.get("line"),
                    "label": reference.get("label"),
                    "mnemonic": mnemonic,
                    "operand": operand,
                },
                label_candidate_pcs=label_candidate_pcs,
                listing_candidate_pcs=listing_candidate_pcs,
                candidate_pcs=matched_pcs,
                function_ids=functions,
                root_contexts=root_contexts,
                mapping_status=status,
                mapping_basis=mapping_basis,
            ))

    for reference in xref.get("macro_expansion_references", []):
        name = str(reference["symbol"])
        value = _number(reference["value"])
        access = str(reference.get("access", "unknown"))
        expanded = reference.get("expanded_statement", {})
        operand = str(expanded.get("operand", ""))
        if access not in ACCESS_ROLES or operand.lstrip().startswith("#"):
            ignored_nonmemory_references += 1
            continue
        bit_index = reference.get("bit_index")
        token = _symbol_token(name, bit_index)
        callsite = reference.get("callsite", {})
        callsite_label = str(callsite.get("label", "")).upper()
        callsite_functions, callsite_pcs = _owners_at_label(
            callsite_label, symbols_by_label, instruction_owners,
            reference_rows, listing_rows, candidate, reference_bin,
        )
        callsite_function_set = set(callsite_functions)
        macro_entry_label = str(reference.get("definition_entry_label") or "").upper()
        macro_entry_functions, macro_entry_pcs = _owners_at_label(
            macro_entry_label, symbols_by_label, instruction_owners,
            reference_rows, listing_rows, candidate, reference_bin,
        )
        owner_function_set = (
            set(macro_entry_functions) if macro_entry_functions
            else callsite_function_set
        )
        mnemonic = str(expanded.get("mnemonic", ""))
        matching_rows = [
            row for row in listing_instructions
            if _statement_uses_symbol(
                row["source_statement"], mnemonic, token
            )
            and _instruction_access_matches(
                _number(row["address"]), value, bit_index, access, reference_rows
            )
            and set(instruction_owners.get(
                f"0x{_number(row['address']):04X}", []
            )).intersection(owner_function_set)
        ]
        listing_candidate_pcs = [_number(row["address"]) for row in matching_rows]
        matched_pcs = [
            _number(row["address"])
            for row in matching_rows
            if _instruction_byte_match(
                _number(row["address"]), candidate, reference_rows,
                listing_rows, reference_bin,
            )
        ]
        functions = {
            function_id
            for pc in matched_pcs
            for function_id in instruction_owners.get(f"0x{pc:04X}", [])
        }
        status = (
            "unmapped" if not functions
            else "function-mapped" if len(functions) == 1
            else "multi-function-ambiguous"
        )
        events.append(_access_event(
            symbol=name,
            value=value,
            access=access,
            bit_index=bit_index,
            provenance="active-macro-expansion-candidate",
            source={
                "callsite": callsite,
                "macro_chain": reference.get("macro_chain", []),
                "expanded_statement": expanded,
                "definition_entry_label": macro_entry_label or None,
                "definition_entry_function_ids": macro_entry_functions,
                "definition_entry_pcs": [f"0x{pc:04X}" for pc in macro_entry_pcs],
                "callsite_function_ids": callsite_functions,
                "callsite_pcs": [f"0x{pc:04X}" for pc in callsite_pcs],
            },
            label_candidate_pcs=symbols_by_label.get(callsite_label, []),
            listing_candidate_pcs=listing_candidate_pcs,
            candidate_pcs=matched_pcs,
            function_ids=functions,
            root_contexts=root_contexts,
            mapping_status=status,
            mapping_basis=(
                "definition-entry-function+expanded-statement"
                if listing_candidate_pcs and macro_entry_functions
                else "callsite-function+expanded-statement"
                if listing_candidate_pcs else None
            ),
        ))

    cells: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for event in events:
        cells[_number(event["storage_address"])].append(event)

    memory_cells = []
    for address, references in sorted(cells.items()):
        read_functions: set[str] = set()
        write_functions: set[str] = set()
        for reference in references:
            roles = ACCESS_ROLES[reference["access"]]
            if "read" in roles:
                read_functions.update(reference["function_ids"])
            if "write" in roles:
                write_functions.update(reference["function_ids"])
        reader_roots = sorted({
            context
            for function_id in read_functions
            for context in root_contexts.get(function_id, [])
        })
        writer_roots = sorted({
            context
            for function_id in write_functions
            for context in root_contexts.get(function_id, [])
        })
        all_roots = sorted(set(reader_roots).union(writer_roots))
        reader_has_interrupt_root = any(
            context.startswith("vector:") for context in reader_roots
        )
        writer_has_interrupt_root = any(
            context.startswith("vector:") for context in writer_roots
        )
        handoff_directions = []
        if "reset" in writer_roots and reader_has_interrupt_root:
            handoff_directions.append("reset-write-to-interrupt-read")
        if writer_has_interrupt_root and "reset" in reader_roots:
            handoff_directions.append("interrupt-write-to-reset-read")
        memory_cells.append({
            "storage_address": f"0x{address:02X}",
            "addressing_note": (
                (
                    "fixed direct internal-RAM byte in the register-bank range; "
                    "PSW.RS selects the bank only for R0-R7 register-mode operands"
                ) if address < 0x20
                else "direct internal-data byte candidate" if address < 0x80
                else "direct address 0x80..0xFF may denote an SFR; indirect-IDATA aliases are not resolved here"
            ),
            "symbol_aliases": sorted({reference["symbol"] for reference in references}),
            "reference_count": len(references),
            "direct_reference_count": sum(
                reference["provenance"] == "direct-source-reference" for reference in references
            ),
            "macro_reference_count": sum(
                reference["provenance"] == "active-macro-expansion-candidate" for reference in references
            ),
            "reader_function_ids": sorted(read_functions),
            "writer_function_ids": sorted(write_functions),
            "reader_root_contexts": reader_roots,
            "writer_root_contexts": writer_roots,
            "root_contexts": all_roots,
            "reset_and_interrupt_root_candidate": (
                0x00 <= address < 0x80
                and "reset" in all_roots
                and any(context.startswith("vector:") for context in all_roots)
            ),
            "cross_root_dataflow_candidate": bool(
                0x00 <= address < 0x80 and handoff_directions
            ),
            "cross_root_handoff_directions": handoff_directions,
            "unmapped_reference_count": sum(
                not reference["function_ids"] for reference in references
            ),
            "references": references,
        })

    mapped = sum(bool(event["function_ids"]) for event in events)
    unique_owner_count = sum(len(event["function_ids"]) == 1 for event in events)
    ambiguous_owner_count = sum(len(event["function_ids"]) > 1 for event in events)
    direct_count = sum(event["provenance"] == "direct-source-reference" for event in events)
    macro_count = sum(event["provenance"] == "active-macro-expansion-candidate" for event in events)
    unmapped_reason_counts = {
        reason: sum(event["unmapped_reason"] == reason for event in events)
        for reason in sorted({
            event["unmapped_reason"] for event in events if event["unmapped_reason"]
        })
    }
    unmapped_by_source_file: dict[str, dict[str, int]] = defaultdict(
        lambda: defaultdict(int)
    )
    for event in events:
        reason = event["unmapped_reason"]
        if reason is None:
            continue
        source = event["source"]
        source_file = source.get("file") or source.get("callsite", {}).get("file")
        unmapped_by_source_file[str(source_file or "<unknown>")][reason] += 1
    return {
        "schema": "openj7-source-ram-owner-audit/v5",
        "source_file_fingerprints": xref.get("source_files", []),
        "source_xref_schema": xref.get("schema"),
        "reference_disasm_instruction_count": len(reference_disasm),
        "cfg_function_count": len(cfg.get("functions", [])),
        "static_root_call_graph_summary": root_call_graph_summary,
        "storage_cell_count": len(memory_cells),
        "reset_and_interrupt_root_candidate_count": sum(
            cell["reset_and_interrupt_root_candidate"] for cell in memory_cells
        ),
        "cross_root_dataflow_candidate_count": sum(
            cell["cross_root_dataflow_candidate"] for cell in memory_cells
        ),
        "reference_count": len(events),
        "mapped_reference_count": mapped,
        "unique_owner_reference_count": unique_owner_count,
        "ambiguous_owner_reference_count": ambiguous_owner_count,
        "unmapped_reference_count": len(events) - mapped,
        "unmapped_reason_counts": unmapped_reason_counts,
        "unmapped_by_source_file": {
            source_file: dict(sorted(reasons.items()))
            for source_file, reasons in sorted(unmapped_by_source_file.items())
        },
        "direct_reference_count": direct_count,
        "macro_reference_count": macro_count,
        "ignored_nonmemory_reference_count": ignored_nonmemory_references,
        "memory_cells": memory_cells,
        "limitations": [
            "Owner candidates require an ASEM-label/statement match and exact instruction-byte equality with the reference BIN. When reachable disassembly provides direct_access metadata, the decoded direct address and R/W role must also match the source xref; repeated CFG contexts remain visible rather than being guessed away.",
            "The direct_access cross-check is unavailable for instructions absent from reachable disassembly; those rows are not assigned a function owner unless CFG ownership independently exists.",
            "Unmapped reasons distinguish absent active labels, labels without a matching source statement, instruction-byte mismatches, and missing CFG owners; they do not identify why source and the selected candidate differ.",
            "Macro references use an active definition-entry label when available; otherwise they fall back to the call-site CFG owner. In either case, the expanded statement and reference-BIN bytes must match. Compile-time conditions inside macro bodies are not evaluated by the textual xref.",
            "This report inventories named direct and macro-expanded RAM operands only. Numeric operands, computed pointers, indirect alias resolution, state lifetimes, execution order, atomicity, and natural reachability require separate evidence.",
            "Direct operands at 0x00..0x1F address fixed lower-IDATA bytes in the register-bank region; PSW.RS selects the physical byte only for R0-R7 register-mode operands. This audit counts its named direct operands, but does not join register-mode or indirect-IDATA aliases to them. A direct address at or above 0x80 can address an SFR; this audit does not reinterpret it as upper IDATA.",
            "Root membership follows both direct CALL and tail-jump edges in the current CFG; it is static reachability and does not prove an execution path, chronology, or interrupt overlap. The reset root includes the reset-root function's foreground loop, not only boot-time execution.",
        ],
    }


def markdown(model: dict[str, Any]) -> str:
    mapping_basis_counts: dict[str, int] = defaultdict(int)
    for cell in model["memory_cells"]:
        for reference in cell["references"]:
            basis = reference.get("mapping_basis") or "no statement candidate"
            mapping_basis_counts[basis] += 1
    lines = [
        "# Владельцы именованных RAM-операндов: source/CFG crosswalk",
        "",
        "> Автоматический индекс источников и кандидатов владельцев. Он не является временным графом состояния и не доказывает совместное выполнение.",
        "",
        f"Ячеек: {model['storage_cell_count']}; ссылок: {model['reference_count']}; однозначный владелец: {model['unique_owner_reference_count']}; неоднозначные владельцы: {model['ambiguous_owner_reference_count']}; без CFG-владельца: {model['unmapped_reference_count']}.",
        (
            "Статическая достижимость по root-call graph: reset — "
            f"{model['static_root_call_graph_summary']['reset_reachable_function_count']} функций; "
            f"объединение {model['static_root_call_graph_summary']['vector_root_count']} "
            "interrupt/vector roots — "
            f"{model['static_root_call_graph_summary']['vector_reachable_function_count']}; "
            f"общие — {model['static_root_call_graph_summary']['shared_reset_vector_function_count']}, "
            f"только reset — {model['static_root_call_graph_summary']['reset_only_function_count']}, "
            f"только vectors — {model['static_root_call_graph_summary']['vector_only_function_count']}, "
            f"без root — {model['static_root_call_graph_summary']['unreachable_function_count']}. "
            "Это не хронология выполнения: reset-root включает основной цикл."
        ),
        f"Direct IDATA cells с reset и interrupt root-контекстами: {model['reset_and_interrupt_root_candidate_count']} (кандидаты для аудита, не доказательство совместного исполнения).",
        f"Из них cross-root read/write candidates: {model['cross_root_dataflow_candidate_count']}.",
        f"Прямые ссылки: {model['direct_reference_count']}; раскрытия макросов: {model['macro_reference_count']}; константные/не-memory ссылки исключены: {model['ignored_nonmemory_reference_count']}.",
        "Причины непривязки: " + (", ".join(
            f"`{reason}` — {count}"
            for reason, count in sorted(model["unmapped_reason_counts"].items())
        ) or "—") + ".",
        "Основания statement-scope: " + ", ".join(
            f"`{basis}` — {count}"
            for basis, count in sorted(mapping_basis_counts.items())
        ) + ". Кандидат также сверяется с прямым адресом и ролью R/W в disassembler `direct_access`, когда эта метаинформация есть; function owner присваивается только после точного совпадения байтов reference BIN.",
        "",
        "| Storage address | Имена/алиасы | Read functions / roots | Write functions / roots | Handoff candidates | Ссылки без владельца |",
        "|---:|---|---|---|---|---:|",
    ]
    for cell in model["memory_cells"]:
        lines.append(
            f"| `{cell['storage_address']}` | {', '.join(f'`{name}`' for name in cell['symbol_aliases'])} "
            f"({cell['addressing_note']}) | {', '.join(cell['reader_function_ids']) or '—'} "
            f"/ {', '.join(cell['reader_root_contexts']) or '—'} "
            f"| {', '.join(cell['writer_function_ids']) or '—'} "
            f"/ {', '.join(cell['writer_root_contexts']) or '—'} "
            f"| {', '.join(cell['cross_root_handoff_directions']) or '—'} "
            f"| {cell['unmapped_reference_count']} |"
        )
    lines.extend(["", "## Ограничения", ""])
    lines.extend(f"- {limitation}" for limitation in model["limitations"])
    reason_columns = sorted(model["unmapped_reason_counts"])
    if model["unmapped_by_source_file"]:
        lines.extend([
            "",
            "## Непривязанные ссылки по исходному модулю",
            "",
            "| Source file | " + " | ".join(reason_columns) + " |",
            "|---|" + "---:|" * len(reason_columns),
        ])
        for source_file, reasons in model["unmapped_by_source_file"].items():
            lines.append(
                "| `" + source_file + "` | "
                + " | ".join(str(reasons.get(reason, 0)) for reason in reason_columns)
                + " |"
            )
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cfg", type=Path, default=GENERATED / "cfg.json")
    parser.add_argument("--bin", type=Path, default=DEFAULT_BIN)
    parser.add_argument("--disasm", type=Path, default=GENERATED / "disasm.lst")
    parser.add_argument("--xref", type=Path, default=GENERATED / "source-xref.json")
    parser.add_argument("--source-root", type=Path, default=DEFAULT_SOURCE_ROOT)
    parser.add_argument("--asem-root", type=Path, default=DEFAULT_ASEM_ROOT)
    parser.add_argument("--out", type=Path, default=GENERATED / "source-ram-owner-audit.json")
    parser.add_argument("--md", type=Path, default=GENERATED / "source-ram-owner-audit.md")
    args = parser.parse_args()

    candidate, _labels, hashes, listing_text = assemble_candidate(args.source_root, args.asem_root)
    model = build(
        read_json(args.cfg),
        read_json(args.xref),
        parse_listing_instructions(listing_text),
        parse_listing_symbols(listing_text),
        candidate,
        read_disasm(args.disasm),
        args.bin.read_bytes(),
    )
    model["assembler_inputs"] = hashes
    model["reference_bin_sha256"] = sha256(args.bin)
    write_json(args.out, model)
    atomic_write(args.md, markdown(model))
    print(
        f"OK: {model['storage_cell_count']} RAM cells; "
        f"{model['mapped_reference_count']}/{model['reference_count']} owner references -> {args.out}"
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
