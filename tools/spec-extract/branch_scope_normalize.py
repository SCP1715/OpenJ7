#!/usr/bin/env python3
"""Нормализует адресные CFG-scope к адресам самих branch-инструкций."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

from _common import GENERATED, atomic_write, read_json


ITEM_RE = re.compile(
    r"^### `(?P<item>SPEC-[^`]+)`[^\n]*\n(?P<body>.*?)(?=^### `SPEC-|\Z)",
    re.MULTILINE | re.DOTALL,
)
LINK_RE = re.compile(
    r"^-\s*(?:CFG Functions|Function ID):\s*(.*?)\s*$", re.MULTILINE
)
FUNCTION_RE = re.compile(r"\bMOD\d+_FN[0-9A-F]+\b", re.IGNORECASE)
SCOPE_LINE_RE = re.compile(
    r"^(-\s*CFG branch scope:\s*)([^\n]*)(?=\n|\Z)", re.MULTILINE | re.IGNORECASE
)
ADDRESS_RE = re.compile(r"0x([0-9A-Fa-f]+)")


def build_branch_maps(cfg: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Возвращает branch-PC и branch-block-start для каждой функции CFG."""
    result: dict[str, dict[str, Any]] = {}
    for function in cfg.get("functions", []):
        branch_pcs: set[int] = set()
        branch_starts: dict[int, int] = {}
        for block in function.get("blocks", []):
            if not any(edge.get("kind") == "branch" for edge in block.get("successors", [])):
                continue
            instructions = block.get("instructions") or [block["start"]]
            start = int(block["start"], 16)
            pc = int(instructions[-1], 16)
            branch_pcs.add(pc)
            branch_starts[start] = pc
        result[function["id"]] = {
            "branch_pcs": branch_pcs,
            "branch_starts": branch_starts,
        }
    return result


def normalize_scope_line(
    line: str,
    function_maps: dict[str, dict[str, Any]],
    function_ids: list[str],
) -> tuple[str, list[dict[str, str]], list[str]]:
    """Переводит только block-start адреса в branch-PC; диапазоны сохраняет."""
    if ".." in line or len(function_ids) != 1:
        return line, [], []
    function_id = function_ids[0]
    maps = function_maps.get(function_id)
    if maps is None:
        return line, [], [f"{function_id}: отсутствует в CFG"]

    changes: list[dict[str, str]] = []
    unresolved: list[str] = []

    def replace(match: re.Match[str]) -> str:
        address = int(match.group(1), 16)
        if address in maps["branch_pcs"]:
            return match.group(0)
        pc = maps["branch_starts"].get(address)
        if pc is None:
            unresolved.append(f"0x{address:04X}")
            return match.group(0)
        changes.append({"from": f"0x{address:04X}", "to": f"0x{pc:04X}"})
        return f"0x{pc:04X}"

    return ADDRESS_RE.sub(replace, line), changes, unresolved


def normalize_file(
    text: str,
    function_maps: dict[str, dict[str, Any]],
) -> tuple[str, list[dict[str, Any]], list[dict[str, Any]]]:
    """Обрабатывает branch scopes в SPEC-разделах с однозначным владельцем."""
    changes: list[dict[str, Any]] = []
    unresolved: list[dict[str, Any]] = []

    def replace_item(match: re.Match[str]) -> str:
        item = match.group("item")
        body = match.group("body")
        link = LINK_RE.search(body)
        if link is None:
            return match.group(0)
        function_ids = FUNCTION_RE.findall(link.group(1))
        if len(function_ids) != 1:
            return match.group(0)

        def replace_scope(scope_match: re.Match[str]) -> str:
            line = scope_match.group(0)
            normalized, line_changes, line_unresolved = normalize_scope_line(
                line, function_maps, function_ids
            )
            changes.extend(
                {"item": item, "function_id": function_ids[0], **entry}
                for entry in line_changes
            )
            unresolved.extend(
                {"item": item, "function_id": function_ids[0], "address": address}
                for address in line_unresolved
            )
            return normalized

        new_body = SCOPE_LINE_RE.sub(replace_scope, body)
        return match.group(0).replace(body, new_body, 1)

    return ITEM_RE.sub(replace_item, text), changes, unresolved


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cfg", type=Path, default=GENERATED / "cfg.json")
    parser.add_argument("--spec-root", type=Path, default=Path("docs/spec"))
    parser.add_argument("--report", type=Path, default=GENERATED / "branch-scope-normalization.json")
    parser.add_argument("--apply", action="store_true", help="перезаписать только scope-строки с нормализованными адресами")
    args = parser.parse_args()

    function_maps = build_branch_maps(read_json(args.cfg))
    file_reports: list[dict[str, Any]] = []
    all_changes: list[dict[str, Any]] = []
    all_unresolved: list[dict[str, Any]] = []
    for path in sorted(args.spec_root.glob("*/SPEC.md")):
        if path.parent.name == "unassigned":
            continue
        original = path.read_text(encoding="utf-8")
        normalized, changes, unresolved = normalize_file(original, function_maps)
        if changes:
            all_changes.extend(changes)
            if args.apply:
                atomic_write(path, normalized)
            file_reports.append({
                "file": path.as_posix(),
                "translated_addresses": len(changes),
                "written": args.apply,
            })
        all_unresolved.extend(
            {"file": path.as_posix(), **entry} for entry in unresolved
        )

    report = {
        "schema": "openj7-branch-scope-normalization/v1",
        "mode": "apply" if args.apply else "dry-run",
        "translated_addresses": len(all_changes),
        "unresolved_addresses": len(all_unresolved),
        "files": file_reports,
        "changes": all_changes,
        "unresolved": all_unresolved,
    }
    atomic_write(args.report, json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(
        f"OK: translated={len(all_changes)} unresolved={len(all_unresolved)} "
        f"files={len(file_reports)} mode={report['mode']} -> {args.report}"
    )
    for entry in all_unresolved:
        print(
            f"UNRESOLVED: {entry['file']} {entry['item']}/"
            f"{entry['function_id']} {entry['address']}"
        )
    return 1 if all_unresolved else 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
