#!/usr/bin/env python3
"""Пакует MkDocs-сайт и компилирует его в CHM через chmcmd."""

# OpenJ7 Documentation Builder
# Copyright (C) 2026 Constantin Veltmann
# Licensed under the GNU General Public License, version 3 or later.

from __future__ import annotations

import argparse
import html
import importlib.metadata
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit


# CHM keeps the static PNG fallbacks; IE Help does not use the HTML site's
# JavaScript/Mermaid runtime or its SVG and web-font assets.
CHM_EXTENSIONS = {".html", ".htm", ".css", ".png", ".jpg", ".jpeg", ".gif", ".ico", ".ttf"}
CHM_EXCLUDED_PAGES = {"404.html", "spec-item-template.html"}
HTML_HREF = re.compile(r"(?P<prefix>\bhref\s*=\s*)(?P<quote>[\"'])(?P<url>.*?)(?P=quote)", re.I | re.S)
HTML_ARTICLE = re.compile(r"<article\b[^>]*>(?P<body>.*?)</article\s*>", re.I | re.S)
HTML_BODY = re.compile(r"<body\b[^>]*>(?P<body>.*?)</body\s*>", re.I | re.S)
HTML_TITLE = re.compile(r"<title\b[^>]*>(.*?)</title\s*>", re.I | re.S)
HTML_INLINE_STYLE = re.compile(r"\sstyle\s*=\s*([\"']).*?\1", re.I | re.S)
HTML_SCRIPT = re.compile(r"<script\b[^>]*>.*?</script\s*>", re.I | re.S)

CHM_MINIMAL_STYLE = (
    "<style type=\"text/css\">"
    ".mermaid,.mermaid-source{display:none!important}"
    ".chm-fallback,img{display:block;max-width:100%;height:auto}"
    "</style>"
)


def find_chmcmd(explicit: Path | None) -> str | None:
    if explicit:
        return str(explicit)
    env_path = os.environ.get("CHMCMD")
    if env_path:
        return env_path
    return shutil.which("chmcmd")


def find_hhc(explicit: Path | None) -> str | None:
    if explicit:
        return str(explicit)
    env_path = os.environ.get("HHC")
    if env_path:
        return env_path
    return shutil.which("hhc.exe") or shutil.which("hhc")


def html_title(path: Path) -> str:
    raw = path.read_bytes()
    has_legacy_charset = re.search(
        rb"charset\s*=\s*[\"']?(?:windows-1251|cp1251)", raw, re.I
    )
    encoding = "cp1251" if has_legacy_charset else "utf-8"
    text = raw.decode(encoding, errors="replace")
    match = re.search(r"<title>(.*?)</title>", text, re.I | re.S)
    return html.unescape(re.sub(r"\s+", " ", match.group(1))).strip() if match else path.stem


def sitemap_object(label: str, local: str | None = None) -> str:
    local_parameter = (
        f'<PARAM name="Local" value="{html.escape(local, quote=True)}">\n'
        if local is not None else ""
    )
    return (
        '<LI><OBJECT type="text/sitemap">\n'
        f'<PARAM name="Name" value="{html.escape(label, quote=True)}">\n'
        f'{local_parameter}'
        "</OBJECT>\n"
    )


def sitemap_branch(label: str, children: list[dict[str, object]], indent: str = "") -> list[str]:
    lines = [indent + sitemap_object(label).rstrip()]
    if children:
        lines.append(indent + "<UL>")
        for child in children:
            child_label = str(child["label"])
            local = child.get("local")
            nested = child.get("children", [])
            if nested:
                lines.extend(sitemap_branch(child_label, nested, indent + "  "))
            else:
                lines.extend(
                    (indent + "  " + sitemap_object(child_label, str(local)).rstrip(),)
                )
        lines.append(indent + "</UL>")
    return lines


