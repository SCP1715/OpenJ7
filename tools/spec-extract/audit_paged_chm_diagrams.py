#!/usr/bin/env python3
"""Проверяет PNG, фактически подключённые к страницам когорты CHM."""

from __future__ import annotations

import argparse
import json
import struct
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


class DiagramImages(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.in_article = False
        self.sources: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if tag == 'article':
            self.in_article = True
        if self.in_article and tag == 'img' and 'chm-fallback' in (values.get('class') or '').split():
            if values.get('src'):
                self.sources.append(values['src'])

    def handle_endtag(self, tag: str) -> None:
        if tag == 'article':
            self.in_article = False


def audit(site: Path, baseline: Path, limit: float) -> dict:
    site = site.resolve()
    cohort = json.loads(baseline.read_text(encoding='utf-8'))['cohort_item_ids']
    missing = []
    images = []
    wide_items = set()
    for locale in ('ru', 'en'):
        directory = site / ('en/spec/modules' if locale == 'en' else 'spec/modules')
        pages = {p.stem.split('--', 1)[1].lower(): p for p in directory.glob('*--SPEC-*.html')}
        for item_id in cohort:
            page = pages.get(item_id.lower())
            if not page:
                missing.append(f'{locale}:{item_id}: page')
                continue
            parser = DiagramImages()
            parser.feed(page.read_text(encoding='utf-8'))
            if not parser.sources:
                missing.append(f'{locale}:{item_id}: image')
            for source in parser.sources:
                url = urlsplit(source)
                if url.scheme or url.netloc:
                    missing.append(f'{locale}:{item_id}: external image {source}')
                    continue
                image = (page.parent / unquote(url.path)).resolve()
                if not image.is_file():
                    missing.append(f'{locale}:{item_id}: {source}')
                    continue
                with image.open('rb') as stream:
                    header = stream.read(24)
                if header[:8] != b'\x89PNG\r\n\x1a\n':
                    missing.append(f'{locale}:{item_id}: not PNG {source}')
                    continue
                width, height = struct.unpack('>II', header[16:24])
                if not height:
                    missing.append(f'{locale}:{item_id}: empty image {source}')
                    continue
                wide = width / height > limit
                if wide:
                    wide_items.add(item_id)
                images.append({'locale': locale, 'id': item_id, 'file': image.name,
                               'width': width, 'height': height,
                               'ratio': round(width / height, 4), 'wide': wide})
    return {'cohort_count': len(cohort), 'expected_locale_pages': len(cohort) * 2,
            'image_references': len(images), 'wide_item_count': len(wide_items),
            'wide_reference_count': sum(image['wide'] for image in images),
            'missing': missing, 'images': images}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--site', type=Path, required=True)
    parser.add_argument('--baseline', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--limit', type=float, default=3.0)
    args = parser.parse_args()
    result = audit(args.site, args.baseline, args.limit)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f"Wide items: {result['wide_item_count']}/{result['cohort_count']}; "
          f"wide image references: {result['wide_reference_count']}/{result['image_references']}; "
          f"missing: {len(result['missing'])}.")
    return 1 if result['missing'] else 0


if __name__ == '__main__':
    raise SystemExit(main())
