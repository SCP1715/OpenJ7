#!/usr/bin/env python3
"""Нормализует только указанные алгоритмы партии 4.2, сохраняя ветвления."""

from __future__ import annotations

import argparse
import re
from pathlib import Path


ITEM_IDS = (
    "SPEC-reset-022", "SPEC-reset-023", "SPEC-reset-024", "SPEC-reset-031",
    "SPEC-reset-033", "SPEC-reset-035", "SPEC-reset-036", "SPEC-reset-037",
    "SPEC-reset-043", "SPEC-reset-045", "SPEC-reset-049", "SPEC-reset-050",
    "SPEC-reset-051", "SPEC-reset-054", "SPEC-reset-055", "SPEC-reset-056",
    "SPEC-reset-057", "SPEC-reset-059", "SPEC-reset-060", "SPEC-reset-061",
    "SPEC-reset-and-startup-102", "SPEC-reset-and-startup-103",
    "SPEC-reset-and-startup-104", "SPEC-reset-and-startup-105",
    "SPEC-reset-and-startup-106", "SPEC-reset-and-startup-107",
    "SPEC-reset-and-startup-119", "SPEC-reset-and-startup-120",
    "SPEC-reset-and-startup-121", "SPEC-reset-and-startup-122",
    "SPEC-reset-and-startup-123", "SPEC-reset-and-startup-124",
    "SPEC-reset-and-startup-125", "SPEC-reset-and-startup-126",
    "SPEC-reset-and-startup-127",
)

MNEMONICS = re.compile(
    r"\b(?:MOVC?|MOVX|CLR|SETB|JNZ|JZ|JNB|JB|DJNZ|LJMP|LCALL|RETI|RET|"
    r"RLC|RRC|CJNE|JC|JNC|NOP|POP|PUSH|INC|DEC|ADD|ADDC|SUBB|MUL|DIV)\b"
    r"|@DPTR|#0x",
    re.IGNORECASE,
)
BRANCH_MNEMONIC = re.compile(
    r"\b(?:JNZ|JZ|JNB|JB|DJNZ|JC|JNC|CJNE)\b", re.IGNORECASE
)


