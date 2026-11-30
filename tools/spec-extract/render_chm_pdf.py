#!/usr/bin/env python3
"""Печатает опубликованные MkDocs-страницы в один автономный PDF."""

# OpenJ7 Documentation Builder
# Copyright (C) 2026 Constantin Veltmann
# Licensed under the GNU General Public License, version 3 or later.

from __future__ import annotations

import argparse
import json
from io import BytesIO
from pathlib import Path

from playwright.sync_api import sync_playwright
from pypdf import PdfReader, PdfWriter


def resolve_pages(site: Path, locale: str, routes: list[str]) -> list[Path]:
    result = []
    prefix = site / "en" if locale == "en" else site
    for relative in routes:
        candidate = prefix / relative
        if not candidate.is_file() and locale == "ru":
            candidate = site / "ru" / relative
        if not candidate.is_file():
            raise FileNotFoundError(f"Нет страницы {locale}: {relative}")
        result.append(candidate)
    return result


def pages_for_locale(site: Path, locale: str, routes: list[str]) -> tuple[list[Path], list[Path]]:
    if locale not in {"ru", "en", "both"}:
        raise ValueError(f"Unsupported locale: {locale}")
    ru_pages = resolve_pages(site, "ru", routes) if locale in {"ru", "both"} else []
    en_pages = resolve_pages(site, "en", routes) if locale in {"en", "both"} else []
    return ru_pages, en_pages


def render_pdf(site: Path, output: Path, routes: list[str], locale: str = "both") -> tuple[int, int, int]:
    ru_pages, en_pages = pages_for_locale(site, locale, routes)
    writer = PdfWriter()
    page_count = 0
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        context = browser.new_context(java_script_enabled=False)
        # Локальная печать не должна ждать внешние шрифты и сетевые ресурсы.
        context.route(
            '**/*',
            lambda route: route.abort() if route.request.url.startswith(('http://', 'https://')) else route.continue_(),
        )
        page = context.new_page()
        page.emulate_media(media="print")
        page.set_default_timeout(60_000)
        for source in [*ru_pages, *en_pages]:
            page.goto(source.resolve().as_uri(), wait_until="load")
            pdf_bytes = page.pdf(print_background=True, prefer_css_page_size=True)
            reader = PdfReader(BytesIO(pdf_bytes))
            writer.append(reader)
            page_count += len(reader.pages)
            print(f"Printed {source.relative_to(site).as_posix()} ({len(reader.pages)} PDF pages)")
        context.close()
        browser.close()
    output.parent.mkdir(parents=True, exist_ok=True)
    writer.add_metadata({
        "/Title": "Справочник OpenJ7" if locale == "ru" else "OpenJ7 Reference",
        "/Author": "OpenJ7 project",
        "/Subject": (
            "Печатная русская версия справочника."
            if locale == "ru"
            else "Printable edition of the OpenJ7 reference."
        ),
    })
    with output.open("wb") as stream:
        writer.write(stream)
    return len(ru_pages), len(en_pages), page_count


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--site", type=Path, default=Path("C:/OpenJ7RefSimProbe/openj7-stage2/site"))
    parser.add_argument("--output", type=Path, default=Path("C:/OpenJ7RefSimProbe/openj7-stage2/OpenJ7-Reference.pdf"))
    parser.add_argument("--locale", choices=("ru", "en", "both"), default="both")
    parser.add_argument("--routes", type=Path, help="JSON-маршруты для альтернативной сборки")
    args = parser.parse_args()
    route_file = args.routes.resolve() if args.routes else args.root.resolve() / "docs" / "chm" / "navigation-pages.json"
    routes = json.loads(route_file.read_text(encoding="utf-8"))["pages"]
    ru_count, en_count, pdf_pages = render_pdf(
        args.site.resolve(), args.output.resolve(), routes, args.locale
    )
    print(f"PDF built: RU {ru_count} pages, EN {en_count} pages, {pdf_pages} printed pages.")
    print(f"{args.output.resolve()} ({args.output.resolve().stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
