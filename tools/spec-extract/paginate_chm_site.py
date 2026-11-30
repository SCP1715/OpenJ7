#!/usr/bin/env python3
"""Создаёт из существующих локализованных страниц отдельную страницу на SPEC."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import struct
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit


HEADING = re.compile(r'^##\s+`(?P<id>SPEC-[^`]+)`[^\n]*$', re.MULTILINE)
EXTRA_ACT = re.compile(r'^##\s+(SPEC-act-001)\b[^\n]*$', re.MULTILINE)
RELATED = re.compile(r'^##\s+(?:Связанный контекст вне когорты из 211 схем|Related context \(outside the 211-item diagram cohort\))\s*$', re.MULTILINE)
RELATED_ITEM = re.compile(r'^###\s+`(SPEC-output-003)`[^\n]*$', re.MULTILINE)
LINK = re.compile(r'(?P<prefix>!?\[[^\]]*\]\()(?P<url>[^)]+)(?P<suffix>\))')


@dataclass
class Topic:
    item_id: str
    module: str
    overview: str
    body: str


def module_name(stem: str) -> str:
    return re.sub(r'-\d{2}$', '', stem) if stem.startswith(('diagnostics-', 'reset-and-startup-')) else stem


def anchor_start(text: str, heading_start: int) -> int:
    prefix = text[:heading_start]
    match = re.search(r'<a id="[^"]+"></a>\s*$', prefix)
    return match.start() if match else heading_start


def extract_topics(path: Path) -> tuple[str, list[Topic]]:
    text = path.read_text(encoding='utf-8')
    matches = list(HEADING.finditer(text))
    if not matches:
        return text, []
    starts = [anchor_start(text, m.start()) for m in matches]
    topics: list[Topic] = []
    module = module_name(path.stem)
    for index, match in enumerate(matches):
        body = text[starts[index]:starts[index + 1] if index + 1 < len(starts) else len(text)]
        item_id = match.group('id')
        act = EXTRA_ACT.search(body)
        if act:
            marker = body.find(f'<!-- CHM-DIAGRAM:{item_id} -->', act.end())
            if item_id != 'SPEC-ign-005' or marker < 0:
                raise ValueError(f'Unexpected embedded SPEC-act-001 in {path}')
            topics.append(Topic('SPEC-act-001', module, path.name, body[act.start():marker].strip()))
            body = body[:act.start()] + body[marker:]
        related = RELATED.search(body)
        if related:
            item = RELATED_ITEM.search(body, related.end())
            if item is None:
                raise ValueError(f'Unrecognised related context in {path}')
            related_body = body[related.start():]
            related_body = RELATED_ITEM.sub(lambda m: '## ' + m.group(0)[4:], related_body, count=1)
            topics.append(Topic(item.group(1), module, path.name, related_body.strip()))
            body = body[:related.start()]
        topics.append(Topic(item_id, module, path.name, body.strip()))
    return text[:starts[0]], topics


def filename(topic: Topic) -> str:
    return f'{topic.module}--{topic.item_id}.md'


def rewrite_links(text: str, source: Path, files: dict[str, Path]) -> str:
    def replace(match: re.Match[str]) -> str:
        parts = urlsplit(match.group('url'))
        if parts.scheme or not parts.fragment:
            return match.group(0)
        fragment = parts.fragment.lower()
        ids = [key for key in files if fragment == key or fragment.startswith(key + '-')]
        if not ids:
            return match.group(0)
        target = files[max(ids, key=len)]
        relative = Path(os.path.relpath(target, source.parent)).as_posix()
        url = urlunsplit(('', '', relative, parts.query, parts.fragment))
        return match.group('prefix') + url + match.group('suffix')
    return LINK.sub(replace, text)


def apply_diagram_overrides(site: Path, locale_maps: dict[str, dict[str, Path]], manifest: Path) -> None:
    overrides = json.loads(manifest.read_text(encoding='utf-8'))
    for item_id, variants in overrides.items():
        for locale in ('ru', 'en'):
            page = locale_maps[locale][item_id.lower()]
            paths = [(manifest.parent / value).resolve() for value in variants[locale]]
            for path in paths:
                with path.open('rb') as stream:
                    header = stream.read(24)
                if header[:8] != b'\x89PNG\r\n\x1a\n':
                    raise ValueError(f'Invalid PNG: {path}')
                width, height = struct.unpack('>II', header[16:24])
                if not height or (width / height >= 3 and not variants.get('allow_wide', False)):
                    raise ValueError(f'Diagram part exceeds aspect limit: {path}')
                shutil.copy2(path, site / 'assets' / 'diagrams' / path.name)
            text = page.read_text(encoding='utf-8')
            pattern = re.compile(
                r'!\[' + re.escape(item_id) + r'[^\]]*\]\(([^)]*/)' +
                re.escape(item_id) + r'(?:-part\d+)?\.png\)(?:\{[^}]+\})?'
            )
            matches = list(pattern.finditer(text))
            if not matches:
                raise ValueError(f'No source diagram image for {item_id} in {page}')
            prefix = matches[0].group(1)
            result = []
            for index, path in enumerate(paths, 1):
                if len(paths) == 1:
                    title = 'Diagram' if locale == 'en' else 'Схема'
                else:
                    title = f'Part {index}/{len(paths)}' if locale == 'en' else f'Часть {index}/{len(paths)}'
                result.append(f'### {title}\n\n![{item_id} — {title}]({prefix}{path.name}){{ .chm-fallback loading="lazy" }}')
            replacement = '\n\n'.join(result)
            count = 0
            def replace_first(match: re.Match[str]) -> str:
                nonlocal count
                count += 1
                return replacement if count == 1 else ''
            text = pattern.sub(replace_first, text)
            if not count:
                raise ValueError(f'Failed to replace source diagrams for {item_id} in {page}')
            page.write_text(text, encoding='utf-8', newline='\n')
        old_reference = re.compile(
            r'!\[[^\]]*\]\([^)]*/' + re.escape(item_id) +
            r'(?:-part\d+)?\.png(?:\)|\s*\{)'
        )
        for locale in ('ru', 'en'):
            for page in (site / locale).rglob('*.md'):
                if old_reference.search(page.read_text(encoding='utf-8')):
                    raise ValueError(f'Old diagram for {item_id} is still referenced in {page}')
        for old_image in (site / 'assets' / 'diagrams').glob(f'{item_id}-part*.png'):
            old_image.unlink()
        old_image = site / 'assets' / 'diagrams' / f'{item_id}.png'
        if old_image.is_file():
            old_image.unlink()


def build(source: Path, destination: Path, config_source: Path, overrides: Path | None = None) -> tuple[int, int]:
    if destination.exists():
        raise FileExistsError(f'Output directory already exists: {destination}')
    destination.mkdir(parents=True)
    site = destination / 'site-src'
    shutil.copytree(source, site)
    locale_maps: dict[str, dict[str, Path]] = {}
    locale_topics: dict[str, list[Topic]] = {}
    for locale in ('ru', 'en'):
        root = site / locale
        module_dir = root / 'spec' / 'modules'
        topics: list[Topic] = []
        overviews: dict[str, str] = {}
        originals = sorted(module_dir.glob('*.md'))
        for page in originals:
            prefix, extracted = extract_topics(page)
            if extracted:
                overviews[page.name] = prefix
                topics.extend(extracted)
        seen: dict[str, Path] = {}
        for topic in topics:
            key = topic.item_id.lower()
            if key in seen:
                raise ValueError(f'Duplicate SPEC item in {locale}: {topic.item_id}')
            seen[key] = module_dir / filename(topic)
        for topic in topics:
            page = seen[topic.item_id.lower()]
            heading = f'# {topic.item_id}\n\n'
            back = 'Module contents' if locale == 'en' else 'Содержание раздела'
            body = re.sub(
                r'(?ms)(<!-- CHM-DIAGRAM:[^>]+ -->)\s*```mermaid[^\n]*\n.*?^```\s*',
                r'\1\n\n', topic.body,
            )
            text = f'---\npdf: true\n---\n\n{heading}[{back}]({topic.overview})\n\n{body}\n'
            page.write_text(text, encoding='utf-8', newline='\n')
        for name, prefix in overviews.items():
            members = [topic for topic in topics if topic.overview == name]
            heading = 'Items' if locale == 'en' else 'Пункты раздела'
            links = '\n'.join(f'- [{item.item_id}]({filename(item)})' for item in members)
            (module_dir / name).write_text(prefix.rstrip() + f'\n\n## {heading}\n\n{links}\n', encoding='utf-8', newline='\n')
        for page in root.rglob('*.md'):
            text = page.read_text(encoding='utf-8')
            rewritten = rewrite_links(text, page, seen)
            if rewritten != text:
                page.write_text(rewritten, encoding='utf-8', newline='\n')
        locale_maps[locale] = seen
        locale_topics[locale] = topics
    if set(locale_maps['ru']) != set(locale_maps['en']):
        raise ValueError('RU and EN SPEC IDs differ')
    baseline = config_source.parent.parent / 'spec' / 'chm-prep-baseline.json'
    if baseline.is_file():
        expected = {item.lower() for item in json.loads(baseline.read_text(encoding='utf-8'))['cohort_item_ids']}
        missing = expected - set(locale_maps['ru'])
        if missing:
            raise ValueError('Missing cohort SPEC pages: ' + ', '.join(sorted(missing)))
    if overrides:
        apply_diagram_overrides(site, locale_maps, overrides)

    def nav(locale: str) -> str:
        topics = locale_topics[locale]
        english = locale == 'en'
        lines = ['          nav:', f'            - {json.dumps("Overview" if english else "Обзор", ensure_ascii=False)}: index.md',
                 f'            - {json.dumps("Specification" if english else "Спецификация", ensure_ascii=False)}:']
        for module in sorted({item.module for item in topics}):
            lines.append(f'                - {json.dumps(module, ensure_ascii=False)}:')
            for item in topics:
                if item.module == module:
                    lines.append(f'                    - {json.dumps(item.item_id)}: spec/modules/{filename(item)}')
        lines.append(f'                - {json.dumps("Diagram index" if english else "Индекс схем", ensure_ascii=False)}: spec/diagram-index.md')
        return '\n'.join(lines) + '\n'

    config = config_source.read_text(encoding='utf-8')
    config = re.sub(r'(?m)^docs_dir:.*$', 'docs_dir: ' + json.dumps(str(site.resolve()).replace('\\', '/'), ensure_ascii=False), config, count=1)
    config, ru_count = re.subn(r'(?ms)^          nav:\s*\n.*?(?=^        - locale: en\s*$)', lambda _: nav('ru'), config, count=1)
    en_start = config.find('        - locale: en')
    if en_start < 0:
        raise ValueError('English locale not found in MkDocs configuration')
    head, tail = config[:en_start], config[en_start:]
    tail, en_count = re.subn(r'(?ms)^          nav:\s*\n.*?(?=^markdown_extensions:)', lambda _: nav('en') + '\n', tail, count=1)
    config = head + tail
    if (ru_count, en_count) != (1, 1):
        raise ValueError('Could not replace both locale navigation blocks')
    config = config.replace('  - assets/openj7.css\n', '  - assets/openj7.css\n  - assets/paged-diagrams.css\n')
    (site / 'assets' / 'paged-diagrams.css').write_text(
        '.chm-fallback { display: block !important; max-width: 100%; height: auto; }\n'
        '@media print { .chm-fallback { display: block !important; } '
        '.md-typeset p:has(> img.chm-fallback)::after { content: none !important; } }\n',
        encoding='utf-8', newline='\n',
    )
    (destination / 'mkdocs.yml').write_text(config, encoding='utf-8', newline='\n')
    routes = ['index.html']
    routes.extend(f'spec/modules/{filename(item)[:-3]}.html' for item in locale_topics['ru'])
    routes.append('spec/diagram-index.html')
    (destination / 'navigation-pages.json').write_text(json.dumps({'pages': routes}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    return len(locale_topics['ru']), len(locale_topics['en'])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--destination', type=Path, required=True)
    parser.add_argument('--config', type=Path, required=True)
    parser.add_argument('--diagram-overrides', type=Path)
    args = parser.parse_args()
    ru, en = build(args.source.resolve(), args.destination.resolve(), args.config.resolve(),
                   args.diagram_overrides.resolve() if args.diagram_overrides else None)
    print(f'Generated SPEC topic pages: RU {ru}, EN {en}.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
