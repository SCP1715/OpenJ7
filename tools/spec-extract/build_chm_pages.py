#!/usr/bin/env python3
"""Собирает локализованные страницы справки из утверждённой CHM-когорты."""

# OpenJ7 Documentation Builder
# Copyright (C) 2026 Constantin Veltmann
# Licensed under the GNU General Public License, version 3 or later.

from __future__ import annotations

import argparse
import json
import re
import shutil
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import unquote, urlsplit, urlunsplit


ITEM_HEADING = re.compile(r"^### `(?P<id>SPEC-[^`]+)`(?P<title>.*)$", re.M)
MARKDOWN_LINK = re.compile(r"(?P<prefix>!?\[[^\]]*\]\()(?P<url>[^)]+)(?P<suffix>\))")
FIELD_TRANSLATIONS = {
    "Контракт": "Contract",
    "Алгоритм": "Algorithm",
    "Входы": "Inputs",
    "Выходы": "Outputs",
    "Условия": "Conditions",
    "Побочные эффекты": "Side effects",
    "Векторы": "Vectors",
    "Доказательства": "Evidence",
    "Ограничения": "Limitations",
}
SEMANTIC_ALGORITHM = re.compile(
    r"(?P<section>^####\s+(?:Алгоритм|Algorithm)\s*\n"
    r"<!--\s*SEMANTIC:algorithm:BEGIN\s*-->.*?"
    r"<!--\s*SEMANTIC:algorithm:END\s*-->)",
    re.M | re.S,
)
MAX_ITEMS_PER_PAGE = 20
MODULE_TITLES_EN = {
    "calibration-formats": "Calibration formats",
    "crank-sync": "Crankshaft synchronization",
    "diagnostics": "Diagnostics",
    "injection-ignition": "Injection and ignition",
    "load-fuel": "Engine load and fuel",
    "mixture-adaptation": "Mixture and adaptation",
    "output-drivers": "Output drivers",
    "output-drivers-followup": "Output drivers — follow-up",
    "protections": "Protection and limiting",
    "ram-calibration": "RAM calibration",
    "reset-and-startup": "Reset and startup",
    "sensors": "Sensors",
    "shared-runtime": "Shared runtime state",
    "start-idle": "Starting and idle control",
    "timer": "Timers",
}


@dataclass(frozen=True)
class Item:
    item_id: str
    title: str
    module: str
    metadata: dict[str, str]
    body: str
    source: Path


def preceding_frontmatter(text: str, offset: int) -> tuple[int, dict[str, str]]:
    prefix = text[:offset]
    end = prefix.rfind("---")
    if end < 0 or prefix[end:].strip() != "---":
        return offset, {}
    start = prefix.rfind("---", 0, end)
    if start < 0:
        return offset, {}
    raw = prefix[start + 3 : end].strip()
    values: dict[str, str] = {}
    for line in raw.splitlines():
        match = re.match(r"^([a-z0-9_]+):\s*(.*?)\s*$", line)
        if match:
            values[match.group(1)] = match.group(2).strip().strip("\"'")
    return start, values


def read_items(spec_root: Path, allowed_ids: set[str] | None) -> list[Item]:
    items: list[Item] = []
    for source in sorted(spec_root.glob("*/SPEC.md")):
        if source.parent.name == "unassigned":
            continue
        text = source.read_text(encoding="utf-8")
        headings = list(ITEM_HEADING.finditer(text))
        starts: list[int] = []
        metadata: list[dict[str, str]] = []
        for heading in headings:
            start, fields = preceding_frontmatter(text, heading.start())
            starts.append(start)
            metadata.append(fields)
        module_title_match = re.search(r"^#\s+(.+)$", text, re.M)
        module_title = module_title_match.group(1).strip() if module_title_match else source.parent.name
        for index, heading in enumerate(headings):
            item_id = heading.group("id")
            if allowed_ids is not None and item_id not in allowed_ids:
                continue
            end = starts[index + 1] if index + 1 < len(starts) else len(text)
            body = text[heading.end() : end].strip()
            body = re.sub(r"(?:\r?\n){3,}", "\n\n", body)
            title = heading.group("title").strip(" —–:-") or item_id
            fields = metadata[index]
            if fields and fields.get("id") != item_id:
                raise ValueError(f"{source}: frontmatter ID не совпадает с {item_id}")
            fields.setdefault("module", source.parent.name)
            fields.setdefault("module_title", module_title)
            items.append(Item(item_id, title, source.parent.name, fields, body, source))
    if allowed_ids is not None:
        found = {item.item_id for item in items}
        missing = allowed_ids - found
        if missing:
            raise ValueError("Когорта содержит отсутствующие пункты: " + ", ".join(sorted(missing)))
    return items


