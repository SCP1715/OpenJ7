#!/usr/bin/env python3
"""Строит семантические Mermaid-блок-схемы из алгоритмов spec-item."""

from __future__ import annotations

import argparse
import heapq
import html
import json
import math
import re
import sys
import textwrap
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path

from semantic_markers import extract_semantic_block


ITEM_HEADING = re.compile(r"^### `(?P<id>SPEC-[A-Za-z0-9-]+)`.*$", re.M)
NUMBERED_STEP = re.compile(r"^\s*(?P<number>\d+)\.\s+(?P<text>.+)$", re.M)
BRANCH_ID = re.compile(r"\bBR-\d+\b", re.I)
BRANCH_SIDE_EFFECTS = re.compile(r"Побочные эффекты:", re.I)
BRANCH_TARGET = re.compile(
    r"(?P<label>taken|fallthrough)\s*"
    r"(?:(?:→|->|—|-)\s*|(?:ведёт|идёт|переходит)\s*(?:к|на)?\s*)?"
    r"(?P<target_text>.*?)(?=\b(?:taken|fallthrough)\b|$)",
    re.I | re.S,
)
BRANCH_DESTINATION = re.compile(
    r"`?(?:шаг(?:а|у)?\s*(?P<step>\d+[a-zа-я]?)|(?P<pc>0x[0-9a-f]+))`?|"
    r"(?P<ret>\bRET\b|\breturn\b|\bвозврат\b)",
    re.I,
)
PAREN_BRANCH_TARGET = re.compile(
    r"(?P<target_text>[^;]*?)\(\s*(?P<label>taken|fallthrough)\s*\)", re.I
)
STEP_ACTION_TARGET = re.compile(
    r"(?:перейти|продолжить|вернуться)\s+(?:к|с)\s+шаг(?:а|у)?\s*(?P<step>\d+[a-zа-я]?)",
    re.I,
)
JUMP_TARGET = re.compile(r"(?:перейти|вернуться) к шагу\s*(\d+)", re.I)
TERMINAL_STEP = re.compile(r"\b(?:завершить|вернуть(?:\s+результат)?|возврат|return|ret)\b", re.I)
LOCAL_COMPLETION = re.compile(r"\b(?:спис\w*|копир\w*|этап\w*|цикл\w*|payload|полезные\s+данные)\b", re.I)
BLOCK_HEADER = re.compile(r"^\s*Блок\s+BB_[A-Za-z0-9_]+\s*\([^)]*\):\s*", re.I)
ASM_MARKER = re.compile(r"\b(?:MOVX?|MOVC|CLR|SETB|JNZ|JZ|JNB|JB|DJNZ|LJMP|LCALL|RET|RETI)\b|@DPTR|#0x", re.I)


@dataclass(frozen=True)
class SpecItem:
    item_id: str
    algorithm: str


@dataclass(frozen=True)
class Branch:
    condition: str
    targets: dict[str, str]
    actions: dict[str, str] | None = None


MAX_DIAGRAM_NODES = 18
SPLIT_THRESHOLD_NODES = 40
MAX_DIAGRAM_PARTS = 3

# Широкие графы разделяются только на границах законченных шагов алгоритма.
# Границы выбраны по смысловым фазам контрактов, а не по числу узлов.
WIDE_DIAGRAM_SPLIT_AFTER = {
    "SPEC-diagnostics-001": [5],
    "SPEC-diagnostics-018": [4],
    "SPEC-diagnostics-019": [4],
    "SPEC-diagnostics-037": [4, 9],
    "SPEC-diagnostics-039": [3],
    "SPEC-diagnostics-046": [4],
    "SPEC-diagnostics-053": [3],
    "SPEC-diagnostics-054": [4, 7],
    "SPEC-diagnostics-056": [4],
    "SPEC-diagnostics-057": [4],
    "SPEC-diagnostics-058": [3, 8],
    "SPEC-diagnostics-075": [3, 8],
    "SPEC-ff-B507": [1],
    "SPEC-ff-B940": [4],
    "SPEC-ff-E156": [4],
    "SPEC-final-A5B6": [6],
    "SPEC-reset-005": [4],
    "SPEC-reset-014": [3],
    "SPEC-reset-019": [3],
    "SPEC-reset-030": [3],
    "SPEC-reset-032": [4],
    "SPEC-reset-041": [6],
    "SPEC-shared-runtime-005": [4],
    "SPEC-shared-runtime-006": [4],
    "SPEC-shared-runtime-007": [2, 5],
    "SPEC-shared-runtime-014": [3],
}
MIN_SUBGRAPH_NODES = 3
NODE_DECLARATION = re.compile(r"^\s*(?P<id>[A-Z][A-Z0-9_]*)(?=\[|\{|\()")
NODE_STEP = re.compile(r"^[A-Z]+(?P<step>\d+)_\d+(?:_(?:YES|NO))?$")
FLOW_EDGE = re.compile(r"^\s*(?P<source>[A-Z][A-Z0-9_]*)\s+-->(?:\|(?P<label>[^|]*)\|)?\s+(?P<target>[A-Z][A-Z0-9_]*)\s*$")
CLASS_LINE = re.compile(r"^\s*class\s+(?P<nodes>[A-Z0-9_, ]+)\s+(?P<kind>[A-Za-z][A-Za-z0-9_]*)\s*;")


def _metadata_before(text: str, heading_start: int) -> dict[str, str]:
    lines = text[:heading_start].splitlines()
    while lines and not lines[-1].strip():
        lines.pop()
    if not lines or lines[-1].strip() != "---":
        return {}
    close = len(lines) - 1
    opening = next((i for i in range(close - 1, -1, -1) if lines[i].strip() == "---"), None)
    if opening is None:
        return {}
    result = {}
    for line in lines[opening + 1 : close]:
        match = re.fullmatch(r"([a-z0-9_]+):\s*(.*?)\s*", line)
        if match:
            result[match.group(1)] = match.group(2)
    return result


def read_items(spec_file: Path) -> list[SpecItem]:
    text = spec_file.read_text(encoding="utf-8")
    headings = list(ITEM_HEADING.finditer(text))
    items = []
    for index, heading in enumerate(headings):
        metadata = _metadata_before(text, heading.start())
        if metadata and metadata.get("id") != heading.group("id"):
            continue
        end = headings[index + 1].start() if index + 1 < len(headings) else len(text)
        body = text[heading.end() : end]
        algorithm, marker_error = extract_semantic_block(body, "algorithm")
        if marker_error:
            raise ValueError(f"{heading.group('id')}: {marker_error}")
        if algorithm:
            items.append(SpecItem(heading.group("id"), algorithm))
    return items


def _step_blocks(algorithm: str) -> list[tuple[int, str]]:
    matches = list(NUMBERED_STEP.finditer(algorithm))
    blocks = []
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(algorithm)
        body = re.sub(r"\s+", " ", algorithm[match.start("text") : end].strip())
        blocks.append((int(match.group("number")), body))
    return blocks


def _metadata_naming_aliases(spec_root: Path) -> dict[str, str]:
    """Reads only explicit non-null aliases; it never invents symbol names."""
    path = spec_root / "naming-map.yaml"
    if not path.is_file():
        return {}
    lines = path.read_text(encoding="utf-8").splitlines()
    aliases: dict[str, str] = {}
    current_function = False
    current: dict[str, str] = {}
    def commit() -> None:
        if current_function and current.get("reference_name"):
            address = current.get("address_bin", "").upper()
            if address:
                aliases[address] = current["reference_name"]
                aliases[address.removeprefix("0X")] = current["reference_name"]
    for line in lines:
        if re.match(r"^\s{6}MOD\d{2}_FN[0-9A-F]+:\s*$", line):
            commit()
            current_function = True
            current = {}
            continue
        if re.match(r"^\s{6}MOD\d{2}_(?:VAR|TBL)\w+:\s*[^n].*$", line):
            key_value = re.match(r"^\s{6}(MOD\d{2}_(?:VAR|TBL)\w+):\s*(.*?)\s*$", line)
            if key_value and key_value.group(2) not in {"null", ""}:
                aliases[key_value.group(1)] = key_value.group(2).strip("'\"")
            current_function = False
            continue
        if current_function:
            match = re.match(r"^\s{8}(reference_name|address_bin):\s*(.*?)\s*$", line)
            if match:
                current[match.group(1)] = match.group(2).strip("'\"")
            elif re.match(r"^\s{6}\w", line):
                commit()
                current_function = False
    commit()
    return aliases


def _branch_destinations(segment: str) -> dict[str, str]:
    parenthesized = {
        match.group("label").lower(): match.group("target_text").strip()
        for match in PAREN_BRANCH_TARGET.finditer(segment)
    }
    if set(parenthesized) == {"taken", "fallthrough"}:
        return parenthesized
    labeled = {
        match.group("label").lower(): match.group("target_text").strip()
        for match in BRANCH_TARGET.finditer(segment)
    }
    if set(labeled) == {"taken", "fallthrough"}:
        return labeled
    step_targets = [match.group("step") for match in STEP_ACTION_TARGET.finditer(segment)]
    if len(step_targets) >= 2:
        return {"taken": f"шаг {step_targets[0]}", "fallthrough": f"шаг {step_targets[1]}"}
    return {}


def _branch_destination(text: str, step_numbers: set[int]) -> tuple[str, str]:
    transitions = list(re.finditer(r"0x[0-9a-f]+\s*(?:→|->)\s*(0x[0-9a-f]+)", text, re.I))
    if transitions:
        target_address = transitions[-1].group(1)
        return f"EXT_{target_address[2:].upper()}", "Продолжить целевой участок алгоритма"
    destination = BRANCH_DESTINATION.search(text)
    if destination is None:
        label = re.sub(r"\s+", " ", text).strip(" .;,:`'")[:70]
        return "OUT_UNSPECIFIED", label or "Продолжить обработку"
    if destination.group("step"):
        step = destination.group("step")
        if step.isdigit() and int(step) in step_numbers:
            return f"S{int(step)}", ""
        return f"MISSING_STEP_{step}", f"Неописанный этап {step}"
    if destination.group("pc"):
        return f"EXT_{destination.group('pc')[2:].upper()}", "Целевой участок не сопоставлен шагу"
    return "END", ""


def _strip_effects(text: str) -> str:
    match = BRANCH_SIDE_EFFECTS.search(text)
    return text[: match.start()].strip() if match else text.strip()


def _condition_text(segment: str, aliases: dict[str, str]) -> str:
    raw = _strip_effects(segment)
    raw = re.sub(r"\*\*|`|__|\*", "", raw)
    raw = re.sub(r"^\s*BR-\d+\s*[:—-]?\s*", "", raw, flags=re.I)
    raw = re.split(r"\b(?:taken|fallthrough)\b", raw, maxsplit=1, flags=re.I)[0]
    raw = re.sub(r"^\s*(?:условие\s*[:—-]?\s*)", "", raw, flags=re.I)
    raw = re.sub(r"^\s*(?:if|если|когда|пока)\s+", "", raw, flags=re.I)
    raw = re.split(
        r"\s*(?:,\s*(?:перейти|продолжить|переход)\b|;\s*(?:иначе|в противном случае)\b)",
        raw,
        maxsplit=1,
        flags=re.I,
    )[0]
    raw = raw.strip(" .;,:—-`*\t")
    # Old semantic prose sometimes phrases a check as a consequence.
    raw = re.sub(r"\s+(?:—\s*)?(?:если истинно|условие истинно)$", "", raw, flags=re.I)
    normalized = _semantic_text(raw, aliases, condition=True)
    if not normalized.endswith("?"):
        normalized += "?"
    return normalized


