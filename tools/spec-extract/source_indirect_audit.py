#!/usr/bin/env python3
"""Строит проверяемый адресный census косвенных ASM-доступов к RAM."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

from _common import DEFAULT_BIN, GENERATED, atomic_write, sha256, write_json
from source_xref import (
    DEFAULT_SOURCE_ROOT,
    DIRECTIVES,
    MNEMONICS,
    _label_and_instruction,
    _split_arguments,
    classify_operands,
    read_source_text,
)


SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_OVERRIDES = SCRIPT_DIR / "indirect-idata-target-overrides.json"
DEFAULT_OUT = GENERATED / "source-indirect-idata-audit.json"
DEFAULT_MD = GENERATED / "source-indirect-idata-audit.md"
POINTER_RE = re.compile(r"(?<![A-Z0-9_.$])@R([01])(?![A-Z0-9_.$])", re.IGNORECASE)
REGISTER_RE = re.compile(r"(?<![A-Z0-9_.$])R([01])(?![A-Z0-9_.$])", re.IGNORECASE)
CONTROL_FLOW = {
    "acall", "ajmp", "cjne", "djnz", "ja", "jc", "jbc", "jb", "jnb",
    "jnc", "jnz", "jz", "jmp", "ljmp", "lcall", "ret", "reti", "sjmp",
}


def _parse_immediate(operand: str) -> int | None:
    value = operand.strip()
    if not value.startswith("#"):
        return None
    value = value[1:].strip()
    if value.lower().startswith("0x"):
        return int(value, 16)
    if value.lower().endswith("h"):
        return int(value[:-1], 16)
    try:
        return int(value, 10)
    except ValueError:
        return None


def _is_pointer_register(operand: str, register: str) -> bool:
    return operand.strip().upper() == register


def _clear_pointer_state(state: dict[str, int | None]) -> None:
    state["R0"] = None
    state["R1"] = None


def _scan_source_file(path: Path) -> list[dict[str, Any]]:
    text, encoding = read_source_text(path)
    current_label = ""
    pointer_values: dict[str, int | None] = {"R0": None, "R1": None}
    macro_depth = 0
    macro_name: str | None = None
    macro_instruction_index = 0
    sites: list[dict[str, Any]] = []

    for line_number, raw_line in enumerate(text.splitlines(), 1):
        code = raw_line.split(";", 1)[0]
        if not code.strip():
            continue

        old_label = current_label
        current_label, mnemonic, operand_text = _label_and_instruction(
            code, current_label
        )
        mnemonic = mnemonic.lower()
        label_changed = current_label != old_label
        if label_changed:
            _clear_pointer_state(pointer_values)

        operands = _split_arguments(operand_text)
        if mnemonic == "macro":
            macro_depth += 1
            macro_name = current_label or None
            macro_instruction_index = 0
            _clear_pointer_state(pointer_values)
            continue
        if mnemonic == "endm":
            macro_depth = max(0, macro_depth - 1)
            macro_name = None
            macro_instruction_index = 0
            _clear_pointer_state(pointer_values)
            continue
        if mnemonic in DIRECTIVES or not mnemonic:
            _clear_pointer_state(pointer_values)
            continue
        if mnemonic not in MNEMONICS:
            _clear_pointer_state(pointer_values)
            continue

        access_roles = (
            ["write", "read"]
            if mnemonic in {"mov", "movx"} and len(operands) == 2
            else classify_operands(mnemonic, operands)
        )
        for operand_index, operand in enumerate(operands):
            for match in POINTER_RE.finditer(operand):
                register = f"R{match.group(1)}".upper()
                known_value = pointer_values[register]
                sites.append({
                    "file": path.name,
                    "line": line_number,
                    "label": current_label or None,
                    "mnemonic": mnemonic,
                    "operands": operands,
                    "operand_index": operand_index,
                    "pointer_register": register,
                    "access": (
                        access_roles[operand_index]
                        if operand_index < len(access_roles) else "unknown"
                    ),
                    "address_space": "XDATA" if mnemonic == "movx" else "IDATA",
                    "macro_definition": macro_depth > 0,
                    "macro_name": macro_name if macro_depth > 0 else None,
                    "macro_instruction_index": (
                        macro_instruction_index if macro_depth > 0 else None
                    ),
                    "local_literal_target": known_value,
                    "local_literal_basis": (
                        "same-source-block literal MOV plus INC/DEC"
                        if known_value is not None else None
                    ),
                    "target_ranges": (
                        [[known_value, known_value]] if known_value is not None else []
                    ),
                    "resolution": (
                        "local-literal" if known_value is not None else "unresolved"
                    ),
                    "qualification": "source-local; not a reachability proof",
                })

        for register in ("R0", "R1"):
            if mnemonic == "mov" and operands and _is_pointer_register(operands[0], register):
                immediate = _parse_immediate(operands[1]) if len(operands) > 1 else None
                pointer_values[register] = (
                    immediate & 0xFF if immediate is not None else None
                )
            elif mnemonic in {"inc", "dec"} and operands and _is_pointer_register(operands[0], register):
                current = pointer_values[register]
                if current is not None:
                    delta = 1 if mnemonic == "inc" else -1
                    pointer_values[register] = (current + delta) & 0xFF
            elif operands and any(
                _is_pointer_register(operand, register) for operand in operands
            ) and mnemonic in {"pop", "xch", "xchd", "djnz"}:
                pointer_values[register] = None

        normalized_operands = ",".join(operands).upper()
        if "PSW" in normalized_operands or mnemonic in CONTROL_FLOW:
            _clear_pointer_state(pointer_values)
        if macro_depth > 0:
            macro_instruction_index += 1

    for site in sites:
        site["source_encoding"] = encoding
    return sites


def extract_macro_instruction_sequences(
    source_root: Path,
) -> dict[tuple[str, str], list[tuple[str, tuple[str, ...]]]]:
    """Возвращает упорядоченные сигнатуры инструкций из каждого macro body."""
    result: dict[tuple[str, str], list[tuple[str, tuple[str, ...]]]] = {}
    for path in sorted(source_root.glob("*.asm")):
        text, _encoding = read_source_text(path)
        current_label = ""
        macro_name: str | None = None
        sequence: list[tuple[str, tuple[str, ...]]] = []
        for raw_line in text.splitlines():
            code = raw_line.split(";", 1)[0]
            if not code.strip():
                continue
            current_label, mnemonic, operand_text = _label_and_instruction(
                code, current_label
            )
            mnemonic = mnemonic.lower()
            if mnemonic == "macro":
                macro_name = current_label.upper()
                sequence = []
                continue
            if mnemonic == "endm":
                if macro_name is not None:
                    key = (path.name, macro_name)
                    if key in result:
                        raise ValueError(f"повторное описание макроса {key}")
                    result[key] = sequence
                macro_name = None
                sequence = []
                continue
            if macro_name is not None and mnemonic in MNEMONICS:
                operands = tuple(
                    re.sub(r"\s+", "", operand).upper()
                    for operand in _split_arguments(operand_text)
                )
                sequence.append((mnemonic, operands))
    return result


def _range_text(ranges: list[list[int]]) -> str:
    return ", ".join(
        f"0x{start:02X}" if start == end else f"0x{start:02X}..0x{end:02X}"
        for start, end in ranges
    ) or "unresolved"


def apply_overrides(
    sites: list[dict[str, Any]], overrides: dict[str, Any]
) -> None:
    by_location: dict[tuple[str, int], list[dict[str, Any]]] = defaultdict(list)
    for site in sites:
        by_location[(site["file"], site["line"])].append(site)

    assigned: set[tuple[str, int]] = set()
    for group in overrides.get("manual_target_groups", []):
        file_name = str(group["file"])
        ranges = [
            [int(bounds[0]), int(bounds[1])]
            for bounds in group["target_ranges"]
        ]
        for raw_line in group["lines"]:
            line_number = int(raw_line)
            key = (file_name, line_number)
            matching_sites = by_location.get(key, [])
            if len(matching_sites) != 1:
                raise ValueError(
                    f"ожидался ровно один @R0/@R1 site в {file_name}:{line_number}, "
                    f"найдено {len(matching_sites)}"
                )
            if key in assigned:
                raise ValueError(f"повторное ручное разрешение {file_name}:{line_number}")
            site = matching_sites[0]
            site["target_ranges"] = ranges
            site["resolution"] = "reviewed-source-flow"
            site["qualification"] = str(group.get("qualification", "source-derived"))
            site["resolution_basis"] = str(group["basis"])
            if group.get("condition"):
                site["condition"] = str(group["condition"])
            assigned.add(key)

    overrides["applied_manual_site_count"] = len(assigned)
    overrides["unmatched_manual_sites"] = sorted(
        f"{file_name}:{line_number}"
        for file_name, line_number in (
            (str(group["file"]), int(line))
            for group in overrides.get("manual_target_groups", [])
            for line in group["lines"]
        )
        if (file_name, line_number) not in assigned
    )


def build(
    source_root: Path,
    reference_bin: Path,
    overrides: dict[str, Any],
) -> dict[str, Any]:
    source_files = sorted(source_root.glob("*.asm"))
    if not source_files:
        raise FileNotFoundError(f"нет ASM-исходников: {source_root}")

    sites = [site for path in source_files for site in _scan_source_file(path)]
    apply_overrides(sites, overrides)

    idata_sites = [site for site in sites if site["address_space"] == "IDATA"]
    xdata_sites = [site for site in sites if site["address_space"] == "XDATA"]
    unresolved_sites = [site for site in sites if site["resolution"] == "unresolved"]
    stack_overlaps = []
    for site in idata_sites:
        if any(start <= 0xFF and end >= 0xC4 for start, end in site["target_ranges"]):
            stack_overlaps.append(site)

    source_fingerprints = [
        {"file": path.name, "sha256": sha256(path)} for path in source_files
    ]
    return {
        "schema": "openj7-source-indirect-audit/v1",
        "source_root": str(source_root),
        "source_files": source_fingerprints,
        "reference_bin_sha256": sha256(reference_bin),
        "source_file_count": len(source_files),
        "site_count": len(sites),
        "idata_site_count": len(idata_sites),
        "xdata_site_count": len(xdata_sites),
        "local_literal_site_count": sum(site["resolution"] == "local-literal" for site in sites),
        "reviewed_source_flow_site_count": sum(site["resolution"] == "reviewed-source-flow" for site in sites),
        "unresolved_site_count": len(unresolved_sites),
        "active_stack_window_overlap_count": len(stack_overlaps),
        "manual_override_source_site_count": int(overrides.get("applied_manual_site_count", 0)),
        "manual_overrides_unmatched": overrides.get("unmatched_manual_sites", []),
        "sites": sorted(sites, key=lambda site: (site["file"], site["line"], site["operand_index"])),
        "stack_window_overlap_sites": [
            f"{site['file']}:{site['line']}" for site in stack_overlaps
        ],
        "unresolved_sites": [
            f"{site['file']}:{site['line']} {site['pointer_register']}"
            for site in unresolved_sites
        ],
        "limitations": [
            "The lexical pass tracks only a literal register load and same-block INC/DEC; manual ranges encode separately reviewed branch, loop, or caller profiles.",
            "Source sites are not expanded into executed instructions and do not prove call reachability, conditional selection, execution count, cross-context lifetime, or reference-BIN source identity.",
            "MOVX @R0/@R1 is classified as XDATA and must not be merged with indirect IDATA even where the numeric address is equal.",
            "An IDATA address at or above 0x80 is upper internal RAM for indirect access; a direct access at the same byte address may denote an SFR and is a separate namespace.",
            "The reference-BIN lookup profile and startup clear's EAL-masked stack traversal are preserved as explicit qualifications, not generalized to other images or board profiles.",
        ],
    }


def markdown(model: dict[str, Any]) -> str:
    lines = [
        "# Косвенные RAM-операнды: source-level address crosswalk",
        "",
        "> Source census, not a runtime/lifetime proof. `MOVX @Ri` is XDATA, not IDATA.",
        "",
        f"Файлов: {model['source_file_count']}; operand sites: {model['site_count']}; IDATA: {model['idata_site_count']}; XDATA: {model['xdata_site_count']}; local literal: {model['local_literal_site_count']}; reviewed flow: {model['reviewed_source_flow_site_count']}; unresolved: {model['unresolved_site_count']}.",
        f"IDATA target ranges overlapping initial stack window `0xC4..0xFF`: {model['active_stack_window_overlap_count']} site(s): {', '.join(model['stack_window_overlap_sites']) or '—'}.",
        "",
        "| Файл:строка | Операция / pointer | R/W | Пространство | Target | Основание / граница |",
        "|---|---|---|---|---|---|",
    ]
    for site in model["sites"]:
        operands = ",".join(site["operands"])
        basis = site.get("resolution_basis", site.get("local_literal_basis", "not resolved"))
        if site.get("condition"):
            basis += "; " + site["condition"]
        lines.append(
            f"| `{site['file']}:{site['line']}` | `{site['mnemonic']} {operands}` / `{site['pointer_register']}` | `{site['access']}` | `{site['address_space']}` | `{_range_text(site['target_ranges'])}` | {basis}; {site['qualification']} |"
        )
    lines.extend([
        "",
        "## Ограничения",
        "",
        *[f"- {item}" for item in model["limitations"]],
        "",
    ])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path, default=DEFAULT_SOURCE_ROOT)
    parser.add_argument("--bin", type=Path, default=DEFAULT_BIN)
    parser.add_argument("--overrides", type=Path, default=DEFAULT_OVERRIDES)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--md", type=Path, default=DEFAULT_MD)
    parser.add_argument("--expected-sites", type=int, default=122)
    parser.add_argument("--allow-unresolved", action="store_true")
    args = parser.parse_args()

    overrides = json.loads(args.overrides.read_text(encoding="utf-8"))
    model = build(args.source_root, args.bin, overrides)
    write_json(args.out, model)
    atomic_write(args.md, markdown(model))
    print(
        f"sites={model['site_count']}; IDATA={model['idata_site_count']}; "
        f"XDATA={model['xdata_site_count']}; local={model['local_literal_site_count']}; "
        f"reviewed={model['reviewed_source_flow_site_count']}; "
        f"unresolved={model['unresolved_site_count']}; "
        f"stack-overlap={model['active_stack_window_overlap_count']}"
    )
    errors = []
    if model["site_count"] != args.expected_sites:
        errors.append(f"expected {args.expected_sites} sites")
    if model["manual_overrides_unmatched"]:
        errors.append("manual overrides did not resolve: " + ", ".join(model["manual_overrides_unmatched"]))
    if model["unresolved_site_count"] and not args.allow_unresolved:
        errors.append(f"{model['unresolved_site_count']} sites unresolved")
    if errors:
        print("ERROR: " + "; ".join(errors), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
