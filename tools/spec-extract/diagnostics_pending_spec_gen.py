#!/usr/bin/env python3
"""Добавляет адресные контракты следующего diagnostics batch."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

from _common import GENERATED, atomic_write, read_disasm, read_json


FUNCTIONS = [
    ("MOD00_FNC049", "SPEC-diagnostics-059", "диагностический блок 0xC049", "kline_node_c049"),
    ("MOD00_FNCD10", "SPEC-diagnostics-060", "диагностический блок 0xCD10", "kline_node_cd10"),
    ("MOD00_FNCD27", "SPEC-diagnostics-061", "диагностический блок 0xCD27", "kline_node_cd27"),
    ("MOD00_FNCD4B", "SPEC-diagnostics-062", "диагностический блок 0xCD4B", "kline_node_cd4b"),
    ("MOD00_FNCDA1", "SPEC-diagnostics-063", "диагностический блок 0xCDA1", "kline_node_cda1"),
    ("MOD00_FNCDC9", "SPEC-diagnostics-064", "диагностический блок 0xCDC9", "kline_node_cdc9"),
    ("MOD00_FND01D", "SPEC-diagnostics-065", "последовательный диагностический блок 0xD01D", "kline_node_d01d"),
    ("MOD00_FND04E", "SPEC-diagnostics-066", "диагностический блок 0xD04E", "kline_node_d04e"),
    ("MOD00_FND1FB", "SPEC-diagnostics-067", "диагностический блок 0xD1FB", "kline_node_d1fb"),
    ("MOD00_FND20C", "SPEC-diagnostics-068", "диагностический блок 0xD20C", "kline_node_d20c"),
    ("MOD00_FND321", "SPEC-diagnostics-069", "последовательный диагностический блок 0xD321", "kline_node_d321"),
    ("MOD00_FND365", "SPEC-diagnostics-070", "последовательный диагностический блок 0xD365", "kline_node_d365"),
    ("MOD00_FND77E", "SPEC-diagnostics-071", "диагностический блок 0xD77E", "kline_node_d77e"),
    ("MOD00_FND7C5", "SPEC-diagnostics-072", "диагностический блок 0xD7C5", "kline_node_d7c5"),
    ("MOD00_FND7F8", "SPEC-diagnostics-073", "диагностический блок 0xD7F8", "kline_node_d7f8"),
    ("MOD00_FND82D", "SPEC-diagnostics-074", "диагностический блок 0xD82D", "kline_node_d82d"),
    ("MOD00_FND881", "SPEC-diagnostics-075", "диагностический блок 0xD881", "kline_node_d881"),
    ("MOD00_FND8E0", "SPEC-diagnostics-076", "диагностический блок 0xD8E0", "kline_node_d8e0"),
    ("MOD00_FNDA2D", "SPEC-diagnostics-077", "последовательный диагностический блок 0xDA2D", "kline_node_da2d"),
    ("MOD00_FNDCAC", "SPEC-diagnostics-078", "последовательный диагностический блок 0xDCAC", "kline_node_dcac"),
]


def fmt_addr(value: Any) -> int:
    return int(str(value), 16) if isinstance(value, str) else int(value)


def clean(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def direct_label(address: int, kind: str, sfr_by_addr: dict[int, str], bit_by_addr: dict[int, str]) -> str:
    if kind == "bit":
        if address in bit_by_addr:
            return bit_by_addr[address] or f"SFR-bit-0x{address:02X}"
        if address >= 0x80:
            return f"SFR-bit-0x{address:02X}"
        base = 0x20 + ((address - 0x20) // 8)
        bit = (address - 0x20) & 7
        return f"IDATA-0x{base:02X}.bit{bit}"
    if address in sfr_by_addr:
        return f"{sfr_by_addr[address] or f'SFR-0x{address:02X}'}(0x{address:02X})"
    if address < 0x80:
        return f"direct-data-0x{address:02X}"
    return f"SFR-0x{address:02X}"


def condition(mnemonic: str, operands: str) -> str:
    op = mnemonic.upper()
    text = clean(operands)
    if op == "JZ":
        return "ACC=0"
    if op == "JNZ":
        return "ACC≠0"
    if op == "JC":
        return "CY=1"
    if op == "JNC":
        return "CY=0"
    if op in {"JB", "JNB", "JBC"}:
        bit = text.split(",", 1)[0].strip()
        relation = "1" if op in {"JB", "JBC"} else "0"
        clear = "; taken дополнительно очищает проверяемый бит" if op == "JBC" else ""
        return f"{bit}={relation}{clear}"
    if op == "CJNE":
        return f"{text.split(',', 1)[0]} ≠ {text.split(',', 1)[1].split(',', 1)[0]}; CY задаёт беззнаковое сравнение <"
    if op == "DJNZ":
        return f"после декремента {text.split(',', 1)[0]} ≠ 0"
    return f"условие ISA для `{op} {text}`"


def render_accesses(
    rows: list[dict[str, Any]],
    sfr_by_addr: dict[int, str],
    bit_by_addr: dict[int, str],
) -> tuple[list[str], list[str], list[str]]:
    reads: set[str] = set()
    writes: set[str] = set()
    indirect: set[str] = set()
    for row in rows:
        for access in row.get("direct_access", []):
            label = direct_label(int(access["address"]), str(access.get("kind", "byte")), sfr_by_addr, bit_by_addr)
            mode = str(access.get("mode", ""))
            if "R" in mode:
                reads.add(label)
            if "W" in mode:
                writes.add(label)
        for flag in row.get("decode_flags", []):
            if "xdata-read" in flag:
                indirect.add("чтение XDATA через вычисляемый DPTR")
            if "xdata-write" in flag:
                indirect.add("запись XDATA через вычисляемый DPTR")
            if "code-read" in flag:
                indirect.add("чтение CODE через MOVC")
    return sorted(reads), sorted(writes), sorted(indirect)


def render_item(
    *,
    function_id: str,
    item_id: str,
    title: str,
    neutral_name: str,
    fn: dict[str, Any],
    disasm_by_pc: dict[int, dict[str, Any]],
    linkage: dict[str, Any],
    vectors: list[dict[str, Any]],
    tier: str,
    sfr_by_addr: dict[int, str],
    bit_by_addr: dict[int, str],
    reference_hash: str,
    module_name: str = "diagnostics",
) -> str:
    entry = fmt_addr(fn["entry"])
    block_ranges = [
        (fmt_addr(block["start"]), fmt_addr(block["end_exclusive"]))
        for block in fn.get("blocks", [])
    ]
    scope_start = min((start for start, _ in block_ranges), default=entry)
    scope_end = max((end for _, end in block_ranges), default=entry + 1)
    pcs = sorted({fmt_addr(address) for block in fn.get("blocks", []) for address in block.get("instructions", [])})
    rows = [disasm_by_pc[pc] for pc in pcs if pc in disasm_by_pc]
    reads, writes, indirect = render_accesses(rows, sfr_by_addr, bit_by_addr)
    calls = sorted({
        f"0x{int(target):04X}"
        for row in rows if row.get("flow") == "call"
        for target in row.get("targets", [])
    })
    item_vectors = [
        vector for vector in vectors
        if vector.get("function_id") == function_id
        and vector.get("spec_item") == item_id
        and vector.get("oracle_status") == "measured"
    ]
    branch_edges = {
        f"{block['id']}->{edge['to']}"
        for block in fn.get("blocks", [])
        for edge in block.get("successors", [])
        if edge.get("kind") == "branch"
    }
    observed_edges = {
        vector.get("branch")
        for vector in item_vectors
        if vector.get("branch") and vector.get("branch_validation", {}).get("matches") is True
    }
    branch_complete = branch_edges <= observed_edges
    count_complete = len(item_vectors) >= (3 if tier == "A-core" else 1)
    status = "locked" if tier == "A-core" and count_complete and branch_complete else (
        "reviewed" if tier == "A-helper" and count_complete and branch_complete else "draft"
    )

    link_records = linkage.get("records", [])
    source_files = sorted({
        Path(str(match.get("file", ""))).name
        for record in link_records
        for match in record.get("source_file_matches", [])
        if match.get("file") and match.get("line") is not None
    })
    source_lines = sorted({
        int(match["line"])
        for record in link_records
        for match in record.get("source_file_matches", [])
        if match.get("file") and match.get("line") is not None
    })
    listing_lines = sorted({
        int(record["asem_listing_line"])
        for record in link_records if record.get("asem_listing_line") is not None
    })
    if not source_files or not source_lines or not listing_lines:
        raise ValueError(f"{function_id}: source/listing evidence is incomplete")
    if linkage.get("byte_match_count") != linkage.get("instruction_count"):
        raise ValueError(f"{function_id}: source/listing/BIN byte mismatch")

    sfrs = sorted({
        value.split("(", 1)[0]
        for value in reads + writes
        if "(" in value and not value.startswith("IDATA[")
    })
    variables = sorted({value for value in reads + writes if value.startswith("IDATA[") or value.startswith("direct-data-")})
    variables.extend(indirect)
    tables = ["CODE-indirect-read"] if any("CODE" in value for value in indirect) else []
    complexity = "complex" if branch_edges else "medium"
    access_text = []
    if reads:
        access_text.append("чтение: " + ", ".join(reads))
    if writes:
        access_text.append("запись: " + ", ".join(writes))
    if indirect:
        access_text.append("косвенный доступ: " + ", ".join(indirect))
    if calls:
        access_text.append("вызовы: " + ", ".join(calls))
    effects = "; ".join(access_text) or "внешние прямые чтения/записи не выявлены"

    lines = [
        "---",
        f"id: {item_id}",
        f"module: {module_name}",
        f"tier: {tier}",
        f"status: {status}",
        f"address_bin: 0x{entry:04X}",
        f"address_listing: 0x{entry:04X}",
        "source_file: " + ", ".join(source_files),
        f"reference_name: {neutral_name}",
        f"openj7_name: {function_id}",
        "parent: null",
        "depends_on: []",
        "sfrs: " + json.dumps(sfrs, ensure_ascii=False),
        "vars: " + json.dumps(variables, ensure_ascii=False),
        "tables: " + json.dumps(tables, ensure_ascii=False),
        "---",
        "",
        f"### `{item_id}` — {title}",
        "",
        f"- Function ID: `{function_id}`",
        f"- Entry: `0x{entry:04X}`",
        f"- Tier: {tier}",
        f"- Complexity: {complexity}",
        f"- Status: {status}",
        f"- CFG branch scope: `0x{scope_start:04X}..0x{scope_end:04X}`",
        f"- Входы/выходы машинного профиля: {effects}.",
        "",
        "#### Контракт",
        "<!-- SEMANTIC:contract:BEGIN -->",
        f"При входе в `0x{entry:04X}` функция выполняет достижимые basic blocks CFG до RET или явно указанного перехода. Зафиксированные прямые ресурсы: {effects}. Этот контракт описывает поведение закреплённого BIN-профиля на уровне доступов и переходов; он не присваивает полям внешний wire-смысл и не утверждает естественную достижимость из каждого caller.",
        "<!-- SEMANTIC:contract:END -->",
        "",
        "#### Алгоритм",
        "<!-- SEMANTIC:algorithm:BEGIN -->",
    ]

    branch_number = 0
    for step_number, block in enumerate(fn.get("blocks", []), 1):
        block_pcs = [fmt_addr(address) for address in block.get("instructions", [])]
        block_rows = [disasm_by_pc[pc] for pc in block_pcs if pc in disasm_by_pc]
        operations = "; ".join(
            f"0x{row['address']:04X}: {row['mnemonic'].upper()} {clean(row['operands'])}"
            for row in block_rows
        ) or "пустой CFG-блок"
        block_reads, block_writes, block_indirect = render_accesses(block_rows, sfr_by_addr, bit_by_addr)
        block_calls = sorted({
            f"0x{int(target):04X}"
            for row in block_rows if row.get("flow") == "call"
            for target in row.get("targets", [])
        })
        block_effects = []
        if block_reads:
            block_effects.append("чтение " + ", ".join(block_reads))
        if block_writes:
            block_effects.append("запись " + ", ".join(block_writes))
        if block_indirect:
            block_effects.extend(block_indirect)
        if block_calls:
            block_effects.append("вызов(ы) " + ", ".join(block_calls))
        if not block_effects:
            block_effects.append("регистры и флаги согласно перечисленным операциям; внешних прямых записей нет")
        successors = block.get("successors", [])
        branch = next((edge for edge in successors if edge.get("kind") == "branch"), None)
        fallthrough = next((edge for edge in successors if edge.get("kind") == "fallthrough"), None)
        conditional = ""
        if branch and fallthrough and block_rows:
            branch_number += 1
            instruction = block_rows[-1]
            pred = condition(str(instruction["mnemonic"]), str(instruction["operands"]))
            conditional = (
                f" `BR-{branch_number:03d}`: условие `{pred}`; если истинно, taken → `{branch['to']}`; "
                f"иначе, fallthrough → `{fallthrough['to']}`."
            )
        elif successors:
            route = ", ".join(f"{edge.get('kind')} → {edge.get('to')}" for edge in successors)
            conditional = f" Переходы CFG: {route}."
        lines.append(
            f"{step_number}. Блок `{block['id']}` ({block.get('start')}..{block.get('end_exclusive')}): "
            f"{operations}.{conditional} Побочные эффекты: {'; '.join(block_effects)}."
        )

    lines.extend([
        "<!-- SEMANTIC:algorithm:END -->",
        "",
        "#### Условия и границы подтверждения",
        "<!-- SEMANTIC:conditions:BEGIN -->",
        f"Машинная цепочка source→ASEM listing→reference BIN byte-exact: {linkage['byte_match_count']}/{linkage['instruction_count']} инструкций. Branch-edge векторы проверяют successor PC и seeded-условия, а не естественную достижимость или полный wire-ответ. Для branchless entry-vector проверяется отдельный checkpoint, его ограничения описаны в vectors.json.",
        "<!-- SEMANTIC:conditions:END -->",
        "",
        "#### Примечания",
        "<!-- SEMANTIC:notes:BEGIN -->Физический смысл входов/выходов, естественный профиль вызова и межфункциональная атомарность здесь не расширяются сверх подтверждённых записей.<!-- SEMANTIC:notes:END -->",
        "",
        "#### Векторы",
        "<!-- SEMANTIC:vectors:BEGIN -->",
    ])
    if item_vectors:
        refs = ", ".join(f"`{vector['id']}`" for vector in item_vectors[:3])
        lines.append(f"{len(item_vectors)} measured reference-BIN vector(s) связаны с этим item; примеры: {refs}.")
    else:
        lines.append("Измеренных function-specific vectors для этого item нет; см. принятую границу/пробел в KNOWN-GAPS.md.")
    lines.extend([
        "<!-- SEMANTIC:vectors:END -->",
        "",
        "#### user_summary",
        f"{title.capitalize()} по зафиксированному address/control-flow профилю.",
        "",
        "- Vectors ref: " + (", ".join(f"`{vector['id']}`" for vector in item_vectors[:3]) if item_vectors else "нет данных"),
        f"- Source evidence: `../j7esa-v0.4.9-git/source/j7es.asm:{min(source_lines)}-{max(source_lines)}`.",
        f"- Listing evidence: pinned ASEM listing, lines `{min(listing_lines)}-{max(listing_lines)}`, PC `0x{entry:04X}`; byte-exact chain.",
        f"- BIN evidence: SHA-256 `{reference_hash}`; `source-linkage-batch.json` confirms `{linkage['byte_match_count']}/{linkage['instruction_count']}` instruction-byte matches.",
    ])
    return "\n".join(lines) + "\n"


def main() -> int:
    work = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", type=Path, default=work / "docs/spec/diagnostics/SPEC.md")
    parser.add_argument("--cfg", type=Path, default=GENERATED / "cfg.json")
    parser.add_argument("--disasm", type=Path, default=GENERATED / "disasm.lst")
    parser.add_argument("--linkage", type=Path, default=GENERATED / "source-linkage-batch.json")
    parser.add_argument("--tiers", type=Path, default=GENERATED / "tier-assignment.json")
    parser.add_argument("--sfr", type=Path, default=GENERATED / "sfr_map.json")
    parser.add_argument("--vectors", type=Path, default=work / "docs/spec/diagnostics/vectors.json")
    parser.add_argument("--bin-audit", type=Path, default=GENERATED / "source-image-audit.json")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()

    spec_text = args.spec.read_text(encoding="utf-8")
    existing_ids = set(re.findall(r"^id:\s*(SPEC-[^\s]+)\s*$", spec_text, re.M))
    cfg_rows = {row["id"]: row for row in read_json(args.cfg).get("functions", [])}
    disasm_by_pc = {row["address"]: row for row in read_disasm(args.disasm)}
    linkage_rows = {row["function_id"]: row for row in read_json(args.linkage).get("functions", [])}
    assignments = {row["function_id"]: row["tier"] for row in read_json(args.tiers).get("assignments", [])}
    vector_doc = read_json(args.vectors)
    sfr_doc = read_json(args.sfr)
    image = read_json(args.bin_audit)
    reference_record = image.get("reference_bin")
    reference_hash = str(image.get("reference_bin_sha256", "")).upper()
    if not reference_hash and isinstance(reference_record, dict):
        reference_hash = str(reference_record.get("sha256", "")).upper()
    if not reference_hash:
        reference = Path(reference_record if isinstance(reference_record, str) else image["reference_bin_path"])
        reference_hash = __import__("hashlib").sha256(reference.read_bytes()).hexdigest().upper()

    sfr_by_addr = {int(row["address"]): "/".join(row.get("names", [])) for row in sfr_doc.get("sfr", [])}
    bit_by_addr = {int(row["bit_address"]): "/".join(row.get("names", [])) for row in sfr_doc.get("sfr_bits", [])}
    additions = []
    for function_id, item_id, title, neutral_name in FUNCTIONS:
        if item_id in existing_ids:
            raise ValueError(f"SPEC item already exists: {item_id}")
        fn = cfg_rows.get(function_id)
        link = linkage_rows.get(function_id)
        if not fn or not link:
            raise ValueError(f"missing CFG/source linkage: {function_id}")
        additions.append(render_item(
            function_id=function_id,
            item_id=item_id,
            title=title,
            neutral_name=neutral_name,
            fn=fn,
            disasm_by_pc=disasm_by_pc,
            linkage=link,
            vectors=vector_doc.get("vectors", []),
            tier=assignments[function_id],
            sfr_by_addr=sfr_by_addr,
            bit_by_addr=bit_by_addr,
            reference_hash=reference_hash,
        ))

    # Каждый spec-item сам начинается YAML-разделителем; дополнительный
    # горизонтальный rule между элементами не нужен.
    addition_text = "\n".join(additions)
    if args.apply:
        atomic_write(args.spec, spec_text.rstrip() + "\n\n" + addition_text)
    else:
        sys.stdout.write(addition_text)
    print(f"items={len(additions)}; statuses=" + ", ".join(
        f"{item_id}:{re.search(r'^- Status: (\w+)$', text, re.M).group(1)}"
        for (function_id, item_id, *_), text in zip(FUNCTIONS, additions, strict=True)
    ), file=sys.stderr)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