def _semantic_text(text: str, aliases: dict[str, str], *, condition: bool = False) -> str:
    value = re.sub(r"\*\*|`|__|\*", "", text)
    value = re.sub(r"\bXDATA[- ]буфер(?:а)?\b", "буфер внешней памяти", value, flags=re.I)
    value = re.sub(r"\bXDATA[- ]банк\s*(\d+)\b", r"банк \1 внешней памяти", value, flags=re.I)
    value = re.sub(r"\bXDATA[- ]поверхность\b", "поверхность внешней памяти", value, flags=re.I)
    value = re.sub(r"\bIDATA[- ]адресов\b", "адресов внутренней памяти", value, flags=re.I)
    value = re.sub(r"\bXDATA[- ]адресов\b", "адресов внешней памяти", value, flags=re.I)
    value = re.sub(r"\bстраниц(?:ей|е|у|а)\s+XDATA\s+FE\b", "страницей FE внешней памяти", value, flags=re.I)
    value = re.sub(r"\bCODE-список\b", "список в таблице CODE", value, flags=re.I)
    value = re.sub(r"\bCODE-(?:0x)?([\da-f]{3,})\b", r"таблица CODE \1", value, flags=re.I)
    value = re.sub(r"\bCODE\s+table\b", "таблица констант", value, flags=re.I)
    value = re.sub(r"\bsource\s+DPTR\b|\bsource\s+pointer\b", "указатель источника данных", value, flags=re.I)
    value = re.sub(r"\boutput\s+pointer(?:s)?\b", "указатель выходного буфера", value, flags=re.I)
    value = re.sub(r"\bCODE-записями\b", "записями таблицы CODE", value, flags=re.I)
    value = re.sub(r"\bCODE-записей\b", "записей таблицы CODE", value, flags=re.I)
    value = re.sub(r"\bCODE-записью\b", "записью таблицы CODE", value, flags=re.I)
    value = re.sub(r"\bCODE-запись\b", "запись таблицы CODE", value, flags=re.I)
    value = BLOCK_HEADER.sub("", value)
    value = re.sub(r"\b(?:taken|fallthrough)\b.*$", "", value, flags=re.I)
    value = re.sub(r"Побочные эффекты:.*$", "", value, flags=re.I)
    value = re.sub(r"\bBR-\d+\b\s*[:—-]?\s*", "", value, flags=re.I)

    # Use reviewed project names where available; the map has no raw register
    # aliases, so unnamed CPU registers are rendered by their semantic role.
    for key in sorted(aliases, key=len, reverse=True):
        value = re.sub(rf"(?<![\w]){re.escape(key)}(?![\w])", aliases[key], value)
    value = re.sub(r"\bR[0-7]\b", "рабочее значение", value, flags=re.I)
    value = re.sub(r"(?<=перенести значение )A\b|\bA\s*(?=(?:==|!=|<=|>=|=))", "промежуточное значение", value, flags=re.I)
    value = re.sub(r"\bACC\b|\bA\s*\(аккумулятор\)", "промежуточное значение", value, flags=re.I)
    value = re.sub(r"@DPTR", "по адресу данных", value, flags=re.I)
    value = re.sub(r"\bDPTR\b", "указатель данных", value, flags=re.I)
    value = re.sub(r"\bDPSEL\b", "выбранный банк памяти", value, flags=re.I)
    value = re.sub(r"\bPSW\.CY\b|\bCY\b", "флаг переноса", value, flags=re.I)
    value = re.sub(r"\bPSW\.P\b", "флаг чётности", value, flags=re.I)
    value = re.sub(r"\bSP\b", "указатель стека", value, flags=re.I)
    value = re.sub(
        r"\b(?:direct-data(?:-bit)?|direct bit)(?:\s+|-)0x([\da-f]+)(?:\.([0-7]))?",
        lambda match: "параметр состояния " + match.group(1).upper()
        + (" бит " + match.group(2) if match.group(2) else ""),
        value,
        flags=re.I,
    )
    value = re.sub(r"\bdirect-data\b", "параметр состояния", value, flags=re.I)
    value = re.sub(
        r"\bSFR-bit(?:\s+|-)?0x([\da-f]+)(?:\.([0-7]))?",
        lambda match: "аппаратный флаг " + match.group(1).upper()
        + (" бит " + match.group(2) if match.group(2) else ""),
        value,
        flags=re.I,
    )
    value = re.sub(r"\bSFR-bit(?:\s+|-)?значение\s+\d+(?:\.\d+)?", "аппаратный флаг", value, flags=re.I)
    value = re.sub(
        r"\bIDATA\s*\[\s*(?:0x)?([\da-f]+)\s*\](?:\.([0-7]))?",
        lambda match: "ячейка внутренней памяти " + match.group(1).upper()
        + (" бит " + match.group(2) if match.group(2) else ""),
        value,
        flags=re.I,
    )
    value = re.sub(
        r"\bXDATA\s*\[\s*(?:0x)?([\da-f]+)(?:\.\.\s*(?:0x)?([\da-f]+))?\s*\](?:\.([0-7]))?",
        lambda match: "ячейка внешней памяти " + match.group(1).upper()
        + ("–" + match.group(2).upper() if match.group(2) else "")
        + (" бит " + match.group(3) if match.group(3) else ""),
        value,
        flags=re.I,
    )
    value = re.sub(
        r"\bCODE\s*\[\s*(?:0x)?([\da-f]+)\s*\](?:\.([0-7]))?",
        lambda match: "таблица CODE " + match.group(1).upper()
        + (" бит " + match.group(2) if match.group(2) else ""),
        value,
        flags=re.I,
    )
    value = re.sub(r"\bCODE\s*\([^)]*\)|\bтаблица\s+(?:CODE|0x[\da-f]+)", "таблица CODE", value, flags=re.I)
    value = re.sub(r"\bIDATA\b", "внутренняя память", value, flags=re.I)
    value = re.sub(r"\bXDATA\b", "внешняя память", value, flags=re.I)
    value = re.sub(r"\bзначение ячейка внутренней памяти\b", "значение ячейки внутренней памяти", value, flags=re.I)
    value = re.sub(r"\bзначение ячейка внешней памяти\b", "значение ячейки внешней памяти", value, flags=re.I)
    value = re.sub(r"\bзначение\s+значение\b", "значение", value, flags=re.I)
    value = re.sub(r"\bN\s*=\s*ячейка внутренней памяти 51\s+байтов\b", "N байтов, число которых хранится в счётчике 51", value, flags=re.I)
    value = re.sub(r"\bбуфера от банк (\d+) внешней памяти\s*\(адрес ([0-9A-F]+)\)", r"буфера банка \1 внешней памяти по адресу \2", value, flags=re.I)
    value = re.sub(r"\bустановить ячейка внутренней памяти (\w+)\s*=\s*(\d+)\b", r"записать значение \2 в ячейку внутренней памяти \1", value, flags=re.I)
    value = re.sub(r"\bувеличить ячейка внутренней памяти (\w+)\b", r"увеличить счётчик в ячейке внутренней памяти \1", value, flags=re.I)
    value = re.sub(r"\bсчётчики каналов ячейка внешней памяти\b", "счётчики каналов во внешней памяти", value, flags=re.I)
    value = re.sub(r"\bрабочие значения ячейка внутренней памяти\b", "рабочие значения в ячейках внутренней памяти", value, flags=re.I)
    value = re.sub(r"\bсчётчик стабильных циклов ячейка внешней памяти\b", "счётчик стабильных циклов в ячейке внешней памяти", value, flags=re.I)
    value = re.sub(r"\bячейка внешней памяти ([0-9A-F]+) равен\b", r"значение ячейки внешней памяти \1 равно", value, flags=re.I)
    value = re.sub(r"\bячейка внутренней памяти ([0-9A-F]+) равен\b", r"значение ячейки внутренней памяти \1 равно", value, flags=re.I)
    value = re.sub(r"\bпроверять таблица CODE\b", "проверять таблицу CODE", value, flags=re.I)
    value = re.sub(r"\bиспользуя вспомогательная функция\b", "используя вспомогательную функцию", value, flags=re.I)
    value = re.sub(r"\bRAM(?:_[0-9A-F]+|\([^)]*\))?(?:\.[0-7])?", "флаг состояния", value, flags=re.I)
    value = re.sub(r"\bP\d+\.\d\b", "сигнальный вывод", value, flags=re.I)
    value = re.sub(r"\b(?:DPH:DPL|DPH|DPL|DPTR)\b", "указатель данных", value, flags=re.I)
    value = re.sub(r"\bкалибровочному helper-у\b", "калибровочной функции", value, flags=re.I)
    value = re.sub(r"\bhelper-ам\b", "вспомогательным функциям", value, flags=re.I)
    value = re.sub(r"\bвыбранному helper\b", "выбранной функции", value, flags=re.I)
    value = re.sub(r"\bhelper-ом\b", "вспомогательной функцией", value, flags=re.I)
    value = re.sub(r"\bhelper-у\b", "вспомогательной функции", value, flags=re.I)
    value = re.sub(r"\bcode_[0-9A-F]+\b|\bhelper\s+[0-9A-F]+\b", "вспомогательная функция", value, flags=re.I)
    value = re.sub(r"\bhelper\b", "вспомогательная функция", value, flags=re.I)
    value = re.sub(r"\b(?:BB_[A-Z0-9_]+|PC\s*0x[\da-f]+)\b", "участок алгоритма", value, flags=re.I)
    value = re.sub(r"\b0x([0-9a-f]{4,})\b", lambda match: "адрес " + match.group(1).upper(), value, flags=re.I)
    value = re.sub(r"\b(?:MOD\d{2}_VAR\w+|MOD\d{2}_TBL\w+)\b", "внутренний параметр", value)

    # Mnemonics are not allowed to leak into flow nodes. These translations
    # preserve the documented operation without exposing the instruction.
    mnemonic_map = {
        "MOVC": "прочитать табличное значение",
        "MOVX": "обратиться к внешней памяти",
        "MOV": "перенести значение",
        "CLR": "очистить значение",
        "SETB": "установить флаг",
        "INC": "увеличить значение",
        "DEC": "уменьшить значение",
        "MUL": "умножить значения",
        "DIV": "разделить значения",
        "DJNZ": "проверить счётчик и повторить цикл",
        "JNZ": "проверить ненулевое значение",
        "JZ": "проверить нулевое значение",
        "JNB": "проверить сброшенный флаг",
        "JB": "проверить установленный флаг",
        "LJMP": "передать управление",
        "LCALL": "вызвать функцию",
        "RETI": "завершить обработчик прерывания",
        "RET": "завершить вызов",
    }
    for mnemonic, semantic in mnemonic_map.items():
        value = re.sub(rf"\b{mnemonic}\b", semantic, value, flags=re.I)
    value = re.sub(r"#(?=значение\s+\d+)", "", value, flags=re.I)
    value = re.sub(
        r"0x([\da-f]+)",
        lambda match: "адрес " + match.group(1).upper()
        if len(match.group(1)) >= 4
        else "значение " + str(int(match.group(1), 16)),
        value,
        flags=re.I,
    )
    value = re.sub(r"\s+", " ", value).strip(" .;,:—-\t")
    value = re.sub(r"\b(?:условие|побочные эффекты)\s*:?", "", value, flags=re.I).strip()
    value = re.sub(r"\bиз табличное значение\b", "из таблицы", value, flags=re.I)
    value = re.sub(r"\bиз внешний параметр\b", "из внешней памяти", value, flags=re.I)
    value = re.sub(r"\bв внешний параметр\b", "во внешнюю память", value, flags=re.I)
    value = re.sub(r"\bbank(\d+)\b", r"банк \1", value, flags=re.I)
    value = re.sub(r"\bselector\b", "селектор", value)
    value = re.sub(r"\bселектор-а\b", "селектора", value, flags=re.I)
    value = re.sub(r"\bселектор-у\b", "селектору", value, flags=re.I)
    value = re.sub(r"\bgate\b", "флаг", value, flags=re.I)
    value = re.sub(r"\bsentinel\b", "служебное значение", value, flags=re.I)
    value = re.sub(r"\bmarker\b", "маркер", value, flags=re.I)
    value = re.sub(r"\binhibit latch\b", "защёлка блокировки", value, flags=re.I)
    value = re.sub(r"\bevent-dispatch\b", "обработка событий", value, flags=re.I)
    value = re.sub(r"\bcompare update\b", "обновление регистра сравнения", value, flags=re.I)
    value = re.sub(r"\bfuel-cut\b", "отсечка топлива", value, flags=re.I)
    value = re.sub(r"\bidle\b", "холостой ход", value, flags=re.I)
    value = re.sub(r"\bcapture\b", "захват", value, flags=re.I)
    value = re.sub(r"\bchecksum\b", "контрольная сумма", value, flags=re.I)
    value = re.sub(r"\bterminator\b", "нулевой байт завершения", value, flags=re.I)
    value = re.sub(r"\bpayload\b", "полезные данные", value, flags=re.I)
    value = re.sub(r"оперативное состояние table", "таблицу констант", value, flags=re.I)
    value = re.sub(r"source\s+указатель данных", "указатель источника данных", value, flags=re.I)
    value = re.sub(r"указатель\s+указатель источника данных", "указатель источника данных", value, flags=re.I)
    value = re.sub(r"\bбанк 7 селектор\b", "банк 7 и селектор", value, flags=re.I)
    value = re.sub(r"\bВычислить контрольная сумма\b", "Вычислить контрольную сумму", value)
    value = re.sub(r"\bвычислить контрольная сумма\b", "вычислить контрольную сумму", value)
    value = re.sub(r"\bдля полезные данные\b", "для полезных данных", value, flags=re.I)
    value = re.sub(r"\bнулевого\s+нулевой байт завершения\b", "нулевого байта завершения", value, flags=re.I)
    value = re.sub(r"\bнулевой\s+нулевой байт завершения\b", "нулевого байта завершения", value, flags=re.I)
    value = re.sub(r"копировать таблица констант", "копировать таблицу констант", value, flags=re.I)
    value = re.sub(r"\bвызвать вспомогательная функция\b", "вызвать вспомогательную функцию", value, flags=re.I)
    value = re.sub(r"\bвызвать вспомогательный функция\b", "вызвать вспомогательную функцию", value, flags=re.I)
    value = re.sub(r"\bв вспомогательная функция\b", "во вспомогательную функцию", value, flags=re.I)
    value = re.sub(r"\bмаске состояния оперативный параметр\b", "маске состояния", value, flags=re.I)
    value = re.sub(r"\bпо оперативный параметр\b", "по значению оперативного параметра", value, flags=re.I)
    value = re.sub(r"\bиз оперативный параметр\b", "из оперативного параметра", value, flags=re.I)
    value = re.sub(r"\bvalue\b", "значение", value, flags=re.I)
    value = re.sub(r"\bresult\b", "результат", value, flags=re.I)
    value = re.sub(r"\s+(?:и|а затем|затем)$", "", value, flags=re.I)
    value = re.sub(r"\bпо ячейка внутренней памяти\b", "по значению ячейки внутренней памяти", value, flags=re.I)
    value = re.sub(r"\bиз ячейка внутренней памяти\b", "из ячейки внутренней памяти", value, flags=re.I)
    value = re.sub(r"\bв ячейка внутренней памяти\b", "в ячейку внутренней памяти", value, flags=re.I)
    value = re.sub(r"\bпо ячейка внешней памяти\b", "по значению ячейки внешней памяти", value, flags=re.I)
    value = re.sub(r"\bиз ячейка внешней памяти\b", "из ячейки внешней памяти", value, flags=re.I)
    value = re.sub(r"\bв ячейка внешней памяти\b", "в ячейку внешней памяти", value, flags=re.I)
    value = re.sub(r"\bиз параметр состояния\b", "из параметра состояния", value, flags=re.I)
    value = re.sub(r"\bиз таблица CODE\b", "из таблицы CODE", value, flags=re.I)
    value = re.sub(r"\bиз таблица постоянных данных\b", "из таблицы постоянных данных", value, flags=re.I)
    value = re.sub(r"\bв таблица CODE\b", "в таблицу CODE", value, flags=re.I)
    value = re.sub(r"\bв таблица постоянных данных\b", "в таблицу постоянных данных", value, flags=re.I)
    value = re.sub(r"\bпо флаг состояния\b", "по флагу состояния", value, flags=re.I)
    value = re.sub(r"\bиз флаг состояния\b", "из флага состояния", value, flags=re.I)
    value = re.sub(r"\bфлаг аппаратный флаг\b", "аппаратный флаг", value, flags=re.I)
    value = re.sub(r"\bвнешняя память-буфер\b", "буфер внешней памяти", value, flags=re.I)
    value = re.sub(r"\bвнешняя память-буфере\b", "буфере внешней памяти", value, flags=re.I)
    value = re.sub(r"\bвнешняя память-буфера\b", "буфера внешней памяти", value, flags=re.I)
    value = re.sub(r"\bвнешняя память-источника\b", "источника внешней памяти", value, flags=re.I)
    value = re.sub(r"\bвнутренняя память-значение\b", "значение внутренней памяти", value, flags=re.I)
    value = re.sub(r"\bвнутренняя память-переменной\b", "переменной внутренней памяти", value, flags=re.I)
    value = re.sub(r"\bвнутренняя память-переменная\b", "переменная внутренней памяти", value, flags=re.I)
    value = re.sub(r"\bвнутренняя память-переменную\b", "переменную внутренней памяти", value, flags=re.I)
    value = re.sub(r"\bвнутренняя память-адресов\b", "адресов внутренней памяти", value, flags=re.I)
    value = re.sub(r"\bвнешняя память-банк\s*(\d+)\b", r"банк \1 внешней памяти", value, flags=re.I)
    value = re.sub(r"\bвнешняя память-банка\s*(\d+)\b", r"банка \1 внешней памяти", value, flags=re.I)
    value = re.sub(r"\bвнешняя память-поверхность\b", "поверхность внешней памяти", value, flags=re.I)
    value = re.sub(r"\bвнутренняя память-адресов\b", "адресов внутренней памяти", value, flags=re.I)
    value = re.sub(r"\bвнешняя память-адресов\b", "адресов внешней памяти", value, flags=re.I)
    value = re.sub(r"\bиз банка (\d+) внешней памяти\b", r"из банка \1 внешней памяти", value, flags=re.I)
    value = re.sub(r"\bзначение значение ячейка внутренней памяти\b", "значение ячейки внутренней памяти", value, flags=re.I)
    value = re.sub(r"\bзначение ячейка внутренней памяти\b", "значение ячейки внутренней памяти", value, flags=re.I)
    value = re.sub(r"\bадрес внутренняя память-([а-я]+)\b", r"адрес \1 внутренней памяти", value, flags=re.I)
    value = re.sub(r"\bпо адресу адрес данных\b", "по вычисляемому адресу", value, flags=re.I)
    value = re.sub(r"\bпо адресу адрес ([0-9A-F]+)\b", r"по адресу \1", value, flags=re.I)
    value = re.sub(r"\bсписок в таблице CODE\s+адресов внутренней памяти\b", "список адресов внутренней памяти в таблице CODE", value, flags=re.I)
    value = re.sub(r"\bсписок в таблице CODE\s+однобайтовых адресов внешней памяти\b", "список однобайтовых адресов внешней памяти в таблице CODE", value, flags=re.I)
    value = re.sub(r"\bсписок в таблице CODE\s+двухбайтовых адресов внешней памяти\b", "список двухбайтовых адресов внешней памяти в таблице CODE", value, flags=re.I)
    value = re.sub(r"\bначалом буфера ячейка внешней памяти ([0-9A-F]+)", r"началом буфера по адресу \1", value, flags=re.I)
    value = re.sub(r"\bначалом буфера ячейка внутренней памяти ([0-9A-F]+)", r"началом буфера по адресу \1", value, flags=re.I)
    value = re.sub(r"\bбуфера ячейка внешней памяти\b", "буфера из ячейки внешней памяти", value, flags=re.I)
    value = re.sub(r"\bбуфера ячейка внутренней памяти\b", "буфера из ячейки внутренней памяти", value, flags=re.I)
    value = re.sub(r"\bзначением ячейка внешней памяти\b", "значением ячейки внешней памяти", value, flags=re.I)
    value = re.sub(r"\bзначением ячейка внутренней памяти\b", "значением ячейки внутренней памяти", value, flags=re.I)
    value = re.sub(r"\bпо признаку страницы флаг состояния\b", "по признаку страницы", value, flags=re.I)
    value = re.sub(r", ячейка внутренней памяти\b", ", значение ячейки внутренней памяти", value, flags=re.I)
    value = re.sub(r"\bбуфера внешняя память банка\b", "буфера внешней памяти банка", value, flags=re.I)
    value = re.sub(r"\bбуфера от банк (\d+) внешней памяти\s*\(адрес ([0-9A-F]+)\)", r"буфера банка \1 внешней памяти по адресу \2", value, flags=re.I)
    value = re.sub(r"\bпо банк (\d+) внешней памяти\s*\(адрес ([^)]+)\)", r"по адресу \2 во внешней памяти банка \1", value, flags=re.I)
    value = re.sub(r"\bравен значение (\d+)\b", r"равен \1", value, flags=re.I)
    value = re.sub(r"\bдля идентификатора значение (\d+)\b", r"для идентификатора \1", value, flags=re.I)
    value = re.sub(r"\bкод результата значение (\d+)\b", r"код результата \1", value, flags=re.I)
    value = re.sub(r"\bзначение\s+значение\s+(\d+)\b", r"значение \1", value, flags=re.I)
    value = re.sub(r"\bрежима\s+значение\s+(\d+)\b", r"режима \1", value, flags=re.I)
    value = re.sub(r"\s*(?:==|=|равно|равен)\s*значение\s+(\d+)\b", r" равен \1", value, flags=re.I)
    if condition:
        value = re.sub(r"^значение\s+(\d+)\b", r"Значение равно \1", value, flags=re.I)
    value = re.sub(r"\bкод операции рабочее значение\b", "код операции", value, flags=re.I)
    value = re.sub(r"\bчерез вспомогательная функция\b", "через вспомогательную функцию", value, flags=re.I)
    value = re.sub(r"\bвспомогательную функция\b", "вспомогательную функцию", value, flags=re.I)
    value = re.sub(r"\bв вспомогательную функцию\b", "во вспомогательную функцию", value, flags=re.I)
    value = re.sub(r"\bвнешняя память FE\b", "страницу FE внешней памяти", value, flags=re.I)
    if condition and value and not value.endswith("?"):
        value = value.rstrip(" .") + "?"
    return value[:180] if value else ("Проверить условие" if condition else "Выполнить действие")


