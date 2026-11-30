#!/usr/bin/env python3
"""Строит отдельные горизонтальные фрагменты B334 и B304 по исходнику J7ESA."""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / 'docs/chm/manual-act001-mmd'

# Последовательность source/j7es.asm:13901–13940; вызовы показаны раздельно.
STAGES = {
    'stop': {
        'ru': [
            ['Запретить<br/>прерывание<br/>EX6', 'Сбросить<br/>флаг<br/>RAM_26.1'],
            ['Очистить<br/>обе тетрады<br/>CMEN', 'Записать P4<br/>OR 0xFF<br/>в P4'],
            ['Обнулить<br/>ячейку<br/>RAM_7C'],
        ],
        'en': [
            ['Disable<br/>interrupt<br/>EX6', 'Clear<br/>flag<br/>RAM_26.1'],
            ['Clear<br/>both nibbles<br/>of CMEN', 'Write P4<br/>OR 0xFF<br/>to P4'],
            ['Clear<br/>the byte<br/>RAM_7C'],
        ],
    },
    'rearm': {
        'ru': [
            ['Сбросить<br/>флаг<br/>RAM_29.6', 'Сбросить<br/>флаг<br/>RAM_29.5', 'Установить<br/>флаг<br/>RAM_2C.2'],
            ['XDATA F810 ←<br/>XDATA F810<br/>AND 0xFC', 'Сбросить<br/>бит 4<br/>XDATA F9A8'],
            ['Обнулить<br/>XDATA<br/>F95B', 'Обнулить<br/>XDATA<br/>F95C'],
            ['Установить<br/>бит 3<br/>XDATA F9A7', 'Установить<br/>бит 6<br/>XDATA F9A7'],
            ['Установить<br/>флаг<br/>RAM_26.1', 'Разрешить<br/>прерывание<br/>EX6'],
        ],
        'en': [
            ['Clear<br/>flag<br/>RAM_29.6', 'Clear<br/>flag<br/>RAM_29.5', 'Set<br/>flag<br/>RAM_2C.2'],
            ['XDATA F810 ←<br/>XDATA F810<br/>AND 0xFC', 'Clear<br/>bit 4 of<br/>XDATA F9A8'],
            ['Clear<br/>XDATA<br/>F95B', 'Clear<br/>XDATA<br/>F95C'],
            ['Set<br/>bit 3 of<br/>XDATA F9A7', 'Set<br/>bit 6 of<br/>XDATA F9A7'],
            ['Set<br/>flag<br/>RAM_26.1', 'Enable<br/>interrupt<br/>EX6'],
        ],
    },
}


def diagram(locale: str, operation: str, index: int, stages: list[list[str]]) -> str:
    if index == 0:
        start = ('Остановка' if operation == 'stop' else 'Повторный<br/>запуск') if locale == 'ru' else ('Stop' if operation == 'stop' else 'Re-arm')
    else:
        start = f'Из части<br/>{index}' if locale == 'ru' else f'From part<br/>{index}'
    if index == len(stages) - 1:
        end = 'Выход' if locale == 'ru' else 'Exit'
    else:
        end = f'К части<br/>{index + 2}' if locale == 'ru' else f'To part<br/>{index + 2}'
    lines = ['flowchart LR',
             '    classDef startEnd fill:#000000,color:#ffffff,stroke:#000000;',
             '    classDef variable fill:#d5e8d4,color:#1f1f1f,stroke:#82b366;',
             f'    START(("{start}"))', f'    END(("{end}"))']
    for number, label in enumerate(stages[index], 1):
        lines.append(f'    A{number}[/"{label}"/]')
    nodes = ['START', *(f'A{i}' for i in range(1, len(stages[index]) + 1)), 'END']
    lines.extend(f'    {a} --> {b}' for a, b in zip(nodes, nodes[1:]))
    lines.append('    class START,END startEnd;')
    lines.append('    class ' + ','.join(nodes[1:-1]) + ' variable;')
    return '\n'.join(lines) + '\n'


def main() -> int:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for locale in ('ru', 'en'):
        for operation in ('stop', 'rearm'):
            stages = STAGES[operation][locale]
            files = []
            for index in range(len(stages)):
                name = f'SPEC-act-001-{locale}-{operation}-part{index + 1:02d}.mmd'
                (OUTPUT / name).write_text(diagram(locale, operation, index, stages), encoding='utf-8', newline='\n')
                files.append(name)
            manifest[f'SPEC-act-001-{locale}-{operation}'] = files
    (OUTPUT / 'diagram-parts.json').write_text(json.dumps({'items': manifest}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'Generated {sum(map(len, manifest.values()))} bilingual Mermaid parts.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