def support_target(item: Item, url: str, source_root: Path, support_root: Path) -> tuple[str, Path] | None:
    parts = urlsplit(url)
    if not parts.path or parts.path.startswith("/"):
        return None
    target = (item.source.parent / unquote(parts.path)).resolve()
    if not target.exists():
        candidate = (source_root / unquote(parts.path)).resolve()
        if candidate.exists():
            target = candidate
    try:
        target.relative_to(source_root.resolve())
        relative = target.relative_to(source_root.resolve())
        if target.suffix.lower() == ".md":
            relative = relative.with_suffix(".txt")
        support_path = support_root / relative
    except ValueError:
        relative = Path("_external") / target.name
        if target.suffix.lower() == ".md":
            relative = relative.with_suffix(".txt")
        support_path = support_root / relative
    if not target.is_file():
        raise FileNotFoundError(f"{item.item_id}: ссылка не найдена: {url} ({target})")
    support_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(target, support_path)
    return relative.as_posix(), support_path


def rewrite_links(item: Item, body: str, source_root: Path, support_root: Path, page_directory: Path) -> str:
    def replace(match: re.Match[str]) -> str:
        original = match.group("url")
        parts = urlsplit(original)
        if parts.scheme or not parts.path:
            return match.group(0)
        target = (item.source.parent / unquote(parts.path)).resolve()
        if not target.exists():
            candidate = (source_root / unquote(parts.path)).resolve()
            if candidate.exists():
                target = candidate
        if target.suffix.lower() == ".md" and target.name == "SPEC.md" and target.parent.parent == source_root.resolve():
            relative = Path(target.parent.name + ".md")
            rewritten = relative.as_posix()
            return match.group("prefix") + urlunsplit(("", "", rewritten, parts.query, parts.fragment)) + match.group("suffix")
        copied = support_target(item, original, source_root, support_root)
        if copied is None:
            return match.group(0)
        relative_path, _ = copied
        destination = support_root / relative_path
        rel = Path(__import__("os").path.relpath(destination, page_directory)).as_posix()
        # Plain-text support copies have no HTML heading anchors.
        fragment = "" if destination.suffix.lower() == ".txt" else parts.fragment
        rewritten = urlunsplit(("", "", rel, parts.query, fragment))
        return match.group("prefix") + rewritten + match.group("suffix")

    return MARKDOWN_LINK.sub(replace, body)


def metadata_table(item: Item, english: bool) -> str:
    fields = [
        ("Module" if english else "Модуль", item.module),
        ("Tier", item.metadata.get("tier", "not stated" if english else "не указан")),
        ("Status" if english else "Статус", item.metadata.get("status", "not stated" if english else "не указан")),
        ("BIN address" if english else "Адрес BIN", item.metadata.get("address_bin", "—")),
        ("Listing address" if english else "Адрес listing", item.metadata.get("address_listing", "—")),
    ]
    rows = ["| Field | Value |" if english else "| Поле | Значение |", "|---|---|"]
    rows.extend(f"| {label} | `{value}` |" for label, value in fields)
    return "\n".join(rows)


