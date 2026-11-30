"""Обновление машинных метаданных и ссылок evidence для уже описанной функции."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ITEM_RE = re.compile(
    r"^### `(?P<item>SPEC-[^`]+)`[^\n]*\n(?P<body>.*?)(?=^---[ \t]*\n(?=id:\s*SPEC-[^\n]+\n)|^### `SPEC-|\Z)",
    re.M | re.S,
)
RESOURCE_FIELDS = {
    "sfrs": "SFR/биты",
    "vars": "Переменные",
    "tables": "Таблицы",
}


def _load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _field(body: str, name: str) -> str:
    match = re.search(rf"^-\s*{re.escape(name)}:\s*(.*?)\s*$", body, re.M)
    return match.group(1) if match else ""


def _primary_function_ids(body: str) -> set[str]:
    """Возвращает функции, назначенные контракту, а не случайные ссылки из прозы."""
    assigned = " ".join(
        (_field(body, "Function ID"), _field(body, "CFG Functions"))
    )
    return set(re.findall(r"\bMOD\d+_FN[0-9A-F]+\b", assigned, re.I))


def _address(value: str) -> int:
    match = re.search(r"0x[0-9A-Fa-f]+", value)
    if not match:
        raise ValueError(f"Не найден адрес в поле: {value}")
    return int(match.group(0), 16)


def _scope_addresses(body: str, item_id: str) -> tuple[int, int]:
    match = re.search(
        r"^-\s*CFG branch scope:\s*`?(0x[0-9A-Fa-f]+)\.\.(0x[0-9A-Fa-f]+)`?\s*$",
        body,
        re.M,
    )
    if not match:
        raise ValueError(f"{item_id}: нет CFG branch scope диапазона")
    return tuple(int(value, 16) for value in match.groups())


def _resource_values(body: str, field_name: str) -> list[str]:
    raw = _field(body, field_name)
    if not raw or raw.strip() in {"—", "-"}:
        return []
    values = []
    for entry in raw.split(","):
        value = entry.strip().split("@", 1)[0].strip()
        if value and value not in {"—", "-"}:
            values.append(value)
    return sorted(set(values))


def _source_lines(
    crosswalk: dict[str, Any], start: int, end: int, source_file: str
) -> tuple[int, int]:
    lines: set[int] = set()
    expected_name = Path(source_file).name.lower()
    for record in crosswalk.get("records", []):
        pc = _address(record.get("pc", ""))
        if not start <= pc < end:
            continue
        for match in record.get("source_file_matches", []):
            if isinstance(match, dict):
                filename = str(match.get("file", ""))
                source_line = match.get("line")
            else:
                file_match = re.search(r"file=([^;]+);\s*line=(\d+)", str(match))
                if not file_match:
                    continue
                filename, source_line = file_match.groups()
            if Path(filename).name.lower() == expected_name and source_line is not None:
                lines.add(int(source_line))
    if not lines:
        raise ValueError(f"Нет source-line crosswalk для {start:04X}..{end:04X}")
    return min(lines), max(lines)


def _first_scope_pc(crosswalk: dict[str, Any], start: int, end: int) -> int:
    pcs = [
        _address(record.get("pc", ""))
        for record in crosswalk.get("records", [])
        if start <= _address(record.get("pc", "")) < end
    ]
    if not pcs:
        raise ValueError(f"Нет instruction PC в CFG-scope {start:04X}..{end:04X}")
    return min(pcs)


def _listing_row(path: Path, address: int) -> tuple[int, str]:
    # Адреса и машинные байты ASCII; ANSI-комментарии не должны срывать чтение.
    for line_number, raw_line in enumerate(path.read_bytes().splitlines(), 1):
        line = raw_line.decode("latin-1")
        tokens = line.split()
        for index, token in enumerate(tokens):
            if token.removeprefix("0x").rstrip(":").upper() != f"{address:04X}":
                continue
            byte_tokens = []
            for candidate in tokens[index + 1 :]:
                if not re.fullmatch(r"[0-9A-Fa-f]{2}", candidate):
                    break
                byte_tokens.append(candidate.upper())
            if byte_tokens:
                return line_number, " ".join(byte_tokens)
    raise ValueError(f"Нет listing PC 0x{address:04X} в {path}")


def _vector_ids(
    vectors: dict[str, Any], function_id: str, item_id: str
) -> list[str]:
    result = []
    for vector in vectors.get("vectors", []):
        functions = set(vector.get("function_ids", []))
        if vector.get("function_id"):
            functions.add(vector["function_id"])
        items = set(vector.get("spec_items", []))
        if vector.get("spec_item"):
            items.add(vector["spec_item"])
        if (
            function_id in functions
            and item_id in items
            and vector.get("oracle_status") == "measured"
            and vector.get("id")
        ):
            result.append(vector["id"])
    if len(set(result)) < 3:
        raise ValueError(f"{item_id}: нужно не менее трёх измеренных векторов")
    return list(dict.fromkeys(result))[:3]


def _item_frontmatter(
    text: str, heading_start: int, item_id: str
) -> tuple[int, int] | None:
    before = text[:heading_start]
    lines = before.splitlines(keepends=True)
    nonblank = [i for i, line in enumerate(lines) if line.strip()]
    if not nonblank or lines[nonblank[-1]].strip() != "---":
        return None
    closing = nonblank[-1]
    opening = next(
        (i for i in range(closing - 1, -1, -1) if lines[i].strip() == "---"),
        None,
    )
    expected_id = f"id: {item_id}"
    if opening is None or not any(
        line.strip() == expected_id for line in lines[opening + 1 : closing]
    ):
        return None
    start = sum(len(line) for line in lines[:opening])
    end = sum(len(line) for line in lines[: closing + 1])
    return start, end


def _yaml_list(values: list[str]) -> str:
    return json.dumps(values, ensure_ascii=False)


def _metadata_block(
    *,
    item_id: str,
    module: str,
    tier: str,
    status: str,
    address_bin: int,
    address_listing: int,
    source_file: str,
    reference_name: str,
    function_id: str,
    sfrs: list[str],
    variables: list[str],
    tables: list[str],
) -> str:
    fields = [
        f"id: {item_id}",
        f"module: {module}",
        f"tier: {tier}",
        f"status: {status}",
        f"address_bin: 0x{address_bin:04X}",
        f"address_listing: 0x{address_listing:04X}",
        f"source_file: {source_file}",
        f"reference_name: {reference_name}",
        f"openj7_name: {function_id}",
        "parent: null",
        "depends_on: []",
        f"sfrs: {_yaml_list(sfrs)}",
        f"vars: {_yaml_list(variables)}",
        f"tables: {_yaml_list(tables)}",
    ]
    return "---\n" + "\n".join(fields) + "\n---"


def _replace_item_metadata(
    text: str, heading_start: int, item_id: str, block: str
) -> str:
    existing = _item_frontmatter(text, heading_start, item_id)
    if existing:
        start, end = existing
        return text[:start] + block + "\n" + text[end:]
    prefix = text[:heading_start].rstrip()
    return prefix + "\n\n" + block + "\n" + text[heading_start:]


def _replace_body_lines(body: str, evidence: list[str], vector_ids: list[str]) -> str:
    body = re.sub(r"^-\s*(?:Source|Listing|BIN) evidence:.*\n?", "", body, flags=re.M)
    body = re.sub(r"^-\s*Vectors ref:.*\n?", "", body, flags=re.M | re.I)
    scope = re.search(r"^-\s*CFG branch scope:.*$", body, re.M)
    if not scope:
        raise ValueError("Нет строки CFG branch scope")
    insertion = "\n".join(evidence + [
        "- Vectors ref: " + ", ".join(f"`{value}`" for value in vector_ids)
    ])
    return body[: scope.end()] + "\n" + insertion + body[scope.end() :]


def upgrade(
    *,
    spec_path: Path,
    function_id: str,
    source_file: str,
    reference_name: str,
    tier_path: Path,
    vectors_path: Path,
    crosswalk_path: Path,
    listing_path: Path,
    binary_path: Path,
    listing_label: str,
    binary_label: str,
) -> tuple[str, int]:
    text = spec_path.read_text(encoding="utf-8")
    tier_data = _load(tier_path)
    vectors = _load(vectors_path)
    crosswalk = _load(crosswalk_path)
    assignment = next(
        (
            row
            for row in tier_data.get("assignments", [])
            if row.get("function_id") == function_id
        ),
        None,
    )
    if not assignment:
        raise ValueError(f"Нет tier assignment для {function_id}")
    tier = assignment["tier"]
    if tier not in {"A-core", "A-helper", "B", "C"}:
        raise ValueError(f"Нельзя создавать метаданные для Tier {tier}")
    if not assignment.get("entry"):
        raise ValueError(f"В tier assignment нет CFG entry для {function_id}")
    function_entry = _address(assignment["entry"])
    if crosswalk.get("function_id") != function_id:
        raise ValueError("Crosswalk относится к другой CFG-функции")
    binary_sha = hashlib.sha256(binary_path.read_bytes()).hexdigest().upper()
    module = spec_path.parent.name
    headings = list(ITEM_RE.finditer(text))
    updates = []
    for match in headings:
        item_id = match.group("item")
        body = match.group("body")
        linked_ids = _primary_function_ids(body)
        if function_id not in linked_ids:
            continue
        start, end = _scope_addresses(body, item_id)
        # Граница scope может приходиться на байт внутри инструкции; берём
        # первый instruction PC внутри собственного диапазона.
        entry = _first_scope_pc(crosswalk, start, end)
        source_start, source_end = _source_lines(crosswalk, start, end, source_file)
        listing_number, listing_bytes = _listing_row(listing_path, entry)
        status = _field(body, "Status") or "draft"
        if status not in {"draft", "reviewed", "locked"}:
            status = "draft"
        metadata = _metadata_block(
            item_id=item_id,
            module=module,
            tier=tier,
            status=status,
            address_bin=function_entry,
            address_listing=entry,
            source_file=source_file,
            reference_name=reference_name,
            function_id=function_id,
            sfrs=_resource_values(body, RESOURCE_FIELDS["sfrs"]),
            variables=_resource_values(body, RESOURCE_FIELDS["vars"]),
            tables=_resource_values(body, RESOURCE_FIELDS["tables"]),
        )
        evidence = [
            f"- Source evidence: {source_file}:{source_start}–{source_end}, pinned J7ESA source snapshot",
            f"- Listing evidence: {listing_label}:{listing_number}, PC 0x{entry:04X}, bytes {listing_bytes}",
            f"- BIN evidence: {binary_label}, SHA-256 {binary_sha}, PC 0x{entry:04X}, bytes {listing_bytes}",
        ]
        vector_ids = _vector_ids(vectors, function_id, item_id)
        updates.append((item_id, metadata, evidence, vector_ids))

    if not updates:
        raise ValueError(f"Не найдены SPEC-items для {function_id} в {spec_path}")
    for item_id, metadata, evidence, vector_ids in reversed(updates):
        match = next(
            m for m in ITEM_RE.finditer(text) if m.group("item") == item_id
        )
        body = _replace_body_lines(match.group("body"), evidence, vector_ids)
        heading_start = match.start()
        body_start = match.start("body")
        body_end = match.end("body")
        text = text[:body_start] + body + text[body_end:]
        text = _replace_item_metadata(text, heading_start, item_id, metadata)
    return text, len(updates)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", required=True, type=Path)
    parser.add_argument("--function-id", required=True)
    parser.add_argument("--source-file", required=True)
    parser.add_argument("--reference-name", required=True)
    parser.add_argument("--tier-assignment", required=True, type=Path)
    parser.add_argument("--vectors", required=True, type=Path)
    parser.add_argument("--crosswalk", required=True, type=Path)
    parser.add_argument("--listing", required=True, type=Path)
    parser.add_argument("--binary", required=True, type=Path)
    parser.add_argument("--listing-label", required=True)
    parser.add_argument("--binary-label", required=True)
    parser.add_argument("--apply", action="store_true", help="Записать результат, сохранив исходник в _generated")
    args = parser.parse_args()
    result, count = upgrade(
        spec_path=args.spec,
        function_id=args.function_id,
        source_file=args.source_file,
        reference_name=args.reference_name,
        tier_path=args.tier_assignment,
        vectors_path=args.vectors,
        crosswalk_path=args.crosswalk,
        listing_path=args.listing,
        binary_path=args.binary,
        listing_label=args.listing_label,
        binary_label=args.binary_label,
    )
    original = args.spec.read_text(encoding="utf-8")
    if result == original:
        print(f"OK: {count} items уже имеют актуальные metadata/evidence")
        return 0
    if not args.apply:
        print(f"Preview: {count} items; перед записью повторите с --apply")
        return 0
    generated_dir = args.spec.resolve().parents[1] / "_generated"
    generated_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    backup = generated_dir / f"{args.spec.stem}-before-metadata-{stamp}.md"
    backup.write_text(original, encoding="utf-8", newline="\n")
    args.spec.write_text(result, encoding="utf-8", newline="\n")
    print(f"Updated {count} items; source snapshot: {backup}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