def _natural_branch(segment: str, next_step: int, current_step: int, aliases: dict[str, str]) -> Branch | None:
    """Converts compact prose branches to an explicit decision and actions."""
    prose = _strip_effects(re.sub(r"^\s*BR-\d+\s*[:—-]?\s*", "", segment, flags=re.I))
    normalized = prose.strip(" .;,:—-`*\t")
    inline = _inline_branch(prose, aliases)
    if inline:
        return inline[1]
    if re.search(r"\b(?:нулевой|равен нулю|равно нулю)\b", normalized, re.I) and re.search(r"заверш|останавли|конец списка", normalized, re.I):
        condition = "Значение адреса равно нулю?" if "адрес" in normalized.lower() else "Элемент списка равен нулю?"
        return Branch(condition, {}, {"taken": "Завершить обработку списка", "fallthrough": "Продолжить обработку элемента"})
    if re.search(r"\bпока\b", normalized, re.I) and re.search(r"продолж|повтор|остаются", normalized, re.I):
        condition = re.sub(r"^пока\s+", "", normalized, flags=re.I)
        condition = re.sub(r"[,;].*$", "", condition).strip()
        return Branch(_semantic_text(condition, aliases, condition=True), {}, {"taken": "Повторить текущий этап", "fallthrough": "Перейти к следующему этапу"})
    return None


def _inline_branch(text: str, aliases: dict[str, str]) -> tuple[str, Branch] | None:
    """Recognizes natural-language if/while phrases without BR annotations."""
    clean = _strip_effects(text)
    zero_item = re.search(r"(?:ноль|нулевой\s+\w+)\s+(?:завершает|заканчивает)\s+([^;,.]+)[;,]\s*(?:ненулевой|иначе)\s*(.*)$", clean, re.I)
    if zero_item:
        conclusion = zero_item.group(1).strip()
        remainder = zero_item.group(2).strip(" .;,:—-\t")
        yes_action = "Завершить " + conclusion
        no_action = remainder or "Обработать ненулевой элемент"
        return "", Branch("Текущий элемент равен нулю?", {}, {"taken": yes_action, "fallthrough": no_action})
    match = re.search(r"\b(если|когда|пока|при)\s+(.+?)([,;:—])\s*(.+)$", clean, re.I)
    if not match:
        return None
    keyword, condition, _, tail = match.groups()
    condition = condition.strip(" .;,:—-`*")
    if len(condition) > 110:
        return None
    if keyword.lower() == "пока" and not re.search(
        r"обработ|остают|повтор|суммир|байт|цикл|достиг|исчерп|элемент|адрес",
        condition,
        re.I,
    ):
        # Do not turn a field description such as “F603 пока не заполнен”
        # into a control-flow decision.
        return None
    prefix = clean[: match.start()].strip(" .;,:—-\t")
    alternate = re.search(
        r"(?:[,;]\s*|\s+)(?:иначе|в противном случае|при нуле|при нулевом значении|иначе при)\s+",
        tail,
        re.I,
    )
    if not alternate:
        alternate = re.search(r";\s*(?:если|при)\s+[^,;]+[,;]\s*", tail, re.I)
    if alternate:
        yes_action = tail[: alternate.start()].strip(" .;,:—-\t")
        no_action = tail[alternate.end() :].strip(" .;,:—-\t")
        secondary = re.match(r"(?:если|при)\s+(.+?)[,;]\s*", tail[alternate.start() + 1 :], re.I)
        if secondary and re.search(r"найден|совпад", secondary.group(1), re.I) and re.search(r"исчерпан|не найден", condition, re.I):
            condition, yes_action, no_action = secondary.group(1), no_action, yes_action
    else:
        yes_action = tail.strip(" .;,:—-\t")
        no_action = "Продолжить штатную обработку"
    condition_text = _semantic_text(condition, aliases, condition=True)
    if keyword.lower() == "пока":
        condition_text = _semantic_text(condition, aliases, condition=True)
    if not condition_text.endswith("?"):
        condition_text += "?"
    return prefix, Branch(
        condition_text,
        {},
        {
            "taken": yes_action or "Выполнить условное действие",
            "fallthrough": no_action or "Продолжить штатную обработку",
        },
    )


def _branch_segments(body: str) -> tuple[str, list[str]]:
    matches = list(BRANCH_ID.finditer(body))
    if not matches:
        return re.sub(r"\*\*|`|__", "", body), []
    preamble = re.sub(r"\*\*|`|__", "", body[: matches[0].start()])
    segments = [
        re.sub(
            r"\*\*|`|__",
            "",
            body[match.start() : matches[index + 1].start() if index + 1 < len(matches) else len(body)],
        )
        for index, match in enumerate(matches)
    ]
    return preamble, segments


def _split_operations(text: str) -> list[str]:
    text = _strip_effects(text)
    text = BLOCK_HEADER.sub("", text)
    text = re.sub(r"Переходы CFG:.*$", "", text, flags=re.I)
    text = re.sub(r"\bВетвлений нет:.*$", "", text, flags=re.I)
    text = re.sub(r"^\s*затем\s+", "", text, flags=re.I)
    text = re.sub(r"(?:,?\s*(?:затем|после этого)\s*)?(?:перейти|вернуться) к шагу\s*\d+[a-zа-я]?", "", text, flags=re.I)
    text = re.sub(r"\s+(?:и|а затем|затем)\s*$", "", text, flags=re.I)
    action_verb = (
        r"(?:прочитать|считать|записать|сохранить|установить|очистить|обновить|"
        r"выбрать|получить|сформировать|скопировать|увеличить|уменьшить|"
        r"вычислить|рассчитать|вызвать|вернуть|восстановить|обнулить|"
        r"проверить|перейти|продолжить|задать|поместить|передать|"
        r"перенести|сравнить|суммировать|сложить|умножить|разделить|начать|обработать|"
        r"добавить|прибавить|продвинуть|трактовать)\b"
    )
    parts = re.split(
        rf"\s*;\s*|,\s*(?=(?:затем|после чего|а затем|{action_verb})\b)"
        rf"|\s+(?:и|а затем|затем|после этого|после чего)\s+(?={action_verb})",
        text,
        flags=re.I,
    )
    return [
        re.sub(r"^(?:затем|после этого)\s+", "", part, flags=re.I).strip(" .;,:—-\t")
        for part in parts
        if part.strip(" .;,:—-\t")
    ]


def _operation_kind(text: str) -> str:
    text = re.sub(r"\*\*|`|__|\*", "", text)
    if re.search(r"\b(?:вызвать|вызов|helper)\b", text, re.I):
        return "function"
    if re.search(r"\b(?:сравнить|проверить .*?равен|равно|меньше|больше)\b", text, re.I):
        return "math"
    if re.search(r"\b(?:CODE\s*[\[(]|CODE-список|таблиц\w*|калибров\w*|lookup|выбрать .*? из постоянной памяти|список .*? в таблице CODE)\b", text, re.I):
        return "table"
    if re.search(r"\b(?:сложить|умножить|разделить|вычислить|интерполир|сдвинуть|маскировать|сравнить|приращ|уменьшить|увеличить|преобразовать|рассчитать)\b|[+*/]|\bXOR\b|\bAND\b|\bOR\b", text, re.I):
        return "math"
    if re.search(r"\b(?:лимит|порог|констант|значение\s+0x[\da-f]+)\b", text, re.I):
        return "constant"
    if re.search(r"\b(?:прочитать|считать|записать|сохранить|установить|очистить|публиковать|обновить|передать|поместить|выбрать|получить)\b", text, re.I):
        return "variable"
    return "action"


def _node_prefix(kind: str) -> str:
    return {
        "function": "F",
        "variable": "V",
        "table": "T",
        "constant": "C",
        "math": "M",
        "action": "A",
    }.get(kind, "A")


