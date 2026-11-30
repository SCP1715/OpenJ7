#!/usr/bin/env python3
"""Собирает ASEM-кандидат и сверяет адреса меток с эталонным BIN."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path
from typing import Any

from _common import GENERATED, atomic_write, read_disasm


WORK_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SOURCE_ROOT = WORK_ROOT.parent / "j7esa-v0.4.9-git" / "source"
DEFAULT_ASEM_ROOT = WORK_ROOT.parents[2] / "tools" / "asem51"
LABEL_LINE_RE = re.compile(
    r"^\s*\d+:\s+(?:\d+\s+)?([0-9A-F]{4,8})\s+code_([0-9A-F]{4}):\s*(?:;.*)?$",
    re.IGNORECASE,
)
LABEL_INLINE_RE = re.compile(
    r"^\s*\d+(?:\+\s*\d+\s+|:\s+)(?:\d+\s+)?([0-9A-F]{4,8})\s+"
    r"(?:(?:[0-9A-F]{2}\s+){0,2}[0-9A-F]{2})\s{2,}"
    r"code_([0-9A-F]{4}):",
    re.IGNORECASE,
)
HEX_RE = re.compile(r"^:([0-9A-Fa-f]+)$")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def parse_intel_hex(text: str) -> dict[int, int]:
    """Проверяет контрольные суммы Intel HEX и возвращает абсолютные байты."""
    memory: dict[int, int] = {}
    base = 0
    eof_seen = False
    for line_number, raw_line in enumerate(text.splitlines(), 1):
        line = raw_line.strip()
        if not line:
            continue
        match = HEX_RE.fullmatch(line)
        if not match:
            raise ValueError(f"строка {line_number}: неверная запись Intel HEX")
        record = bytes.fromhex(match.group(1))
        if len(record) < 5 or len(record) != record[0] + 5:
            raise ValueError(f"строка {line_number}: неверная длина Intel HEX")
        if sum(record) & 0xFF:
            raise ValueError(f"строка {line_number}: ошибка checksum Intel HEX")
        count = record[0]
        address = (record[1] << 8) | record[2]
        record_type = record[3]
        data = record[4 : 4 + count]
        if eof_seen:
            raise ValueError(f"строка {line_number}: данные после EOF")
        if record_type == 0x00:
            for offset, value in enumerate(data):
                absolute = base + address + offset
                if absolute in memory and memory[absolute] != value:
                    raise ValueError(f"строка {line_number}: конфликтующий адрес 0x{absolute:X}")
                memory[absolute] = value
        elif record_type == 0x01:
            if count != 0:
                raise ValueError(f"строка {line_number}: EOF содержит данные")
            eof_seen = True
        elif record_type == 0x02:
            if count != 2:
                raise ValueError(f"строка {line_number}: неверная extended segment address")
            base = int.from_bytes(data, "big") << 4
        elif record_type == 0x04:
            if count != 2:
                raise ValueError(f"строка {line_number}: неверная extended linear address")
            base = int.from_bytes(data, "big") << 16
        elif record_type in (0x03, 0x05):
            continue
        else:
            raise ValueError(f"строка {line_number}: неизвестный тип записи {record_type:02X}")
    if not eof_seen:
        raise ValueError("Intel HEX не содержит EOF")
    return memory


def parse_listing_labels(text: str) -> list[dict[str, Any]]:
    """Извлекает активные source labels с фактическим PC из ASEM listing."""
    labels = []
    for line_number, line in enumerate(text.splitlines(), 1):
        match = LABEL_LINE_RE.match(line)
        if not match:
            match = LABEL_INLINE_RE.match(line)
        if match:
            labels.append(
                {
                    "listing_line": line_number,
                    "assembled_address": int(match.group(1), 16),
                    "label": f"code_{match.group(2).upper()}",
                    "label_suffix": int(match.group(2), 16),
                }
            )
    return labels


def parse_listing_symbols(text: str) -> list[dict[str, Any]]:
    """Извлекает именованные адресные символы, а не только code_XXXX метки."""
    symbol_re = re.compile(
        r"^\s*\d+(?:\+\s*\d+\s+|:\s+)"
        r"(?:\d+\s+)?"
        r"([0-9A-F]{4,8})\s+([A-Za-z_][A-Za-z0-9_]*):",
        re.IGNORECASE,
    )
    inline_symbol_re = re.compile(
        r"^\s*\d+(?:\+\s*\d+\s+|:\s+)(?:\d+\s+)?"
        r"([0-9A-F]{4,8})\s+"
        r"(?:(?:[0-9A-F]{2}\s+){0,2}[0-9A-F]{2})\s{2,}"
        r"([A-Za-z_][A-Za-z0-9_]*):",
        re.IGNORECASE,
    )
    symbols = []
    for listing_line, line in enumerate(text.splitlines(), 1):
        match = symbol_re.match(line)
        if not match:
            match = inline_symbol_re.match(line)
        if match:
            symbols.append(
                {
                    "listing_line": listing_line,
                    "assembled_address": int(match.group(1), 16),
                    "label": match.group(2),
                }
            )
    return symbols


def parse_listing_instructions(text: str) -> list[dict[str, Any]]:
    """Извлекает инструкции ASEM с фактическим PC и текстом исходной строки."""
    row_re = re.compile(
        r"^\s*(\d+)(?:\+\s*(\d+)\s+|:\s+)(?:\d+\s+)?([0-9A-F]{4,8})\s+"
        r"((?:[0-9A-F]{2}\s+){0,2}[0-9A-F]{2})\s{2,}(.+?)\s*$",
        re.IGNORECASE,
    )
    rows = []
    for listing_line, line in enumerate(text.splitlines(), 1):
        match = row_re.match(line)
        if not match:
            continue
        source_statement = match.group(5).split(";", 1)[0].strip()
        source_statement = re.sub(r"^[A-Za-z_][A-Za-z0-9_]*:\s*", "", source_statement)
        if not source_statement:
            continue
        rows.append(
            {
                "listing_line": listing_line,
                "asem_source_line": int(match.group(1)),
                "expansion_index": int(match.group(2)) if match.group(2) else None,
                "address": int(match.group(3), 16),
                "bytes": bytes.fromhex(match.group(4)),
                "source_statement": source_statement,
            }
        )
    return rows


def parse_listing_emissions(text: str) -> tuple[dict[int, dict[str, Any]], dict[str, int]]:
    """Сопоставляет каждый байт из листинга с исходной assembler-строкой."""
    main_re = re.compile(
        r"^\s*(?P<source_line>\d+)(?:(?:\+\s*(?P<expansion>\d+))|:)\s+"
        r"(?:(?P<file_index>\d+)\s+)?(?P<address>[0-9A-F]{4,8})\t+"
        r"(?P<bytes>(?:[0-9A-F]{2}(?: +[0-9A-F]{2})*)?)\t+"
        r"(?P<statement>.*)$",
        re.IGNORECASE,
    )
    continuation_re = re.compile(
        r"^\s*(?:(?P<file_index>\d+)\s+)?(?P<address>[0-9A-F]{4,8})\t+"
        r"(?P<bytes>(?:[0-9A-F]{2}(?: +[0-9A-F]{2})*)?)"
        r"(?:\t+.*)?\s*$",
        re.IGNORECASE,
    )
    label_re = re.compile(r"^([A-Za-z_][A-Za-z0-9_$]*):\s*(.*)$")
    emissions: dict[int, dict[str, Any]] = {}
    current_origin: dict[str, Any] | None = None
    duplicate_byte_count = 0
    conflicting_byte_count = 0
    ambiguous_origin_count = 0
    listing_byte_count = 0

    for listing_line, line in enumerate(text.splitlines(), 1):
        match = main_re.match(line)
        if match:
            raw_bytes = match.group("bytes")
            if not raw_bytes:
                continue
            statement = match.group("statement").split(";", 1)[0].strip()
            source_label = None
            label_match = label_re.match(statement)
            if label_match:
                source_label, statement = label_match.groups()
            directive = statement.split(None, 1)[0].lower() if statement else "<unknown>"
            current_origin = {
                "listing_line": listing_line,
                "source_line": int(match.group("source_line")),
                "source_file_index": (
                    int(match.group("file_index")) if match.group("file_index") else None
                ),
                "expansion_index": (
                    int(match.group("expansion")) if match.group("expansion") else None
                ),
                "source_label": source_label,
                "directive": directive.upper(),
                "source_statement": statement,
            }
            address = int(match.group("address"), 16)
        else:
            match = continuation_re.match(line)
            if not match or current_origin is None or not match.group("bytes"):
                continue
            raw_bytes = match.group("bytes")
            address = int(match.group("address"), 16)

        for offset, value in enumerate(bytes.fromhex(raw_bytes)):
            absolute = address + offset
            listing_byte_count += 1
            row = {"value": value, **current_origin}
            previous = emissions.get(absolute)
            if previous is not None:
                duplicate_byte_count += 1
                if previous["value"] != value:
                    conflicting_byte_count += 1
                    raise ValueError(
                        f"листинг содержит конфликт байта 0x{absolute:04X}"
                    )
                if any(
                    previous[key] != row[key]
                    for key in (
                        "source_line",
                        "source_file_index",
                        "source_label",
                        "directive",
                        "source_statement",
                    )
                ):
                    ambiguous_origin_count += 1
                continue
            emissions[absolute] = row

    return emissions, {
        "listing_byte_count": listing_byte_count,
        "unique_address_count": len(emissions),
        "duplicate_byte_count": duplicate_byte_count,
        "conflicting_byte_count": conflicting_byte_count,
        "ambiguous_origin_count": ambiguous_origin_count,
    }


def assemble_candidate(
    source_root: Path, asem_root: Path, *, keep_outputs: bool = False
) -> tuple[dict[int, int], list[dict[str, Any]], dict[str, str], str]:
    assembler = asem_root / "ASEMW.EXE"
    include_dir = asem_root / "MCU"
    source_file = source_root / "j7es.asm"
    device_include = include_dir / "C509.MCU"
    for required in (assembler, source_file, device_include):
        if not required.is_file():
            raise FileNotFoundError(required)

    with tempfile.TemporaryDirectory(prefix="openj7-asem-image-") as temporary:
        temp_root = Path(temporary)
        hex_path = temp_root / "j7es.hex"
        listing_path = temp_root / "j7es.lst"
        env = os.environ.copy()
        env["ASEM51INC"] = str(include_dir)
        result = subprocess.run(
            [str(assembler), "j7es.asm", str(hex_path), str(listing_path), "/COLUMNS"],
            cwd=source_root,
            env=env,
            capture_output=True,
            text=True,
            errors="replace",
            check=False,
        )
        if result.returncode != 0 or not hex_path.is_file() or not listing_path.is_file():
            raise RuntimeError(
                "ASEM assembly failed: "
                f"exit={result.returncode}; stdout={result.stdout[-1200:]!r}; "
                f"stderr={result.stderr[-1200:]!r}"
            )
        hex_text = hex_path.read_text(encoding="ascii")
        # Листинг содержит CP437-разделители; синтаксис адресных строк ASCII.
        listing_text = listing_path.read_text(encoding="cp437", errors="replace")
        memory = parse_intel_hex(hex_text)
        labels = parse_listing_labels(listing_text)
        hashes = {
            "assembler_sha256": sha256_file(assembler),
            "device_include_sha256": sha256_file(device_include),
            "source_sha256": sha256_file(source_file),
        }
        if keep_outputs:
            # Сборка не экспортирует BIN: временные HEX/listing создаются только для аудита.
            GENERATED.mkdir(parents=True, exist_ok=True)
            atomic_write(GENERATED / "asem-candidate.hex", hex_path.read_bytes())
            atomic_write(GENERATED / "asem-candidate.lst", listing_path.read_bytes())
        return memory, labels, hashes, listing_text


def compare_candidate(
    candidate: dict[int, int], labels: list[dict[str, Any]], reference: bytes,
    reachable_rows: list[dict[str, Any]] | None = None,
    listing_text: str | None = None,
) -> dict[str, Any]:
    if not candidate:
        raise ValueError("ASEM HEX не содержит байтов")
    emitted_addresses = set(candidate)
    matched_addresses = emitted_addresses & set(range(len(reference)))
    diff_addresses = sorted(
        address for address in matched_addresses if candidate[address] != reference[address]
    )
    label_rows = []
    for label in labels:
        pc = label["assembled_address"]
        available = all(pc + offset in candidate for offset in range(3))
        same = available and pc + 2 < len(reference) and all(
            candidate[pc + offset] == reference[pc + offset] for offset in range(3)
        )
        label_rows.append(
            {
                **label,
                "candidate_bytes": bytes(candidate[pc + i] for i in range(3)).hex(" ").upper()
                if available else None,
                "reference_bytes": reference[pc : pc + 3].hex(" ").upper()
                if pc + 2 < len(reference) else None,
                "three_byte_match": bool(same),
            }
        )

    instruction_summary = None
    if reachable_rows is not None:
        exact_instructions = 0
        differing_instructions = 0
        missing_instructions = 0
        exact_bytes = 0
        total_bytes = 0
        differing_examples = []
        for row in reachable_rows:
            pc = row["address"]
            opcode = bytes(row["bytes"])
            total_bytes += len(opcode)
            if not all(pc + offset in candidate for offset in range(len(opcode))):
                missing_instructions += 1
                continue
            candidate_bytes = bytes(candidate[pc + offset] for offset in range(len(opcode)))
            if candidate_bytes == opcode:
                exact_instructions += 1
                exact_bytes += len(opcode)
            else:
                differing_instructions += 1
                if len(differing_examples) < 12:
                    differing_examples.append(
                        {
                            "address": f"0x{pc:04X}",
                            "mnemonic": row["mnemonic"],
                            "candidate": candidate_bytes.hex(" ").upper(),
                            "reference": opcode.hex(" ").upper(),
                        }
                    )
        instruction_summary = {
            "reachable_instruction_count": len(reachable_rows),
            "exact_instruction_count": exact_instructions,
            "differing_instruction_count": differing_instructions,
            "missing_instruction_count": missing_instructions,
            "exact_instruction_bytes": exact_bytes,
            "total_reachable_instruction_bytes": total_bytes,
            "differing_examples": differing_examples,
        }

    page_differences = Counter(address >> 12 for address in diff_addresses)
    diff_spans = 0
    previous = None
    for address in diff_addresses:
        if previous is None or address != previous + 1:
            diff_spans += 1
        previous = address
    label_matches = sum(row["three_byte_match"] for row in label_rows)
    sample = [row for row in label_rows if row["label"] in {"code_4A10", "code_4A23", "RESET_0"}]
    result = {
        "candidate_emitted_byte_count": len(candidate),
        "reference_byte_count": len(reference),
        "candidate_reference_equal_bytes": len(matched_addresses) - len(diff_addresses),
        "candidate_reference_differing_bytes": len(diff_addresses),
        "candidate_reference_unmatched_emitted_addresses": len(emitted_addresses - matched_addresses),
        "difference_spans": diff_spans,
        "difference_bytes_by_4k_page": {
            f"0x{page:X}000-0x{page:X}FFF": count
            for page, count in sorted(page_differences.items())
        },
        "active_code_label_count": len(label_rows),
        "active_code_label_unique_names": len({row["label"] for row in label_rows}),
        "active_code_label_three_byte_matches": label_matches,
        "active_code_label_three_byte_mismatches": len(label_rows) - label_matches,
        # Keep the full address crosswalk so later analyses use ASEM's actual PC,
        # never the hexadecimal suffix embedded in a source label.
        "active_code_label_map": label_rows,
        "label_samples": sample,
        "reachable_instruction_comparison": instruction_summary,
    }
    if listing_text is not None:
        emissions, listing_stats = parse_listing_emissions(listing_text)
        listing_mismatches = [
            address
            for address, value in candidate.items()
            if address not in emissions or emissions[address]["value"] != value
        ]
        difference_source_map = []
        directive_counts: Counter[str] = Counter()
        unattributed_difference_count = 0
        for address in diff_addresses:
            owner = emissions.get(address)
            if owner is None:
                unattributed_difference_count += 1
                owner = {
                    "directive": "UNMAPPED",
                    "source_line": None,
                    "listing_line": None,
                    "source_file_index": None,
                    "source_label": None,
                    "source_statement": None,
                }
            directive_counts[owner["directive"]] += 1
            difference_source_map.append({
                "address": f"0x{address:04X}",
                "candidate_byte": f"{candidate[address]:02X}",
                "reference_byte": f"{reference[address]:02X}",
                **{
                    key: owner[key]
                    for key in (
                        "directive",
                        "source_line",
                        "listing_line",
                        "source_file_index",
                        "source_label",
                        "source_statement",
                    )
                },
            })
        listing_classification_complete = (
            not listing_mismatches
            and not unattributed_difference_count
            and not listing_stats["ambiguous_origin_count"]
        )
        result["source_emission_classification"] = {
            **listing_stats,
            "candidate_listing_mismatch_count": len(listing_mismatches),
            "candidate_listing_mismatch_addresses": [
                f"0x{address:04X}" for address in listing_mismatches[:32]
            ],
            "unattributed_difference_byte_count": unattributed_difference_count,
            "difference_bytes_by_source_directive": dict(sorted(directive_counts.items())),
            "classification_complete": listing_classification_complete,
            "difference_source_map": difference_source_map,
        }
    return result


def render_report(result: dict[str, Any], hashes: dict[str, str], bin_hash: str) -> str:
    label_matches = result["active_code_label_three_byte_matches"]
    label_total = result["active_code_label_count"]
    instruction = result["reachable_instruction_comparison"]
    lines = [
        "# ASEM-кандидат: сверка адресной карты с reference BIN",
        "",
        "> Это исследовательская сборка pinned source, не восстановление оригинального toolchain. Генератор не создаёт BIN.",
        "",
        f"Исходник `j7es.asm`: SHA-256 `{hashes['source_sha256']}`.",
        f"ASEMW.EXE: SHA-256 `{hashes['assembler_sha256']}`; C509.MCU: SHA-256 `{hashes['device_include_sha256']}`.",
        f"Reference BIN: SHA-256 `{bin_hash}`.",
        "",
        "## Адресные метки",
        "",
        f"В активном ASEM listing найдено {label_total} меток `code_XXXX`; у {label_matches} из них первые три байта по фактическому PC листинга совпадают с reference BIN.",
        "Суффикс `XXXX` — часть имени метки, а не адрес в BIN. Например, `code_4A10` в listing разрешается в `0x35F5`, где обе сборки содержат `20 62 0D`; адрес `0x4A10` из суффикса использовать нельзя.",
        "Полная таблица всех меток, фактических ASEM PC и сравнения первых трёх байтов сохранена в JSON поле `active_code_label_map`.",
        "",
        "## Сверка образов",
        "",
        f"ASEM HEX содержит {result['candidate_emitted_byte_count']} байт; из них {result['candidate_reference_equal_bytes']} совпадают и {result['candidate_reference_differing_bytes']} отличаются в пределах reference BIN. Различия составляют {result['difference_spans']} непрерывных диапазонов.",
    ]
    emissions = result.get("source_emission_classification")
    if emissions is None:
        lines.append("Сопоставление каждого отличающегося байта с source listing не выполнялось.")
    else:
        completeness = "полна" if emissions["classification_complete"] else "неполна"
        lines.append(
            f"Атрибуция к source listing {completeness}: {emissions['unique_address_count']} уникальных адресов листинга, "
            f"{emissions['unattributed_difference_byte_count']} отличающихся байтов без source-строки и "
            f"{emissions['candidate_listing_mismatch_count']} расхождений HEX/listing."
        )
        lines.extend([
            "",
            "## Source listing origin для отличающихся байтов",
            "",
            "Каждый отличающийся адрес сопоставлен с байтами, которые ASEM listing приписывает активной source-строке. Это классифицирует источник в исследовательской ASEM-сборке, но не доказывает, что reference BIN собран этим toolchain, и не объясняет происхождение каждого различия значений/конфигурации.",
            "",
            "| Тип assembler-строки | Отличающихся байтов |",
            "|---|---:|",
        ])
        for directive, count in emissions["difference_bytes_by_source_directive"].items():
            lines.append(f"| `{directive}` | {count} |")
        lines.extend([
            "",
            "Полная адресная карта хранит candidate/reference bytes, номер строки ASEM, метку и директиву в JSON `source_emission_classification.difference_source_map`.",
        ])
        if emissions["classification_complete"]:
            counts = emissions["difference_bytes_by_source_directive"]
            if counts.get("LJMP", 0) == 3:
                lines.append(
                    "Три байта `LJMP` относятся к трёхбайтовой source-записи вектора EX1; оставшиеся различия отнесены к директивам инициализации данных `DB`/`DW`."
                )
    lines.extend(["", "## Достижимые инструкции BIN", ""])
    if instruction:
        lines.append(
            f"Из {instruction['reachable_instruction_count']} декодированных достижимых инструкций байт-в-байт совпали {instruction['exact_instruction_count']}; отличаются {instruction['differing_instruction_count']}, отсутствуют в HEX {instruction['missing_instruction_count']}. Совпавшие инструкции занимают {instruction['exact_instruction_bytes']} из {instruction['total_reachable_instruction_bytes']} байт."
        )
        if instruction["differing_examples"]:
            lines.extend(["", "Первые отличия:", ""])
            for row in instruction["differing_examples"]:
                lines.append(
                    f"- `{row['address']}` `{row['mnemonic']}`: ASEM `{row['candidate']}`, BIN `{row['reference']}`"
                )
    else:
        lines.append("Сопоставление с disasm.lst не выполнялось.")
    lines.extend(["", "## Различия по 4-КиБ страницам", "", "| Диапазон | Байтов отличается |", "|---|---:|"])
    for page, count in result["difference_bytes_by_4k_page"].items():
        lines.append(f"| `{page}` | {count} |")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path, default=DEFAULT_SOURCE_ROOT)
    parser.add_argument("--asem-root", type=Path, default=DEFAULT_ASEM_ROOT)
    parser.add_argument("--bin", type=Path, default=WORK_ROOT.parents[2] / "j7esa_v0.4.9.bin")
    parser.add_argument("--disasm", type=Path, default=GENERATED / "disasm.lst")
    parser.add_argument("--json-out", type=Path, default=GENERATED / "source-image-audit.json")
    parser.add_argument("--report-out", type=Path, default=GENERATED / "source-image-audit.md")
    args = parser.parse_args()

    candidate, labels, hashes, listing_text = assemble_candidate(args.source_root, args.asem_root)
    reference = args.bin.read_bytes()
    reachable_rows = read_disasm(args.disasm) if args.disasm.is_file() else None
    result = compare_candidate(
        candidate, labels, reference, reachable_rows, listing_text
    )
    output = {
        "schema": "openj7-source-image-audit/v1",
        "source_root": str(args.source_root.resolve()),
        "asem_root": str(args.asem_root.resolve()),
        "reference_bin": str(args.bin.resolve()),
        "reference_bin_sha256": sha256_file(args.bin),
        "input_hashes": hashes,
        **result,
    }
    atomic_write(args.json_out, json.dumps(output, ensure_ascii=False, indent=2) + "\n")
    atomic_write(args.report_out, render_report(result, hashes, output["reference_bin_sha256"]))
    print(
        "OK: "
        f"active-labels={result['active_code_label_count']} "
        f"label-3byte-matches={result['active_code_label_three_byte_matches']} "
        f"image-differences={result['candidate_reference_differing_bytes']} "
        f"report={args.report_out}"
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
