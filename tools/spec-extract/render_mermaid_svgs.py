#!/usr/bin/env python3
"""Рендерит Mermaid-файлы в SVG через mmdc, npx или локальный Chrome."""

from __future__ import annotations

import argparse
import html
import os
import re
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path


SVG_PATTERN = re.compile(r"<svg\b.*?</svg>", re.S)


def find_command(name: str, fallback: list[Path]) -> Path | str | None:
    found = shutil.which(name)
    if found:
        return found
    return next((path for path in fallback if path.is_file()), None)


def run_windows_command(command: Path | str, arguments: list[str]) -> None:
    command_text = " ".join([f'"{command}"', *(f'"{arg}"' for arg in arguments)])
    subprocess.run(
        ["cmd.exe", "/d", "/s", "/c", command_text],
        check=True,
    )


def render_one_mmdc(mmdc: Path | str, source: Path, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    run_windows_command(mmdc, ["-i", str(source), "-o", str(target)])


def render_one_npx(npx: Path | str, source: Path, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    run_windows_command(
        npx,
        ["-y", "@mermaid-js/mermaid-cli", "-i", str(source), "-o", str(target)],
    )


def render_with_chrome(
    chrome: Path,
    mermaid_js: Path,
    sources: list[Path],
    renderer: str,
) -> None:
    groups = [sources[index : index + 8] for index in range(0, len(sources), 8)]
    with tempfile.TemporaryDirectory(prefix="openj7-mermaid-") as temporary:
        temp_root = Path(temporary)
        for group_index, group in enumerate(groups):
            nodes = "\n".join(
                f'<pre class="mermaid" data-file="{index}">'
                f"{html.escape(source.read_text(encoding='utf-8'))}</pre>"
                for index, source in enumerate(group)
            )
            document = (
                "<!doctype html><html><head><meta charset=\"utf-8\">"
                f'<script src="{mermaid_js.as_uri()}"></script>'
                "</head><body>"
                f"{nodes}"
                "<script>"
                "mermaid.initialize({startOnLoad:false,securityLevel:'loose',htmlLabels:false,"
                f"flowchart:{{curve:'step',htmlLabels:false,defaultRenderer:'{renderer}'}}}});"
                "mermaid.run({querySelector:'.mermaid'}).then(()=>"
                "document.body.dataset.rendered='true').catch(e=>{"
                "document.body.dataset.renderError=String(e);});"
                "</script></body></html>"
            )
            page = temp_root / f"batch-{group_index:02}.html"
            page.write_text(document, encoding="utf-8", newline="\n")
            profile = temp_root / f"profile-{group_index:02}"
            result = subprocess.run(
                [
                    str(chrome),
                    "--headless",
                    "--disable-gpu",
                    "--no-sandbox",
                    "--no-first-run",
                    "--no-default-browser-check",
                    "--disable-extensions",
                    "--disable-background-mode",
                    "--allow-file-access-from-files",
                    "--disable-dev-shm-usage",
                    "--virtual-time-budget=30000",
                    f"--user-data-dir={profile}",
                    "--dump-dom",
                    page.as_uri(),
                ],
                check=True,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
            if "data-rendered=\"true\"" not in result.stdout:
                error = re.search(r'data-render-error="([^"]*)"', result.stdout)
                raise RuntimeError(
                    f"Chrome Mermaid render failed for batch {group_index}: "
                    f"{error.group(1) if error else result.stderr[-1000:]}"
                )
            svg_docs = SVG_PATTERN.findall(result.stdout)
            if len(svg_docs) != len(group):
                raise RuntimeError(
                    f"batch {group_index}: expected {len(group)} SVG, got {len(svg_docs)}"
                )
            for source, svg in zip(group, svg_docs, strict=True):
                target = source.with_suffix(".svg")
                ET.fromstring(svg)
                target.write_text(svg, encoding="utf-8", newline="\n")
                print(f"SVG {target.name}")


def main() -> int:
    root = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", nargs="+", type=Path, help="пути к .mmd-файлам")
    parser.add_argument("--chrome", type=Path)
    parser.add_argument("--mermaid-js", type=Path)
    parser.add_argument("--renderer", choices=("dagre", "elk"), default="dagre")
    args = parser.parse_args()

    sources = [path.resolve() for path in args.inputs]
    missing = [str(path) for path in sources if not path.is_file()]
    if missing:
        parser.error("файлы не найдены: " + ", ".join(missing))

    appdata = Path(os.environ.get("APPDATA", Path.home() / "AppData/Roaming"))
    mmdc = find_command("mmdc", [appdata / "npm" / "mmdc.cmd"])
    if mmdc:
        for source in sources:
            render_one_mmdc(mmdc, source, source.with_suffix(".svg"))
        renderer = "mmdc"
    else:
        npx = find_command("npx", [appdata / "npm" / "npx.cmd"])
        if npx:
            for source in sources:
                render_one_npx(npx, source, source.with_suffix(".svg"))
            renderer = "npx @mermaid-js/mermaid-cli"
        else:
            chrome = args.chrome or Path(
                r"C:\Program Files\Google\Chrome\Application\chrome.exe"
            )
            mermaid_js = args.mermaid_js or root / "docs/chm/assets/mermaid.min.js"
            if not chrome.is_file() or not mermaid_js.is_file():
                parser.error("нет mmdc/npx или локальных Chrome и Mermaid JS")
            render_with_chrome(chrome, mermaid_js, sources, args.renderer)
            renderer = f"локальный Chrome + Mermaid JS ({args.renderer})"

    print(f"OK: {len(sources)} SVG; renderer={renderer}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