def _quote(text: str, *, width: int = 36) -> str:
    value = text.replace('"', "'").replace("`", "'").replace("[", "(").replace("]", ")")
    lines = textwrap.wrap(value, width=width, break_long_words=False, break_on_hyphens=False) or [value]
    escaped = [line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;") for line in lines]
    return "<br/>".join(escaped)


def _compact_label(label: str, max_words: int = 7) -> str:
    """Сокращает подпись для схемы; полный контракт остаётся в тексте страницы."""
    value = re.sub(r"\s+", " ", label).strip()
    condition = value.endswith("?")
    plain = value.rstrip("?").strip()

    compact_rules = (
        (r"^вызвать вспомогательную функцию\s+(MOD[0-9A-F]{2}_FN[0-9A-F]+).*", r"Вызвать \1"),
        (r"^вызвать (MOD[0-9A-F]{2}_FN[0-9A-F]+).*", r"Вызвать \1"),
        (r"^снять двухбайтовый адрес возврата с вершины стека.*", "Снять адрес возврата со стека"),
        (r"^обнулить байты накопленных ошибок.*", "Обнулить счётчики ошибок"),
        (r"^декодировать биты (\d+\.\.\d+).*", r"Декодировать биты \1"),
        (r"^аналогично декодировать биты (\d+\.\.\d+).*", r"Декодировать биты \1"),
        (r"^значение 3 пропускать.*", "Код 3: пропустить"),
        (r"^значения 0, 1, 2 устанавливают.*", "Сопоставить статусы кодам 0–2"),
        (r"^по нему выбрать двухбитное состояние реле топливного насоса.*", "Выбрать состояние реле насоса"),
        (r"^проверить конфигурационный селектор таблица CODE ([0-9A-F]+).*", r"Прочитать селектор CODE \1"),
        (r"^установить бит (REN0|ES0).*", r"Установить бит \1"),
        (r"^установить S0CON равен (\d+), PCON равен.*", r"Настроить S0CON = \1"),
        (r"^S0RELL равен (\d+) и S0RELH равен (\d+).*", r"Задать S0RELL/S0RELH: \1/\2"),
        (r"^записать значение (\d+) в косвенный.*", r"Задать делитель \1"),
        (r"^записать ячейка внутренней памяти ([0-9A-F]+)=0.*", r"Очистить ячейку RAM \1"),
        (r"^установить ячейка внутренней памяти ([0-9A-F]+) бит (\d+).*", r"Установить бит \1.\2"),
        (r"^прочитать ячейка внешней памяти ([0-9A-F]+).*", r"Прочитать состояние \1"),
        (r"^установить рабочее значение равен (\d+).*", r"Установить параметр \1"),
        (r"^увеличить счётчик ячейка внешней памяти ([0-9A-F]+).*", r"Увеличить счётчик \1"),
        (r"^увеличивать ячейка внешней памяти ([0-9A-F]+).*", r"Увеличивать счётчик \1"),
        (r"^достигать периода таблица CODE ([0-9A-F]+).*", r"Проверить период CODE \1"),
        (r"^неактивном регуляторе очистить интеграторы.*", "Регулятор неактивен"),
        (r"^активном управлении изменять верхнюю цель.*", "Активное управление включено"),
        (r"^запрещающем флаге DEV_FLAGS\.5 вернуть управление.*", "Интегральный шаг запрещён флагом"),
        (r"^ошибка из шага \d+ ниже порога.*", "Ошибка ниже порога"),
        (r"^перейти к общей обработке.*", "Перейти к общей обработке"),
        (r"^используя\b.*", "Изменить верхнюю цель по скорости"),
        (r"^UOZXX_2,\s*сложить с\b.*", "Сложить базовый угол с поправкой"),
        (r"^результат — опубликованные параметры ХХ.*", "Опубликовать параметры ХХ"),
        (r"^сравнить модуль с порогом .*", "Сравнить ошибку с порогом"),
        (r"^выполнить запись значения .*$", "Записать значение"),
        (r"^ограничить целевые обороты.*", "Ограничить целевые обороты"),
        (r"^вычислить знаковую ошибку.*", "Вычислить знаковую ошибку"),
        (r"^ограничить индекс времени.*", "Ограничить индекс времени"),
        (r"^получить пропорциональную поправку.*", "Получить P- и D-поправки"),
        (r"^обнулить обе P/D-поправки.*", "Рассчитать угол зажигания"),
        (r"^применить скорость изменения.*", "Обновить интегральную поправку"),
        (r"^ограничить итоговую коррекцию.*", "Ограничить итоговую коррекцию"),
        (r"^сохранить её в .*", "Сохранить итоговую коррекцию"),
        (r"^уменьшить индекс на (\d+).*", r"Индекс -= \1"),
        (r"^увеличить индекс на (\d+).*", r"Индекс += \1"),
        (r"^удвоить (?:16-битную )?сумму.*", "Удвоить сумму"),
        (r"^разделить (?:16-битную )?сумму на (\d+).*", r"Сумму разделить на \1"),
    )
    for pattern, replacement in compact_rules:
        if re.match(pattern, plain, re.I):
            plain = re.sub(pattern, replacement, plain, flags=re.I)
            break

    plain = re.sub(r"abs\(error\)", "модуль ошибки", plain, flags=re.I)
    plain = re.sub(r"\btable\s+CODE\b", "таблица CODE", plain, flags=re.I)

    if len(plain.split()) > max_words:
        # Preserve the operation and its object where possible; addresses and
        # detailed qualifications remain in the normative algorithm below.
        plain = re.sub(
            r"\s+(?:ячейка внешней памяти|ячейка внутренней памяти|"
            r"внешней памяти|внутренней памяти|по адресу|из таблицы|"
            r"по таблицам|согласно|затем|после этого)\b.*$",
            "",
            plain,
            flags=re.I,
        ).strip(" ,;:")
    words = plain.split()
    if len(words) > max_words:
        plain = " ".join(words[: max_words - 1]) + "…"
    if condition or value.endswith("?"):
        plain = plain.rstrip("?") + "?"
    return plain


def _shape(node_id: str, label: str, kind: str, *, compact: bool = False) -> str:
    if compact:
        # Компактность означает только плотный перенос строк: семантический
        # текст узла нельзя обрезать или заменять многоточием.
        label = re.sub(r"\s+", " ", label).strip()
    value = _quote(label, width=10 if compact else 36)
    if kind == "function":
        return f'    {node_id}(["{value}"])'
    if kind == "variable":
        return f'    {node_id}[/"{value}"/]'
    if kind == "table":
        return f'    {node_id}[("{value}")]'
    if kind == "constant":
        return f'    {node_id}{{{{"{value}"}}}}'
    if kind == "decision":
        return f'    {node_id}{{"{value}"}}'
    if kind == "startEnd":
        return f'    {node_id}(("{value}"))'
    return f'    {node_id}["{value}"]'


def _render_styles() -> list[str]:
    return [
        "    classDef startEnd fill:#000000,color:#ffffff,stroke:#000000,stroke-width:1px;",
        "    classDef decision fill:#fff2cc,color:#222222,stroke:#d6b656,stroke-width:1px;",
        "    classDef function fill:#dae8fc,color:#1f1f1f,stroke:#6c8ebf,stroke-width:1px;",
        "    classDef variable fill:#d5e8d4,color:#1f1f1f,stroke:#82b366,stroke-width:1px;",
        "    classDef table fill:#e1d5e7,color:#1f1f1f,stroke:#9673a6,stroke-width:1px;",
        "    classDef constant fill:#f8cecc,color:#1f1f1f,stroke:#b85450,stroke-width:1px;",
        "    classDef math fill:#f5f5f5,color:#1f1f1f,stroke:#666666,stroke-width:1px;",
        "    classDef action fill:#ffffff,color:#1f1f1f,stroke:#666666,stroke-width:1px;",
    ]


def _extract_effects(item: SpecItem) -> list[str]:
    effects = []
    for number, body in _step_blocks(item.algorithm):
        match = BRANCH_SIDE_EFFECTS.search(body)
        if match:
            text = re.sub(r"\s+", " ", body[match.end() :]).strip(" .;,:—-*")
            if text:
                effects.append(f"Шаг {number}: {text}")
    return effects


def render_mermaid(
    item: SpecItem,
    aliases: dict[str, str] | None = None,
    *,
    compact: bool = False,
) -> str:
    aliases = aliases or {}
    steps = _step_blocks(item.algorithm)
    if not steps:
        raise ValueError(f"{item.item_id}: нет нумерованных шагов")
    numbers = {number for number, _ in steps}
    address_to_step: dict[str, int] = {}
    for number, body in steps:
        match = re.search(r"\(\s*0x([0-9a-f]+)\s*\.\.", body, re.I)
        if match:
            address_to_step[match.group(1).upper()] = number

    lines = [
        f"%% {item.item_id}",
        '%%{init: {"flowchart": {"curve": "stepAfter"}}}%%',
        "flowchart LR",
        "    %% Направление задаётся по наличию ветвлений.",
        *_render_styles(),
        _shape("START", "Начало", "startEnd", compact=compact),
        _shape("END", "Завершение", "startEnd", compact=compact),
        "    class START,END startEnd;",
    ]
    node_kinds: dict[str, str] = {"START": "startEnd", "END": "startEnd"}
    entry: dict[int, str] = {}
    outgoing: dict[int, list[tuple[str, str, str]]] = {}
    external_labels: dict[str, str] = {}
    pending_edges: list[tuple[str, str, str, str]] = []

    for step_index, (number, body) in enumerate(steps):
        preamble, branch_segments = _branch_segments(body)
        inline_branch = _inline_branch(body, aliases) if not branch_segments else None
        if inline_branch:
            preamble, inline_event = inline_branch
        else:
            inline_event = None
        action_text = _strip_effects(preamble)
        action_text = re.sub(r"Переходы CFG:.*$", "", action_text, flags=re.I).strip()
        node_chain: list[str] = []
        operations = _split_operations(action_text)
        if branch_segments and len(operations) == 1 and re.match(r"^(?:проверить|сравнить)\b", operations[0], re.I):
            operations = []
        for op_index, operation in enumerate(operations, start=1):
            label = _semantic_text(operation, aliases)
            kind = _operation_kind(operation)
            if ASM_MARKER.search(label):
                raise ValueError(f"{item.item_id} шаг {number}: ASM-transliteration detected in node")
            node_id = f"{_node_prefix(kind)}{number}_{op_index}"
            lines.append(_shape(node_id, label, kind, compact=compact))
            node_kinds[node_id] = kind
            if node_chain:
                pending_edges.append((node_chain[-1], node_id, "", "normal"))
            node_chain.append(node_id)

        branches: list[tuple[str, Branch]] = []
        if inline_event:
            branches.append((f"D{number}_1", inline_event))
        for branch_index, segment in enumerate(branch_segments, start=1):
            destinations = _branch_destinations(segment)
            if set(destinations) == {"taken", "fallthrough"}:
                condition = _condition_text(segment, aliases)
                targets = {
                    label: target
                    for label, target in destinations.items()
                }
                branches.append((f"D{number}_{branch_index}", Branch(condition, targets)))
                continue
            natural = _natural_branch(segment, number + 1 if number + 1 in numbers else number, number, aliases)
            if natural:
                branches.append((f"D{number}_{branch_index}", natural))
            else:
                # A BR label that documents a transfer, not a predicate, is an
                # action and must not be drawn as a decision diamond.
                action = _semantic_text(segment, aliases)
                action_kind = _operation_kind(action)
                node_id = f"{_node_prefix(action_kind)}{number}_{len(node_chain) + 1}"
                lines.append(_shape(node_id, action, action_kind, compact=compact))
                node_kinds[node_id] = action_kind
                if node_chain:
                    pending_edges.append((node_chain[-1], node_id, "", "normal"))
                node_chain.append(node_id)

        for branch_id, branch in branches:
            condition = _semantic_text(branch.condition, aliases, condition=True)
            if not condition.endswith("?"):
                condition += "?"
            lines.append(_shape(branch_id, condition, "decision", compact=compact))
            node_kinds[branch_id] = "decision"
            if node_chain:
                pending_edges.append((node_chain[-1], branch_id, "", "normal"))
            elif not node_chain and not entry.get(number):
                entry[number] = branch_id
            for label in ("taken", "fallthrough"):
                if branch.actions:
                    raw_action = branch.actions[label]
                    explicit_jump = JUMP_TARGET.search(raw_action)
                    repeat_jump = re.search(r"(?:повторить|вернуться к)\s+шаг(?:и)?\s*(\d+)", raw_action, re.I)
                    action_source = re.sub(
                        r"\s*(?:и\s+)?(?:перейти к|повторить|вернуться к)\s+шаг(?:у|и)?\s*\d+\s*$",
                        "",
                        raw_action,
                        flags=re.I,
                    ).strip(" .;,:—-\t")
                    action_source = re.sub(r"^(?:затем|после этого|после чего)\s+", "", action_source, flags=re.I)
                    if not action_source:
                        target_step = (
                            int(explicit_jump.group(1))
                            if explicit_jump
                            else int(repeat_jump.group(1))
                            if repeat_jump
                            else number + 1
                            if number + 1 in numbers
                            else None
                        )
                        target = f"S{target_step}" if target_step in numbers else "END"
                        pending_edges.append((branch_id, target, "Да" if label == "taken" else "Нет", "branch"))
                        continue
                    action_label = _semantic_text(action_source, aliases)
                    action_id = f"{branch_id}_{'YES' if label == 'taken' else 'NO'}"
                    kind = _operation_kind(action_label)
                    lines.append(_shape(action_id, action_label, kind, compact=compact))
                    node_kinds[action_id] = kind
                    pending_edges.append((branch_id, action_id, "Да" if label == "taken" else "Нет", "branch"))
                    if TERMINAL_STEP.search(action_label) and not LOCAL_COMPLETION.search(action_label):
                        pending_edges.append((action_id, "END", "", "normal"))
                    else:
                        explicit_jump = JUMP_TARGET.search(raw_action)
                        repeat_jump = re.search(r"(?:повторить|вернуться к)\s+шаг(?:и)?\s*(\d+)", raw_action, re.I)
                        target_step = (
                            int(explicit_jump.group(1))
                            if explicit_jump
                            else int(repeat_jump.group(1))
                            if repeat_jump
                            else number
                            if re.search(
                                r"повтор|текущ|следующ(?:ий|его)\s+(?:элемент|адрес|пара|байт)",
                                action_label,
                                re.I,
                            )
                            else (number + 1 if number + 1 in numbers else None)
                        )
                        if target_step is not None:
                            pending_edges.append((action_id, f"S{target_step}", "", "normal"))
                        else:
                            pending_edges.append((action_id, "END", "", "normal"))
                else:
                    target, external_label = _branch_destination(branch.targets[label], numbers)
                    if target.startswith("EXT_"):
                        address = target[4:]
                        internal_step = address_to_step.get(address)
                        if internal_step is not None:
                            target = f"S{internal_step}"
                        else:
                            external_labels[target] = "Целевой участок не сопоставлен шагу"
                    elif target.startswith("MISSING_STEP_"):
                        external_labels[target] = external_label
                    if target == "OUT_UNSPECIFIED":
                        target = f"OUT_{number}_{branch_id[-1]}"
                        external_labels[target] = _semantic_text(external_label, aliases)
                    pending_edges.append((branch_id, target, "Да" if label == "taken" else "Нет", "branch"))

        if not entry.get(number):
            entry[number] = node_chain[0] if node_chain else f"S{number}"
        if not node_chain and not branches:
            # Avoid hiding a numbered step even if its prose is only a marker.
            fallback_source = BLOCK_HEADER.sub("", _strip_effects(body))
            fallback_source = re.sub(r"Переходы CFG:.*$", "", fallback_source, flags=re.I)
            fallback = _semantic_text(fallback_source, aliases) if fallback_source.strip() else "Продолжить обработку"
            if ASM_MARKER.search(fallback):
                raise ValueError(f"{item.item_id} шаг {number}: ASM-transliteration detected in node")
            fallback_kind = _operation_kind(fallback)
            fallback_id = f"{_node_prefix(fallback_kind)}{number}_1"
            lines.append(_shape(fallback_id, fallback, fallback_kind, compact=compact))
            node_kinds[fallback_id] = fallback_kind
            entry[number] = fallback_id

        if not branches:
            cfg_jump = re.search(r"Переходы CFG:\s*(?:jump|tail-call)\s*→\s*0x([0-9a-f]+)", body, re.I)
            jump = JUMP_TARGET.search(body)
            if cfg_jump:
                target_number = address_to_step.get(cfg_jump.group(1).upper())
                target = f"S{target_number}" if target_number else f"EXT_{cfg_jump.group(1).upper()}"
                if target.startswith("EXT_"):
                    external_labels[target] = "Целевой участок не сопоставлен шагу"
            elif jump:
                target_number = int(jump.group(1))
                if target_number not in numbers:
                    raise ValueError(f"{item.item_id}: переход ведёт на отсутствующий шаг {target_number}")
                target = f"S{target_number}"
            elif TERMINAL_STEP.search(body) and not LOCAL_COMPLETION.search(body):
                target = "END"
            elif step_index + 1 < len(steps):
                target = f"S{steps[step_index + 1][0]}"
            else:
                target = "END"
            tail = node_chain[-1] if node_chain else entry[number]
            if tail != target:
                pending_edges.append((tail, target, "", "normal"))
        outgoing[number] = []

    first_entry = entry[steps[0][0]]
    pending_edges.insert(0, ("START", first_entry, "", "normal"))
    resolved_edges: list[tuple[str, str, str, str]] = []
    for source, target, label, edge_kind in pending_edges:
        step_match = re.fullmatch(r"S(\d+)", target)
        if step_match and int(step_match.group(1)) in entry:
            target = entry[int(step_match.group(1))]
        resolved_edges.append((source, target, label, edge_kind))

    for _, target, _, _ in resolved_edges:
        if target not in node_kinds and target not in {"START", "END"}:
            lines.append(
                _shape(
                    target,
                    external_labels.get(target, "Продолжить обработку"),
                    "action",
                    compact=compact,
                )
            )
            node_kinds[target] = "action"

    reachable = {"START"}
    while True:
        previous_count = len(reachable)
        for source, target, _, _ in resolved_edges:
            if source in reachable:
                reachable.add(target)
        if len(reachable) == previous_count:
            break
    unlinked = set(node_kinds) - reachable
    if unlinked:
        node_lines = {}
        for line in lines:
            match = re.match(r"\s*([A-Z][A-Z0-9_]*)(?=\[|\{|\()", line)
            if match and match.group(1) in unlinked:
                node_lines[match.group(1)] = line
        lines = [
            line
            for line in lines
            if not re.match(r"\s*([A-Z][A-Z0-9_]*)(?=\[|\{|\()", line)
            or re.match(r"\s*([A-Z][A-Z0-9_]*)(?=\[|\{|\()", line).group(1) not in unlinked
        ]
        lines.append("%% OPENJ7_NOTE: Отдельный фрагмент без описанного входящего перехода; связь не предполагается.")
        lines.extend(f"    {line.strip()}" for line in node_lines.values())
        lines.extend(
            f"    {source} -->|{label}| {target}" if label else f"    {source} --> {target}"
            for source, target, label, _ in resolved_edges
            if source in unlinked and target in unlinked
        )

    for source, target, label, edge_kind in resolved_edges:
        if source in unlinked and target in unlinked:
            continue
        connector = f"-->|{label}|" if label else "-->"
        lines.append(f"    {source} {connector} {target}")
    for node_id, kind in node_kinds.items():
        if kind in {"startEnd", "decision"}:
            continue
        lines.append(f"    class {node_id} {kind if kind in {'function','variable','table','constant','math'} else 'action'};")
    for node_id, kind in node_kinds.items():
        if kind == "decision":
            lines.append(f"    class {node_id} decision;")
    outdegree: dict[str, int] = {}
    for source, _, _, _ in resolved_edges:
        outdegree[source] = outdegree.get(source, 0) + 1
    has_branch = any(kind == "decision" for kind in node_kinds.values()) or any(
        degree > 1 for degree in outdegree.values()
    )
    direction_line = next(
        index for index, line in enumerate(lines)
        if line.strip() in {"flowchart LR", "flowchart TD"}
    )
    lines[direction_line] = "flowchart LR" if has_branch else "flowchart TD"
    return "\n".join(lines) + "\n"


def _diagram_node_step(node_id: str) -> int | None:
    match = NODE_STEP.fullmatch(node_id)
    if match:
        return int(match.group("step"))
    match = re.match(r"^OUT_(\d+)_", node_id)
    return int(match.group(1)) if match else None


def _partition_steps(
    steps: list[int],
    node_steps: dict[str, int],
    edges: list[tuple[str, str, str]],
    max_nodes: int,
) -> list[list[int]]:
    """Выбирает 2–3 последовательные группы шагов с близким размером."""
    if len(steps) < 2:
        return [steps]

    for part_count in range(2, min(MAX_DIAGRAM_PARTS, len(steps)) + 1):
        best: tuple[tuple[int, int, int], list[list[int]]] | None = None
        for cut_indexes in combinations(range(1, len(steps)), part_count - 1):
            bounds = (0, *cut_indexes, len(steps))
            groups = [steps[bounds[i] : bounds[i + 1]] for i in range(part_count)]
            step_owner = {step: index for index, group in enumerate(groups) for step in group}
            counts = [
                sum(step_owner[step] == index for step in node_steps.values())
                for index in range(part_count)
            ]
            cross_targets: list[set[tuple[int, int]]] = [set() for _ in groups]
            cross_inputs: list[set[tuple[int, int]]] = [set() for _ in groups]
            for source, target, _ in edges:
                source_step = node_steps.get(source)
                target_step = node_steps.get(target)
                if source_step not in step_owner or target_step not in step_owner:
                    continue
                source_part = step_owner[source_step]
                target_part = step_owner[target_step]
                if source_part != target_part:
                    cross_targets[source_part].add((target_part, target_step))
                    cross_inputs[target_part].add((source_part, target_step))
            counts = [
                counts[index] + len(cross_targets[index]) + len(cross_inputs[index])
                for index in range(part_count)
            ]
            peak = max(counts)
            # Prefer a two-part solution when it fits; otherwise balance three
            # parts. Synthetic hand-off nodes are counted in the target size.
            score = (max(0, peak - max_nodes), peak, max(counts) - min(counts))
            if best is None or score < best[0]:
                best = (score, groups)
        if best and best[0][0] == 0:
            return best[1]

    # Three parts is the limit for one item. Return the best balanced division;
    # very large strongly connected routines may still exceed the soft limit.
    if best:
        return best[1]
    return [steps]


def _split_mermaid_aspect(
    headers: list[str],
    nodes: dict[str, str],
    edges: list[tuple[str, str, str]],
    classes: dict[str, str],
    *,
    max_parts: int,
) -> list[str]:
    """Делит широкий граф на короткие LR-фрагменты с текстовыми переходами."""
    branch_actions: dict[str, list[str]] = {}
    consumed: set[str] = set()
    for node_id in nodes:
        match = re.fullmatch(r"(D\d+_\d+)_(YES|NO)", node_id)
        if match:
            branch_actions.setdefault(match.group(1), []).append(node_id)
    units: list[list[str]] = []
    for node_id in nodes:
        if node_id in {"START", "END"} or node_id in consumed:
            continue
        actions = branch_actions.get(node_id)
        if actions:
            unit = [node_id, *actions]
            consumed.update(actions)
        else:
            unit = [node_id]
        units.append(unit)
    unit_for = {node_id: unit for unit in units for node_id in unit}

    groups: list[list[str]] = []
    current: list[str] = []
    current_size = 0
    for unit in units:
        if len(unit) > 2:
            if current:
                groups.append(current)
                current = []
                current_size = 0
            groups.append(unit)
            continue
        if current and current_size + len(unit) > 2:
            groups.append(current)
            current = []
            current_size = 0
        current.extend(unit)
        current_size += len(unit)
    if current:
        groups.append(current)

    entry_targets = {target for source, target, _ in edges if source == "START"}
    if groups and len(entry_targets) == 1:
        entry = next(iter(entry_targets))
        entry_unit = unit_for.get(entry, [entry])
        first = groups[0]
        remainder = [node for node in first if node not in entry_unit]
        if entry in first and remainder:
            groups[0] = entry_unit
            groups.insert(1, remainder)

    exit_sources = {source for source, target, _ in edges if target == "END"}
    if groups and len(exit_sources) == 1:
        exit_node = next(iter(exit_sources))
        exit_unit = unit_for.get(exit_node, [exit_node])
        last = groups[-1]
        remainder = [node for node in last if node not in exit_unit]
        if exit_node in last and remainder:
            groups[-1] = exit_unit
            groups.insert(len(groups) - 1, remainder)

    while len(groups) > max_parts:
        merge_at = min(
            range(len(groups) - 1),
            key=lambda index: len(groups[index]) + len(groups[index + 1]),
        )
        groups[merge_at : merge_at + 2] = [groups[merge_at] + groups[merge_at + 1]]

    owner = {node_id: index for index, group in enumerate(groups) for node_id in group}
    outputs: list[str] = []

    def narrow_node(line: str) -> str:
        match = re.search(r'"(?P<label>.*?)"', line)
        if not match:
            return line
        wrapped = []
        for segment in match.group("label").split("<br/>"):
            words = segment.split()
            wrapped.extend(words or [segment])
        label = "<br/>".join(wrapped)
        return line[: match.start("label")] + label + line[match.end("label") :]

    for part_index, group in enumerate(groups):
        notes_in: set[str] = set()
        notes_out: set[str] = set()
        local_edges: list[tuple[str, str, str]] = []
        for source, target, label in edges:
            source_part = owner.get(source)
            target_part = owner.get(target)
            if source == "START" and target_part == part_index:
                notes_in.add("начало функции")
                local_edges.append((source, target, label))
            elif target == "END" and source_part == part_index:
                notes_out.add("завершение функции")
                local_edges.append((source, target, label))
            elif source_part == part_index and target_part == part_index:
                local_edges.append((source, target, label))
            elif source_part == part_index and target_part is not None:
                notes_out.add(f"{label or 'далее'} → часть {target_part + 1}")
            elif target_part == part_index and source_part is not None:
                notes_in.add(f"из части {source_part + 1} по ветви {label or 'далее'}")

        part_nodes = set(group)
        if part_index == 0 and any(source == "START" and target in part_nodes for source, target, _ in edges):
            part_nodes.add("START")
        if part_index == len(groups) - 1 and any(target == "END" and source in part_nodes for source, target, _ in edges):
            part_nodes.add("END")
        note_lines = []
        if notes_in:
            note_lines.append(f"%% OPENJ7_NOTE: Вход — {'; '.join(sorted(notes_in))}.")
        if notes_out:
            note_lines.append(f"%% OPENJ7_NOTE: Выход — {'; '.join(sorted(notes_out))}.")
        part_lines = [
            *headers,
            f"%% Часть {part_index + 1}/{len(groups)}; горизонтальная компоновка.",
            *note_lines,
        ]
        for node_id in nodes:
            if node_id in part_nodes:
                part_lines.append(f"    {narrow_node(nodes[node_id])}")
        if "START" in part_nodes:
            part_lines.append("    class START startEnd;")
        if "END" in part_nodes:
            part_lines.append("    class END startEnd;")
        for node_id in group:
            if node_id in classes:
                part_lines.append(f"    class {node_id} {classes[node_id]};")
        for source, target, label in local_edges:
            if source in part_nodes and target in part_nodes:
                connector = f"-->|{label}|" if label else "-->"
                part_lines.append(f"    {source} {connector} {target}")
        outputs.append("\n".join(part_lines))
    return outputs


def _wrap_large_graph_in_subgraphs(mermaid: str) -> str:
    """Обрамляет линейные участки и ветви без разрезания потока на файлы."""
    lines = mermaid.splitlines()
    direction = next(
        (line.strip() for line in lines if line.strip() in {"flowchart LR", "flowchart TD"}),
        "flowchart LR",
    )
    declarations: list[tuple[int, str, str]] = []
    edges: list[tuple[str, str, str]] = []
    decision_nodes: set[str] = set()
    for index, line in enumerate(lines):
        declaration = NODE_DECLARATION.match(line)
        if declaration and declaration.group("id") not in {"START", "END"}:
            declarations.append((index, declaration.group("id"), line.strip()))
        edge = FLOW_EDGE.match(line)
        if edge:
            edges.append((edge.group("source"), edge.group("target"), edge.group("label") or ""))
        class_match = CLASS_LINE.match(line)
        if class_match and class_match.group("kind") == "decision":
            decision_nodes.update(class_match.group("nodes").replace(" ", "").split(","))

    node_ids = {node_id for _, node_id, _ in declarations}
    if direction == "flowchart TD":
        return mermaid
    if direction == "flowchart LR" and len(node_ids) < MIN_SUBGRAPH_NODES:
        return mermaid

    outgoing: dict[str, list[tuple[str, str]]] = {}
    incoming: dict[str, list[str]] = {}
    for source, target, label in edges:
        outgoing.setdefault(source, []).append((target, label))
        incoming.setdefault(target, []).append(source)
    branch_nodes = set(decision_nodes) | {
        node_id for node_id, targets in outgoing.items() if len(targets) > 1
    }
    merge_nodes = {node_id for node_id, sources in incoming.items() if len(sources) > 1}
    special_nodes = branch_nodes | merge_nodes | {"START", "END"}
    declaration_order = [node_id for _, node_id, _ in declarations]
    declaration_index = {node_id: index for index, node_id in enumerate(declaration_order)}
    groups: list[tuple[str, list[str]]] = []
    assigned: set[str] = set()

    def trace(start: str) -> list[str]:
        path: list[str] = []
        seen: set[str] = set()
        current = start
        while current in node_ids and current not in special_nodes and current not in assigned and current not in seen:
            path.append(current)
            seen.add(current)
            targets = [target for target, _ in outgoing.get(current, []) if target in node_ids or target == "END"]
            if len(targets) != 1:
                break
            current = targets[0]
        return path

    if direction == "flowchart LR":
        # Цикл — естественная граница крупного алгоритма. Сначала выделяем
        # узлы, лежащие на пути от обратной дуги до её источника; это сохраняет
        # цикл целиком и не создаёт подграфов для одиночных команд.
        reverse: dict[str, set[str]] = {}
        for source, targets in outgoing.items():
            for target, _ in targets:
                if target in node_ids:
                    reverse.setdefault(target, set()).add(source)

        forward_graph = {
            key: {target for target, _ in value if target in node_ids}
            for key, value in outgoing.items()
        }
        for source, target, _ in edges:
            if source not in node_ids or target not in node_ids:
                continue
            if declaration_index[target] > declaration_index[source]:
                continue
            lower = declaration_index[target]
            upper = declaration_index[source]

            def walk(start: str, graph: dict[str, set[str]]) -> set[str]:
                reached: set[str] = set()
                pending = [start]
                while pending:
                    current = pending.pop()
                    position = declaration_index.get(current, -1)
                    if current in reached or not lower <= position <= upper:
                        continue
                    reached.add(current)
                    pending.extend(graph.get(current, ()))
                return reached

            forward = walk(target, forward_graph)
            backward = walk(source, reverse)
            cycle = [node for node in declaration_order if node in forward & backward]
            if 1 < len(cycle) < MIN_SUBGRAPH_NODES:
                entry_node = min(cycle, key=declaration_index.__getitem__)
                predecessors = [
                    predecessor
                    for predecessor in incoming.get(entry_node, ())
                    if predecessor in node_ids and predecessor not in cycle and predecessor not in assigned
                ]
                if len(predecessors) == 1 and len(outgoing.get(predecessors[0], ())) == 1:
                    cycle.insert(0, predecessors[0])
            if len(cycle) >= MIN_SUBGRAPH_NODES and not any(node in assigned for node in cycle):
                groups.append((f"Цикл {len(groups) + 1}", cycle))
                assigned.update(cycle)

        # В небольших графах развилка с короткими альтернативами и общим
        # продолжением — цельный логический блок. Не создаём такие рамки для
        # больших fan-out графов: там это превратилось бы в десятки карточек.
        if len(node_ids) <= 40:
            for decision in declaration_order:
                targets = [target for target, _ in outgoing.get(decision, ()) if target in node_ids]
                if decision not in branch_nodes or len(targets) < 2 or decision in assigned:
                    continue
                arms = [trace(target) for target in targets]
                members = {decision, *targets, *(node for arm in arms for node in arm)}
                if any(node in assigned for node in members):
                    continue
                merge_candidates: list[set[str]] = []
                for target, arm in zip(targets, arms):
                    tail = arm[-1] if arm else target
                    merge_candidates.append(
                        {
                            next_node
                            for next_node, _ in outgoing.get(tail, ())
                            if next_node in special_nodes and next_node in node_ids
                        }
                    )
                common_merges = set.intersection(*merge_candidates) if merge_candidates else set()
                if common_merges:
                    members.add(min(common_merges, key=declaration_index.__getitem__))
                if len(members) >= MIN_SUBGRAPH_NODES:
                    ordered_members = [node for node in declaration_order if node in members]
                    groups.append(("Ветвление", ordered_members))
                    assigned.update(ordered_members)

        # Сначала выделяются эксклюзивные цепочки каждой ветви до слияния.
        for decision in declaration_order:
            if decision not in branch_nodes:
                continue
            for target, label in outgoing.get(decision, []):
                if target in assigned:
                    continue
                path = trace(target)
                if len(path) >= MIN_SUBGRAPH_NODES:
                    route = label or f"{len(groups) + 1}"
                    groups.append((f"Ветвь {route}", path))
                    assigned.update(path)

        # Затем — входные и общие линейные участки между условиями/слияниями.
        for node_id in declaration_order:
            if node_id in special_nodes or node_id in assigned:
                continue
            predecessors = incoming.get(node_id, [])
            starts_region = not predecessors or any(
                predecessor in special_nodes or predecessor in assigned
                for predecessor in predecessors
            )
            if not starts_region:
                continue
            path = trace(node_id)
            if len(path) >= MIN_SUBGRAPH_NODES:
                title = "Подготовка" if any(p == "START" for p in predecessors) else f"Линейный участок {len(groups) + 1}"
                groups.append((title, path))
                assigned.update(path)

        # Циклические или оставшиеся компоненты сохраняются единым участком.
        for node_id in declaration_order:
            if node_id in special_nodes or node_id in assigned:
                continue
            path = trace(node_id)
            if len(path) >= MIN_SUBGRAPH_NODES:
                groups.append((f"Продолжение {len(groups) + 1}", path))
                assigned.update(path)

    if not groups:
        return mermaid

    line_for_node = {node_id: line for _, node_id, line in declarations}
    index_for_node = {node_id: index for index, node_id, _ in declarations}
    groups.sort(key=lambda group: min(index_for_node[node_id] for node_id in group[1]))
    grouped_nodes = {node_id for _, members in groups for node_id in members}
    region_for = {
        node_id: f"REGION_{group_index}"
        for group_index, (_, members) in enumerate(groups, start=1)
        for node_id in members
    }
    first_index = min(index_for_node[node_id] for node_id in grouped_nodes)
    declaration_indexes = {index_for_node[node_id] for node_id in grouped_nodes}
    group_lines: list[str] = []
    for group_index, (title, members) in enumerate(groups, start=1):
        group_lines.append(f'    subgraph REGION_{group_index}["{title}"]')
        group_lines.append("        direction TB")
        group_lines.extend(f"        {line_for_node[node_id]}" for node_id in members)
        group_lines.append("    end")

    rebuilt: list[str] = []
    inserted = False
    seen_edges: set[tuple[str, str, str]] = set()
    for index, line in enumerate(lines):
        if index == first_index:
            rebuilt.extend(group_lines)
            inserted = True
        if index in declaration_indexes:
            continue
        edge = FLOW_EDGE.match(line)
        if edge:
            original_source = edge.group("source")
            original_target = edge.group("target")
            # Метка «Да/Нет» должна оставаться на ребре, выходящем именно
            # из ромба, даже если его цель находится в другом подграфе.
            if original_source in decision_nodes:
                rebuilt.append(line)
                continue
            source_region = region_for.get(original_source)
            target_region = region_for.get(original_target)
            if source_region and source_region == target_region:
                rebuilt.append(line)
                continue
            source = source_region or original_source
            target = target_region or original_target
            label = edge.group("label") or ""
            mapped_edge = (source, target, label)
            if mapped_edge in seen_edges:
                continue
            seen_edges.add(mapped_edge)
            connector = f"-->|{label}|" if label else "-->"
            rebuilt.append(f"    {source} {connector} {target}")
            continue
        rebuilt.append(line)
    return "\n".join(rebuilt) + "\n" if inserted else mermaid


def split_mermaid(
    mermaid: str,
    *,
    max_nodes: int = MAX_DIAGRAM_NODES,
    split_threshold: int = SPLIT_THRESHOLD_NODES,
    max_parts: int = MAX_DIAGRAM_PARTS,
    force: bool = False,
) -> list[str]:
    """Группирует крупные графы и делит только гигантские ветвящиеся функции."""
    del force  # Старый force-split режим создавал нечитаемые фрагменты.
    nodes: dict[str, str] = {}
    edges: list[tuple[str, str, str]] = []
    decision_nodes: set[str] = set()
    for line in mermaid.splitlines():
        declaration = NODE_DECLARATION.match(line)
        if declaration:
            nodes[declaration.group("id")] = line.strip()
        edge = FLOW_EDGE.match(line)
        if edge:
            edges.append((edge.group("source"), edge.group("target"), edge.group("label") or ""))
        class_match = CLASS_LINE.match(line)
        if class_match and class_match.group("kind") == "decision":
            decision_nodes.update(class_match.group("nodes").replace(" ", "").split(","))
    outdegree: dict[str, int] = {}
    for source, _, _ in edges:
        outdegree[source] = outdegree.get(source, 0) + 1
    has_branch = bool(decision_nodes) or any(degree > 1 for degree in outdegree.values())

    item_id = next(
        (line[3:].strip() for line in mermaid.splitlines() if line.startswith("%% SPEC-")),
        "",
    )
    logical_boundaries = WIDE_DIAGRAM_SPLIT_AFTER.get(item_id)
    if logical_boundaries:
        parts = _split_mermaid(
            mermaid,
            max_nodes=max_nodes,
            split_threshold=0,
            max_parts=max_parts,
            logical_boundaries=logical_boundaries,
        )
    elif has_branch and len(nodes) > split_threshold:
        parts = _split_mermaid(
            mermaid,
            max_nodes=max_nodes,
            split_threshold=split_threshold,
            max_parts=max_parts,
        )
    else:
        parts = [mermaid]
    return [_wrap_large_graph_in_subgraphs(part) for part in parts]


def _split_mermaid(
    mermaid: str,
    *,
    max_nodes: int,
    split_threshold: int,
    max_parts: int = MAX_DIAGRAM_PARTS,
    logical_boundaries: list[int] | None = None,
) -> list[str]:
    lines = mermaid.splitlines()
    headers = [
        line for line in lines
        if line.startswith("%% ")
        or line.lstrip().startswith("%%{init:")
        or line.strip() in {"flowchart LR", "flowchart TD"}
        or line.lstrip().startswith("classDef ")
    ]
    nodes: dict[str, str] = {}
    edges: list[tuple[str, str, str]] = []
    classes: dict[str, str] = {}
    for line in lines:
        declaration = NODE_DECLARATION.match(line)
        if declaration:
            nodes[declaration.group("id")] = line.strip()
            continue
        edge = FLOW_EDGE.match(line)
        if edge:
            edges.append((edge.group("source"), edge.group("target"), edge.group("label") or ""))
            continue
        class_match = CLASS_LINE.match(line)
        if class_match:
            for node_id in class_match.group("nodes").replace(" ", "").split(","):
                if node_id:
                    classes[node_id] = class_match.group("kind")

    if len(nodes) <= split_threshold:
        return [mermaid]
    node_steps = {
        node_id: step
        for node_id in nodes
        if (step := _diagram_node_step(node_id)) is not None
    }
    operation_path = False
    if len(set(node_steps.values())) < 2:
        path = _linear_operation_path(nodes, edges)
        if path:
            node_steps = {node_id: index for index, node_id in enumerate(path, start=1)}
            operation_path = True
    steps = sorted(set(node_steps.values()))
    if logical_boundaries:
        invalid = set(logical_boundaries) - set(steps[:-1])
        if invalid:
            item_id = next(
                (line[3:].strip() for line in lines if line.startswith("%% SPEC-")),
                "unknown item",
            )
            raise ValueError(
                f"{item_id}: недопустимые границы диаграммы "
                + ", ".join(map(str, sorted(invalid)))
            )
        boundary_set = set(logical_boundaries)
        groups: list[list[int]] = []
        current: list[int] = []
        for step in steps:
            current.append(step)
            if step in boundary_set:
                groups.append(current)
                current = []
        if current:
            groups.append(current)
        if not 2 <= len(groups) <= max_parts:
            raise ValueError("Число смысловых частей диаграммы должно быть от 2 до 3")
    else:
        groups = _partition_steps(steps, node_steps, edges, max_nodes)
    if len(groups) < 2:
        return [mermaid]

    step_owner = {step: index for index, group in enumerate(groups) for step in group}
    node_owner = {node_id: index for node_id, step in node_steps.items() for index in [step_owner[step]]}
    part_count = len(groups)
    handoff_unit = "операция" if operation_path else ("этап" if max_parts > MAX_DIAGRAM_PARTS else "шаг")
    in_links: list[set[tuple[int, str]]] = [set() for _ in groups]
    for source, target, _ in edges:
        source_part = node_owner.get(source)
        target_part = node_owner.get(target)
        if source_part is not None and target_part is not None and source_part != target_part:
            in_links[target_part].add((source_part, target))

    outputs: list[str] = []
    for part_index, group in enumerate(groups):
        current_nodes = {
            node_id for node_id, owner in node_owner.items() if owner == part_index
        }
        local_edges: list[tuple[str, str, str]] = []
        continuation_nodes: dict[str, tuple[str, str]] = {}
        external_nodes: set[str] = set()
        for source, target, label in edges:
            source_part = node_owner.get(source)
            if source_part != part_index:
                continue
            target_part = node_owner.get(target)
            if target_part == part_index or target in {"END"}:
                local_edges.append((source, target, label))
                if target in nodes:
                    current_nodes.add(target)
                continue
            if target_part is None:
                # External/terminal nodes belong to the step that references them.
                external_nodes.add(target)
                local_edges.append((source, target, label))
                continue
            target_step = node_steps.get(target)
            direction = "NEXT" if target_part > part_index else "RETURN"
            stub_key = (direction, target_part, target_step)
            stub_id = next(
                (node_id for node_id, key in continuation_nodes.items() if key[1] == stub_key),
                f"{direction}_P{target_part + 1}_S{target_step}",
            )
            stub_label = (
                f"К части {target_part + 1}: {handoff_unit} {target_step}"
                if target_part > part_index
                else f"Назад к части {target_part + 1}: {handoff_unit} {target_step}"
            )
            continuation_nodes[stub_id] = (stub_label, stub_key)
            local_edges.append((source, stub_id, label))

        if part_index == 0 and "START" in nodes:
            current_nodes.add("START")
            first_edges = [edge for edge in edges if edge[0] == "START"]
            local_edges.extend(first_edges)
        elif "START" in nodes:
            current_nodes.add("START")

        incoming_nodes: dict[str, tuple[str, str]] = {}
        for source_part, target in sorted(in_links[part_index]):
            target_step = node_steps.get(target)
            input_id = f"IN_P{source_part + 1}_{target_step}_{len(incoming_nodes) + 1}"
            incoming_nodes[input_id] = (f"Из части {source_part + 1}: {handoff_unit} {target_step}", target)
        if incoming_nodes:
            local_edges.extend(("START", input_id, "") for input_id in incoming_nodes)
            local_edges.extend((input_id, target, "") for input_id, (_, target) in incoming_nodes.items())
        elif part_index > 0:
            first_step = group[0]
            first_nodes = [node_id for node_id, step in node_steps.items() if step == first_step]
            local_edges.extend(("START", node_id, "") for node_id in first_nodes)

        for source, target, _ in local_edges:
            if source in nodes:
                current_nodes.add(source)
            if target in nodes:
                current_nodes.add(target)
        current_nodes.update(external_nodes)
        current_nodes.update(continuation_nodes)
        current_nodes.update(incoming_nodes)

        step_range = f"{group[0]}–{group[-1]}" if group else "нет"
        range_label = "операции" if operation_path else "шаги"
        part_lines = [
            *headers,
            f"%% Часть {part_index + 1}/{part_count}; {range_label} {step_range}; горизонтальная компоновка.",
        ]
        for node_id in sorted(current_nodes):
            if node_id == "START":
                label = "Начало" if part_index == 0 else f"Вход в часть {part_index + 1}"
                part_lines.append(f'    START(("{label}"))')
            elif node_id in continuation_nodes:
                label, _ = continuation_nodes[node_id]
                part_lines.append(f'    {node_id}["{label}"]')
            elif node_id in incoming_nodes:
                label, _ = incoming_nodes[node_id]
                part_lines.append(f'    {node_id}["{label}"]')
            elif node_id in nodes:
                part_lines.append(f"    {nodes[node_id]}")
        if "START" in current_nodes:
            part_lines.append("    class START startEnd;")
        for node_id in sorted(current_nodes):
            if node_id in continuation_nodes:
                part_lines.append(f"    class {node_id} action;")
            elif node_id in incoming_nodes:
                part_lines.append(f"    class {node_id} action;")
            elif node_id != "START" and node_id in classes:
                part_lines.append(f"    class {node_id} {classes[node_id]};")
        seen_edges: set[tuple[str, str, str]] = set()
        for source, target, label in local_edges:
            edge = (source, target, label)
            if edge in seen_edges:
                continue
            seen_edges.add(edge)
            connector = f"-->|{label}|" if label else "-->"
            part_lines.append(f"    {source} {connector} {target}")
        outputs.append("\n".join(part_lines) + "\n")
    return outputs


def _linear_operation_path(
    nodes: dict[str, str],
    edges: list[tuple[str, str, str]],
) -> list[str] | None:
    """Возвращает узлы простой цепочки, если граф не содержит развилок."""
    if "START" not in nodes or "END" not in nodes:
        return None
    outgoing: dict[str, list[str]] = {}
    incoming: dict[str, list[str]] = {}
    for source, target, label in edges:
        if label:
            return None
        outgoing.setdefault(source, []).append(target)
        incoming.setdefault(target, []).append(source)
    if len(outgoing.get("START", [])) != 1 or len(incoming.get("END", [])) != 1:
        return None
    flow_nodes = set(nodes) - {"START", "END"}
    if any(len(outgoing.get(node_id, [])) != 1 for node_id in flow_nodes):
        return None
    if any(len(incoming.get(node_id, [])) != 1 for node_id in flow_nodes):
        return None
    path: list[str] = []
    current = outgoing["START"][0]
    while current != "END" and current not in path:
        if current not in flow_nodes:
            return None
        path.append(current)
        current = outgoing.get(current, [None])[0]
    if current != "END" or set(path) != flow_nodes:
        return None
    return path


def render_linear_snake_svg(mermaid: str, *, columns: int = 4, minimum_nodes: int = 11) -> str | None:
    """Переносит только доказанную линейную цепочку, не меняя её переходы."""
    if columns < 2:
        raise ValueError("В змейке нужно не менее двух столбцов")
    nodes: dict[str, str] = {}
    classes: dict[str, str] = {}
    edges: list[tuple[str, str, str]] = []
    for line in mermaid.splitlines():
        declaration = NODE_DECLARATION.match(line)
        if declaration:
            nodes[declaration.group('id')] = line.strip()
        edge = FLOW_EDGE.match(line)
        if edge:
            edges.append((edge.group('source'), edge.group('target'), edge.group('label') or ''))
        class_match = CLASS_LINE.match(line)
        if class_match:
            for node_id in class_match.group('nodes').replace(' ', '').split(','):
                classes[node_id] = class_match.group('kind')
    path = _linear_operation_path(nodes, edges)
    if (path is None or len(nodes) < minimum_nodes or 'decision' in classes.values()
            or len(edges) != len(nodes) - 1
            or any(source == 'END' or target == 'START' for source, target, _ in edges)):
        return None
    order = ['START', *path, 'END']
    labels: dict[str, list[str]] = {}
    for node in order:
        match = re.search(r'"([^"\n]*)"', nodes[node])
        if not match:
            return None
        text = html.unescape(re.sub(r'<br\s*/?>', ' ', match.group(1), flags=re.I))
        if '…' in text or '...' in text:
            return None
        labels[node] = textwrap.wrap(text, width=20, break_long_words=False, break_on_hyphens=False) or ['']
    if any(len(line) > 20 for lines in labels.values() for line in lines):
        return None
    cell_w, gap_x, gap_y = 256, 48, 52
    cell_h = max(86, 28 + 22 * max(map(len, labels.values())))
    rows = (len(order) + columns - 1) // columns
    width = 40 + columns * cell_w + (columns - 1) * gap_x
    height = 40 + rows * cell_h + (rows - 1) * gap_y
    coords: dict[str, tuple[int, int]] = {}
    for i, node in enumerate(order):
        row, offset = divmod(i, columns)
        col = offset if row % 2 == 0 else columns - 1 - offset
        coords[node] = (20 + col * (cell_w + gap_x), 20 + row * (cell_h + gap_y))
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
           '<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="#333"/></marker></defs>',
           '<rect width="100%" height="100%" fill="white"/>']
    for source, target in zip(order, order[1:]):
        x1, y1 = coords[source]
        x2, y2 = coords[target]
        if y1 == y2:
            start_x = x1 + cell_w if x2 > x1 else x1
            end_x = x2 if x2 > x1 else x2 + cell_w
            points = f'{start_x},{y1 + cell_h // 2} {end_x},{y2 + cell_h // 2}'
        else:
            points = f'{x1 + cell_w // 2},{y1 + cell_h} {x2 + cell_w // 2},{y2}'
        svg.append(f'<polyline data-source="{source}" data-target="{target}" points="{points}" fill="none" stroke="#333" stroke-width="2" marker-end="url(#arrow)"/>')
    colors = {'function': ('#dae8fc', '#6c8ebf'), 'variable': ('#d5e8d4', '#82b366'),
              'table': ('#e1d5e7', '#9673a6'), 'constant': ('#f8cecc', '#b85450'),
              'math': ('#f5f5f5', '#666666'), 'action': ('#ffffff', '#666666')}
    for node in order:
        x, y = coords[node]
        kind = classes.get(node, 'action')
        fill, stroke = colors.get(kind, ('#ffffff', '#666666'))
        svg.append(f'<g data-node="{node}">')
        if kind == 'startEnd':
            svg.append(f'<ellipse cx="{x + cell_w // 2}" cy="{y + cell_h // 2}" rx="{cell_w // 2}" ry="{cell_h // 2}" fill="#000" stroke="#000"/>')
        elif kind == 'variable':
            svg.append(f'<polygon points="{x + 15},{y} {x + cell_w},{y} {x + cell_w - 15},{y + cell_h} {x},{y + cell_h}" fill="{fill}" stroke="{stroke}"/>')
        elif kind == 'table':
            svg.append(f'<path d="M {x} {y + 10} C {x} {y - 3}, {x + cell_w} {y - 3}, {x + cell_w} {y + 10} L {x + cell_w} {y + cell_h - 10} C {x + cell_w} {y + cell_h + 3}, {x} {y + cell_h + 3}, {x} {y + cell_h - 10} Z" fill="{fill}" stroke="{stroke}"/>')
            svg.append(f'<path d="M {x} {y + 10} C {x} {y + 23}, {x + cell_w} {y + 23}, {x + cell_w} {y + 10}" fill="none" stroke="{stroke}"/>')
        elif kind == 'constant':
            svg.append(f'<polygon points="{x + 15},{y} {x + cell_w - 15},{y} {x + cell_w},{y + cell_h // 2} {x + cell_w - 15},{y + cell_h} {x + 15},{y + cell_h} {x},{y + cell_h // 2}" fill="{fill}" stroke="{stroke}"/>')
        else:
            radius = 14 if kind == 'function' else 0
            svg.append(f'<rect x="{x}" y="{y}" width="{cell_w}" height="{cell_h}" rx="{radius}" fill="{fill}" stroke="{stroke}"/>')
        text_color = '#fff' if kind == 'startEnd' else '#222'
        first_y = y + cell_h / 2 - (len(labels[node]) - 1) * 11 + 6
        for index, label in enumerate(labels[node]):
            svg.append(f'<text x="{x + cell_w // 2}" y="{first_y + index * 22:g}" text-anchor="middle" font-family="Arial,sans-serif" font-size="17" fill="{text_color}">{html.escape(label)}</text>')
        svg.append('</g>')
    svg.append('</svg>')
    return '\n'.join(svg) + '\n'


