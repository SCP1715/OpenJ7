#!/usr/bin/env python3
# OpenJ7 Watchdog Source Audit
# Copyright (C) 2026 Constantin Veltmann
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License.

"""Проверяет статический инвентарь прямых watchdog-инструкций ASM."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from source_xref import read_source_text


INSTRUCTION_RE = re.compile(
    r"^\s*(?:[A-Za-z_.$][\w.$]*\s*:\s*)?"
    r"([A-Za-z][A-Za-z0-9]*)\s*(.*?)\s*$"
)
IMMEDIATE_RE = re.compile(r"^#\s*(?:0x([0-9A-F]+)|([0-9A-F]+)H)$", re.IGNORECASE)


def _instructions(source: str) -> list[dict[str, Any]]:
    result: list[dict[str, Any]] = []
    for line_number, raw_line in enumerate(source.splitlines(), 1):
        code = raw_line.split(";", 1)[0]
        match = INSTRUCTION_RE.match(code)
        if not match:
            continue
        mnemonic, operands = match.groups()
        result.append({
            "line": line_number,
            "mnemonic": mnemonic.upper(),
            "operands": re.sub(r"\s+", "", operands).upper(),
        })
    return result


def inventory(source_root: Path) -> dict[str, Any]:
    """Возвращает прямые sites, не раскрывая макросы и IF-профили."""
    files = sorted(
        path for path in source_root.iterdir()
        if path.is_file() and path.suffix.lower() in {".asm", ".a51"}
    )
    pairs: list[dict[str, Any]] = []
    reloads: list[dict[str, Any]] = []
    clears: list[dict[str, Any]] = []
    unpaired: list[dict[str, Any]] = []
    unpaired_swdt: list[dict[str, Any]] = []

    for path in files:
        source, _encoding = read_source_text(path)
        rows = _instructions(source)
        for index, row in enumerate(rows):
            operands = row["operands"]
            site = {"file": path.name, "line": row["line"]}
            if row["mnemonic"] == "MOV" and operands.startswith("WDTREL,#"):
                match = IMMEDIATE_RE.fullmatch(operands[len("WDTREL,"):])
                if match:
                    raw_value = match.group(1) or match.group(2)
                    reloads.append({**site, "value": int(raw_value, 16)})
            if row["mnemonic"] == "CLR" and operands in {"WDT", "SWDT"}:
                clears.append({**site, "register": operands})
            if row["mnemonic"] != "SETB" or operands != "WDT":
                if row["mnemonic"] == "SETB" and operands == "SWDT":
                    previous_row = rows[index - 1] if index else None
                    if not (
                        previous_row
                        and previous_row["mnemonic"] == "SETB"
                        and previous_row["operands"] == "WDT"
                    ):
                        unpaired_swdt.append(site)
                continue
            next_row = rows[index + 1] if index + 1 < len(rows) else None
            if next_row and next_row["mnemonic"] == "SETB" and next_row["operands"] == "SWDT":
                pairs.append({**site, "next_line": next_row["line"]})
            else:
                unpaired.append(site)

    return {
        "file_count": len(files),
        "files": [path.name for path in files],
        "refresh_pairs": pairs,
        "reloads": reloads,
        "clears": clears,
        "unpaired_wdt_sets": unpaired,
        "unpaired_swdt_sets": unpaired_swdt,
    }