def diagram_part_names(chm_root: Path, item_id: str) -> list[str]:
    manifest = chm_root / "generated" / "diagram-parts.json"
    if manifest.is_file():
        data = json.loads(manifest.read_text(encoding="utf-8"))
        names = data.get("items", {}).get(item_id)
        if names:
            return names
    image_root = chm_root / "assets" / "diagrams"
    part_images = list(image_root.glob(f"{item_id}-part*.png"))
    if part_images:
        part_images.sort(
            key=lambda path: int(re.search(r"-part(\d+)\.png$", path.name).group(1))
        )
        return [f"{path.stem}.mmd" for path in part_images]
    return [f"{item_id}.mmd"]


def diagram_part_notes(chm_root: Path, filename: str, item_id: str, english: bool) -> list[str]:
    source = chm_root / "generated" / filename
    if not source.is_file():
        return []
    notes = []
    for line in source.read_text(encoding="utf-8").splitlines():
        match = re.match(r"^%% OPENJ7_NOTE:\s*(.*?)\s*$", line)
        if not match:
            continue
        note = match.group(1)
        if english:
            note = re.sub(r"^Вход — начало функции", "Input — function entry", note)
            note = re.sub(r"^Выход — завершение функции", "Output — function exit", note)
            note = re.sub(r"из части (\d+) по ветви Да", r"from Part \1 via Yes branch", note)
            note = re.sub(r"из части (\d+) по ветви Нет", r"from Part \1 via No branch", note)
            note = re.sub(r"Да → часть (\d+)", r"Yes → Part \1", note)
            note = re.sub(r"Нет → часть (\d+)", r"No → Part \1", note)
            note = re.sub(r"далее → часть (\d+)", r"continue → Part \1", note)
            note = re.sub(r"^Вход — ", "Input — ", note)
            note = re.sub(r"^Выход — ", "Output — ", note)
            note = note.replace("; ", "; ")
        anchor_prefix = item_id.lower() + "-part"
        note = re.sub(
            r"(?i)(?:часть|части|part)\s+(\d+)",
            lambda match: f"[{match.group(0)}](#{anchor_prefix}{int(match.group(1)):02d})",
            note,
        )
        notes.append(note)
    return notes


def page_for_module(module: str, items: list[Item], related: list[tuple[Item, str]], output_root: Path, spec_root: Path, source_root: Path, english: bool, title_override: str | None = None) -> str:
    module_title = title_override or (
        MODULE_TITLES_EN.get(module, module)
        if english
        else (items[0].metadata.get("module_title", module) if items else module)
    )
    lines = ["---", "pdf: true", "---", "", f"# {module_title}", ""]
    if english:
        lines.extend([
            "> RU: the normative body below remains in Russian; section labels and metadata are also provided in English.",
            "",
        ])
    else:
        lines.extend([
            "> Статусы контрактов и ограничения приведены из исходных spec-item без переклассификации при публикации.",
            "",
        ])
    for item in items:
        title = f"Spec item — {item.item_id}" if english else item.title
        lines.extend([f'<a id="{item.item_id.lower()}"></a>', f"## `{item.item_id}` — {title}", "", metadata_table(item, english), ""])
        body = item.body
        if english:
            for source_label, translated_label in FIELD_TRANSLATIONS.items():
                body = re.sub(rf"(?<!\w){re.escape(source_label)}(?=\s*[:：])", translated_label, body)
        body = rewrite_links(item, body, spec_root, output_root / "support", output_root / "modules")
        algorithm_match = SEMANTIC_ALGORITHM.search(body)
        algorithm_details = algorithm_match.group("section") if algorithm_match else ""
        if algorithm_match:
            body = body[:algorithm_match.start()] + body[algorithm_match.end():]
        lines.extend([body, ""])
        chm_root = output_root.parents[1]
        diagram_names = diagram_part_names(chm_root, item.item_id)
        for part_index, filename in enumerate(diagram_names, start=1):
            part_suffix = f" — часть {part_index}/{len(diagram_names)}" if len(diagram_names) > 1 and not english else (
                f" — Part {part_index}/{len(diagram_names)}" if len(diagram_names) > 1 else ""
            )
            lines.extend([
                f'<a id="{item.item_id.lower()}-part{part_index:02d}"></a>',
                f"### Схема{part_suffix}" if not english else f"### Diagram{part_suffix}",
                "",
            ])
            source = chm_root / "generated" / filename
            if source.is_file():
                lines.extend([f"```mermaid\n{source.read_text(encoding='utf-8').strip()}\n```", ""])
            diagram = chm_root / "assets" / "diagrams" / Path(filename).with_suffix(".png").name
            relative = Path(__import__("os").path.relpath(diagram, output_root / "modules")).as_posix()
            lines.extend([
                f"![{item.item_id}{part_suffix}]({relative}){{ .chm-fallback loading=\"lazy\" }}",
                "",
            ])
            for route_note in diagram_part_notes(chm_root, filename, item.item_id, english):
                lines.extend([f"> {route_note}", ""])
        if algorithm_details:
            heading = "Detailed algorithm (RU)" if english else "Подробный алгоритм"
            note = "> Normative step-by-step description, retained in Russian." if english else "> Полное пошаговое описание; подписи узлов схемы сокращены для читаемости."
            lines.extend([f"### {heading}", "", note, "", algorithm_details, ""])
    if related:
        lines.extend(["## Related context (outside the 211-item diagram cohort)" if english else "## Связанный контекст вне когорты из 211 схем", ""])
        for item, alias in related:
            status = item.metadata.get("status", "not stated")
            title = f"Related item — {item.item_id}" if english else item.title
            note = (
                f"> RU: related source item outside the 211-diagram cohort; status `{status}`."
                if english
                else f"> Контекстный пункт не входит в когорту из 211 схем. Статус исходника: `{status}`."
            )
            lines.extend([
                f'<a id="{alias}"></a>',
                f"### `{item.item_id}` — {title}",
                "",
                note,
                "",
            ])
            body = rewrite_links(item, item.body, spec_root, output_root / "support", output_root / "modules")
            lines.extend([body, ""])
    return "\n".join(lines)