def _snake_graph(mermaid: str) -> tuple[dict[str, str], dict[str, str], list[tuple[str, str, str]]]:
    nodes: dict[str, str] = {}
    classes: dict[str, str] = {}
    edges: list[tuple[str, str, str]] = []
    for line in mermaid.splitlines():
        declaration = NODE_DECLARATION.match(line)
        if declaration:
            nodes[declaration.group('id')] = line.strip()
        edge = FLOW_EDGE.match(line)
        if edge:
            edges.append((edge.group('source'), edge.group('target'), edge.group('label') or ''))
        class_match = CLASS_LINE.match(line)
        if class_match:
            for node_id in class_match.group('nodes').replace(' ', '').split(','):
                classes[node_id] = class_match.group('kind')
    return nodes, classes, edges


def _snake_label(line: str) -> str | None:
    match = re.search(r'"([^"\n]*)"', line)
    if not match:
        return None
    value = html.unescape(re.sub(r'<br\s*/?>', ' ', match.group(1), flags=re.I))
    value = re.sub(r'\s+', ' ', value).strip()
    if not value:
        return None
    return value


def _snake_route(
    start: tuple[float, float],
    finish: tuple[float, float],
    obstacles: list[tuple[float, float, float, float]],
    width: int,
    height: int,
    used: set[tuple[int, int]],
    *,
    grid: int = 20,
    allow_overlap: bool = False,
) -> list[tuple[float, float]] | None:
    """Строит ортогональный путь по свободным ячейкам между фигурами."""
    def clear(points: list[tuple[float, float]]) -> bool:
        for (x1, y1), (x2, y2) in zip(points, points[1:]):
            for left, top, right, bottom in obstacles:
                if abs(y1 - y2) < 1:
                    if top < y1 < bottom and max(min(x1, x2), left) < min(max(x1, x2), right):
                        return False
                elif abs(x1 - x2) < 1:
                    if left < x1 < right and max(min(y1, y2), top) < min(max(y1, y2), bottom):
                        return False
        return True

    candidates = []
    for candidate in (
        [start, (finish[0], start[1]), finish],
        [start, (start[0], finish[1]), finish],
    ):
        if clear(candidate):
            compact = []
            for point in candidate:
                if compact and compact[-1] == point:
                    continue
                if len(compact) >= 2:
                    ax, ay = compact[-2]
                    bx, by = compact[-1]
                    cx, cy = point
                    if (abs(ax - bx) < 1 and abs(bx - cx) < 1) or (abs(ay - by) < 1 and abs(by - cy) < 1):
                        compact[-1] = point
                        continue
                compact.append(point)
            cells: set[tuple[int, int]] = set()
            for (x1, y1), (x2, y2) in zip(compact, compact[1:]):
                if abs(x1 - x2) < 1:
                    low, high = sorted((round(y1 / grid), round(y2 / grid)))
                    cells.update((round(x1 / grid), y) for y in range(low, high + 1))
                else:
                    low, high = sorted((round(x1 / grid), round(x2 / grid)))
                    cells.update((x, round(y1 / grid)) for x in range(low, high + 1))
            shared = len((cells - {(round(start[0] / grid), round(start[1] / grid)),
                                   (round(finish[0] / grid), round(finish[1] / grid))}) & used)
            candidates.append((shared, compact, cells))
    if candidates:
        shared, compact, cells = min(candidates, key=lambda value: value[0])
        if shared == 0:
            used.update(cells)
            return compact

    sx, sy = (round(value / grid) for value in start)
    tx, ty = (round(value / grid) for value in finish)
    # Ищем обход по всей странице: ограничение только окрестностью ребра
    # оставляло невозможные переходы длинных альтернативных ветвей.
    margin = max(width, height)
    min_x = max(0, math.floor((min(start[0], finish[0]) - margin) / grid))
    max_x = min(math.ceil(width / grid), math.ceil((max(start[0], finish[0]) + margin) / grid))
    min_y = max(0, math.floor((min(start[1], finish[1]) - margin) / grid))
    max_y = min(math.ceil(height / grid), math.ceil((max(start[1], finish[1]) + margin) / grid))
    blocked_cells: set[tuple[int, int]] = set()
    for left, top, right, bottom in obstacles:
        ix0 = max(min_x, math.ceil(left / grid))
        ix1 = min(max_x, math.floor(right / grid))
        iy0 = max(min_y, math.ceil(top / grid))
        iy1 = min(max_y, math.floor(bottom / grid))
        for ix in range(ix0, ix1 + 1):
            for iy in range(iy0, iy1 + 1):
                blocked_cells.add((ix, iy))

    source, target = (sx, sy), (tx, ty)
    blocked_cells.difference_update((source, target))
    endpoint_cells = {
        (x + dx, y + dy)
        for x, y in (source, target)
        for dx in range(-1, 2)
        for dy in range(-1, 2)
    }
    queue: list[tuple[float, int, int, int, int]] = []
    serial = 0
    heapq.heappush(queue, (abs(tx - sx) + abs(ty - sy), serial, sx, sy, -1))
    best: dict[tuple[int, int, int], float] = {(sx, sy, -1): 0.0}
    previous: dict[tuple[int, int, int], tuple[int, int, int]] = {}
    terminal: tuple[int, int, int] | None = None
    directions = ((1, 0), (0, 1), (-1, 0), (0, -1))
    while queue:
        _, _, x, y, last_direction = heapq.heappop(queue)
        state = (x, y, last_direction)
        cost = best.get(state)
        if cost is None:
            continue
        if (x, y) == target:
            terminal = state
            break
        for direction, (dx, dy) in enumerate(directions):
            nx, ny = x + dx, y + dy
            if not (min_x <= nx <= max_x and min_y <= ny <= max_y):
                continue
            point = (nx, ny)
            if point in blocked_cells:
                continue
            if point in used and point not in endpoint_cells and not allow_overlap:
                continue
            next_state = (nx, ny, direction)
            step_cost = 1.0 + (0.22 if last_direction not in (-1, direction) else 0.0)
            if point in used and allow_overlap:
                step_cost += 9.0
            candidate = cost + step_cost
            if candidate >= best.get(next_state, float('inf')):
                continue
            best[next_state] = candidate
            previous[next_state] = state
            serial += 1
            heuristic = abs(tx - nx) + abs(ty - ny)
            heapq.heappush(queue, (candidate + heuristic, serial, nx, ny, direction))
    if terminal is None:
        if not allow_overlap:
            return _snake_route(start, finish, obstacles, width, height, used,
                                grid=grid, allow_overlap=True)
        return None
    cells = []
    current = terminal
    while current != (sx, sy, -1):
        cells.append((current[0] * grid, current[1] * grid))
        current = previous[current]
    cells.reverse()
    cells = [start, *cells, finish]
    compact: list[tuple[float, float]] = []
    for point in cells:
        if len(compact) >= 2:
            ax, ay = compact[-2]
            bx, by = compact[-1]
            cx, cy = point
            if (abs(ax - bx) < 1 and abs(bx - cx) < 1) or (abs(ay - by) < 1 and abs(by - cy) < 1):
                compact[-1] = point
                continue
        compact.append(point)
    used.update((round(x / grid), round(y / grid)) for x, y in cells)
    return compact


