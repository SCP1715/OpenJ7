#!/usr/bin/env python3
"""Создаёт PNG-предпросмотры SVG-змеек без обращения к сети."""

import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    sources = sorted(args.source.glob('*.svg'))
    errors = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page(device_scale_factor=1)
        for source in sources:
            page.goto(source.resolve().as_uri(), wait_until='load')
            overflowing = page.locator('svg').evaluate('''svg => {
                const errors = [];
                for (const group of svg.querySelectorAll('g[data-node]')) {
                    const shape = group.querySelector('rect, ellipse, polygon, path');
                    const bounds = shape.getBBox();
                    for (const text of group.querySelectorAll('text')) {
                        const box = text.getBBox();
                        if (box.x < bounds.x + 15 || box.x + box.width > bounds.x + bounds.width - 15 ||
                            box.y < bounds.y || box.y + box.height > bounds.y + bounds.height)
                            errors.push(group.dataset.node);
                    }
                }
                return errors;
            }''')
            if overflowing:
                errors.append(f'{source.name}: {", ".join(overflowing)}')
            page.locator('svg').screenshot(path=str(args.output / f'{source.stem}.png'))
        browser.close()
    print(f'PNG: {len(sources)}; text overflow: {len(errors)}')
    for error in errors:
        print(error)
    return 1 if errors else 0


if __name__ == '__main__':
    raise SystemExit(main())