def bilingual_toc(pages: list[Path], chm_dir: Path) -> list[str]:
    """Build one HHC tree with separate Russian and English branches."""
    language_nodes: dict[str, dict[str, object]] = {
        "ru": {"label": "Русский (RU)", "children": []},
        "en": {"label": "English (EN)", "children": []},
    }
    specification_nodes: dict[str, dict[str, object]] = {
        "ru": {"label": "Спецификация", "children": []},
        "en": {"label": "Specification", "children": []},
    }
    topic_groups = {
        ("ru", "diagnostics"): {"label": "Диагностика", "children": []},
        ("en", "diagnostics"): {"label": "Diagnostics", "children": []},
        ("ru", "reset"): {"label": "Сброс и запуск", "children": []},
        ("en", "reset"): {"label": "Reset and startup", "children": []},
    }
    module_groups: dict[tuple[str, str], dict[str, object]] = {}
    module_titles = {
        'crank-sync': ('Синхронизация ДПКВ', 'Crankshaft synchronization'),
        'injection-ignition': ('Впрыск и зажигание', 'Injection and ignition'),
        'load-fuel': ('Наполнение и топливо', 'Engine load and fuel'),
        'output-drivers': ('Драйверы выходов', 'Output drivers'),
        'output-drivers-followup': ('Драйверы выходов — продолжение', 'Output drivers — follow-up'),
        'protections': ('Защитные режимы', 'Protection modes'),
        'ram-calibration': ('RAM-калибровки', 'RAM calibration'),
        'sensors': ('Датчики', 'Sensors'),
        'shared-runtime': ('Общее состояние', 'Shared runtime'),
        'start-idle': ('Пуск и холостой ход', 'Starting and idle'),
        'timer': ('Таймеры', 'Timers'),
    }
    seen: set[str] = set()

    for path in pages:
        local = path.relative_to(chm_dir).as_posix()
        parts = path.relative_to(chm_dir / "site").parts
        locale = "en" if parts and parts[0] == "en" else "ru"
        relative = Path(*parts[1:]) if locale == "en" else Path(*parts)
        title = html_title(path)
        language_children = language_nodes[locale]["children"]
        if not isinstance(language_children, list):
            raise TypeError("Invalid HHC language branch")

        if relative.as_posix() == "index.html":
            language_children.append(
                {"label": "Overview" if locale == "en" else "Обзор", "local": local}
            )
        elif len(relative.parts) >= 3 and relative.parts[:2] == ("spec", "modules"):
            stem = Path(relative.parts[-1]).stem
            if '--spec-' in stem.lower():
                module = stem.split('--', 1)[0]
                if module == 'diagnostics':
                    group = topic_groups[(locale, 'diagnostics')]
                elif module == 'reset-and-startup':
                    group = topic_groups[(locale, 'reset')]
                else:
                    labels = module_titles.get(module, (module, module))
                    group = module_groups.setdefault(
                        (locale, module), {'label': labels[locale == 'en'], 'children': []}
                    )
                    spec_children = specification_nodes[locale]['children']
                    if not isinstance(spec_children, list):
                        raise TypeError('Invalid HHC specification group')
                    if group not in spec_children:
                        spec_children.append(group)
            elif stem.startswith("diagnostics"):
                group = topic_groups[(locale, "diagnostics")]
            elif stem.startswith("reset-and-startup"):
                group = topic_groups[(locale, "reset")]
            else:
                group = specification_nodes[locale]
            children = group["children"]
            if not isinstance(children, list):
                raise TypeError("Invalid HHC topic group")
            children.append({"label": title, "local": local})
            if group is specification_nodes[locale]:
                if group not in language_children:
                    language_children.append(group)
        else:
            language_children.append({"label": title, "local": local})
        seen.add(local)

    for locale in ("ru", "en"):
        children = language_nodes[locale]["children"]
        if not isinstance(children, list):
            raise TypeError("Invalid HHC language branch")
        topics = topic_groups[(locale, "diagnostics")]
        reset = topic_groups[(locale, "reset")]
        spec = specification_nodes[locale]
        if topics["children"]:
            spec_children = spec["children"]
            if not isinstance(spec_children, list):
                raise TypeError("Invalid HHC specification group")
            spec_children.append(topics)
        if reset["children"]:
            spec_children = spec["children"]
            if not isinstance(spec_children, list):
                raise TypeError("Invalid HHC specification group")
            spec_children.append(reset)
        if spec["children"] and spec not in children:
            children.insert(1 if children else 0, spec)

    expected = {
        path.relative_to(chm_dir).as_posix()
        for path in pages
    }
    if seen != expected:
        raise ValueError("HHC tree did not account for every HTML topic")
    if any(not language_nodes[locale]["children"] for locale in ("ru", "en")):
        raise ValueError("Both RU and EN branches must contain at least one page")

    lines: list[str] = []
    for locale in ("ru", "en"):
        branch = language_nodes[locale]
        children = branch["children"]
        if not isinstance(children, list):
            raise TypeError("Invalid HHC language branch")
        lines.extend(sitemap_branch(str(branch["label"]), children))
    return lines


