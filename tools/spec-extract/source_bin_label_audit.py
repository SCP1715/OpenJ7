#!/usr/bin/env python3
"""Сверяет числовые метки ASM с инструкциями BIN по тому же адресу."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from _common import GENERATED, atomic_write, read_disasm
from source_xref import DIRECTIVES, MNEMONICS, file_sha256, read_source_text


WORK_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SOURCE = WORK_ROOT.parent / "j7esa-v0.4.9-git" / "source" / "j7es.asm"
LABEL_RE = re.compile(r"^\s*code_([0-9A-F]{4}):", re.IGNORECASE)
STATEMENT_RE = re.compile(r"^([A-Za-z][A-Za-z0-9]*)\b")


def source_label_rows(source_text: str) -> list[dict[str, Any]]:
    """Извлекает первую инструкцию после каждой числовой code-метки."""
    lines = source_text.splitlines()
    rows: list[dict[str, Any]] = []
    for index, line in enumerate(lines):
        match = LABEL_RE.match(line)
        if not match:
            continue
        statement = ""
        mnemonic = ""
        for following in lines[index + 1 :]:
            if LABEL_RE.match(following):
                break
            code = following.split(";", 1)[0].strip()
            if not code:
                continue
            parsed = STATEMENT_RE.match(code)
            if not parsed:
                continue
            candidate = parsed.group(1).lower()
            if candidate in DIRECTIVES:
                continue
            if candidate in MNEMONICS:
                statement = code
                mnemonic = candidate.upper()
                break
        rows.append(
            {
                "address": int(match.group(1), 16),
                "label": f"code_{match.group(1).upper()}",
                "source_line": index + 1,
                "source_statement": statement,
                "source_mnemonic": mnemonic,
            }
        )
    return rows


def audit(source_text: str, disasm_rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Сопоставляет метки только по равенству числового адреса."""
    instructions = {row["address"]: row for row in disasm_rows}
    labels = source_label_rows(source_text)
    comparisons = []
    for label in labels:
        instruction = instructions.get(label["address"])
        binary_mnemonic = instruction["mnemonic"] if instruction else None
        status = (
            "NO_SOURCE_INSTRUCTION"
            if not label["source_mnemonic"]
            else "NO_REACHABLE_BIN_INSTRUCTION"
            if instruction is None
            else "SAME_MNEMONIC"
            if label["source_mnemonic"] == binary_mnemonic
            else "DIFFERENT_MNEMONIC"
        )
        comparisons.append(
            {
                **label,
                "bin_mnemonic": binary_mnemonic,
                "bin_bytes": instruction["bytes"].hex(" ").upper() if instruction else None,
                "status": status,
            }
        )

    counts = {
        status: sum(row["status"] == status for row in comparisons)
        for status in (
            "SAME_MNEMONIC",
            "DIFFERENT_MNEMONIC",
            "NO_REACHABLE_BIN_INSTRUCTION",
            "NO_SOURCE_INSTRUCTION",
        )
    }
    return {"counts": counts, "comparisons": comparisons}


def source_sequences(source_text: str, width: int) -> list[tuple[int, tuple[str, ...]]]:
    """Извлекает непрерывные последовательности команд внутри каждой метки."""
    lines = source_text.splitlines()
    sequences = []
    for index, line in enumerate(lines):
        match = LABEL_RE.match(line)
        if not match:
            continue
        mnemonics = []
        for following in lines[index + 1 :]:
            if LABEL_RE.match(following):
                break
            code = following.split(";", 1)[0].strip()
            parsed = STATEMENT_RE.match(code)
            if not parsed:
                continue
            candidate = parsed.group(1).lower()
            if candidate in DIRECTIVES:
                break
            if candidate in MNEMONICS:
                mnemonics.append(candidate.upper())
                if len(mnemonics) == width:
                    sequences.append((int(match.group(1), 16), tuple(mnemonics)))
                    break
    return sequences


def sequence_alignment_audit(
    source_text: str, disasm_rows: list[dict[str, Any]], widths: tuple[int, ...] = (4, 6, 8)
) -> list[dict[str, Any]]:
    """Ищет mnemonic-only окна как screening, не как доказательство релокации."""
    ordered = sorted(disasm_rows, key=lambda row: row["address"])
    by_address = {row["address"]: row for row in ordered}
    summaries = []
    for width in widths:
        candidates: dict[tuple[str, ...], list[int]] = defaultdict(list)
        for row in ordered:
            sequence = [row["mnemonic"]]
            address = row["address"] + len(row["bytes"])
            while len(sequence) < width:
                next_row = by_address.get(address)
                if next_row is None:
                    break
                sequence.append(next_row["mnemonic"])
                address += len(next_row["bytes"])
            if len(sequence) == width:
                candidates[tuple(sequence)].append(row["address"])

        eligible = source_sequences(source_text, width)
        same_address = unique_elsewhere = multiple_elsewhere = no_match = 0
        offsets: Counter[int] = Counter()
        for source_address, sequence in eligible:
            matches = candidates.get(sequence, [])
            if not matches:
                no_match += 1
            elif source_address in matches:
                same_address += 1
            elif len(matches) == 1:
                unique_elsewhere += 1
                offsets[matches[0] - source_address] += 1
            else:
                multiple_elsewhere += 1
        summaries.append(
            {
                "width": width,
                "eligible_source_labels": len(eligible),
                "same_numeric_address": same_address,
                "unique_match_elsewhere": unique_elsewhere,
                "multiple_matches_elsewhere": multiple_elsewhere,
                "no_match": no_match,
                "unique_elsewhere_offsets_top": [
                    {"offset": offset, "count": count}
                    for offset, count in offsets.most_common(5)
                ],
            }
        )
    return summaries


