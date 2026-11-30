#!/usr/bin/env python3
"""Проверяет локальные HTML-ссылки и фрагменты в подготовленном CHM-сайте."""

from __future__ import annotations

import argparse
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


class LinkCollector(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.anchors: set[str] = set()
        self.links: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        for key in ("id", "name"):
            if values.get(key):
                self.anchors.add(values[key])
        if tag.lower() == "a" and values.get("href"):
            self.links.append(values["href"])


def parse_html(path: Path) -> LinkCollector:
    parser = LinkCollector()
    parser.feed(path.read_bytes().decode("cp1251", errors="strict"))
    return parser


def audit(root: Path) -> tuple[int, list[str]]:
    root = root.resolve()
    pages = {path.resolve() for path in root.rglob("*.html")}
    parsed = {path: parse_html(path) for path in pages}
    checked = 0
    errors: list[str] = []
    for source, document in parsed.items():
        for href in document.links:
            parts = urlsplit(href)
            if parts.scheme or parts.netloc:
                continue
            checked += 1
            relative = unquote(parts.path)
            # This audit covers navigable HTML topics. Evidence JSON/TXT files
            # are intentionally excluded from the CHM package payload.
            if relative and not relative.endswith("/") and Path(relative).suffix.lower() not in {".htm", ".html"}:
                continue
            if relative.startswith("/"):
                target = (root / relative.lstrip("/"))
            elif relative:
                target = source.parent / relative
            else:
                target = source
            target = target.resolve()
            if target.is_dir() or (not target.exists() and not target.suffix):
                target = target / "index.html"
            if target not in parsed:
                errors.append(f"{source.relative_to(root)} -> {href}: page missing")
                continue
            fragment = unquote(parts.fragment)
            if fragment and fragment not in parsed[target].anchors:
                errors.append(f"{source.relative_to(root)} -> {href}: anchor missing")
    return checked, errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Каталог CHM-содержимого с HTML")
    args = parser.parse_args()
    checked, errors = audit(args.root)
    print(f"Проверено локальных ссылок: {checked}; ошибок: {len(errors)}")
    for error in errors:
        print(error)
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