def write_projects(chm_dir: Path, html_root: Path) -> tuple[Path, int]:
    pages = sorted(path for path in (chm_dir / "site").rglob("*.html") if path.name not in CHM_EXCLUDED_PAGES)
    if not pages:
        raise FileNotFoundError(f"HTML Help site не найден: {chm_dir / 'site'}")
    rel_pages = [path.relative_to(chm_dir).as_posix() for path in pages]
    toc = [
        "<!DOCTYPE HTML PUBLIC \"-//IETF//DTD HTML//EN\">",
        '<HTML><HEAD><meta http-equiv="Content-Type" content="text/html; charset=windows-1251"></HEAD><BODY><UL>',
    ]
    toc.extend(bilingual_toc(pages, chm_dir))
    toc.extend(["</UL></BODY></HTML>", ""])
    (chm_dir / "index.hhc").write_bytes(
        "\n".join(toc).encode("cp1251", errors="xmlcharrefreplace")
    )

    index = [
        "<!DOCTYPE HTML PUBLIC \"-//IETF//DTD HTML//EN\">",
        '<HTML><HEAD><meta http-equiv="Content-Type" content="text/html; charset=windows-1251"></HEAD><BODY><UL>',
    ]
    for path, relative in zip(pages, rel_pages):
        index.append(sitemap_object(html_title(path), relative))
    index.extend(["</UL></BODY></HTML>", ""])
    (chm_dir / "index.hhk").write_bytes(
        "\n".join(index).encode("cp1251", errors="xmlcharrefreplace")
    )

    project_files = ["index.hhc", "index.hhk"]
    payload = [
        path for path in html_root.rglob("*")
        if path.is_file() and path.name not in CHM_EXCLUDED_PAGES
        and path.suffix.lower() in CHM_EXTENSIONS
    ]
    # chmcmd reports unresolved forward anchors when the diagram index is
    # parsed before the module topics that own those anchors.
    priority = {
        ".html": 0,
        ".htm": 0,
    }
    payload.sort(key=lambda path: (
        2 if path.name == "diagram-index.html" else priority.get(path.suffix.lower(), 1),
        path.as_posix().lower(),
    ))
    project_files.extend(
        (Path("site") / path.relative_to(html_root)).as_posix()
        for path in payload
    )
    lines = [
        "[OPTIONS]",
        "Compatibility=1.1 or 1.1.0",
        "Compiled file=OpenJ7-Reference.chm",
        "Contents file=index.hhc",
        "Index file=index.hhk",
        "Default topic=site/index.html",
        "Title=OpenJ7 Reference",
        "Language=0x419 Russian",
        "Full-text search=Yes",
        "Display compile progress=No",
        "Binary TOC=Yes",
        "",
        "[FILES]",
        *project_files,
        "",
    ]
    project = chm_dir / "OpenJ7-Reference.hhp"
    project.write_bytes("\n".join(lines).encode("cp1251", errors="xmlcharrefreplace"))
    return project, len(pages)


def copy_html(site_dir: Path, destination: Path) -> int:
    if not site_dir.is_dir():
        raise FileNotFoundError(f"MkDocs site не найден: {site_dir}")
    if destination.exists():
        raise FileExistsError(f"Папка выпуска уже существует; не перезаписываю: {destination}")
    shutil.copytree(site_dir, destination)
    return sum(1 for path in destination.rglob("*.html") if path.name != "404.html")