def english_page_override(chm_root: Path, filename: str, expected_ids: set[str]) -> str | None:
    """Load a hand-translated page and fail closed on partial/unclean overrides."""
    override = chm_root / "translations" / "en" / "spec" / "modules" / filename
    if not override.is_file():
        return None
    text = override.read_text(encoding="utf-8")
    cyrillic = re.search(r"[А-Яа-яЁё]", text)
    if cyrillic:
        line_number = text.count("\n", 0, cyrillic.start()) + 1
        raise ValueError(f"English override contains Cyrillic: {override}:{line_number}")
    translated_ids = set(re.findall(r"^## `(?P<id>SPEC-[^`]+)`", text, re.M))
    if translated_ids != expected_ids:
        missing = sorted(expected_ids - translated_ids)
        extra = sorted(translated_ids - expected_ids)
        raise ValueError(
            f"English override item mismatch in {override}: "
            f"missing={missing}, extra={extra}"
        )
    return text


def apply_english_item_overrides(
    chm_root: Path, page_text: str, expected_ids: set[str]
) -> str:
    """Replace selected generated SPEC sections with reviewed English items."""
    override_root = chm_root / "translations" / "en" / "spec" / "items"
    if not override_root.is_dir():
        return page_text
    for override in sorted(override_root.glob("SPEC-*.md")):
        item_id = override.stem
        if item_id not in expected_ids:
            continue
        text = override.read_text(encoding="utf-8")
        if re.search(r"[А-Яа-яЁё]", text):
            raise ValueError(f"English item override contains Cyrillic: {override}")
        headings = re.findall(r"^## `(?P<id>SPEC-[^`]+)`", text, re.M)
        if headings != [item_id]:
            raise ValueError(
                f"English item override must contain exactly {item_id}: {override}"
            )
        section_pattern = re.compile(
            rf"^## `{re.escape(item_id)}`[^\n]*\n.*?"
            rf"(?=^<a id=\"[^\"]+\"></a>\n## `SPEC-[^`]+`|^## `SPEC-[^`]+`|\Z)",
            re.M | re.S,
        )
        if not section_pattern.search(page_text):
            raise ValueError(f"English item override target is missing: {item_id}")
        page_text = section_pattern.sub(text.strip() + "\n\n", page_text, count=1)
    return page_text


