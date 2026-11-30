#!/usr/bin/env python3
"""Создаёт module SPEC items только после полного измерения FF batch."""

from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

from _common import GENERATED, atomic_write, read_disasm, read_json
from diagnostics_pending_spec_gen import render_item
from ff_batch_prepare import BATCH, WORK, function_id_to_item


SPEC = WORK / "docs/spec"


def require_measured_edges(
    function_id: str,
    item_id: str,
    tier: str,
    fn: dict[str, Any],
    vectors: list[dict[str, Any]],
) -> None:
    item_vectors = [
        row for row in vectors
        if row.get("function_id") == function_id
        and row.get("spec_item") == item_id
    ]
    measured = [row for row in item_vectors if row.get("oracle_status") == "measured"]
    if len(measured) < (3 if tier == "A-core" else 1):
        raise ValueError(
            f"{function_id}: insufficient measured item vectors ({len(measured)})"
        )
    failed = [
        row["id"] for row in measured
        if row.get("branch_validation", {}).get("matches") is not True
    ]
    if failed:
        raise ValueError(f"{function_id}: branch oracle mismatch: {', '.join(failed)}")
    required = {
        f"{block['id']}->{edge['to']}"
        for block in fn.get("blocks", [])
        for edge in block.get("successors", [])
        if edge.get("kind") in {"branch", "fallthrough"}
        and any(other.get("kind") == "branch" for other in block.get("successors", []))
    }
    observed = {row.get("branch") for row in measured}
    missing = sorted(required - observed)
    if missing:
        raise ValueError(f"{function_id}: missing measured CFG successors: {missing}")


def main() -> int:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from _common import read_json

    cfg = read_json(GENERATED / "cfg.json")
    cfg_functions = {row["id"]: row for row in cfg["functions"]}
    disasm_by_pc = {row["address"]: row for row in read_disasm(GENERATED / "disasm.lst")}
    linkage_doc = read_json(GENERATED / "source-linkage-batch.json")
    linkage_rows = {row["function_id"]: row for row in linkage_doc["functions"]}
    tier_doc = read_json(GENERATED / "tier-assignment.json")
    tiers = {row["function_id"]: row["tier"] for row in tier_doc["assignments"]}
    sfr_doc = read_json(GENERATED / "sfr_map.json")
    sfr_by_addr = {
        int(row["address"]): "/".join(row.get("names", []))
        for row in sfr_doc.get("sfr", [])
    }
    bit_by_addr = {
        int(row["bit_address"]): "/".join(row.get("names", []))
        for row in sfr_doc.get("sfr_bits", [])
    }
    image = read_json(GENERATED / "source-image-audit.json")
    reference_hash = str(image.get("reference_bin_sha256", "")).upper()
    if not reference_hash:
        reference_hash = str(image.get("reference_bin", {}).get("sha256", "")).upper()
    if not reference_hash:
        raise ValueError("reference BIN SHA-256 is absent from source-image-audit.json")

    by_module: dict[str, list[str]] = defaultdict(list)
    for function_id, module, title in BATCH:
        item_id = function_id_to_item(function_id)
        spec_path = SPEC / module / "SPEC.md"
        vector_path = SPEC / module / "vectors.json"
        if not spec_path.is_file() or not vector_path.is_file():
            raise ValueError(f"{module}: SPEC.md or vectors.json is absent")
        vectors_doc = read_json(vector_path)
        vectors = vectors_doc.get("vectors", vectors_doc.get("reference_bin_vectors", []))
        fn = cfg_functions[function_id]
        require_measured_edges(function_id, item_id, tiers[function_id], fn, vectors)

        existing = spec_path.read_text(encoding="utf-8")
        if re.search(rf"^id:\s*{re.escape(item_id)}\s*$", existing, re.M):
            raise ValueError(f"{spec_path}: item {item_id} already exists")
        generated = render_item(
            function_id=function_id,
            item_id=item_id,
            title=title,
            neutral_name="REF_ROUTINE_" + function_id.rsplit("FN", 1)[1],
            fn=fn,
            disasm_by_pc=disasm_by_pc,
            linkage=linkage_rows[function_id],
            vectors=vectors,
            tier=tiers[function_id],
            sfr_by_addr=sfr_by_addr,
            bit_by_addr=bit_by_addr,
            reference_hash=reference_hash,
            module_name=module,
        )
        status_match = re.search(r"^- Status: (locked|reviewed|draft)$", generated, re.M)
        expected_status = "locked" if tiers[function_id] == "A-core" else "reviewed"
        if not status_match or status_match.group(1) != expected_status:
            raise ValueError(
                f"{function_id}: generated status {status_match.group(1) if status_match else 'missing'}, "
                f"expected {expected_status}"
            )
        by_module[module].append(generated)

    # До этой точки проверены все функции; теперь пакет записывается целиком.
    for module, additions in sorted(by_module.items()):
        path = SPEC / module / "SPEC.md"
        original = path.read_text(encoding="utf-8")
        text = original.rstrip() + "\n\n" + "\n".join(additions)
        atomic_write(path, text)
    print(
        "applied=" + str(len(BATCH)) + "; "
        + ", ".join(f"{module}:{len(rows)}" for module, rows in sorted(by_module.items()))
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