def normalize_algorithm(item_id: str, algorithm: str) -> str:
    """Replace instruction spellings with their documented behavior."""
    result = algorithm
    result = re.sub(
        r"\s*\(\s*(?:BIN\s+)?`(?:JNZ|JZ|JNB|JB|DJNZ|JC|JNC|CJNE)\b[^`]*`\s*\)",
        "",
        result,
        flags=re.IGNORECASE,
    )
    # Сначала переписываем только конкретные выражения, а не произвольные
    # подстроки: например, RET не должен срабатывать внутри слова retry.
    result = re.sub(r"(?i)Выполнить `RETI`:", "Вернуть управление прерванному коду:", result)
    result = re.sub(r"(?i)и выполнить `RETI`", "и вернуть управление прерванному коду", result)
    result = re.sub(r"(?i)через `RETI`", "при возврате из обработчика прерывания", result)
    result = re.sub(r"(?i)`RETI`", "возвратом из обработчика прерывания", result)
    result = re.sub(r"(?i)выполнить три `?NOP`?", "выдержать три такта без изменения данных", result)
    result = re.sub(r"(?i)выполнить `?NOP`?", "выдержать такт без изменения данных", result)
    result = re.sub(r"(?i)выполнить `RLC A`", "сдвинуть байтовое значение влево через флаг переноса", result)
    result = re.sub(r"(?i)выполнить второй `RLC A`", "повторить сдвиг байтового значения влево через флаг переноса", result)
    result = re.sub(r"(?i)выполнить `RRC A`", "сдвинуть байтовое значение вправо через флаг переноса", result)
    result = re.sub(r"(?i)выполнить второй `RRC A`", "повторить сдвиг байтового значения вправо через флаг переноса", result)
    result = re.sub(r"(?i)очистить CY, выполнить `RRC A`", "сбросить перенос и сдвинуть байтовое значение вправо", result)
    result = re.sub(r"(?i)операцией POP", "восстановлением сохранённого значения со стека", result)
    result = re.sub(r"(?i)командой SETB", "установкой бита", result)
    result = re.sub(r"(?i)(?:выполнить\s+)?`?MOVC\s+A,@A\+DPTR`?", "прочитать байт из таблицы CODE по адресу базы плюс индекс", result)
    result = re.sub(r"(?i)выполнить `INC DPL`", "увеличить младший байт указателя данных, сохранив старший байт", result)
    result = re.sub(r"(?i)multiply/add", "умножения и сложения", result)
    result = re.sub(r"(?i)signed-around-`?0x80`?", "со знаковой коррекцией относительно 0x80", result)
    result = re.sub(r"(?i)\bRETI\b", "возврат из обработчика прерывания", result)
    if item_id == "SPEC-reset-031":
        result = re.sub(
            r"участвует в отдельном со знаковой коррекцией относительно 0x80 умножения и сложения пути",
            "корректируется отдельным умножением и сложением со знаковой интерпретацией относительно 0x80",
            result,
            flags=re.I,
        )
        result = re.sub(r"(?i)атомарно в смысле одного байт-exchange", "в рамках одной атомарной замены байта", result)
        replacements = {
            r"\b24-bit\b": "24-битный",
            r"\bshared retry flag\b": "общий флаг повтора обмена",
            r"\bbyte multiply\b": "умножение байтового значения",
            r"\bbyte\b": "байт",
            r"\bpair\b": "пара",
            r"\boperand\b": "операнд",
            r"\bresult bytes\b": "байты результата",
            r"\bForeground speed consumer\b": "Обработчик скорости основного цикла",
            r"\bDSA pulse\b": "импульсов DSA",
            r"\bincremented counter\b": "увеличенный счётчик",
            r"\bcounter byte\b": "байт счётчика",
            r"\bVehicle-motion state\b": "Признак движения",
            r"\bupper threshold\b": "верхний порог",
            r"\blower threshold\b": "нижний порог",
            r"\bstate was clear\b": "признак был сброшен",
            r"\bstate was set\b": "признак был установлен",
            r"\bspeed/RPM index helper\b": "вспомогательная функция индекса скорости/оборотов",
            r"\bMDU operands\b": "операнды сопроцессора умножения/деления",
            r"\blow byte\b": "младший байт",
            r"\bhigh byte\b": "старший байт",
            r"\braw map result\b": "сырое значение карты",
            r"\bsource-to-BIN binding\b": "привязки исходника к BIN",
            r"\bDSA qualification\b": "квалификация DSA",
            r"\bscheduler bit\b": "бит планировщика",
            r"\bmarker\b": "признак",
            r"\bnibble\b": "тетрада",
            r"\bbyte step\b": "шаг в байтах",
            r"\blearned-page\b": "страница адаптации",
            r"\bwrap index\b": "циклический индекс",
            r"\bstate was clear\b": "признак был сброшен",
            r"\bstate was set\b": "признак был установлен",
            r"\bstate был clear\b": "признак был сброшен",
            r"\bstate был set\b": "признак был установлен",
            r"\bmovement bit\b": "признак движения",
            r"\balready set\b": "уже установлен",
            r"\bfirst bit\b": "первый признак",
            r"\bbyte-exchange\b": "атомарная замена байта",
            r"\bcounter байт\b": "байт счётчика",
            r"\bspeed байт\b": "байт скорости",
            r"\bnatural reset-started\b": "естественные прогоны от сброса",
            r"\bseeded boundary vectors\b": "граничные пробы с подготовленным состоянием",
            r"\bsource-visible\b": "видимый в исходном коде",
            r"\bNB/WB caller split\b": "разделение вызовов узкополосного и широкополосного режима",
            r"\baccumulator fold\b": "свёртка аккумулятора",
            r"\bcorrection paths\b": "пути коррекции",
            r"\bbyte counters\b": "байтовые счётчики",
            r"\bthreshold <\b": "порог <",
        }
        for pattern, replacement in replacements.items():
            result = re.sub(pattern, replacement, result, flags=re.I)
        result = re.sub(
            r"Побочные эффекты: updates only the IDATA/XDATA/SFR outputs named in this algorithm step and its contract; CODE tables are read-only\.",
            "Побочные эффекты: изменяются только перечисленные в шаге и контракте ячейки IDATA/XDATA/SFR; таблицы CODE не изменяются.",
            result,
            flags=re.I,
        )

    # Арифметические примитивы описываются по входу/выходу и условию
    # насыщения, а не через шаги работы регистра аккумулятора.
    if item_id == "SPEC-reset-and-startup-102":
        return (
            "1. Прочитать 16-битный вход `x` из выбранной пары и задать два прохода обработки. Побочные эффекты: пара временно используется для промежуточного значения и счётчика; внешняя память и таблицы не меняются.\n"
            "2. Сдвинуть младший байт влево, сохранив вытесненный старший бит во флаге переноса. Побочные эффекты: обновляются младший байт и флаг переноса.\n"
            "3. Передать перенос в старший байт при сдвиге влево. Побочные эффекты: обновляются старший байт и флаг переноса.\n"
            "4. BR-001: если из старшего байта вытеснен значащий бит, перейти к шагу 7; иначе продолжить с шага 5. Побочные эффекты: проверяется флаг переноса; память не меняется.\n"
            "5. Завершить проход и уменьшить счётчик оставшихся проходов. Побочные эффекты: обновляется только счётчик в выбранной паре.\n"
            "6. BR-002: если проход остался, вернуться к шагу 2; иначе перейти к шагу 8. Побочные эффекты: проверяется счётчик; прочие состояния не меняются.\n"
            "7. Записать `0xFFFF` как насыщенный результат и вернуть управление. Побочные эффекты: выходная пара становится `0xFFFF`; остальные области памяти не меняются.\n"
            "8. Вернуть вычисленное значение `4*x` и завершить вызов. Побочные эффекты: выходная пара заменяется точным результатом; округления нет."
        )
    if item_id == "SPEC-reset-and-startup-103":
        return (
            "1. Прочитать беззнаковое 16-битное значение `x` и проверить старшую тетраду старшего байта. Побочные эффекты: промежуточное значение формируется в выбранном банке; PSW и внешняя память не меняются.\n"
            "2. BR-001: если старшая тетрада не равна нулю (`x > 0x0FFF`), перейти к шагу 7; иначе продолжить с шага 3. Побочные эффекты: проверяется условие переполнения; данные памяти не меняются.\n"
            "3. Сформировать старший байт `y_hi = ((x_hi & 0x0F) << 4) | (x_lo >> 4)`. Побочные эффекты: вычисляется промежуточный старший байт.\n"
            "4. Записать сформированный старший байт результата. Побочные эффекты: обновляется старшая часть выходной пары.\n"
            "5. Сформировать младший байт `y_lo = (x_lo & 0x0F) << 4`. Побочные эффекты: вычисляется промежуточный младший байт.\n"
            "6. Записать младший байт и вернуть управление. Побочные эффекты: выходная пара равна `16*x`; PSW и внешняя память не меняются.\n"
            "7. Записать `0xFFFF` и вернуть управление. Побочные эффекты: выходная пара насыщается; точное значение за пределами 16 бит не сохраняется."
        )
    if item_id in {"SPEC-reset-and-startup-104", "SPEC-reset-and-startup-105"}:
        passes = "2" if item_id.endswith("104") else "3"
        return (
            f"1. Прочитать 16-битное беззнаковое значение `x` и установить число проходов, равное {passes}. "
            "Побочные эффекты: выбранная пара байтов используется для входа, результата и счётчика.\n"
            "2. Выполнить один логический сдвиг пары вправо: старший байт заполняется нулём, младшие биты переходят в старшую часть младшего байта, а вытесненный младший бит отражается во флаге переноса. "
            "Побочные эффекты: обновляются оба байта пары и флаг переноса.\n"
            "3. BR-001: если остался проход, повторить шаг 2; иначе перейти к шагу 4. "
            "Побочные эффекты: уменьшается счётчик проходов; при нуле цикл завершается.\n"
            f"4. Вернуть пару как `x >> {passes}` с нулевым заполнением. Побочные эффекты: результат заменяет вход; младшие отброшенные биты не округляются."
        )
    if item_id in {f"SPEC-reset-and-startup-{number}" for number in range(119, 128)}:
        return (
            "1. Снять двухбайтовый адрес возврата с вершины стека, восстановить PC и продолжить прерванный код. "
            "Побочные эффекты: читаются два байта IDATA, указатель стека уменьшается на два, завершается состояние обслуживания прерывания; "
            "прочие RAM, порты, таблицы и программно адресуемые SFR не изменяются."
        )

    # Ветвевые строки уже содержат смысловое условие и обе цели; удаляем из
    # них только дизассемблерную подпись операции.
    lines = []
    for line in result.splitlines(keepends=True):
        if re.search(r"\bBR-\d+\b", line):
            line = re.sub(r"\s*\(\s*BIN\s+`[^`]*`\s*\)", "", line, flags=re.I)
            line = re.sub(
                r"`(BR-\d+\s+@0x[0-9a-f]+)\s+(?:JNZ|JZ|JNB|JB|DJNZ|JC|JNC|CJNE)`",
                r"\1",
                line,
                flags=re.I,
            )
            line = re.sub(r"(?i)\bDJNZ\s+R[0-7]\b", "условный переход по счётчику", line)
            line = re.sub(
                r"(?i)(\bBR-\d+\s+@`?0x[0-9a-f]+`?\s+)`?(?:JNZ|JZ|JNB|JB|DJNZ|JC|JNC|CJNE)\b`?\s*:?,?",
                r"\1",
                line,
            )
            line = re.sub(
                r"(?i)`(?:JNZ|JZ|JNB|JB|DJNZ|JC|JNC|CJNE)\b[^`]*`",
                "условный переход",
                line,
            )
            line = BRANCH_MNEMONIC.sub("условный переход", line)
            line = re.sub(r"(?i)\bbit\s+bit\s+", "бит ", line)
            line = re.sub(r"(?i)\bbit\s+(0x[0-9a-f]+)\s+clear\b", r"бит \1 сброшен", line)
            line = re.sub(r"(?i)\bbit\s+(0x[0-9a-f]+)\s+set\b", r"бит \1 установлен", line)
            line = re.sub(r"(?i)\bCY\s*=\s*1\b", "флаг переноса установлен", line)
            line = re.sub(r"(?i)\bCY\s*=\s*0\b", "флаг переноса сброшен", line)
            line = re.sub(r"(?i)\bACC\s*!=\s*0\b", "промежуточное значение не равно нулю", line)
            line = re.sub(r"(?i)\bACC\s*=\s*0\b", "промежуточное значение равно нулю", line)
            line = re.sub(r"(?i)\bACC\s*!=\s*(\d+)\b", r"промежуточное значение не равно \1", line)
            line = re.sub(r"(?i)\bACC\s*=\s*(\d+)\b", r"промежуточное значение равно \1", line)
            line = re.sub(r"(?i)проверить (.+?) инструкцией условный переход по PC [`']?(0x[0-9a-f]+)[`']?", r"условие: \1; точка проверки `\2`", line)
            line = re.sub(r"(?i)operands\s+A,\s*(0x[0-9a-f]+)\s+differ", r"промежуточное значение не равно \1", line)
            line = re.sub(r"(?i)\bclear\b", "сброшен", line)
            line = re.sub(r"(?i)\bset\b", "установлен", line)
            line = re.sub(r"(?i)\bunsigned compare\b", "беззнаковое сравнение", line)
            line = re.sub(r"(?i)CY обновляется по unsigned compare; PC выбирает successor", "флаг переноса отражает беззнаковое сравнение; выбирается следующая ветвь", line)
            line = re.sub(r"(?i)\bPC selects successor\b", "выбирается следующая ветвь", line)
            line = re.sub(r"(?i)\bRAM/XDATA/SFR unchanged\b", "данные памяти и периферии не изменяются", line)
            line = re.sub(r"(?i)\breads bit/CY/ACC\b", "читается проверяемый флаг или промежуточное значение", line)
            line = re.sub(r"(?i)читаются bit/CY/ACC", "читается проверяемый флаг или промежуточное значение", line)
            line = re.sub(r"(?i)RAM/XDATA/SFR unchanged", "данные памяти и периферии не изменяются", line)
            line = re.sub(r"(?i)\bоперанды не меняются; CY обновляется по беззнаковому сравнению; PC выбирает successor\.", "операнды не изменяются; флаг переноса отражает беззнаковое сравнение, затем выбирается следующая ветвь.", line)
        lines.append(line)
    result = "".join(lines)
    result = re.sub(r"(?i)#(?=0x[0-9a-f])", "", result)
    result = re.sub(r"(?i)\bACC\s*!=\s*0\b", "промежуточное значение не равно нулю", result)
    result = re.sub(r"(?i)\bACC\s*=\s*0\b", "промежуточное значение равно нулю", result)
    result = re.sub(r"(?i)`RETI`", "возвратом из обработчика прерывания", result)

    return result


