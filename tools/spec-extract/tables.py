#!/usr/bin/env python3
"""Выявляет статически видимые таблицы и XDATA/code lookup sites."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Any

from _common import GENERATED, atomic_write, read_disasm, read_json, write_json


def _cfg_predecessor_bases(
    address: int,
    function_id: str,
    cfg: dict[str, Any],
    rows_by_address: dict[int, dict[str, Any]],
) -> set[tuple[int, bool, int]]:
    """Find last immediate DPTR loads on bounded CFG paths to a MOVC site."""
    function = next(
        (item for item in cfg.get("functions", []) if item.get("id") == function_id),
        None,
    )
    if function is None:
        return set()

    blocks = function.get("blocks", [])
    block_by_id = {block["id"]: block for block in blocks}
    block_by_start = {block["start"]: block["id"] for block in blocks}
    owner_by_address = {
        int(instruction, 16): block["id"]
        for block in blocks
        for instruction in block.get("instructions", [])
    }
    site_block_id = owner_by_address.get(address)
    if site_block_id is None:
        return set()

    predecessors: dict[str, list[str]] = {block["id"]: [] for block in blocks}
    for block in blocks:
        for edge in block.get("successors", []):
            target_id = block_by_start.get(edge.get("to"))
            if target_id is not None:
                predecessors[target_id].append(block["id"])

    site_block = block_by_id[site_block_id]
    site_index = next(
        index
        for index, instruction in enumerate(site_block.get("instructions", []))
        if int(instruction, 16) == address
    )
    pending = [(site_block_id, site_index - 1, False)]
    visited: set[tuple[str, int, bool]] = set()
    bases: set[tuple[int, bool, int]] = set()
    inspected_instructions = 0

    while pending and inspected_instructions < 512 and len(visited) < 128:
        block_id, instruction_index, indexed = pending.pop()
        state_key = (block_id, instruction_index, indexed)
        if state_key in visited:
            continue
        visited.add(state_key)
        block = block_by_id[block_id]
        stopped = False
        instructions = block.get("instructions", [])

        while instruction_index >= 0:
            instruction_address = int(instructions[instruction_index], 16)
            row = rows_by_address.get(instruction_address)
            inspected_instructions += 1
            instruction_index -= 1
            if row is None:
                stopped = True
                break

            mnemonic = row["mnemonic"]
            operands = row["operands"].replace(" ", "")
            writes = {
                access["address"]
                for access in row["direct_access"]
                if "W" in access["mode"]
            }

            if mnemonic == "INC" and operands == "DPTR":
                indexed = True
                continue
            if mnemonic == "MOV" and operands.startswith("DPTR,#0x"):
                try:
                    bases.add((int(operands.split("#0x", 1)[1], 16), indexed, instruction_address))
                except ValueError:
                    pass
                stopped = True
                break

            # A bank switch, computed pointer write, or call makes the earlier
            # immediate base insufficient evidence for this lookup path.
            if (
                0x92 in writes
                or writes.intersection((0x82, 0x83))
                or mnemonic == "MOV" and operands.startswith("DPTR,")
                or row["flow"] in {"call", "return"}
            ):
                stopped = True
                break

        if not stopped:
            for predecessor_id in predecessors.get(block_id, []):
                previous = block_by_id[predecessor_id]
                pending.append(
                    (predecessor_id, len(previous.get("instructions", [])) - 1, indexed)
                )

    return bases


def _accumulator_after(value: int | None, row: dict[str, Any]) -> int | None:
    """Переносит точное значение A только через доказанно безопасные команды."""
    mnemonic = row.get("mnemonic", "").upper()
    operands = row.get("operands", "").replace(" ", "").upper()
    parts = operands.split(",", 1)
    destination = parts[0] if parts else ""
    writes_accumulator_sfr = any(
        access.get("address") == 0xE0 and "W" in access.get("mode", "")
        for access in row.get("direct_access", [])
    )

    if mnemonic == "CLR" and destination in {"A", "ACC"}:
        return 0
    if writes_accumulator_sfr:
        return None

    if mnemonic == "MOV":
        if destination in {"A", "ACC"}:
            if len(parts) != 2:
                return None
            source = parts[1]
            if source in {"A", "ACC", "0XE0"}:
                return value
            match = re.fullmatch(r"#(0X[0-9A-F]+|[0-9]+)", source)
            if match:
                literal = match.group(1)
                exact_value = (
                    int(literal, 16) if literal.startswith("0X") else int(literal, 10)
                )
                return exact_value if 0 <= exact_value <= 0xFF else None
            return None
        return value

    # Эти команды могут читать A или менять флаги, но не изменяют сам A.
    if mnemonic in {
        "NOP", "AJMP", "LJMP", "SJMP", "JMP", "JZ", "JNZ", "JC", "JNC",
        "JB", "JNB", "JBC", "CJNE", "DJNZ", "PUSH", "SETB",
    }:
        return value
    if mnemonic in {"CLR", "CPL", "INC", "DEC"}:
        return None if destination in {"A", "ACC"} else value
    if mnemonic in {"ANL", "ORL", "XRL"}:
        return None if destination in {"A", "ACC"} else value
    if mnemonic == "MOVX" and destination not in {"A", "ACC"}:
        return value
    if mnemonic in {"ADD", "ADDC", "SUBB", "MUL", "DIV", "DA", "RL", "RLC", "RR", "RRC", "SWAP", "XCH", "XCHD", "MOVC", "MOVX"}:
        return None
    return None


def build(rows: list[dict[str, Any]], cfg: dict[str, Any] | None = None) -> dict[str, Any]:
    sites = []
    xdata_sites = []
    candidates: dict[tuple[str, int | None], list[dict[str, Any]]] = {}
    function_owners = (cfg or {}).get("instruction_owner", {})
    rows_by_address = {row["address"]: row for row in rows}
    accumulator_indices_by_site: dict[tuple[int, str], int | None] = {}
    for function in (cfg or {}).get("functions", []):
        function_id = function.get("id")
        if not function_id:
            continue
        for block in function.get("blocks", []):
            instructions = block.get("instructions", [])
            accumulator_value: int | None = None
            for instruction in instructions:
                address = int(instruction, 16)
                row = rows_by_address.get(address)
                if row is None:
                    accumulator_value = None
                    continue
                if row["mnemonic"] == "MOVC":
                    accumulator_indices_by_site[(address, function_id)] = accumulator_value
                accumulator_value = _accumulator_after(accumulator_value, row)
    function_entries = {
        int(function["entry"], 16): function["id"]
        for function in (cfg or {}).get("functions", [])
    }
    direct_dpsel_writers: set[str] = set()
    calls_by_function: dict[str, set[str]] = {}
    for row in rows:
        owners = function_owners.get(f"0x{row['address']:04X}", [])
        writes_dpsel = any(
            access["address"] == 0x92 and "W" in access["mode"]
            for access in row["direct_access"]
        )
        if writes_dpsel:
            direct_dpsel_writers.update(owners)
        if row["flow"] == "call":
            callees = {
                function_entries[target]
                for target in row["targets"]
                if target in function_entries
            }
            for owner in owners:
                calls_by_function.setdefault(owner, set()).update(callees)
    dpsel_writers = set(direct_dpsel_writers)
    changed = True
    while changed:
        changed = False
        for caller, callees in calls_by_function.items():
            if caller not in dpsel_writers and callees.intersection(dpsel_writers):
                dpsel_writers.add(caller)
                changed = True

    dptr_bases: dict[int, dict[str, Any]] = {}
    scalar_reads: dict[int, list[dict[str, Any]]] = {}
    active_dptr: int | None = 0
    unknown_dptr_base: dict[str, Any] | None = None
    explicit_dpsel_ambiguous = False
    legacy_dptr: int | None = None
    acc_dptr_origin: int | None = None
    previous_next: int | None = None
    previous_owners: list[str] | None = None
    for row in rows:
        row_address = row["address"]
        owners = function_owners.get(f"0x{row_address:04X}", [])
        if previous_next is not None and row_address != previous_next:
            dptr_bases.clear()
            active_dptr = 0
            unknown_dptr_base = None
            explicit_dpsel_ambiguous = False
            legacy_dptr = None
            acc_dptr_origin = None
        if previous_owners and owners and owners != previous_owners:
            dptr_bases.clear()
            active_dptr = 0
            unknown_dptr_base = None
            explicit_dpsel_ambiguous = False
            legacy_dptr = None
            acc_dptr_origin = None

        mnem = row["mnemonic"]
        op = row["operands"].replace(" ", "")
        direct_reads = {
            access["address"] for access in row["direct_access"]
            if "R" in access["mode"]
        }
        direct_writes = {
            access["address"] for access in row["direct_access"]
            if "W" in access["mode"]
        }

        if mnem == "MOV" and 0x92 in direct_writes:
            if op.startswith("0x92,#0x"):
                try:
                    selected = int(op.split("#0x", 1)[1], 16)
                    active_dptr = selected if 0 <= selected < 8 else None
                    explicit_dpsel_ambiguous = active_dptr is None
                except ValueError:
                    active_dptr = None
                    explicit_dpsel_ambiguous = True
            else:
                active_dptr = None
                explicit_dpsel_ambiguous = True
            unknown_dptr_base = None
            acc_dptr_origin = None

        if mnem == "MOV" and op.startswith("DPTR,#0x"):
            try:
                value = int(op.split("0x", 1)[1], 16)
                legacy_dptr = value
                if active_dptr is not None:
                    dptr_bases[active_dptr] = {"base": value, "indexed": False}
                    unknown_dptr_base = None
                else:
                    unknown_dptr_base = {"base": value, "indexed": False}
            except ValueError:
                legacy_dptr = None
                if active_dptr is not None:
                    dptr_bases.pop(active_dptr, None)
                unknown_dptr_base = None
            acc_dptr_origin = None

        if mnem == "INC" and op == "DPTR":
            if active_dptr is not None and active_dptr in dptr_bases:
                dptr_bases[active_dptr]["indexed"] = True
            elif unknown_dptr_base is not None:
                unknown_dptr_base["indexed"] = True
            acc_dptr_origin = None

        dptr_byte_writes = direct_writes.intersection((0x82, 0x83))
        if dptr_byte_writes:
            derived_write = (
                mnem == "MOV"
                and op in ("0x82,A", "0x83,A")
                and (
                    active_dptr is not None and acc_dptr_origin == active_dptr
                    or active_dptr is None and acc_dptr_origin == -1
                    and unknown_dptr_base is not None
                )
            )
            if derived_write and active_dptr in dptr_bases:
                dptr_bases[active_dptr]["indexed"] = True
            elif derived_write and active_dptr is None and unknown_dptr_base is not None:
                unknown_dptr_base["indexed"] = True
            elif active_dptr is not None:
                dptr_bases.pop(active_dptr, None)
            else:
                unknown_dptr_base = None
            acc_dptr_origin = None

        if (mnem in ("ADD", "ADDC") and direct_reads.intersection((0x82, 0x83))
                and (active_dptr is not None or unknown_dptr_base is not None)):
            acc_dptr_origin = active_dptr if active_dptr is not None else -1
        elif mnem == "MOV" and op in ("A,0x82", "A,0x83"):
            acc_dptr_origin = active_dptr if active_dptr is not None else (
                -1 if unknown_dptr_base is not None else None
            )
        elif mnem not in ("MOV",):
            acc_dptr_origin = None
        elif not dptr_byte_writes:
            acc_dptr_origin = None

        if mnem == "MOVC":
            mode = "code-pc-relative" if "@A+PC" in op else "code-dptr-relative"
            if mode == "code-pc-relative":
                base = (row_address + len(row["bytes"])) & 0xFFFF
                indexed = True
                resolution = "pc-relative"
            else:
                pointer = (dptr_bases.get(active_dptr, {}) if active_dptr is not None
                           else unknown_dptr_base or {})
                base = pointer.get("base")
                indexed = pointer.get("indexed", False)
                resolution = (
                    "tracked-dpsel" if active_dptr is not None and base is not None
                    else "unresolved-dpsel-bank" if base is not None
                    else "unresolved"
                )
                if (base is None and active_dptr is None and not explicit_dpsel_ambiguous
                        and legacy_dptr is not None):
                    base = legacy_dptr
                    resolution = "legacy-dptr-fallback"
            known_indices = [
                accumulator_indices_by_site.get((row_address, function_id))
                for function_id in owners
            ]
            accumulator_index = (
                known_indices[0]
                if known_indices and known_indices[0] is not None
                and all(value == known_indices[0] for value in known_indices)
                else None
            )
            effective_address = (
                (base + accumulator_index) & 0xFFFF
                if base is not None and accumulator_index is not None
                else None
            )
            site = {
                "address": f"0x{row_address:04X}", "mode": mode,
                "base_candidate": f"0x{base:04X}" if base is not None else None,
                "accumulator_index_candidate": accumulator_index,
                "effective_address_candidate": (
                    f"0x{effective_address:04X}" if effective_address is not None else None
                ),
                "address_relation": "indexed-from-base" if indexed else "base",
                "base_resolution": resolution,
                "index_source": "A",
                "function_ids": owners,
            }
            sites.append(site)
            if base is not None:
                if effective_address is not None:
                    scalar_reads.setdefault(effective_address, []).append(site)
                else:
                    candidates.setdefault(("CODE", base), []).append(site)
            legacy_dptr = None
        elif mnem == "MOVX":
            is_write = "computed-xdata-write" in row["decode_flags"]
            mode = "XDATA-write" if is_write else "XDATA-read"
            pointer = (dptr_bases.get(active_dptr, {}) if active_dptr is not None
                       else unknown_dptr_base or {})
            base = pointer.get("base") if "@DPTR" in op else None
            site = {
                "address": f"0x{row_address:04X}", "mode": mode,
                "base_candidate": f"0x{base:04X}" if base is not None else None,
                "address_relation": "indexed-from-base" if pointer.get("indexed") else "base",
                "index_source": "DPTR or R0/R1; runtime state required",
                "function_ids": owners,
            }
            xdata_sites.append(site)
            legacy_dptr = None

        if mnem in ("LCALL", "ACALL", "LJMP", "AJMP", "SJMP", "RET", "RETI", "JMP"):
            dptr_bases.clear()
            unknown_dptr_base = None
            acc_dptr_origin = None
            if row["flow"] != "conditional":
                legacy_dptr = None
            if row["flow"] == "call":
                callees = {
                    function_entries[target]
                    for target in row["targets"]
                    if target in function_entries
                }
                if not callees or callees.intersection(dpsel_writers):
                    active_dptr = None
            elif row["flow"] == "jump":
                # Переход не меняет DPSEL, но статический адрес DPTR через него теряется.
                pass
            elif row["flow"] == "return":
                active_dptr = None
        elif (row["flow"] != "normal" or mnem == "INC" and op == "DPTR"
              or dptr_byte_writes):
            legacy_dptr = None
        previous_next=(row_address+len(row["bytes"]))&0xFFFF
        previous_owners=owners or previous_owners

    if cfg is not None:
        linear_bases_by_site = {
            (site["address"], function_id): site["base_candidate"]
            for site in sites
            for function_id in site["function_ids"]
            if site["base_candidate"] is not None
        }
        # The linear scan is retained as the conservative baseline. This bounded
        # predecessor pass recovers alternate immediate bases that join at MOVC.
        for site in list(sites):
            if site["mode"] != "code-dptr-relative":
                continue
            address = int(site["address"], 16)
            for function_id in site["function_ids"]:
                for base, indexed, definition_pc in sorted(
                    _cfg_predecessor_bases(address, function_id, cfg, rows_by_address)
                ):
                    if linear_bases_by_site.get((site["address"], function_id)) == f"0x{base:04X}":
                        continue
                    alternate = {
                        **site,
                        "base_candidate": f"0x{base:04X}",
                        "effective_address_candidate": (
                            f"0x{(base + site['accumulator_index_candidate']) & 0xFFFF:04X}"
                            if site.get("accumulator_index_candidate") is not None
                            else None
                        ),
                        "address_relation": "indexed-from-base" if indexed else "base",
                        "base_resolution": "cfg-predecessor-path",
                        "base_definition_pc": f"0x{definition_pc:04X}",
                        "function_ids": [function_id],
                    }
                    sites.append(alternate)
                    effective = alternate["effective_address_candidate"]
                    if effective is not None:
                        scalar_reads.setdefault(int(effective, 16), []).append(alternate)
                    else:
                        candidates.setdefault(("CODE", base), []).append(alternate)

    lookup_bases_by_site: dict[tuple[str, str], set[str]] = {}
    for site in sites:
        if site["mode"] != "code-dptr-relative" or site["base_candidate"] is None:
            continue
        for function_id in site["function_ids"]:
            lookup_bases_by_site.setdefault(
                (site["address"], function_id), set()
            ).add(site["base_candidate"])
    ambiguous_lookup_sites = {
        key for key, bases in lookup_bases_by_site.items() if len(bases) > 1
    }

    bases_by_space: dict[str, list[int]] = {}
    for space, base in candidates:
        bases_by_space.setdefault(space, []).append(base)
    tables=[]
    for (space, base), refs in sorted(candidates.items(), key=lambda item:(item[0][0],item[0][1])):
        has_alternate_base = any(
            (ref["address"], function_id) in ambiguous_lookup_sites
            for ref in refs
            for function_id in ref["function_ids"]
        )
        higher=sorted(x for x in set(bases_by_space[space]) if x>base)
        next_base=higher[0] if higher and not has_alternate_base else None
        size=next_base-base if next_base is not None else None
        tables.append({
            "id": f"AUTO_{space}_{base:04X}", "space": space,
            "address": f"0x{base:04X}", "size_bytes_candidate": size,
            "size_confidence": "low" if size is not None else "unknown",
            "access_type": "code-lookup", "shape_hypothesis": "unknown",
            "references": [r["address"] for r in refs],
            "function_ids": sorted({fid for ref in refs for fid in ref["function_ids"]}),
            "evidence": "nearest greater statically recovered base is only a boundary heuristic; does not prove table extent, element format, axis count, or ownership.",
        })
    scalar_code_reads = [
        {
            "id": f"AUTO_SCALAR_CODE_{address:04X}",
            "address": f"0x{address:04X}",
            "size_bytes": 1,
            "references": sorted({site["address"] for site in refs}),
            "function_ids": sorted({
                function_id for site in refs for function_id in site["function_ids"]
            }),
            "evidence": "A is known at this MOVC from a same-basic-block constant and only instructions classified as preserving A; this is one byte, not an inferred table extent.",
        }
        for address, refs in sorted(scalar_reads.items())
    ]
    return {
        "schema": "openj7-table-candidates/v1",
        "table_candidates": tables,
        "scalar_code_reads": scalar_code_reads,
        "xdata_access_candidates": xdata_sites,
        "code_lookup_sites": [s for s in sites if s["mode"].startswith("code-")],
        "access_sites": sites+xdata_sites,
        "candidate_count": len(tables),
        "limitations": ["The linear DPTR scan is supplemented by a bounded CFG-predecessor search for alternate immediate bases at MOVC joins; this pass stops at calls, DPSEL changes, and computed DPL/DPH writes, and path ambiguity remains explicit. DPSEL and pointer origins are not fully path-sensitive.", "MOVC with PC uses the instruction fallthrough address. A scalar index is recognized only from a constant established and preserved within the same basic block; control-flow joins and unclassified accumulator effects reset the value to unknown.", "MOVX accesses are listed separately and are not promoted to tables without shape evidence.", "Computed control-flow and axis shape are not inferred as facts."],
    }


def apply_confirmations(model: dict[str, Any], manifest: dict[str, Any]) -> dict[str, Any]:
    """Attach reviewed table extents without promoting heuristic neighbours."""
    if manifest.get("schema") != "openj7-table-confirmations/v1":
        raise ValueError("unsupported table confirmation schema")

    candidates = {table["address"]: table for table in model["table_candidates"]}
    seen: set[str] = set()
    confirmed: list[dict[str, Any]] = []
    matched = 0
    for entry in manifest.get("tables", []):
        address_text = str(entry.get("address", ""))
        address = (
            "0x" + address_text[2:].upper()
            if address_text.lower().startswith("0x")
            else address_text
        )
        size = entry.get("size_bytes")
        if not re.fullmatch(r"0x[0-9A-F]{4,8}", address) or not isinstance(size, int) or size < 1:
            raise ValueError(f"invalid confirmed table address/size: {entry}")
        if address in seen:
            raise ValueError(f"duplicate confirmed table address: {address}")
        seen.add(address)
        record = dict(entry)
        record["address"] = address
        candidate = candidates.get(address)
        record["auto_candidate_id"] = candidate["id"] if candidate else None
        if candidate:
            matched += 1
            candidate["size_bytes_candidate"] = size
            candidate["size_confidence"] = "confirmed"
            candidate["shape_hypothesis"] = record.get("shape", "confirmed extent; shape unknown")
            candidate["evidence"] = record.get("evidence", "")
        confirmed.append(record)

    model["confirmed_tables"] = confirmed
    model["confirmed_table_count"] = len(confirmed)
    model["confirmed_auto_candidate_count"] = matched
    model["heuristic_candidate_count"] = model["candidate_count"] - matched
    return model


def markdown(model: dict[str, Any]) -> str:
    definitions_by_base: dict[str, set[str]] = {}
    for site in model["code_lookup_sites"]:
        base = site.get("base_candidate")
        definition_pc = site.get("base_definition_pc")
        if base and definition_pc:
            definitions_by_base.setdefault(base, set()).add(
                f"{definition_pc}→{site['address']}"
            )

    lines=["# Автоматические кандидаты таблиц", "", "Размеры здесь эвристические, а не подтверждённые границы; гипотеза формы намеренно остаётся `unknown`, если машинный код не даёт однозначного доказательства."]
    confirmed = model.get("confirmed_tables", [])
    if confirmed:
        lines.extend([
            "",
            "## Подтверждённые границы таблиц",
            "",
            "Границы сверены с отдельными CFG-читателями и явными лимитами цикла.",
            "`shape` описывает только форму хранения; инженерные оси/единицы не",
            "утверждаются, если это отдельно не указано в evidence.",
            "",
            "| ID | Адрес | Байт | Форма | Владелец/потребитель | Доказательство | AUTO-кандидат |",
            "|---|---:|---:|---|---|---|---|",
        ])
        for table in confirmed:
            lines.append(
                f"| `{table['id']}` | `{table['address']}` | {table['size_bytes']} | "
                f"{table.get('shape', 'unknown')} | {table.get('owner', 'не установлен')} | "
                f"{table.get('evidence', 'нет данных')} | "
                f"{table.get('auto_candidate_id') or 'нет совпадения'} |"
            )
    lines.extend([
        "",
        "## Эвристические AUTO-кандидаты",
        "",
        "Подтверждённые кандидаты помечены `size_confidence=confirmed`; остальные",
        "размеры остаются только гипотезами.",
        "",
        "| ID | Пространство | Адрес | Размер-кандидат | Тип доступа | Форма | База CFG → чтение | Ссылки |",
        "|---|---|---:|---:|---|---|---|---|",
    ])
    for table in model["table_candidates"]:
        size=str(table["size_bytes_candidate"]) if table["size_bytes_candidate"] is not None else "не установлен"
        definitions = ", ".join(sorted(definitions_by_base.get(table["address"], set()))) or "—"
        lines.append(f"| `{table['id']}` | {table['space']} | `{table['address']}` | {size} | {table['access_type']} | {table['shape_hypothesis']} | {definitions} | {', '.join(table['references'])} |")
    scalar_reads = model.get("scalar_code_reads", [])
    if scalar_reads:
        lines.extend([
            "",
            "## Точечные чтения CODE, не считающиеся таблицами",
            "",
            "Точный индекс, заданный через `CLR A` или `MOV A,#constant` и",
            "сохранённый только через классифицированные команды внутри того же",
            "basic block, доказывает чтение одного байта. Это CODE-ресурс, а не",
            "предположение о размере таблицы.",
            "",
            "| ID | Адрес | Размер | Читающие инструкции | Функции |",
            "|---|---:|---:|---|---|",
        ])
        for item in scalar_reads:
            lines.append(
                f"| `{item['id']}` | `{item['address']}` | 1 | "
                f"{', '.join(item['references'])} | {', '.join(item['function_ids'])} |"
            )
    lines += ["", "## Ограничения", ""] + [f"- {x}" for x in model["limitations"]]
    return "\n".join(lines)+"\n"


def main()->int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--disasm",type=Path,default=GENERATED/"disasm.lst")
    parser.add_argument("--cfg",type=Path,default=GENERATED/"cfg.json")
    parser.add_argument("--out",type=Path,default=GENERATED/"tables.json")
    parser.add_argument("--md",type=Path,default=GENERATED/"tables.md")
    parser.add_argument("--confirmations",type=Path,default=GENERATED.parent/"table-confirmations.json")
    args=parser.parse_args()
    cfg=read_json(args.cfg) if args.cfg.exists() else None
    model=build(read_disasm(args.disasm),cfg)
    if args.confirmations.exists():
        model=apply_confirmations(model,read_json(args.confirmations))
    write_json(args.out,model)
    atomic_write(args.md,markdown(model))
    print(f"OK: {model['confirmed_table_count']} confirmed, {model['heuristic_candidate_count']} heuristic of {model['candidate_count']} AUTO candidates -> {args.out}")
    return 0


if __name__=="__main__":
    try: raise SystemExit(main())
    except (OSError,ValueError) as exc:
        print(f"ERROR: {exc}",file=sys.stderr); raise SystemExit(2)
