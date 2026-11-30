#!/usr/bin/env python3
"""Пишет компактные логические схемы партии 4.2 по контрактам SPEC."""

from __future__ import annotations

import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs/chm/functional/semantic-batch-0042"


STYLE = [
    "flowchart LR",
    "    %% Вход слева, выход справа; подробные ветви остаются в SPEC.",
    "    classDef startEnd fill:#000000,color:#ffffff,stroke:#000000,stroke-width:1px;",
    "    classDef decision fill:#fff2cc,color:#222222,stroke:#d6b656,stroke-width:1px;",
    "    classDef function fill:#dae8fc,color:#1f1f1f,stroke:#6c8ebf,stroke-width:1px;",
    "    classDef variable fill:#d5e8d4,color:#1f1f1f,stroke:#82b366,stroke-width:1px;",
    "    classDef table fill:#e1d5e7,color:#1f1f1f,stroke:#9673a6,stroke-width:1px;",
    "    classDef constant fill:#f8cecc,color:#1f1f1f,stroke:#b85450,stroke-width:1px;",
    "    classDef math fill:#f5f5f5,color:#1f1f1f,stroke:#666666,stroke-width:1px;",
    "    classDef action fill:#ffffff,color:#1f1f1f,stroke:#666666,stroke-width:1px;",
]


def n(node_id: str, label: str, kind: str) -> tuple[str, str, str]:
    return node_id, label, kind


def e(source: str, target: str, label: str = "") -> tuple[str, str, str]:
    return source, target, label