def copy_third_party_licenses(root: Path, release: Path) -> None:
    licenses_dir = release / "licenses"
    licenses_dir.mkdir(parents=True, exist_ok=True)
    for package, output_name in (
        ("mkdocs", "MkDocs-LICENSE.txt"),
        ("mkdocs-material", "Material-for-MkDocs-LICENSE.txt"),
    ):
        distribution = importlib.metadata.distribution(package)
        license_files = [
            item for item in (distribution.files or [])
            if "/licenses/" in f"/{str(item).replace(chr(92), '/')}".lower()
            and Path(str(item)).name.lower() in {"license", "license.txt", "license.md"}
        ]
        if not license_files:
            raise FileNotFoundError(f"No packaged license found for {package}")
        source = distribution.locate_file(license_files[0])
        shutil.copy2(source, licenses_dir / output_name)
    notice = root / "docs" / "chm" / "THIRD-PARTY-NOTICES.md"
    if not notice.is_file():
        raise FileNotFoundError(f"Third-party notice not found: {notice}")
    shutil.copy2(notice, release / notice.name)


def chm_compatible_html(text: str, current_page: str = "") -> str:
    """Keep one anchor per heading and make index routes explicit for HTML Help."""

    # Markdown emits an explicit empty anchor before a heading that already
    # carries the same id. HTML Help sees this as a duplicate definition.
    text = re.sub(
        r'<p>\s*<a\b[^>]*\bid=["\']([^"\']+)["\'][^>]*>\s*</a>\s*</p>\s*'
        r'(?=<h[1-6]\b[^>]*\bid=["\']\1["\'])',
        "",
        text,
        flags=re.IGNORECASE,
    )

    def rewrite_directory_href(match: re.Match[str]) -> str:
        original = html.unescape(match.group("url"))
        parts = urlsplit(original)
        if parts.scheme or parts.netloc:
            return match.group(0)
        path = parts.path
        if not path and parts.fragment and current_page:
            # CHM's URL resolver treats a bare #fragment on index.html as the
            # containing directory. Naming the current file avoids that bug.
            path = Path(current_page).name
        elif path.endswith("/"):
            path = f"{path}index.html"
        else:
            return match.group(0)
        route = urlunsplit((parts.scheme, parts.netloc, path, parts.query, parts.fragment))
        return f"{match.group('prefix')}{match.group('quote')}{html.escape(route, quote=True)}{match.group('quote')}"

    return HTML_HREF.sub(rewrite_directory_href, text)


def safe_console_print(value: str, stream=None) -> None:
    stream = stream or sys.stdout
    encoding = getattr(stream, "encoding", None) or "utf-8"
    try:
        stream.write(value + "\n")
    except UnicodeEncodeError:
        stream.write(value.encode(encoding, errors="replace").decode(encoding) + "\n")