def process(path: Path, apply: bool) -> int:
    original_bytes = path.read_bytes()
    text = original_bytes.decode("utf-8")
    newline = "\r\n" if b"\r\n" in original_bytes else "\n"
    changed = text
    failures = 0
    for item_id in ITEM_IDS:
        header = re.compile(
            rf"(?m)^### `{re.escape(item_id)}`[^\r\n]*\r?\n"
        )
        match = header.search(changed)
        if not match:
            raise ValueError(f"Не найден spec-item {item_id}")
        next_heading = re.search(r"(?m)^### ", changed[match.end():])
        end = match.end() + next_heading.start() if next_heading else len(changed)
        item = changed[match.start():end]
        begin_marker = "<!-- SEMANTIC:algorithm:BEGIN -->"
        end_marker = "<!-- SEMANTIC:algorithm:END -->"
        begin = item.find(begin_marker)
        finish = item.find(end_marker, begin + len(begin_marker))
        if begin < 0 or finish < 0:
            raise ValueError(f"{item_id}: нет границ algorithm")
        algo_begin = begin + len(begin_marker)
        old_algo = item[algo_begin:finish]
        new_algo = normalize_algorithm(item_id, old_algo)
        leftover = sorted(set(MNEMONICS.findall(new_algo)), key=str.lower)
        if leftover:
            failures += 1
            print(f"LEFTOVER {item_id}: {', '.join(leftover)}")
        else:
            print(f"OK {item_id}")
        item = item[:algo_begin] + new_algo + item[finish:]
        changed = changed[:match.start()] + item + changed[end:]

    if apply:
        path.write_bytes(changed.encode("utf-8"))
    elif changed == text:
        print("No changes would be made")
    if changed.count("\r\n") and newline == "\n":
        raise ValueError("Unexpected mixed newline transformation")
    return failures


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", type=Path, default=Path("docs/spec/reset-and-startup/SPEC.md"))
    parser.add_argument("--apply", action="store_true", help="write the normalized algorithms")
    args = parser.parse_args()
    return 1 if process(args.spec, args.apply) else 0


if __name__ == "__main__":
    raise SystemExit(main())