def render_branched_snake_svg(mermaid: str, *, columns: int = 3, minimum_nodes: int = 11) -> str | None:
    """Компактно размещает ветвящийся граф рядами, сохраняя все исходные дуги."""
    nodes, classes, edges = _snake_graph(mermaid)
    if len(nodes) < minimum_nodes or not any(kind == 'decision' for kind in classes.values()):
        return None
    if columns < 2 or not nodes or any(source not in nodes or target not in nodes for source, target, _ in edges):
        return None

    labels: dict[str, list[str]] = {}
    kinds: dict[str, str] = {}
    for node_id, line in nodes.items():
        label = _snake_label(line)
        if label is None or '…' in label or '...' in label:
            return None
        kind = classes.get(node_id, 'action')
        kinds[node_id] = kind
        wrap_width = 17 if kind == 'decision' else 18
        labels[node_id] = textwrap.wrap(label, width=wrap_width, break_long_words=True,
                                        break_on_hyphens=True) or ['']

    def dimensions(node_id: str) -> tuple[int, int]:
        kind = kinds[node_id]
        lines = labels[node_id]
        w = 260 if kind == 'decision' else 224
        h = max(84, 34 + len(lines) * 19)
        if kind == 'decision':
            h = max(108, 40 + len(lines) * 20)
            w = max(w, min(340, max(map(len, lines)) * 9 + 84))
        return w, h

    step_keys: dict[str, float] = {}
    max_step = 0
    for node_id in nodes:
        if node_id == 'START':
            step_keys[node_id] = -1.0
        elif node_id == 'END':
            continue
        else:
            match = NODE_STEP.fullmatch(node_id)
            if match:
                step = int(match.group('step'))
                step_keys[node_id] = float(step)
                max_step = max(max_step, step)
    for node_id in nodes:
        if node_id in step_keys or node_id == 'END':
            continue
        incoming = [step_keys[source] for source, target, _ in edges
                    if target == node_id and source in step_keys and source != 'START']
        step_keys[node_id] = min(incoming) + 0.45 if incoming else max_step + 0.45
    step_keys['END'] = float(max_step + 1)

    groups: dict[float, list[str]] = {}
    for node_id in nodes:
        groups.setdefault(step_keys[node_id], []).append(node_id)
    group_keys = sorted(groups)
    group_nodes = [groups[key] for key in group_keys]
    tile_width = 360
    tile_gap = 26
    row_count = math.ceil(len(group_nodes) / columns)
    width = 44 + columns * tile_width + (columns - 1) * tile_gap
    row_heights = []
    node_sizes: dict[str, tuple[int, int]] = {node_id: dimensions(node_id) for node_id in nodes}
    for row in range(row_count):
        row_groups = group_nodes[row * columns:(row + 1) * columns]
        row_heights.append(max(sum(node_sizes[node][1] + 26 for node in group) + 8 for group in row_groups))
    row_tops = []
    y_cursor = 36
    for row_height in row_heights:
        row_tops.append(y_cursor)
        y_cursor += row_height + 108
    height = y_cursor - 72

    coords: dict[str, tuple[float, float, int, int]] = {}
    group_order = {node_id: index for index, group in enumerate(group_nodes) for node_id in group}
    for group_index, group in enumerate(group_nodes):
        row, offset = divmod(group_index, columns)
        col = offset if row % 2 == 0 else columns - 1 - offset
        x_left = 22 + col * (tile_width + tile_gap)
        total_h = sum(node_sizes[node][1] + 26 for node in group)
        y_cursor = row_tops[row] + max(0, (row_heights[row] - total_h) / 2) + 12
        for node_id in group:
            w, h = node_sizes[node_id]
            x = x_left + (tile_width - w) / 2
            coords[node_id] = (x, y_cursor, w, h)
            y_cursor += h + 26

    # Полосы вокруг всех фигур дают ортогональному поиску свободные коридоры.
    obstacle_by_node = {
        node_id: (x - 14, y - 14, x + w + 14, y + h + 14)
        for node_id, (x, y, w, h) in coords.items()
    }
    grid_used: set[tuple[int, int]] = set()
    routed_edges = []
    for source, target, label in edges:
        sx, sy, sw, sh = coords[source]
        tx, ty, tw, th = coords[target]
        sc = (sx + sw / 2, sy + sh / 2)
        tc = (tx + tw / 2, ty + th / 2)
        dx, dy = tc[0] - sc[0], tc[1] - sc[1]
        if abs(dy) > abs(dx):
            source_side = 'bottom' if dy > 0 else 'top'
            target_side = 'top' if dy > 0 else 'bottom'
        else:
            source_side = 'right' if dx > 0 else 'left'
            target_side = 'left' if dx > 0 else 'right'

        def port(box, side):
            x, y, w, h = box
            if side == 'right':
                return (x + w + 4, y + h / 2)
            if side == 'left':
                return (x - 4, y + h / 2)
            if side == 'bottom':
                return (x + w / 2, y + h + 4)
            return (x + w / 2, y - 4)

        start = port(coords[source], source_side)
        finish = port(coords[target], target_side)
        excluded = [rect for node_id, rect in obstacle_by_node.items()
                    if node_id not in {source, target}]
        route = _snake_route(start, finish, excluded, width, height, grid_used)
        if route is None:
            return None
        routed_edges.append((source, target, label, route))

    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
           '<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M 0 0 L 10 5 L 0 10 z" fill="#333"/></marker></defs>',
           '<rect width="100%" height="100%" fill="#fff"/>']
    for source, target, label, route in routed_edges:
        points = ' '.join(f'{x:g},{y:g}' for x, y in route)
        svg.append(f'<polyline data-source="{html.escape(source)}" data-target="{html.escape(target)}" data-label="{html.escape(label)}" points="{points}" fill="none" stroke="#333" stroke-width="2" marker-end="url(#arrow)"/>')
        if label:
            ax, ay = route[0]
            bx, by = route[1] if len(route) > 1 else route[0]
            length = math.hypot(bx - ax, by - ay)
            fraction = min(0.65, max(0.35, 34 / max(length, 1)))
            lx, ly = ax + (bx - ax) * fraction, ay + (by - ay) * fraction
            label_w = max(30, len(label) * 10 + 12)
            svg.append(f'<rect x="{lx - label_w / 2:g}" y="{ly - 13:g}" width="{label_w}" height="24" fill="#fff"/>')
            svg.append(f'<text x="{lx:g}" y="{ly + 5:g}" text-anchor="middle" font-family="Arial,sans-serif" font-size="16" fill="#222">{html.escape(label)}</text>')
    colors = {'function': ('#dae8fc', '#6c8ebf'), 'variable': ('#d5e8d4', '#82b366'),
              'table': ('#e1d5e7', '#9673a6'), 'constant': ('#f8cecc', '#b85450'),
              'math': ('#f5f5f5', '#666666'), 'action': ('#ffffff', '#666666')}
    for node_id, line in nodes.items():
        x, y, w, h = coords[node_id]
        kind = kinds[node_id]
        fill, stroke = colors.get(kind, ('#ffffff', '#666666'))
        svg.append(f'<g data-node="{html.escape(node_id)}" data-kind="{html.escape(kind)}">')
        if kind == 'startEnd':
            svg.append(f'<ellipse cx="{x + w / 2:g}" cy="{y + h / 2:g}" rx="{w / 2:g}" ry="{h / 2:g}" fill="#000" stroke="#000"/>')
        elif kind == 'decision':
            svg.append(f'<polygon points="{x + w / 2:g},{y:g} {x + w:g},{y + h / 2:g} {x + w / 2:g},{y + h:g} {x:g},{y + h / 2:g}" fill="#fff2cc" stroke="#d6b656"/>')
        elif kind == 'variable':
            svg.append(f'<polygon points="{x + 16:g},{y:g} {x + w:g},{y:g} {x + w - 16:g},{y + h:g} {x:g},{y + h:g}" fill="{fill}" stroke="{stroke}"/>')
        elif kind == 'table':
            svg.append(f'<path d="M {x:g} {y + 10:g} C {x:g} {y - 3:g}, {x + w:g} {y - 3:g}, {x + w:g} {y + 10:g} L {x + w:g} {y + h - 10:g} C {x + w:g} {y + h + 3:g}, {x:g} {y + h + 3:g}, {x:g} {y + h - 10:g} Z" fill="{fill}" stroke="{stroke}"/>')
            svg.append(f'<path d="M {x:g} {y + 10:g} C {x:g} {y + 23:g}, {x + w:g} {y + 23:g}, {x + w:g} {y + 10:g}" fill="none" stroke="{stroke}"/>')
        elif kind == 'constant':
            svg.append(f'<polygon points="{x + 15:g},{y:g} {x + w - 15:g},{y:g} {x + w:g},{y + h / 2:g} {x + w - 15:g},{y + h:g} {x + 15:g},{y + h:g} {x:g},{y + h / 2:g}" fill="{fill}" stroke="{stroke}"/>')
        else:
            radius = 14 if kind == 'function' else 0
            svg.append(f'<rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" stroke="{stroke}"/>')
        text_color = '#fff' if kind == 'startEnd' else '#222'
        first_y = y + h / 2 - (len(labels[node_id]) - 1) * 9.5 + 5
        for index, text_line in enumerate(labels[node_id]):
            svg.append(f'<text x="{x + w / 2:g}" y="{first_y + index * 19:g}" text-anchor="middle" font-family="Arial,sans-serif" font-size="14" fill="{text_color}">{html.escape(text_line)}</text>')
        svg.append('</g>')
    for match in re.finditer(r'^\s*%% OPENJ7_NOTE:\s*(.*?)\s*$', mermaid, re.M):
        note = html.escape(match.group(1))
        y = height - 18
        svg.append(f'<text x="22" y="{y}" font-family="Arial,sans-serif" font-size="13" fill="#444">{note}</text>')
        height += 28
    svg[0] = f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">'
    svg.append('</svg>')
    # Every source Mermaid edge must appear exactly once with the same endpoints and label.
    if [(source, target, label) for source, target, label, _ in routed_edges] != edges:
        raise ValueError('Snake layout changed edge order or labels')
    return '\n'.join(svg) + '\n'


