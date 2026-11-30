#!/usr/bin/env python3
"""Проверяет геометрию Mermaid SVG в браузере; не доказывает семантику."""

import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--bundle', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(f'Отчёт уже существует: {args.output}')
    sources = sorted(args.source.glob('*.mmd'))
    results = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page(viewport={'width': 1600, 'height': 1000})
        page.set_default_timeout(30000)
        page.set_content('<!doctype html><html><body><main id="diagram"></main></body></html>')
        page.add_script_tag(path=str(args.bundle.resolve()))
        page.evaluate("mermaid.initialize({startOnLoad:false, securityLevel:'strict', theme:'default', flowchart:{curve:'stepAfter',rankSpacing:15,nodeSpacing:60}})")
        for source in sources:
            try:
                result = page.evaluate('''async ({id, source}) => {
                    const rendered = await mermaid.render(id, source);
                    const host = document.querySelector('#diagram');
                    host.innerHTML = rendered.svg;
                    const svg = host.querySelector('svg');
                    svg.style.maxWidth = 'none';
                    svg.style.width = `${svg.viewBox.baseVal.width}px`;
                    svg.style.height = `${svg.viewBox.baseVal.height}px`;
                    const nodes = [...svg.querySelectorAll('g.node')];
                    const boxes = nodes.map(node => ({id: node.id, box: node.getBoundingClientRect()}));
                    const overlaps = [];
                    for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
                        const a = boxes[i].box, b = boxes[j].box;
                        if (Math.min(a.right, b.right) - Math.max(a.left, b.left) > 2 &&
                            Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 2)
                            overlaps.push([boxes[i].id, boxes[j].id]);
                    }
                    const overflows = [];
                    for (const node of nodes) {
                        const shape = node.querySelector('rect, polygon, ellipse, circle, path');
                        const label = node.querySelector('.label');
                        if (!shape || !label) continue;
                        const a = shape.getBoundingClientRect(), b = label.getBoundingClientRect();
                        if (b.left < a.left - 1 || b.right > a.right + 1 ||
                            b.top < a.top - 1 || b.bottom > a.bottom + 1)
                            overflows.push(node.id);
                    }
                    return {nodes: nodes.length, overlaps, overflows,
                            width: svg.viewBox.baseVal.width, height: svg.viewBox.baseVal.height};
                }''', {'id': 'audit_' + source.stem.replace('-', '_'),
                        'source': source.read_text(encoding='utf-8')})
                results.append({'id': source.stem, **result})
            except Exception as exc:
                results.append({'id': source.stem, 'error': str(exc)})
        browser.close()
    args.output.write_text(json.dumps({'items': results}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'Схем: {len(results)}; ошибки: {sum("error" in r for r in results)}; '
          f'пересечения узлов: {sum(bool(r.get("overlaps")) for r in results)}; '
          f'подписи за формой: {sum(bool(r.get("overflows")) for r in results)}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