def render_report(
    result: dict[str, Any], source_path: Path, disasm_path: Path, binary_sha256: str
) -> str:
    counts = result["counts"]
    compared = counts["SAME_MNEMONIC"] + counts["DIFFERENT_MNEMONIC"]
    lines = [
        "# Устаревший экран: суффиксы ASM-меток против BIN",
        "",
        "> УСТАРЕЛО ДЛЯ SOURCE/BIN MAPPING: суффикс `code_XXXX` не является физическим адресом. Используйте [ASEM crosswalk](source-image-audit.md), который берёт PC из assembler listing.",
        "",
        f"Исходник: `{source_path}` (SHA-256 `{file_sha256(source_path)}`).",
        f"Дизассемблирование: `{disasm_path}`; BIN SHA-256 `{binary_sha256}`.",
        "",
        "| Результат | Число меток |",
        "|---|---:|",
        f"| Одинаковая мнемоника по тому же адресу | {counts['SAME_MNEMONIC']} |",
        f"| Разная мнемоника по тому же адресу | {counts['DIFFERENT_MNEMONIC']} |",
        f"| Нет достижимой инструкции BIN по адресу метки | {counts['NO_REACHABLE_BIN_INSTRUCTION']} |",
        f"| Не извлечена инструкция ASM после метки | {counts['NO_SOURCE_INSTRUCTION']} |",
        "",
        f"Из {compared} числовых меток, встретившихся в достижимом BIN-дизассемблировании, {counts['DIFFERENT_MNEMONIC']} имеют другую первую мнемонику. Это основание не считать числовое имя метки доказанной адресной привязкой без отдельного сопоставления.",
        "",
        "## Mnemonic-only последовательности",
        "",
        "Эта дополнительная эвристика ищет последовательные окна инструкций по всему достижимому BIN. Она игнорирует операнды, байты и условия перехода, поэтому кандидат в другом месте не считается установленной релокацией.",
        "",
        "| Длина окна | Меток с достаточным исходником | Совпадение по тому же адресу | Единственный кандидат в другом месте | Несколько кандидатов в другом месте | Нет кандидата |",
        "|---:|---:|---:|---:|---:|---:|",
    ]
    for window in result["sequence_windows"]:
        lines.append(
            f"| {window['width']} | {window['eligible_source_labels']} | {window['same_numeric_address']} | {window['unique_match_elsewhere']} | {window['multiple_matches_elsewhere']} | {window['no_match']} |"
        )
    lines.extend(
        [
            "",
            "## Примеры несовпадений",
            "",
            "| Адрес метки | Строка ASM | Мнемоника ASM | Байты BIN | Мнемоника BIN |",
            "|---:|---:|---|---|---|",
        ]
    )
    examples = [
        row
        for row in result["comparisons"]
        if row["status"] == "DIFFERENT_MNEMONIC"
        and row["address"] in {0x4A10, 0x4A23}
    ]
    for row in examples:
        lines.append(
            f"| `0x{row['address']:04X}` | {row['source_line']} | `{row['source_mnemonic']}` | `{row['bin_bytes']}` | `{row['bin_mnemonic']}` |"
        )
    if not examples:
        lines.append("| Нет фиксированных контрольных примеров | — | — | — | — |")
    lines.extend(
        [
            "",
            "Этот отчёт исторически проверяет ошибочное предположение, что числовой суффикс `code_XXXX` задаёт PC. ASEM listing показывает фактические адреса меток; результат здесь не пригоден для оценки адресного соответствия, релокации или расхождения релизов. Используйте `source-image-audit.md`.",
            "",
        ]
    )
    return "\n".join(lines)


def read_disasm_metadata(path: Path) -> dict[str, Any]:
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if line.startswith("# {"):
            return json.loads(line[2:])
    raise ValueError(f"disassembly metadata not found: {path}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--disasm", type=Path, default=GENERATED / "disasm.lst")
    parser.add_argument("--json-out", type=Path, default=GENERATED / "source-bin-label-audit.json")
    parser.add_argument("--report-out", type=Path, default=GENERATED / "source-bin-label-audit.md")
    args = parser.parse_args()

    source_text, _encoding = read_source_text(args.source)
    disasm_rows = read_disasm(args.disasm)
    result = audit(source_text, disasm_rows)
    result["sequence_windows"] = sequence_alignment_audit(source_text, disasm_rows)
    metadata = read_disasm_metadata(args.disasm)
    output = {
        "schema": "openj7-source-bin-label-audit/v1",
        "source": str(args.source.resolve()),
        "source_sha256": file_sha256(args.source),
        "binary": metadata.get("binary"),
        "binary_sha256": metadata.get("binary_sha256"),
        **result,
    }
    atomic_write(args.json_out, json.dumps(output, ensure_ascii=False, indent=2) + "\n")
    atomic_write(
        args.report_out,
        render_report(result, args.source, args.disasm, str(metadata.get("binary_sha256", "unknown"))),
    )
    counts = result["counts"]
    print(
        "OK: "
        f"same={counts['SAME_MNEMONIC']} different={counts['DIFFERENT_MNEMONIC']} "
        f"unreachable={counts['NO_REACHABLE_BIN_INSTRUCTION']} "
        f"json={args.json_out} report={args.report_out}"
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