def render_snake_svg(mermaid: str, *, minimum_nodes: int = 11) -> str | None:
    """Выбирает змейку для линейного или ветвящегося графа без правки CFG."""
    linear = render_linear_snake_svg(mermaid, minimum_nodes=minimum_nodes)
    if linear is not None:
        return linear
    return render_branched_snake_svg(mermaid, minimum_nodes=minimum_nodes)


def _write_gallery(out_dir: Path, items: list[SpecItem], diagrams: dict[str, list[str]]) -> None:
    lines = ["# Семантические блок-схемы", "", "Длинные линейные цепочки раскладываются змейкой; ветвящиеся схемы требуют отдельной проверки. Побочные эффекты перечислены под схемой.", ""]
    for item in items:
        lines.extend([f"## `{item.item_id}`", ""])
        files = diagrams.get(item.item_id, [])
        for part_index, filename in enumerate(files, start=1):
            if len(files) > 1:
                lines.append(f"### Часть {part_index}/{len(files)}")
                lines.append("")
            lines.extend([f"![Блок-схема {item.item_id}, часть {part_index}]({Path(filename).with_suffix('.png').name})", ""])
        effects = _extract_effects(item)
        if effects:
            lines.append("**Побочные эффекты**")
            lines.extend(f"- {effect}" for effect in effects)
            lines.append("")
        lines.append("Исходные Mermaid-схемы: " + ", ".join(f"[{Path(name).name}]({Path(name).name})" for name in files))
        lines.append("")
    (out_dir / "index.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")


