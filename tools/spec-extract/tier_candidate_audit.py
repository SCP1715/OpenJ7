#!/usr/bin/env python3
"""Показывает покрытие и признаки для ручного назначения Tier по CFG-функциям."""

from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path

from _common import GENERATED


ITEM_RE = re.compile(
    r"^### `(?P<item>SPEC-[^`]+)`[^\n]*\n(?P<body>.*?)(?=^### `SPEC-|\Z)",
    re.M | re.S,
)
FIELD_RE = {
    key: re.compile(rf"<!-- SEMANTIC:{key}:BEGIN -->(.*?)<!-- SEMANTIC:{key}:END -->", re.S)
    for key in ("contract", "algorithm")
}


def _field(body: str, key: str) -> str:
    match = FIELD_RE[key].search(body)
    return match.group(1).strip() if match else ""


def collect(spec_root: Path, cfg: dict, ram_audit: dict) -> list[dict]:
    functions = {fn["id"]: fn for fn in cfg["functions"]}
    roots = {"reset": set(), "vector": set()}
    for fn in cfg["functions"]:
        for root in fn.get("vector_roots", []):
            (roots["reset"] if root == "0x0000" else roots["vector"]).add(fn["id"])

    records: dict[str, list[dict]] = defaultdict(list)
    for path in spec_root.glob("*/SPEC.md"):
        if path.parent.name == "unassigned":
            continue
        text = path.read_text(encoding="utf-8")
        vector_path = path.parent / "vectors.json"
        vectors = json.loads(vector_path.read_text(encoding="utf-8-sig")).get("vectors", []) if vector_path.exists() else []
        for match in ITEM_RE.finditer(text):
            body = match.group("body")
            link = re.search(r"^-\s*(?:CFG Functions|Function ID):\s*(.*?)\s*$", body, re.M)
            linked_ids = re.findall(r"\bMOD\d+_FN[0-9A-F]+\b", link.group(1), re.I) if link else []
            for function_id in linked_ids:
                item_id = match.group("item")
                attached = [
                    vector for vector in vectors
                    if vector.get("oracle_status") == "measured"
                    and function_id in ({vector.get("function_id")} | set(vector.get("function_ids", [])))
                    and item_id in ({vector.get("spec_item")} | set(vector.get("spec_items", [])))
                ]
                records[function_id].append({
                    "item_id": item_id,
                    "path": path.relative_to(spec_root).as_posix(),
                    "contract_chars": len(_field(body, "contract")),
                    "algorithm_chars": len(_field(body, "algorithm")),
                    "vectors": len({v.get("id") for v in attached}),
                    "status": (re.search(r"^-\s*Status:\s*(draft|reviewed|locked)", body, re.M | re.I) or [None, "draft"])[1],
                    "tier": (re.search(r"^-\s*Tier:\s*([ABC])", body, re.M | re.I) or [None, "?"])[1],
                    "source_evidence": bool(re.search(r"^-\s*Source evidence:", body, re.M | re.I)),
                    "listing_evidence": bool(re.search(r"^-\s*Listing evidence:", body, re.M | re.I)),
                    "bin_evidence": bool(re.search(r"^-\s*BIN evidence:", body, re.M | re.I)),
                })

    state_access: dict[str, set[str]] = defaultdict(set)
    for cell in ram_audit.get("memory_cells", []):
        for function_id in cell.get("writer_function_ids", []):
            state_access[function_id].add("write")
        for function_id in cell.get("reader_function_ids", []):
            state_access[function_id].add("read")

    rows = []
    for function_id, fn in functions.items():
        items = records.get(function_id, [])
        rows.append({
            "function_id": function_id,
            "entry": fn.get("entry"),
            "vector_roots": fn.get("vector_roots", []),
            "blocks": len(fn.get("blocks", [])),
            "branch_blocks": sum(any(edge.get("kind") == "branch" for edge in block.get("successors", [])) for block in fn.get("blocks", [])),
            "calls": len(fn.get("calls", [])) + len(fn.get("tail_calls", [])),
            "shared_ram_access": sorted(state_access.get(function_id, set())),
            "items": items,
            "item_count": len(items),
            "all_items_substantive": bool(items) and all(i["contract_chars"] >= 80 and i["algorithm_chars"] >= 80 for i in items),
            "all_items_have_evidence": bool(items) and all(i["source_evidence"] and i["listing_evidence"] and i["bin_evidence"] for i in items),
            "measured_vectors": sum(i["vectors"] for i in items),
        })
    return rows


def main() -> int:
    spec_root = GENERATED.parent
    cfg = json.loads((GENERATED / "cfg.json").read_text(encoding="utf-8"))
    ram_audit = json.loads((GENERATED / "source-ram-owner-audit.json").read_text(encoding="utf-8"))
    for row in collect(spec_root, cfg, ram_audit):
        if row["all_items_substantive"] and row["measured_vectors"]:
            items = ",".join(f"{i['item_id']}:{i['vectors']}v" for i in row["items"])
            print(
                f"{row['function_id']} entry={row['entry']} roots={','.join(row['vector_roots']) or '-'} "
                f"blocks={row['blocks']} branches={row['branch_blocks']} calls={row['calls']} "
                f"shared={','.join(row['shared_ram_access']) or '-'} items={items} "
                f"evidence={'yes' if row['all_items_have_evidence'] else 'no'}"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
