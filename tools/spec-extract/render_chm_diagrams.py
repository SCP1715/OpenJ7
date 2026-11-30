#!/usr/bin/env python3
"""Рендерит Mermaid-схемы в автономные PNG для HTML Help."""

# OpenJ7 Documentation Builder
# Copyright (C) 2026 Constantin Veltmann
# Licensed under the GNU General Public License, version 3 or later.

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import sync_playwright


def render(root: Path, browser_executable: Path | None = None,
           source_dir: Path | None = None, output_dir: Path | None = None,
           node_padding: int | None = None) -> tuple[int, list[str]]:
    chm_root = root / "docs" / "chm"
    source_dir = source_dir or chm_root / "generated"
    output_dir = output_dir or chm_root / "diagnostic-renders"
    protected = {
        (chm_root / "assets" / "diagrams").resolve(),
        (chm_root / "site-src" / "assets" / "diagrams").resolve(),
    }
    if output_dir.resolve() in protected:
        raise ValueError(
            "Legacy/basic-block renders cannot overwrite approved CHM PNGs; "
            "use sync_clean_diagram_assets.py"
        )
    output_dir.mkdir(parents=True, exist_ok=True)
    part_manifest = source_dir / "diagram-parts.json"
    if part_manifest.is_file():
        mapping = json.loads(part_manifest.read_text(encoding="utf-8")).get("items", {})
        source_names = sorted({name for names in mapping.values() for name in names})
        missing = [name for name in source_names if not (source_dir / name).is_file()]
        if missing:
            raise FileNotFoundError("В manifest отсутствуют Mermaid-файлы: " + ", ".join(missing))
        sources = [source_dir / name for name in source_names]
    else:
        sources = sorted(source_dir.glob("*.mmd"))
    if not sources:
        raise FileNotFoundError(f"Нет Mermaid-источников в {source_dir}")
    mermaid_js = chm_root / "assets" / "mermaid.min.js"
    if not mermaid_js.is_file():
        raise FileNotFoundError(f"Нет локального Mermaid bundle: {mermaid_js}")

    errors: list[str] = []
    rendered: list[dict[str, object]] = []
    with sync_playwright() as playwright:
        launch_options = {"headless": True}
        if browser_executable:
            launch_options["executable_path"] = str(browser_executable)
        browser = playwright.chromium.launch(**launch_options)
        page = browser.new_page(device_scale_factor=1)
        page.set_default_timeout(30_000)
        page.set_content("<!doctype html><html><head><style>body{margin:12px;background:#fff}svg{max-width:none!important;height:auto!important}</style></head><body><main id='diagram'></main></body></html>")
        page.add_script_tag(path=str(mermaid_js))
        padding_option = f", padding:{node_padding}" if node_padding is not None else ""
        page.evaluate(
            "mermaid.initialize({startOnLoad:false, securityLevel:'strict', "
            "theme:'default', flowchart:{curve:'stepAfter', "
            f"rankSpacing:15, nodeSpacing:60{padding_option}" + "}})"
        )
        for source in sources:
            try:
                code = source.read_text(encoding="utf-8")
                metrics = page.evaluate(
                    """async ({diagramId, source}) => {
                      const result = await mermaid.render(diagramId, source);
                      const host = document.querySelector('#diagram');
                      host.innerHTML = result.svg;
                      const node = host.querySelector('svg');
                      const viewBox = node.viewBox.baseVal;
                      if (!viewBox.width || !viewBox.height) throw new Error('SVG viewBox is empty');
                      node.style.width = `${viewBox.width}px`;
                      node.style.height = `${viewBox.height}px`;
                      node.style.maxWidth = 'none';
                      return {width: viewBox.width, height: viewBox.height};
                    }""",
                    {"diagramId": "diagram_" + source.stem.replace("-", "_"), "source": code},
                )
                if not metrics:
                    raise RuntimeError("Mermaid не вернул SVG")
                page.locator("#diagram svg").screenshot(path=str(output_dir / f"{source.stem}.png"))
                rendered.append({
                    "file": f"{source.stem}.png",
                    "width": metrics["width"],
                    "height": metrics["height"],
                    "aspect_ratio": round(metrics["width"] / metrics["height"], 3),
                })
            except (PlaywrightError, RuntimeError, ValueError) as exc:
                errors.append(f"{source.stem}: {exc}")
        browser.close()

    manifest = {
        "item_count": len(mapping) if part_manifest.is_file() else len(sources),
        "source_count": len(sources),
        "rendered_count": len(sources) - len(errors),
        "split_item_count": sum(len(names) > 1 for names in mapping.values()) if part_manifest.is_file() else 0,
        "rendered": rendered,
        "failed": errors,
    }
    (output_dir / "render-manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    return len(sources) - len(errors), errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--browser", type=Path)
    parser.add_argument("--source-dir", type=Path)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--node-padding", type=int)
    args = parser.parse_args()
    count, errors = render(
        args.root.resolve(), args.browser, args.source_dir, args.output_dir,
        args.node_padding,
    )
    print(f"Rendered {count} Mermaid PNG diagrams.")
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