def generate(
    spec_root: Path,
    out_dir: Path,
    item_ids: set[str] | None = None,
) -> list[Path]:
    aliases = _metadata_naming_aliases(spec_root)
    generated: list[Path] = []
    generated_items: list[SpecItem] = []
    diagram_files: dict[str, list[str]] = {}
    manifest_path = out_dir / "diagram-parts.json"
    if item_ids is not None and manifest_path.is_file():
        try:
            previous = json.loads(manifest_path.read_text(encoding="utf-8"))
            diagram_files.update(previous.get("items", {}))
        except (OSError, ValueError, AttributeError):
            pass
    for spec_file in sorted(spec_root.glob("*/SPEC.md")):
        if spec_file.parent.name == "unassigned":
            continue
        for item in read_items(spec_file):
            if item_ids is not None and item.item_id not in item_ids:
                continue
            rendered = render_mermaid(item, aliases, compact=True)
            # Нельзя смешивать старые части и новую цельную схему в одной сборке.
            stale_parts = list(out_dir.glob(f'{item.item_id}-part[0-9][0-9].mmd')) if out_dir.exists() else []
            if stale_parts:
                raise ValueError(f'{item.item_id}: найдены старые части; используйте новый каталог вывода')
            snake_svg = render_snake_svg(rendered)
            if snake_svg is None and (out_dir / f'{item.item_id}.svg').exists():
                raise ValueError(f'{item.item_id}: обнаружен устаревший SVG; используйте новый каталог вывода')
            parts = [rendered]
            filenames = [f"{item.item_id}.mmd"]
            out_dir.mkdir(parents=True, exist_ok=True)
            for filename, part in zip(filenames, parts):
                output = out_dir / filename
                output.write_text(part, encoding="utf-8", newline="\n")
                generated.append(output)
            if snake_svg is not None:
                (out_dir / f'{item.item_id}.svg').write_text(snake_svg, encoding='utf-8', newline='\n')
            diagram_files[item.item_id] = filenames
            generated_items.append(item)
    if item_ids is not None:
        missing = item_ids - {item.item_id for item in generated_items}
        if missing:
            raise ValueError("spec-item не найден: " + ", ".join(sorted(missing)))
    manifest_path.write_text(
        json.dumps({"version": 1, "items": diagram_files}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    if generated_items:
        _write_gallery(out_dir, generated_items, diagram_files)
    return generated


def main() -> int:
    root = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec-root", type=Path, default=root / "docs" / "spec")
    parser.add_argument("--out-dir", type=Path, default=root / "docs" / "spec" / "_generated" / "diagrams")
    parser.add_argument("--item-id", action="append", default=[])
    args = parser.parse_args()
    try:
        paths = generate(
            args.spec_root,
            args.out_dir,
            set(args.item_id) or None,
        )
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    print(f"OK: {len(paths)} диаграмм -> {args.out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