def make_chm_site(site_dir: Path, destination: Path) -> None:
    if destination.exists():
        raise FileExistsError(f"Папка CHM-содержимого уже существует: {destination}")
    shutil.copytree(site_dir, destination, ignore=shutil.ignore_patterns("spec-item-template.html"))
    for page in destination.rglob("*.html"):
        text = page.read_text(encoding="utf-8", errors="strict")
        title_match = HTML_TITLE.search(text)
        title = html.unescape(title_match.group(1)).strip() if title_match else page.stem
        article = HTML_ARTICLE.search(text)
        body_match = article or HTML_BODY.search(text)
        body = body_match.group("body") if body_match else text
        body = HTML_SCRIPT.sub("", body)
        body = HTML_INLINE_STYLE.sub("", body)
        minimal = (
            '<!DOCTYPE HTML PUBLIC "-//W3C//DTD HTML 4.01 Transitional//EN">\n'
            '<html><head><meta charset="windows-1251">'
            '<meta http-equiv="Content-Type" content="text/html; charset=windows-1251">'
            f"<title>{html.escape(title)}</title>{CHM_MINIMAL_STYLE}</head><body>"
            f"{body}</body></html>"
        )
        minimal = chm_compatible_html(minimal, page.name)
        page.write_bytes(minimal.encode("cp1251", errors="xmlcharrefreplace"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--site", type=Path, default=Path("C:/OpenJ7RefSimProbe/openj7-stage2/site"))
    parser.add_argument("--pdf", type=Path, default=Path("C:/OpenJ7RefSimProbe/openj7-stage2/OpenJ7-Reference.pdf"))
    parser.add_argument("--release", type=Path)
    parser.add_argument("--chmcmd", type=Path)
    parser.add_argument("--hhc", type=Path, help="Microsoft HTML Help Workshop compiler")
    args = parser.parse_args()
    root = args.root.resolve()
    site_dir = args.site.resolve()
    release = (args.release or root / "docs" / "chm" / "release").resolve()
    pdf_source = args.pdf.resolve()
    html_dir = release / "html"
    chm_dir = release / "chm"
    html_count = copy_html(site_dir, html_dir)
    pdf_output = release / "OpenJ7-Reference.pdf"
    if pdf_source.is_file():
        shutil.copy2(pdf_source, pdf_output)
    mermaid_license = root / "docs" / "chm" / "assets" / "mermaid-LICENSE.txt"
    if mermaid_license.is_file():
        shutil.copy2(mermaid_license, release / "Mermaid-LICENSE.txt")
    copy_third_party_licenses(root, release)
    chm_dir.mkdir(parents=True, exist_ok=True)
    make_chm_site(site_dir, chm_dir / "site")
    project, page_count = write_projects(chm_dir, html_dir)
    hhc = find_hhc(args.hhc)
    compiler = hhc or find_chmcmd(args.chmcmd)
    compiler_is_hhc = hhc is not None
    if not compiler:
        print(f"HTML packaged ({html_count} pages), but no CHM compiler is available.", file=sys.stderr)
        return 2
    startupinfo = None
    if os.name == "nt" and compiler_is_hhc:
        startupinfo = subprocess.STARTUPINFO()
        startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        startupinfo.wShowWindow = subprocess.SW_HIDE
    run = subprocess.run(
        [compiler, project.name if compiler_is_hhc else str(project)],
        cwd=chm_dir,
        check=False,
        text=True,
        capture_output=True,
        errors="replace",
        startupinfo=startupinfo,
    )
    stdout_log = chm_dir / "compiler-stdout.log"
    stderr_log = chm_dir / "compiler-stderr.log"
    stdout_log.write_text(run.stdout or "", encoding="utf-8", newline="\n")
    stderr_log.write_text(run.stderr or "", encoding="utf-8", newline="\n")
    compiler_errors = [
        line for line in f"{run.stdout}\n{run.stderr}".splitlines()
        if line.lstrip().startswith("Error:")
    ]
    if compiler_errors:
        safe_console_print(f"CHM compiler reported {len(compiler_errors)} errors:", sys.stderr)
        for line in compiler_errors[:20]:
            safe_console_print(line, sys.stderr)
        return 3
    chm_file = chm_dir / "OpenJ7-Reference.chm"
    has_itsf_header = False
    if chm_file.is_file():
        with chm_file.open("rb") as compiled:
            has_itsf_header = compiled.read(4) == b"ITSF"
    hhc_succeeded = compiler_is_hhc and run.returncode in {0, 1} and has_itsf_header
    chmcmd_succeeded = not compiler_is_hhc and run.returncode == 0 and has_itsf_header
    if not hhc_succeeded and not chmcmd_succeeded:
        print(f"CHM compilation failed (exit={run.returncode}).", file=sys.stderr)
        return run.returncode or 1
    compiler_name = "hhc.exe" if compiler_is_hhc else "chmcmd"
    print(f"CHM compiler: {compiler_name} (exit={run.returncode}; ITSF header valid).")
    print(f"Compiler logs: {stdout_log}, {stderr_log}")
    print(f"Packaged HTML: {html_count} pages; CHM sitemap: {page_count} topics.")
    if pdf_output.is_file():
        print(f"PDF: {pdf_output} ({pdf_output.stat().st_size} bytes)")
    else:
        print("PDF not built: CHM compilation succeeded; PDF is the fallback format.")
    print(f"CHM: {chm_file} ({chm_file.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