def build(root: Path) -> tuple[int, int]:
    chm_root = root / "docs" / "chm"
    spec_root = root / "docs" / "spec"
    baseline = json.loads((spec_root / "chm-prep-baseline.json").read_text(encoding="utf-8"))
    cohort = set(baseline["cohort_item_ids"])
    all_items = read_items(spec_root, None)
    all_ids = {item.item_id for item in all_items}
    missing = cohort - all_ids
    if missing:
        raise ValueError("Когорта содержит отсутствующие пункты: " + ", ".join(sorted(missing)))
    items = [item for item in all_items if item.item_id in cohort]
    parts_manifest = chm_root / "generated" / "diagram-parts.json"
    if parts_manifest.is_file():
        diagram_parts = json.loads(parts_manifest.read_text(encoding="utf-8")).get("items", {})
    else:
        diagram_parts = {
            item.item_id: diagram_part_names(chm_root, item.item_id) for item in items
        }
    missing_diagrams = cohort - set(diagram_parts)
    if missing_diagrams:
        raise ValueError("Нет схем в manifest: " + ", ".join(sorted(missing_diagrams)))
    diagram_part_count = sum(len(diagram_parts[item.item_id]) for item in items)
    cohort_ids = {item.item_id for item in items}
    candidates = {item.item_id.lower(): item for item in all_items if item.item_id not in cohort_ids}
    related_by_module: dict[str, dict[str, tuple[Item, str]]] = {}
    for item in items:
        for match in MARKDOWN_LINK.finditer(item.body):
            parts = urlsplit(match.group("url"))
            if parts.path or not parts.fragment:
                continue
            fragment = parts.fragment
            candidate_id = next((item_id for item_id in candidates if fragment == item_id or fragment.startswith(item_id + "--")), None)
            if candidate_id:
                related = candidates[candidate_id]
                related_by_module.setdefault(item.module, {})[related.item_id] = (related, fragment)
    modules: dict[str, list[Item]] = {}
    for item in items:
        modules.setdefault(item.module, []).append(item)
    navigation_pages = ["index.html"]
    for locale, english in (("ru", False), ("en", True)):
        locale_root = chm_root / locale
        modules_root = locale_root / "spec" / "modules"
        modules_root.mkdir(parents=True, exist_ok=True)
        module_names = sorted(modules)
        title = "OpenJ7 Reference" if english else "Справочник OpenJ7"
        welcome = "English navigation and headings; normative bodies are marked RU." if english else "Двуязычная офлайн-справка по спецификации OpenJ7."
        index_lines = [
            "---", "pdf: true", "---", "", f"# {title}", "", welcome, "",
            (
                f"CHM baseline cohort: **{len(items)} spec-items / {diagram_part_count} horizontal diagram parts**."
                if english
                else f"Когорта справки: **{len(items)} пунктов / {diagram_part_count} горизонтальных частей схем**."
            ),
            "",
        ]
        index_lines.append("## Modules" if english else "## Разделы")
        item_pages: dict[str, str] = {}
        for module in module_names:
            module_items = modules[module]
            module_title = MODULE_TITLES_EN.get(module, module) if english else module_items[0].metadata.get("module_title", module)
            overview_name = f"{module}.md"
            related = list(related_by_module.get(module, {}).values())
            if len(module_items) <= MAX_ITEMS_PER_PAGE:
                index_lines.append(f"- [{module_title} ({len(module_items)})](spec/modules/{overview_name})")
                page_text = english_page_override(
                    chm_root, overview_name, {item.item_id for item in module_items}
                ) if english else None
                if page_text is None:
                    page_text = page_for_module(
                        module, module_items, related, locale_root / "spec", spec_root, spec_root, english
                    )
                    if english:
                        page_text = apply_english_item_overrides(
                            chm_root, page_text, {item.item_id for item in module_items}
                        )
                (modules_root / overview_name).write_text(page_text, encoding="utf-8", newline="\n")
                item_pages.update({item.item_id: overview_name for item in module_items})
                navigation_pages.append(f"spec/modules/{overview_name[:-3]}.html")
                continue

            chunks = [module_items[i : i + MAX_ITEMS_PER_PAGE] for i in range(0, len(module_items), MAX_ITEMS_PER_PAGE)]
            index_lines.append(f"- [{module_title} ({len(module_items)}, {len(chunks)} parts)](spec/modules/{overview_name})")
            overview = page_for_module(module, [], related, locale_root / "spec", spec_root, spec_root, english, module_title)
            overview += "\n## Parts\n\n" if english else "\n## Части раздела\n\n"
            navigation_pages.append(f"spec/modules/{overview_name[:-3]}.html")
            for chunk_index, chunk in enumerate(chunks, start=1):
                part_name = f"{module}-{chunk_index:02d}.md"
                part_title = (
                    f"{module_title} — Part {chunk_index}/{len(chunks)}"
                    if english
                    else f"{module_title} — часть {chunk_index}/{len(chunks)}"
                )
                overview += f"- [{part_title}]({part_name})\n"
                page_text = english_page_override(
                    chm_root, part_name, {item.item_id for item in chunk}
                ) if english else None
                if page_text is None:
                    page_text = page_for_module(
                        module, chunk, [], locale_root / "spec", spec_root, spec_root, english, part_title
                    )
                    if english:
                        page_text = apply_english_item_overrides(
                            chm_root, page_text, {item.item_id for item in chunk}
                        )
                (modules_root / part_name).write_text(page_text, encoding="utf-8", newline="\n")
                item_pages.update({item.item_id: part_name for item in chunk})
                navigation_pages.append(f"spec/modules/{part_name[:-3]}.html")
            overview_path = modules_root / overview_name
            overview_path.write_text(overview, encoding="utf-8", newline="\n")
        index_lines.extend(["", "## Diagram index" if english else "## Индекс схем", "", f"[Open the full diagram index](spec/diagram-index.md)" if english else "[Открыть полный индекс схем](spec/diagram-index.md)", ""])
        (locale_root / "index.md").write_text("\n".join(index_lines), encoding="utf-8", newline="\n")
        diagram_title = "Diagram index" if english else "Индекс схем"
        diagram_lines = [
            "---", "pdf: true", "---", "", f"# {diagram_title}", "",
            (
                f"{diagram_part_count} horizontal parts cover {len(items)} approved spec-items."
                if english
                else f"{len(items)} пунктов спецификации представлены {diagram_part_count} горизонтальными частями схем."
            ),
            "",
        ]
        for item in items:
            diagram_lines.append(f"- [`{item.item_id}`](modules/{item_pages[item.item_id]}#{item.item_id.lower()})")
        (locale_root / "spec" / "diagram-index.md").write_text("\n".join(diagram_lines) + "\n", encoding="utf-8", newline="\n")
        navigation_pages.append("spec/diagram-index.html")
        navigation_pages.append("spec-item-template.html")
        if locale == "ru":
            serialized_routes = navigation_pages.copy()
    site_source = chm_root / "site-src"
    site_source.mkdir(parents=True, exist_ok=True)
    for locale in ("ru", "en"):
        shutil.copytree(chm_root / locale, site_source / locale, dirs_exist_ok=True)
    if (chm_root / "assets").is_dir():
        shutil.copytree(chm_root / "assets", site_source / "assets", dirs_exist_ok=True)
    for locale in ("ru", "en"):
        for locale_root in (chm_root / locale, site_source / locale):
            support_root = locale_root / "spec" / "support"
            if support_root.exists():
                for stale in support_root.rglob("*.md"):
                    if stale.with_suffix(".txt").is_file():
                        stale.unlink()
    (chm_root / "navigation-pages.json").write_text(
        json.dumps({"pages": serialized_routes}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    return len(items), len(modules)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args()
    count, modules = build(args.root.resolve())
    print(f"Generated {count} cohort spec-items across {modules} modules in RU and EN.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
