#!/usr/bin/env python3
"""Извлекает перекрёстные ссылки RAM-символов из дерева ASM-референса."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

from _common import GENERATED, write_json


WORK_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SOURCE_ROOT = WORK_ROOT.parent / "j7esa-v0.4.9-git" / "source"
DEFAULT_RAM_MAP = DEFAULT_SOURCE_ROOT / "j7es_ram.asm"
DEFAULT_OUTPUT = GENERATED / "source-xref.json"
DEFAULT_BIT_REPORT = GENERATED / "source-bit-xref.md"

DEFINITION_RE = re.compile(
    r"^\s*([A-Za-z_][A-Za-z0-9_.$]*)\s+equ\s+([0-9A-F]+h?)\b", re.IGNORECASE
)
SYMBOL_RE = re.compile(r"(?<![A-Za-z0-9_.$])([A-Za-z_][A-Za-z0-9_$]*)(\.\d+)?(?![A-Za-z0-9_.$])")
HEX_SUFFIX_RE = re.compile(r"^([0-9A-F]+)h$", re.IGNORECASE)

MNEMONICS = {
    "acall", "add", "addc", "ajmp", "anl", "cjne", "clr", "cpl", "da",
    "dec", "div", "djnz", "inc", "jb", "jbc", "jc", "jmp", "jnb", "jnc",
    "jnp", "jnz", "jnt0", "jnt1", "jz", "ljmp", "lcall", "mov", "movc", "movx",
    "mul", "nop", "orl", "pop", "push", "ret", "reti", "rl", "rlc", "rr",
    "rrc", "setb", "sjmp", "subb", "swap", "xch", "xchd", "xrl",
}

DIRECTIVES = {
    "db", "dd", "df", "ds", "dw", "end", "equ", "include", "org", "segment",
    "using", "public", "extern", "name", "dseg", "cseg", "bseg", "xseg", "rseg", "endm",
    "if", "ifdef", "ifndef", "else", "endif", "endifif", "set", "define", "undef",
}
MACRO_HEADER_RE = re.compile(
    r"^\s*([A-Za-z_][A-Za-z0-9_.$]*)\s+macro\b(.*)$", re.IGNORECASE
)
MACRO_END_RE = re.compile(r"^\s*endm\b", re.IGNORECASE)
REPT_RE = re.compile(r"^\s*rept\b", re.IGNORECASE)


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def parse_number(value: str) -> int:
    match = HEX_SUFFIX_RE.fullmatch(value)
    return int(match.group(1), 16) if match else int(value, 10)


def read_source_text(path: Path) -> tuple[str, str]:
    raw = path.read_bytes()
    try:
        return raw.decode("utf-8-sig"), "utf-8-sig"
    except UnicodeDecodeError:
        # В старых комментариях встречаются неопределённые для Windows-1251 байты.
        return raw.decode("cp1251", errors="replace"), "cp1251-replacement"


def load_symbols(ram_map: Path) -> dict[str, dict[str, Any]]:
    symbols: dict[str, dict[str, Any]] = {}
    ram_text, _ = read_source_text(ram_map)
    for line_number, line in enumerate(ram_text.splitlines(), 1):
        code = line.split(";", 1)[0]
        match = DEFINITION_RE.match(code)
        if not match:
            continue
        name, raw_value = match.groups()
        value = parse_number(raw_value)
        symbols[name.upper()] = {
            "name": name,
            "value": value,
            "value_hex": f"0x{value:02X}",
            "definition": {"file": ram_map.name, "line": line_number},
        }
    if not symbols:
        raise ValueError(f"не найдены EQU-символы в карте RAM: {ram_map}")
    return symbols


def _label_and_instruction(line: str, current_label: str) -> tuple[str, str, str]:
    stripped = line.strip()
    if not stripped:
        return current_label, "", ""
    parts = stripped.split(None, 1)
    first = parts[0]
    remainder = parts[1] if len(parts) > 1 else ""
    first_lower = first.rstrip(":").lower()
    if first_lower in MNEMONICS or first_lower in DIRECTIVES or first_lower == "macro":
        return current_label, first_lower, remainder.strip()
    if first.endswith(":"):
        current_label = first[:-1]
        remainder = remainder.strip()
        if not remainder:
            return current_label, "", ""
        parts = remainder.split(None, 1)
        operands = parts[1] if len(parts) > 1 else ""
        return current_label, parts[0].lower(), operands.strip()
    if remainder:
        second_parts = remainder.split(None, 1)
        second = second_parts[0].lower()
        if second not in MNEMONICS and second not in DIRECTIVES and second != "macro":
            return current_label, "", ""
        current_label = first
        operands = second_parts[1] if len(second_parts) > 1 else ""
        return current_label, second, operands.strip()
    return first, "", ""


def classify_operands(mnemonic: str, operands: list[str]) -> list[str]:
    access = ["none"] * len(operands)
    if mnemonic == "mov" and len(operands) == 2:
        access = ["write", "read"]
    elif mnemonic in {"inc", "dec", "djnz", "xch", "xchd", "anl", "orl", "xrl"} and operands:
        access[0] = "read-write"
        if len(operands) > 1:
            access[1] = "read"
    elif mnemonic in {"setb", "clr"} and operands:
        access[0] = "write"
    elif mnemonic == "cpl" and operands:
        access[0] = "read-write"
    elif mnemonic in {"jb", "jnb", "cjne"}:
        access = ["read"] * len(operands)
    elif mnemonic == "jbc" and operands:
        access[0] = "read-write"
    elif mnemonic in {"push"} and operands:
        access[0] = "read"
    elif mnemonic in {"pop"} and operands:
        access[0] = "write"
    elif mnemonic in {"add", "addc", "subb"}:
        access = ["read"] * len(operands)
    return access


def bit_address(storage_address: int, bit_index: int) -> int | None:
    if 0x20 <= storage_address <= 0x2F:
        return (storage_address - 0x20) * 8 + bit_index
    return None


def _split_arguments(text: str) -> list[str]:
    return [part.strip() for part in text.split(",") if part.strip()]


def _load_macro_definitions(
    source_root: Path,
) -> tuple[dict[str, dict[str, Any]], dict[str, set[int]]]:
    """Читает макросы и отмечает их строки, чтобы не считать шаблон вызовом."""
    macros: dict[str, dict[str, Any]] = {}
    definition_lines: dict[str, set[int]] = defaultdict(set)
    for path in sorted(source_root.glob("*.asm")):
        lines, _ = read_source_text(path)
        source_lines = lines.splitlines()
        index = 0
        while index < len(source_lines):
            header_line = source_lines[index].split(";", 1)[0]
            header = MACRO_HEADER_RE.match(header_line)
            if not header:
                index += 1
                continue

            name, raw_parameters = header.groups()
            parameters = [
                item.strip().upper()
                for item in _split_arguments(raw_parameters)
            ]
            body: list[tuple[int, str]] = []
            definition_lines[path.name].add(index + 1)
            depth = 1
            end = index + 1
            while end < len(source_lines):
                raw = source_lines[end]
                code = raw.split(";", 1)[0]
                definition_lines[path.name].add(end + 1)
                if MACRO_HEADER_RE.match(code) or REPT_RE.match(code):
                    depth += 1
                elif MACRO_END_RE.match(code):
                    depth -= 1
                    if depth == 0:
                        break
                body.append((end + 1, raw))
                end += 1

            if depth != 0:
                raise ValueError(f"не завершено определение макроса {name} в {path}:{index + 1}")
            key = name.upper()
            if key in macros:
                raise ValueError(f"повторное определение макроса {name}: {path}:{index + 1}")
            entry_label = None
            active_label = ""
            for _, raw in body:
                active_label, _, _ = _label_and_instruction(
                    raw.split(";", 1)[0], active_label
                )
                if active_label:
                    entry_label = active_label
                    break
            macros[key] = {
                "name": name,
                "parameters": parameters,
                "body": body,
                "file": path.name,
                "line": index + 1,
                "entry_label": entry_label,
            }
            definition_lines[path.name].add(end + 1)
            index = end + 1
    return macros, definition_lines


def _substitute_parameters(text: str, bindings: dict[str, str]) -> str:
    for parameter, value in bindings.items():
        text = re.sub(
            rf"(?<![A-Za-z0-9_.$]){re.escape(parameter)}(?![A-Za-z0-9_.$])",
            lambda _: value,
            text,
            flags=re.IGNORECASE,
        )
    return text


def macro_expansion_references(
    source_root: Path, symbols: dict[str, dict[str, Any]]
) -> list[dict[str, Any]]:
    """Связывает RAM-ссылки из тел макросов с исходными call-site-ами.

    Условные директивы остаются перечисленными без вычисления. Поэтому запись
    показывает возможную развёрнутую ссылку, но сама по себе не доказывает,
    что её ветвь активна или достижима в выбранной сборке.
    """
    macros, definition_lines = _load_macro_definitions(source_root)
    references: list[dict[str, Any]] = []

    def expand(
        macro_name: str,
        arguments: list[str],
        callsite: dict[str, Any],
        chain: list[str],
    ) -> None:
        key = macro_name.upper()
        macro = macros[key]
        if key in (name.upper() for name in chain):
            raise ValueError(f"рекурсивное раскрытие макроса: {' -> '.join(chain + [macro_name])}")
        if len(chain) >= 16:
            raise ValueError(f"глубина раскрытия макросов превышена: {' -> '.join(chain)}")
        parameters = macro["parameters"]
        if len(arguments) != len(parameters):
            raise ValueError(
                f"макрос {macro['name']} ожидает {len(parameters)} аргументов, "
                f"получено {len(arguments)} в {callsite['file']}:{callsite['line']}"
            )
        bindings = dict(zip(parameters, arguments))
        active_chain = chain + [macro["name"]]

        for body_line, raw in macro["body"]:
            code = _substitute_parameters(raw.split(";", 1)[0], bindings).strip()
            if not code:
                continue
            first = code.split(None, 1)[0].rstrip(":")
            nested_name = first.upper()
            if nested_name in macros:
                nested_args = _split_arguments(code[len(first):].strip())
                expand(nested_name, nested_args, callsite, active_chain)
                continue

            current_label, mnemonic, raw_operands = _label_and_instruction(code, "")
            if mnemonic not in MNEMONICS:
                continue
            operands = [part.strip() for part in raw_operands.split(",")]
            modes = classify_operands(mnemonic, operands)
            for operand_index, operand in enumerate(operands):
                for match in SYMBOL_RE.finditer(operand):
                    name, bit_suffix = match.groups()
                    symbol = symbols.get(name.upper())
                    if not symbol:
                        continue
                    bit_index = int(bit_suffix[1:]) if bit_suffix else None
                    reference: dict[str, Any] = {
                        "symbol": symbol["name"],
                        "value": symbol["value"],
                        "access": modes[operand_index] if operand_index < len(modes) else "unknown",
                        "bit_index": bit_index,
                        "bit_address": bit_address(symbol["value"], bit_index) if bit_index is not None else None,
                        "callsite": callsite,
                        "macro_chain": active_chain,
                        "definition": {"file": macro["file"], "line": macro["line"]},
                        "definition_entry_label": macro["entry_label"],
                        "expanded_statement": {
                            "file": macro["file"],
                            "line": body_line,
                            "label": current_label,
                            "mnemonic": mnemonic,
                            "operand": operand,
                        },
                    }
                    references.append(reference)

    for path in sorted(source_root.glob("*.asm")):
        source_lines, _ = read_source_text(path)
        current_label = ""
        for line_number, raw in enumerate(source_lines.splitlines(), 1):
            if line_number in definition_lines.get(path.name, set()):
                continue
            code = raw.split(";", 1)[0].strip()
            if not code:
                continue
            first = code.split(None, 1)[0].rstrip(":")
            key = first.upper()
            if key in macros:
                arguments = _split_arguments(code[len(first):].strip())
                expand(
                    key,
                    arguments,
                    {
                        "file": path.name,
                        "line": line_number,
                        "label": current_label,
                        "statement": code,
                    },
                    [],
                )
                continue
            current_label, _, _ = _label_and_instruction(code, current_label)
    return references


def numeric_address_aliases(result: dict[str, Any]) -> list[dict[str, Any]]:
    """Find equal numeric values used by direct-byte and IDATA bit operands."""
    byte_symbols: dict[int, list[dict[str, Any]]] = defaultdict(list)
    bit_operands: dict[int, list[dict[str, Any]]] = defaultdict(list)

    for symbol in result["symbols"]:
        for ref in symbol["references"]:
            if ref["bit_index"] is None:
                byte_symbols[symbol["value"]].append(symbol)
            elif ref.get("bit_address") is not None:
                bit_operands[ref["bit_address"]].append({
                    "symbol": symbol,
                    "bit_index": ref["bit_index"],
                })

    aliases: list[dict[str, Any]] = []
    for numeric_value in sorted(byte_symbols.keys() & bit_operands.keys()):
        byte_names = sorted({symbol["name"] for symbol in byte_symbols[numeric_value]})
        bit_names = sorted({
            f"{entry['symbol']['name']}.{entry['bit_index']}"
            for entry in bit_operands[numeric_value]
        })
        aliases.append({
            "numeric_value": numeric_value,
            "byte_symbols": byte_names,
            "bit_symbols": bit_names,
        })
    return aliases


def extract(source_root: Path, ram_map: Path) -> dict[str, Any]:
    symbols = load_symbols(ram_map)
    macro_definitions, macro_definition_lines = _load_macro_definitions(source_root)
    macro_names = set(macro_definitions)
    hits: dict[str, list[dict[str, Any]]] = defaultdict(list)
    files: list[dict[str, str]] = []
    total_statements = 0
    macro_lines = 0

    for path in sorted(source_root.glob("*.asm")):
        relative = path.name
        source_text, encoding = read_source_text(path)
        files.append({"path": relative, "sha256": file_sha256(path), "encoding": encoding})
        current_label = ""
        in_macro = False
        for line_number, raw in enumerate(source_text.splitlines(), 1):
            code = raw.split(";", 1)[0]
            if not code.strip():
                continue
            first_token = code.strip().split(None, 1)[0].rstrip(":").upper()
            if (
                line_number not in macro_definition_lines.get(relative, set())
                and first_token in macro_names
            ):
                # Вызов макроса не является новой меткой; его ссылки раскрываются отдельно.
                continue
            current_label, mnemonic, raw_operands = _label_and_instruction(code, current_label)
            if "macro" in code.lower().split():
                in_macro = True
                macro_lines += 1
                continue
            if mnemonic == "endm" or code.strip().lower().startswith("endm"):
                in_macro = False
                continue
            if in_macro:
                macro_lines += 1
            if mnemonic not in MNEMONICS:
                continue
            total_statements += 1
            operands = [part.strip() for part in raw_operands.split(",")]
            modes = classify_operands(mnemonic, operands)
            for operand_index, operand in enumerate(operands):
                for match in SYMBOL_RE.finditer(operand):
                    name, bit_suffix = match.groups()
                    symbol = symbols.get(name.upper())
                    if not symbol:
                        continue
                    mode = modes[operand_index] if operand_index < len(modes) else "unknown"
                    bit_index = int(bit_suffix[1:]) if bit_suffix else None
                    hit = {
                        "file": relative,
                        "line": line_number,
                        "label": current_label,
                        "mnemonic": mnemonic,
                        "operand": operand,
                        "operand_index": operand_index,
                        "access": mode,
                        "bit_index": bit_index,
                        "macro_definition": in_macro,
                    }
                    if bit_index is not None:
                        hit["bit_address"] = bit_address(symbol["value"], bit_index)
                    hits[name.upper()].append(hit)

    if not files:
        raise ValueError(f"в {source_root} не найдены ASM-файлы")

    result_symbols = []
    for key in sorted(hits, key=lambda item: (symbols[item]["value"], item)):
        refs = hits[key]
        modes = defaultdict(int)
        contexts = defaultdict(set)
        for ref in refs:
            modes[ref["access"]] += 1
            contexts[ref["file"]].add(ref["label"])
        result_symbols.append({
            **symbols[key],
            "reference_count": len(refs),
            "access_counts": dict(sorted(modes.items())),
            "files": sorted(contexts),
            "references": refs,
        })

    macro_references = macro_expansion_references(source_root, symbols)

    return {
        "schema": "openj7-source-symbol-xref/v1",
        "source_root": str(source_root.resolve()),
        "ram_map": str(ram_map.resolve()),
        "ram_map_sha256": file_sha256(ram_map),
        "source_files": files,
        "source_file_count": len(files),
        "instruction_statement_count": total_statements,
        "macro_definition_line_count": macro_lines,
        "symbols_with_references": len(result_symbols),
        "symbols": result_symbols,
        "macro_expansion_reference_count": len(macro_references),
        "macro_expansion_references": macro_references,
        "limitations": [
            "Макро-ссылки раскрыты до известных вызовов, но IF/ELSE директивы перечислены без выбора compile-time ветви.",
            "Это текстовый xref по RAM-карте, а не полное разрешение вычисляемых адресов или эквивалентность source/BIN.",
            "Классификация R/W эвристическая и зависит от формата операндов ASEM-51; записи macro_definition нужно трактовать отдельно.",
            "Наличие ссылки не доказывает исполнимость, естественную достижимость, время жизни или соответствие BIN.",
        ],
    }


def render_bit_report(result: dict[str, Any]) -> str:
    """Render exact named-bit and whole-byte RAM references for bit-addressable IDATA."""
    lines = [
        "# Перекрёстные ссылки битовых RAM-символов",
        "",
        "Автогенерируемый индекс по закреплённым ASM-файлам и карте RAM. Классы",
        "доступа эвристические; строки macro-definition — шаблоны, не отдельные",
        "исполнения. Отчёт не разрешает вычисляемые адреса и не доказывает",
        "достижимость или соответствие BIN.",
        "",
        f"Источник: `{result['source_root']}`; RAM map SHA-256: `"
        f"{result['ram_map_sha256']}`.",
        "",
    ]

    aliases = numeric_address_aliases(result)
    lines.extend([
        "## Совпадения числовых значений адресов",
        "",
        "Совпадение цифр не означает один storage: прямой адрес байта и bit-address",
        "относятся к разным адресным пространствам. Список строится только по",
        "именованным whole-byte и bit-операндам из закреплённых ASM-файлов.",
        "",
        "| Число | Прямой байт | Битовый операнд |",
        "|---:|---|---|",
    ])
    for alias in aliases:
        lines.append(
            f"| `0x{alias['numeric_value']:02X}` | "
            f"{', '.join(f'`{name}`' for name in alias['byte_symbols'])} | "
            f"{', '.join(f'`{name}`' for name in alias['bit_symbols'])} |"
        )
    if not aliases:
        lines.append("| — | — | — |")
    lines.append("")

    for symbol in result["symbols"]:
        address = symbol["value"]
        if not 0x20 <= address <= 0x2F:
            continue
        refs = symbol["references"]
        byte_refs = [ref for ref in refs if ref["bit_index"] is None]
        bit_refs: dict[int, list[dict[str, Any]]] = defaultdict(list)
        for ref in refs:
            bit_index = ref["bit_index"]
            if bit_index is not None:
                bit_refs[bit_index].append(ref)

        lines.extend([
            f"## `{symbol['name']}` — `IDATA[{symbol['value_hex']}]`",
            "",
            f"Ссылок всего: {len(refs)}; операнд целого байта: {len(byte_refs)}.",
            "",
        ])
        for bit_index in range(8):
            bit_address_value = (address - 0x20) * 8 + bit_index
            hits = bit_refs.get(bit_index, [])
            counts: dict[str, int] = defaultdict(int)
            for ref in hits:
                counts[ref["access"]] += 1
            summary = ", ".join(
                f"{access} {counts[access]}"
                for access in ("read", "write", "read-write", "unknown")
                if counts[access]
            ) or "нет именованных bit-операндов"
            lines.append(
                f"### Bit {bit_index} (`0x{bit_address_value:02X}`) — "
                f"{len(hits)} ссылок ({summary})"
            )
            lines.append("")
            for ref in hits:
                macro = "; macro-template" if ref["macro_definition"] else ""
                lines.append(
                    f"- `{ref['file']}:{ref['line']}` `{ref['label']}`: "
                    f"`{ref['mnemonic']} {ref['operand']}` — {ref['access']}{macro}"
                )
            if not hits:
                lines.append("- —")
            lines.append("")

        lines.append("### Операнды целого байта")
        lines.append("")
        if byte_refs:
            for ref in byte_refs:
                macro = "; macro-template" if ref["macro_definition"] else ""
                lines.append(
                    f"- `{ref['file']}:{ref['line']}` `{ref['label']}`: "
                    f"`{ref['mnemonic']} {ref['operand']}` — {ref['access']}{macro}"
                )
        else:
            lines.append("- —")
        lines.append("")

        expanded = [
            item for item in result.get("macro_expansion_references", [])
            if item["symbol"].upper() == symbol["name"].upper()
        ]
        lines.extend(["### Ссылки в контексте вызовов макросов", ""])
        if expanded:
            for item in expanded:
                expanded_statement = item["expanded_statement"]
                lines.append(
                    f"- `{item['callsite']['file']}:{item['callsite']['line']}` "
                    f"`{' → '.join(item['macro_chain'])}` → "
                    f"`{expanded_statement['mnemonic']} {expanded_statement['operand']}` "
                    f"— {item['access']}; тело `{expanded_statement['file']}:"
                    f"{expanded_statement['line']}`"
                )
        else:
            lines.append("- —")
        lines.append("")

    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path, default=DEFAULT_SOURCE_ROOT)
    parser.add_argument("--ram-map", type=Path, default=DEFAULT_RAM_MAP)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--bit-report", type=Path, default=DEFAULT_BIT_REPORT)
    args = parser.parse_args()
    if not args.source_root.is_dir():
        parser.error(f"каталог исходников не найден: {args.source_root}")
    if not args.ram_map.is_file():
        parser.error(f"карта RAM не найдена: {args.ram_map}")
    result = extract(args.source_root, args.ram_map)
    write_json(args.out, result)
    args.bit_report.parent.mkdir(parents=True, exist_ok=True)
    args.bit_report.write_text(render_bit_report(result), encoding="utf-8", newline="\n")
    print(
        f"ASM files: {result['source_file_count']}; statements: "
        f"{result['instruction_statement_count']}; symbols: "
        f"{result['symbols_with_references']}; JSON: {args.out}; "
        f"bit report: {args.bit_report}"
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, UnicodeError, ValueError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