GRAPHS: dict[str, tuple[list[tuple[str, str, str]], list[tuple[str, str, str]]]] = {
    "SPEC-reset-022": (
        [n("S", "Вход в участок выборки", "startEnd"), n("G", "Режим и калибровка\nразрешают выборку?", "decision"),
         n("Q", "Запрошено обновление\nизмерения?", "decision"), n("C", "Выбрать ADC-канал\nпо конфигурации", "function"),
         n("A", "Считать выбранный\nаналоговый канал", "function"), n("W", "Сохранить результат\nв буфере измерения", "variable"),
         n("H", "Рассчитать диагностические\nпороги", "function"), n("R", "Нужен повторный\nрасчёт порогов?", "decision"),
         n("X", "Пропустить текущий\nсрез алгоритма", "action"), n("F", "Выход", "startEnd")],
        [e("S", "G"), e("G", "Q", "Да"), e("G", "X", "Нет"), e("Q", "C", "Да"), e("Q", "H", "Нет"),
         e("C", "A"), e("A", "W"), e("W", "H"), e("H", "R"), e("R", "H", "Да"), e("R", "X", "Нет"), e("X", "F")],
    ),
    "SPEC-reset-023": (
        [n("S", "Вход", "startEnd"), n("I", "Обновить циклический\nселектор ветви", "variable"),
         n("G", "Выбрана дроссельная\nкарта A?", "decision"), n("T1", "Карта CODE\n0x852F", "table"),
         n("T0", "Карта CODE\n0x736D", "table"), n("L", "Выполнить поверхностный\nпоиск по координатам", "function"),
         n("M", "Ограничить результат\nотносительно опорного значения", "function"),
         n("D", "Куда публиковать\nрезультат?", "decision"), n("V1", "Записать буфер FAA3", "variable"),
         n("V0", "Записать буфер FAA4", "variable"), n("G2", "Калибровка задаёт\nновую координату?", "decision"),
         n("K", "Заменить координату\nзначением XDATA[F88D]", "variable"), n("KEEP", "Сохранить прежнюю\nкоординату", "variable"),
         n("F", "Выход", "startEnd")],
        [e("S", "I"), e("I", "G"), e("G", "T1", "Да"), e("G", "T0", "Нет"), e("T1", "L"), e("T0", "L"),
         e("L", "M"), e("M", "D"), e("D", "V1", "Ветвь A"), e("D", "V0", "Ветвь B"),
         e("V1", "G2"), e("V0", "G2"), e("G2", "K", "Да"), e("G2", "KEEP", "Нет"), e("K", "F"), e("KEEP", "F")],
    ),
    "SPEC-reset-024": (
        [n("S", "Вход", "startEnd"), n("M", "Прочитать режим\nвыбора источника", "variable"),
         n("G", "Режим совпал\nс ожидаемым?", "decision"), n("X", "Прочитать RAM-карту\nпо индексу режима", "table"),
         n("C", "Выбрать CODE-карту\nпо режиму", "table"), n("L", "Выполнить типизированный\nтабличный поиск", "function"),
         n("W", "Передать найденное\nзначение потребителю", "variable"), n("F", "Выход", "startEnd")],
        [e("S", "M"), e("M", "G"), e("G", "X", "Да"), e("G", "C", "Нет"), e("X", "L"), e("C", "L"), e("L", "W"), e("W", "F")],
    ),
    "SPEC-reset-031": (
        [n("S", "Вход", "startEnd"), n("O", "Собрать расходный\nоперанд и коррекцию", "math"),
         n("R", "MDU запросил\nповтор операции?", "decision"), n("V", "Обновить счётчики\nскорости", "variable"),
         n("Z", "Скорость равна нулю?", "decision"), n("SAT", "Установить\nнасыщенный результат", "constant"),
         n("P", "Вычислить произведение\nи ограничить разрядность", "math"), n("T", "Применить пороги\nи карту скорости", "table"),
         n("D", "Условия квалификации\nDSA выполнены?", "decision"), n("Q", "Обновить признак\nквалификации", "variable"),
         n("A", "Обучение разрешено?", "decision"), n("U", "Ограничить и обновить\nячейку адаптации", "function"),
         n("F", "Выход", "startEnd")],
        [e("S", "O"), e("O", "R"), e("R", "O", "Да"), e("R", "V", "Нет"), e("V", "Z"), e("Z", "SAT", "Да"),
         e("Z", "P", "Нет"), e("SAT", "T"), e("P", "T"), e("T", "D"), e("D", "Q", "Да"), e("D", "A", "Нет"),
         e("Q", "A"), e("A", "U", "Да"), e("A", "F", "Нет"), e("U", "F")],
    ),
    "SPEC-reset-033": (
        [n("S", "Вход", "startEnd"), n("I", "Обнулить счётчик\nи поставить индекс 0", "variable"),
         n("R", "Прочитать статус\nи оставить старшую тетраду", "variable"), n("G", "Статус активен?", "decision"),
         n("T", "Прочитать пару кодов\nиз таблицы CODE", "table"), n("A", "Добавить запись\nв выходной список", "variable"),
         n("N", "Перейти к следующему\nстатусу", "action"), n("L", "Обработаны все\n64 статуса?", "decision"),
         n("Z", "Записать нулевой\nтерминатор", "variable"), n("F", "Вернуть список\nи число записей", "startEnd")],
        [e("S", "I"), e("I", "R"), e("R", "G"), e("G", "T", "Да"), e("G", "N", "Нет"), e("T", "A"), e("A", "N"),
         e("N", "L"), e("L", "R", "Нет"), e("L", "Z", "Да"), e("Z", "F")],
    ),
    "SPEC-reset-035": (
        [n("S", "Вход по запросу\nпрерывания", "startEnd"), n("I", "Увеличить байтовый\nсчётчик по модулю 256", "math"),
         n("R", "Вернуть управление\nпрерванному коду", "action"), n("F", "Выход", "startEnd")],
        [e("S", "I"), e("I", "R"), e("R", "F")],
    ),
    "SPEC-reset-036": (
        [n("S", "Вход compare-прерывания", "startEnd"), n("P", "Сохранить контекст\nи прочитать фазу", "variable"),
         n("G0", "Фаза равна 0?", "decision"), n("A0", "Перепланировать compare\nот базы F8A2", "math"),
         n("O0", "Включить P5.1,\nвыключить P5.2", "variable"), n("G2", "Фаза равна 2?", "decision"),
         n("A2", "Перепланировать compare\nот базы F8A4", "math"), n("O2", "Включить P5.2,\nвыключить P5.1", "variable"),
         n("AX", "Сдвинуть compare на 0x28\nи выключить оба выхода", "math"),
         n("C", "Перейти к следующей фазе\nпо модулю 4", "math"), n("R", "Восстановить контекст\nи вернуться из IRQ", "action"), n("F", "Выход", "startEnd")],
        [e("S", "P"), e("P", "G0"), e("G0", "A0", "Да"), e("G0", "G2", "Нет"), e("A0", "O0"), e("O0", "C"),
         e("G2", "A2", "Да"), e("G2", "AX", "Нет"), e("A2", "O2"), e("O2", "C"), e("AX", "C"), e("C", "R"), e("R", "F")],
    ),
    "SPEC-reset-037": (
        [n("S", "Вход compare-match", "startEnd"), n("P", "Сохранить контекст\nи снять флаги ожидания", "variable"),
         n("C4", "Канал CM4 ожидает\nсобытие и P4.4 выключен?", "decision"), n("A4", "Перепланировать CM4\nи активировать P4.4", "function"),
         n("C5", "Канал CM5 ожидает\nсобытие и P4.5 выключен?", "decision"), n("A5", "Перепланировать CM5\nи активировать P4.5", "function"),
         n("C6", "Канал CM6 ожидает\nсобытие и P4.6 выключен?", "decision"), n("A6", "Перепланировать CM6\nи активировать P4.6", "function"),
         n("C7", "Канал CM7 ожидает\nсобытие и P4.7 выключен?", "decision"), n("A7", "Перепланировать CM7\nи активировать P4.7", "function"),
         n("R", "Очистить флаги\nи восстановить контекст", "action"), n("F", "Выход из IRQ", "startEnd")],
        [e("S", "P"), e("P", "C4"), e("C4", "A4", "Да"), e("C4", "C5", "Нет"), e("A4", "C5"),
         e("C5", "A5", "Да"), e("C5", "C6", "Нет"), e("A5", "C6"), e("C6", "A6", "Да"),
         e("C6", "C7", "Нет"), e("A6", "C7"), e("C7", "A7", "Да"), e("C7", "R", "Нет"),
         e("A7", "R"), e("R", "F")],
    ),
    "SPEC-reset-043": (
        [n("S", "Вход capture-прерывания", "startEnd"), n("I", "Определить индекс\nсобытия и фазовую точку", "variable"),
         n("M", "Вычислить дату compare\nиз метки времени и коэффициента", "math"),
         n("W", "Подготовить завершающую\nпару compare-событий", "variable"),
         n("R", "Восстановить контекст\nи вернуть управление", "action"), n("F", "Выход", "startEnd")],
        [e("S", "I"), e("I", "M"), e("M", "W"), e("W", "R"), e("R", "F")],
    ),
    "SPEC-reset-045": (
        [n("S", "Вход", "startEnd"), n("Z", "Обнулить четыре\nрабочие ячейки XDATA", "variable"),
         n("C", "Очистить флаг\nсостояния", "variable"), n("F", "Возврат", "startEnd")],
        [e("S", "Z"), e("Z", "C"), e("C", "F")],
    ),
    "SPEC-reset-049": (
        [n("S", "Вход: 16-битовое\nбеззнаковое значение", "startEnd"), n("M", "Сдвинуть пару вправо\nна один разряд с нулём", "math"),
         n("C", "Перенести вытесненный\nбит во флаг переноса", "variable"), n("F", "Вернуть пару\nи флаг переноса", "startEnd")],
        [e("S", "M"), e("M", "C"), e("C", "F")],
    ),
    "SPEC-reset-050": (
        [n("S", "Вход", "startEnd"), n("C", "Очистить связанные\nфлаги и состояние", "variable"),
         n("T", "Прочитать CODE[0x87E4 + i]", "table"), n("W", "Скопировать байт\nв два рабочих состояния", "variable"), n("F", "Возврат", "startEnd")],
        [e("S", "C"), e("C", "T"), e("T", "W"), e("W", "F")],
    ),
    "SPEC-reset-051": (
        [n("S", "Вход: байт и XDATA-слово", "startEnd"), n("L", "Сложить входной байт\nс младшей ячейкой", "math"),
         n("W0", "Записать младший\nбайт результата", "variable"), n("C", "Есть перенос\nв старший байт?", "decision"),
         n("H", "Сложить перенос\nсо старшей ячейкой", "math"), n("W1", "Записать старший\nбайт результата", "variable"), n("F", "Возврат", "startEnd")],
        [e("S", "L"), e("L", "W0"), e("W0", "C"), e("C", "H", "Да"), e("C", "W1", "Нет"), e("H", "W1"), e("W1", "F")],
    ),
    "SPEC-reset-054": (
        [n("S", "Вход", "startEnd"), n("Z", "Сбросить счётчики\nочереди ответа", "variable"),
         n("P", "Направить DPTR7\nна буфер F600", "variable"), n("R", "Восстановить выбранный\nбанк указателя", "variable"), n("F", "Возврат", "startEnd")],
        [e("S", "Z"), e("Z", "P"), e("P", "R"), e("R", "F")],
    ),
    "SPEC-reset-055": (
        [n("S", "Вход", "startEnd"), n("U", "Настроить скорость\nи режим UART0", "variable"),
         n("B", "Сбросить состояния\nRX/TX и буферов", "function"), n("G", "Разрешить приём\nи UART-прерывание", "variable"), n("F", "Возврат", "startEnd")],
        [e("S", "U"), e("U", "B"), e("B", "G"), e("G", "F")],
    ),
    "SPEC-reset-056": (
        [n("S", "Вход UART0 IRQ", "startEnd"), n("R", "Есть принятый\nбайт?", "decision"),
         n("H", "HSP-режим\nактивен?", "decision"), n("HSP", "Проверить синхронизацию\nи длину HSP-кадра", "function"),
         n("RX", "Принять обычный\nRX-байт и обновить буфер", "variable"), n("TX", "Передача ожидает\nследующий байт?", "decision"),
         n("SEND", "Передать следующий\nбайт ответа", "variable"), n("DONE", "Отметить передачу\nзавершённой", "variable"),
         n("E", "Восстановить контекст\nи вернуть управление", "action"), n("F", "Выход из IRQ", "startEnd")],
        [e("S", "R"), e("R", "H", "Да"), e("R", "TX", "Нет"), e("H", "HSP", "Да"), e("H", "RX", "Нет"),
         e("HSP", "E"), e("RX", "E"), e("TX", "SEND", "Да"), e("TX", "DONE", "Нет"), e("SEND", "E"), e("DONE", "E"), e("E", "F")],
    ),
    "SPEC-reset-057": (
        [n("S", "Вход EX0 IRQ", "startEnd"), n("Q", "Есть внутренний\nзапрос обработки?", "decision"),
         n("C", "Погасить запрос\nи выбрать тракт датчика", "variable"), n("G", "HIP9011 включён\nв конфигурации?", "decision"),
         n("H", "Прочитать и обновить\nфильтр HIP9011", "function"), n("A", "Обработать\nальтернативный тракт", "function"),
         n("K", "Обновить состояние\nдетонации цилиндра", "variable"), n("E", "Восстановить контекст\nи вернуть управление", "action"),
         n("X", "Продолжить внешний\nучасток EX0", "action"), n("F", "Граница описанного\nфрагмента", "startEnd")],
        [e("S", "Q"), e("Q", "C", "Да"), e("Q", "X", "Нет"), e("C", "G"), e("G", "H", "Да"), e("G", "A", "Нет"),
         e("H", "K"), e("A", "K"), e("K", "E"), e("E", "F"), e("X", "F")],
    ),
    "SPEC-reset-059": (
        [n("S", "Вход расчёта наполнения", "startEnd"), n("G", "Источник — дроссельная\nкарта?", "decision"),
         n("T", "Преобразовать индекс\nи прочитать таблицу\nCODE[0x75EF]", "table"),
         n("P", "Взять индекс давления\nи прочитать CODE[0x99A7]", "table"),
         n("D", "Сравнить с прошлым\nзначением и проверить\nзону нечувствительности", "decision"),
         n("C", "Ограничить или\nэкстраполировать результат", "math"),
         n("K", "Применить динамические\nпоправки", "function"), n("W", "Опубликовать новое\nнаполнение", "variable"), n("F", "Выход", "startEnd")],
        [e("S", "G"), e("G", "T", "Да"), e("G", "P", "Нет"), e("T", "D"), e("P", "D"),
         e("D", "W", "В пределах зоны"), e("D", "C", "За пределами"), e("C", "K"), e("K", "W"), e("W", "F")],
    ),
    "SPEC-reset-060": (
        [n("S", "Вход расчёта режимных\nограничений", "startEnd"), n("C", "Условия запрета впрыска\nпо оборотам/давлению?", "decision"),
         n("Z", "Обнулить длительности\nвпрыска и установить\nфлаг блокировки", "variable"),
         n("L", "Режим Launch активен?", "decision"), n("A", "Установить Launch\nпоправку угла", "math"),
         n("N", "Установить нулевую\nпоправку угла", "constant"), n("M", "Обновить связанные\nрежимные состояния", "variable"), n("F", "Выход", "startEnd")],
        [e("S", "C"), e("C", "Z", "Да"), e("C", "L", "Нет"), e("Z", "L"), e("L", "A", "Да"), e("L", "N", "Нет"),
         e("A", "M"), e("N", "M"), e("M", "F")],
    ),
    "SPEC-reset-061": (
        [n("S", "Вход compare/расход\nобработчика", "startEnd"), n("T", "Моментный режим РХХ\nактивен?", "decision"),
         n("A", "Накопить скорректированное\nзначение расхода", "math"), n("W", "Вычесть калибровочный\nвес", "math"),
         n("G", "Остаток достаточен\nдля compare-события?", "decision"), n("E", "Подготовить compare\nи разрешить выход", "variable"),
         n("K", "Установить флаг\nследующего прохода", "variable"), n("R", "Восстановить контекст\nи вернуть управление", "action"), n("F", "Выход", "startEnd")],
        [e("S", "T"), e("T", "R", "Да"), e("T", "A", "Нет"), e("A", "W"), e("W", "G"), e("G", "E", "Да"),
         e("G", "K", "Нет"), e("E", "K"), e("K", "R"), e("R", "F")],
    ),
    "SPEC-reset-and-startup-102": (
        [n("S", "Вход: uint16 x", "startEnd"), n("M", "Выполнить два\nсдвига влево", "math"),
         n("G", "Переполнение\n16-битного результата?", "decision"), n("L", "Остался проход?", "decision"),
         n("N", "Вернуть 0xFFFF", "constant"), n("R", "Вернуть точное\nзначение 4*x", "variable"), n("F", "Выход", "startEnd")],
        [e("S", "M"), e("M", "G"), e("G", "N", "Да"), e("G", "L", "Нет"), e("L", "M", "Да"), e("L", "R", "Нет"), e("N", "F"), e("R", "F")],
    ),
    "SPEC-reset-and-startup-103": (
        [n("S", "Вход: uint16 x", "startEnd"), n("G", "x больше 0x0FFF?", "decision"),
         n("M", "Вычислить y = x << 4", "math"), n("N", "Вернуть 0xFFFF", "constant"), n("R", "Вернуть y", "variable"), n("F", "Выход", "startEnd")],
        [e("S", "G"), e("G", "N", "Да"), e("G", "M", "Нет"), e("M", "R"), e("N", "F"), e("R", "F")],
    ),
    "SPEC-reset-and-startup-104": (
        [n("S", "Вход: uint16 x", "startEnd"), n("M", "Логически сдвинуть\nпару вправо", "math"),
         n("G", "Остался проход?", "decision"), n("R", "Вернуть x >> 2", "variable"), n("F", "Выход", "startEnd")],
        [e("S", "M"), e("M", "G"), e("G", "M", "Да"), e("G", "R", "Нет"), e("R", "F")],
    ),
    "SPEC-reset-and-startup-105": (
        [n("S", "Вход: uint16 x", "startEnd"), n("M", "Логически сдвинуть\nпару вправо", "math"),
         n("G", "Остался проход?", "decision"), n("R", "Вернуть x >> 3", "variable"), n("F", "Выход", "startEnd")],
        [e("S", "M"), e("M", "G"), e("G", "M", "Да"), e("G", "R", "Нет"), e("R", "F")],
    ),
    "SPEC-reset-and-startup-106": (
        [n("S", "Вход: signed int8 x", "startEnd"), n("G", "x отрицателен?", "decision"),
         n("P", "Заполнить старший байт\nединицами", "constant"), n("Z", "Заполнить старший байт\nнулями", "constant"),
         n("R", "Вернуть знаково\nрасширенную пару", "variable"), n("F", "Выход", "startEnd")],
        [e("S", "G"), e("G", "P", "Да"), e("G", "Z", "Нет"), e("P", "R"), e("Z", "R"), e("R", "F")],
    ),
    "SPEC-reset-and-startup-107": (
        [n("S", "Вход: signed int8 x", "startEnd"), n("G", "x отрицателен?", "decision"),
         n("N", "Инвертировать и\nприбавить единицу", "math"), n("K", "x равен 0x80?", "decision"),
         n("P", "Оставить битовый\nшаблон 0x80", "variable"), n("R", "Вернуть модуль\nв 8-битовом формате", "variable"), n("F", "Выход", "startEnd")],
        [e("S", "G"), e("G", "R", "Нет"), e("G", "N", "Да"), e("N", "K"), e("K", "P", "Да"), e("K", "R", "Нет"), e("P", "F"), e("R", "F")],
    ),
}


