#!/usr/bin/env python3
"""Готовит несоставные MMD и диагностирует змейку для когорты CHM."""

import argparse
import json
from pathlib import Path

from diagram_gen import (ASM_MARKER, CLASS_LINE, FLOW_EDGE, NODE_DECLARATION,
                         _metadata_naming_aliases, read_items, render_snake_svg,
                         render_mermaid)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--spec-root', type=Path, required=True)
    parser.add_argument('--baseline', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(f'Каталог уже существует: {args.output}')
    args.output.mkdir(parents=True)
    cohort = json.loads(args.baseline.read_text(encoding='utf-8'))['cohort_item_ids']
    items = {}
    for spec in sorted(args.spec_root.glob('*/SPEC.md')):
        if spec.parent.name == 'unassigned':
            continue
        for item in read_items(spec):
            if item.item_id in items:
                raise ValueError(f'Повтор SPEC ID: {item.item_id}')
            items[item.item_id] = item
    aliases = _metadata_naming_aliases(args.spec_root)
    results = []
    for item_id in cohort:
        if item_id not in items:
            results.append({'id': item_id, 'error': 'SPEC отсутствует'})
            continue
        try:
            mmd = render_mermaid(items[item_id], aliases, compact=True)
            (args.output / f'{item_id}.mmd').write_text(mmd, encoding='utf-8', newline='\n')
            declarations = [line for line in mmd.splitlines() if NODE_DECLARATION.match(line)]
            edges = [FLOW_EDGE.match(line) for line in mmd.splitlines()]
            edges = [edge for edge in edges if edge]
            decisions = set()
            for line in mmd.splitlines():
                match = CLASS_LINE.match(line)
                if match and match.group('kind') == 'decision':
                    decisions.update(match.group('nodes').replace(' ', '').split(','))
            bad_decisions = {node: sorted(edge.group('label') or '' for edge in edges
                                          if edge.group('source') == node)
                             for node in decisions}
            bad_decisions = {node: labels for node, labels in bad_decisions.items()
                             if set(labels) != {'Да', 'Нет'}}
            svg = render_snake_svg(mmd)
            if svg is not None:
                (args.output / f'{item_id}.svg').write_text(svg, encoding='utf-8', newline='\n')
            results.append({'id': item_id, 'nodes': len(declarations), 'decisions': len(decisions),
                            'bad_decisions': bad_decisions,
                            'truncated_node_labels': sum('…' in line or '...' in line for line in declarations),
                            'asm_node_labels': sum(bool(ASM_MARKER.search(line)) for line in declarations),
                            'snake_svg': svg is not None,
                            'branched_snake_svg': bool(svg is not None and decisions)})
        except (ValueError, OSError) as exc:
            results.append({'id': item_id, 'error': str(exc)})
    (args.output / 'audit.json').write_text(json.dumps({'items': results}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'Обработано: {len(results)}; SVG-змейка: {sum(bool(r.get("snake_svg")) for r in results)}; '
          f'ошибки: {sum("error" in r for r in results)}; '
          f'обрезанные подписи: {sum(bool(r.get("truncated_node_labels")) for r in results)}; '
          f'неполные ветви: {sum(bool(r.get("bad_decisions")) for r in results)}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
