#!/usr/bin/env python3
"""Сверяет автоматически созданные каркасы с текущим COVERAGE."""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path


TICK = chr(96)
ITEM_RE = re.compile(
    r"^### " + re.escape(TICK) +
    r"(?P<item>SPEC-auto-[^" + re.escape(TICK) + r"]+)" +
    re.escape(TICK) + r"[^\n]*\n(?P<body>.*?)(?=^### " +
    re.escape(TICK) + r"SPEC-|\Z)",
    re.MULTILINE | re.DOTALL,
)
FUNCTION_RE = re.compile(
    r"^- Function ID:\s*" + re.escape(TICK) +
    r"(?P<function>MOD00_FN[0-9A-F]{4})" + re.escape(TICK) + r"\s*$",
    re.MULTILINE,
)


def markdown_rows(path: Path) -> list[list[str]]:
    return [
        line.split("|")
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.startswith("| ")
    ]


def audit(spec_root: Path, source: Path, output: Path) -> tuple[int, Counter[str]]:
    current_rows = markdown_rows(spec_root / "COVERAGE.md")
    legacy_rows = markdown_rows(spec_root / "COVERAGE-legacy.md")
    current_items = {
        row[2].strip().strip(TICK) for row in current_rows if len(row) > 10
    }
    legacy_items = {
        row[2].strip().strip(TICK) for row in legacy_rows if len(row) > 10
    }
    by_function: dict[str, list[tuple[str, str, str]]] = {}
    for row in current_rows:
        if len(row) <= 10:
            continue
        module = row[1].strip().strip(TICK)
        item = row[2].strip().strip(TICK)
        status = row[4].strip()
        for match in re.finditer(r"MOD00_FN[0-9A-F]{4}", row[9]):
            by_function.setdefault(match.group(0), []).append(
                (module, item, status)
            )

    records: list[tuple[str, str, str, list[tuple[str, str, str]]]] = []
    for match in ITEM_RE.finditer(source.read_text(encoding="utf-8")):
        item = match.group("item")
        function_match = FUNCTION_RE.search(match.group("body"))
        if not function_match:
            raise ValueError(f"{item}: отсутствует Function ID")
        function = function_match.group("function")
        linked = by_function.get(function, [])
        if not linked:
            raise ValueError(f"{item}/{function}: нет связи в текущем COVERAGE.md")
        statuses = {status for _, _, status in linked}
        if not statuses <= {"reviewed", "locked"}:
            raise ValueError(f"{item}/{function}: неприемлемые статусы {sorted(statuses)}")
        if item in current_items:
            disposition = "дубликат активного SPEC-ID"
        elif item in legacy_items:
            disposition = "исторический каркас; функция уже связана с актуальным SPEC"
        else:
            disposition = "автокаркас CFG; функция уже связана с актуальным SPEC"
        records.append((item, function, disposition, linked))

    if not records:
        raise ValueError(f"в {source} не найдено ни одного SPEC-auto")
    if len({item for item, _, _, _ in records}) != len(records):
        raise ValueError("в источнике повторяются SPEC-auto ID")

    category_counts = Counter(disposition for _, _, disposition, _ in records)
    status_counts = Counter()
    lines = [
        "# Разбор архивных CFG-каркасов — 2026-11-12",
        "",
        "Это аудит сгенерированных заготовок, а не перенос новых контрактов.",
        "Каждый Function ID из исходного файла найден в текущем COVERAGE.md;",
        "для каждой связи статус текущего контракта — reviewed или locked.",
        "Следовательно, содержимое заготовок дублировало уже учтённые функции.",
        "Полные исходные каркасы сохранены рядом в архиве без нормативного статуса.",
        "",
        f"- Разобрано: **{len(records)}**.",
        "- Без текущей связи: **0**.",
        "- Новых записей в COVERAGE: **0** (все функции уже присутствовали).",
        "- Классификация: " + "; ".join(
            f"{count} — {label}" for label, count in sorted(category_counts.items())
        ) + ".",
        "",
        "## Поэлементная сверка",
        "",
        "| Каркас | Function ID | Disposition | Текущий SPEC / статус |",
        "|---|---|---|---|",
    ]
    for item, function, disposition, linked in records:
        linked_text = "; ".join(
            f"{module}/{spec} ({status})" for module, spec, status in linked
        )
        status_set = {status for _, _, status in linked}
        status_class = (
            "reviewed-only" if status_set == {"reviewed"}
            else "locked-only" if status_set == {"locked"}
            else "reviewed+locked"
        )
        status_counts[status_class] += 1
        lines.append(f"| {item} | {function} | {disposition} | {linked_text} |")
    lines.extend([
        "",
        "### Статусные группы функций",
        "",
        "| Группа по статусам связанного SPEC | Функций |",
        "|---|---:|",
    ])
    for label in ("locked-only", "reviewed-only", "reviewed+locked"):
        lines.append(f"| {label} | {status_counts[label]} |")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return len(records), category_counts


def main() -> int:
    work = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec-root", type=Path, default=work / "docs" / "spec")
    parser.add_argument(
        "--source", type=Path,
        default=work / "docs" / "spec" / "ARCHIVE" /
        "unassigned-skeletons-generated-2026-11-12.md",
    )
    parser.add_argument(
        "--out", type=Path,
        default=work / "docs" / "spec" / "ARCHIVE" /
        "unassigned-skeleton-disposition-2026-11-12.md",
    )
    args = parser.parse_args()
    count, categories = audit(args.spec_root, args.source, args.out)
    print(f"OK: {count} каркасов сверены; нет несвязанных; отчет: {args.out}")
    for label, amount in sorted(categories.items()):
        print(f"- {label}: {amount}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)