def render(item_id: str, nodes: list[tuple[str, str, str]], edges: list[tuple[str, str, str]]) -> str:
    lines = [f"%% {item_id}", *STYLE]
    for node_id, label, kind in nodes:
        label = label.replace("\n", "<br/>")
        if kind == "startEnd":
            lines.append(f'    {node_id}(("{label}"))')
        elif kind == "decision":
            lines.append(f'    {node_id}{{"{label}"}}')
        elif kind == "function":
            lines.append(f'    {node_id}(["{label}"])')
        elif kind == "variable":
            lines.append(f'    {node_id}[/"{label}"/]')
        elif kind == "table":
            lines.append(f'    {node_id}[("{label}")]')
        elif kind == "constant":
            lines.append(f'    {node_id}{{{{"{label}"}}}}')
        else:
            lines.append(f'    {node_id}["{label}"]')
    for source, target, label in edges:
        lines.append(f"    {source} -->|{label}| {target}" if label else f"    {source} --> {target}")
    for node_id, _label, kind in nodes:
        lines.append(f"    class {node_id} {kind};")
    return "\n".join(lines) + "\n"


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    for item_id, (nodes, edges) in GRAPHS.items():
        (OUT / f"{item_id}.mmd").write_text(render(item_id, nodes, edges), encoding="utf-8", newline="\n")
    for suffix in range(119, 128):
        item_id = f"SPEC-reset-and-startup-{suffix}"
        graph = (
            [n("S", "Вход по вектору прерывания", "startEnd"), n("R", "Снять адрес возврата\nсо стека и продолжить\nпрерванный код", "action"), n("F", "Выход", "startEnd")],
            [e("S", "R"), e("R", "F")],
        )
        (OUT / f"{item_id}.mmd").write_text(render(item_id, *graph), encoding="utf-8", newline="\n")
    spec = (ROOT / "docs/spec/reset-and-startup/SPEC.md").read_text(encoding="utf-8")
    item_ids = [*GRAPHS, *(f"SPEC-reset-and-startup-{suffix}" for suffix in range(119, 128))]
    index = [
        "# Семантические схемы — партия 4.2",
        "",
        "Для функций с большим числом ветвей схема показывает крупные этапы и ключевые решения; полный перечень BR-NNN, точные условия и побочные эффекты остаются в алгоритме контракта.",
        "",
    ]
    for item_id in item_ids:
        match = re.search(r"(?m)^### `" + re.escape(item_id) + r"`[^\r\n]*", spec)
        title = match.group(0).split(" — ", 1)[-1].replace("`", "").strip() if match else item_id
        index.extend(
            [
                f"## `{item_id}` — {title}",
                "",
                f"[Контракт и подробные ветви — {item_id}](../../../spec/reset-and-startup/SPEC.md)",
                "",
                f"![Семантическая схема {item_id}]({item_id}.svg)",
                "",
                f"[Исходник Mermaid]({item_id}.mmd)",
                "",
            ]
        )
    (OUT / "index.md").write_text("\n".join(index), encoding="utf-8", newline="\n")
    print(f"OK: {len(item_ids)} decomposed Mermaid diagrams -> {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
