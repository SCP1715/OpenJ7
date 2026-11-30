#!/usr/bin/env python3
"""Публикует final-batch SPEC только при полном measured evidence."""

from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

from _common import GENERATED, atomic_write, read_disasm, read_json
from diagnostics_pending_spec_gen import render_item


WORK = Path(__file__).resolve().parents[2]
SPEC = WORK / "docs/spec"
MANIFEST = GENERATED / "ff-final/roster.json"


def validate_vectors(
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
        and row.get("oracle_status") == "measured"
    ]
    minimum = 3 if tier == "A-core" else 1
    if len(item_vectors) < minimum:
        raise ValueError(f"{function_id}: {len(item_vectors)}/{minimum} measured vectors")
    for vector in item_vectors:
        branch_result = vector.get("branch_validation", {}).get("matches")
        outcome_result = vector.get("outcome_validation", {}).get("matches")
        if branch_result is False or outcome_result is False:
            raise ValueError(f"{function_id}/{vector.get('id')}: oracle mismatch")

    required = {
        f"{block['id']}->{edge['to']}"
        for block in fn.get("blocks", [])
        for edge in block.get("successors", [])
        if edge.get("kind") in {"branch", "fallthrough"}
        and any(other.get("kind") == "branch" for other in block.get("successors", []))
    }
    observed = {row.get("branch") for row in item_vectors if row.get("branch")}
    missing = sorted(required - observed)
    if missing:
        raise ValueError(f"{function_id}: missing measured CFG successors {missing}")


def main() -> int:
    manifest = read_json(MANIFEST)
    cfg = read_json(GENERATED / "cfg.json")
    cfg_functions = {row["id"]: row for row in cfg["functions"]}
    disasm_by_pc = {row["address"]: row for row in read_disasm(GENERATED / "disasm.lst")}
    linkage_rows = {
        row["function_id"]: row
        for row in read_json(GENERATED / "source-linkage-batch.json")["functions"]
    }
    tiers = {
        row["function_id"]: row["tier"]
        for row in read_json(GENERATED / "tier-assignment.json")["assignments"]
    }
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
        raise ValueError("reference BIN SHA-256 is absent")

    by_module: dict[str, list[str]] = defaultdict(list)
    for row in manifest["functions"]:
        fid = row["function_id"]
        module = row["module"]
        item_id = row["item_id"]
        path = SPEC / module / "SPEC.md"
        vector_path = SPEC / module / "vectors.json"
        if not path.is_file() or not vector_path.is_file():
            raise ValueError(f"missing module artifacts for {fid}")
        text = path.read_text(encoding="utf-8")
        if re.search(rf"^id:\s*{re.escape(item_id)}\s*$", text, re.M):
            raise ValueError(f"duplicate SPEC item {item_id}")
        vectors_doc = read_json(vector_path)
        vectors = vectors_doc.get("vectors", vectors_doc.get("reference_bin_vectors", []))
        tier = tiers[fid]
        fn = cfg_functions[fid]
        validate_vectors(fid, item_id, tier, fn, vectors)
        addition = render_item(
            function_id=fid,
            item_id=item_id,
            title=f"Контракт функции по адресу {fn['entry']}",
            neutral_name="REF_ROUTINE_" + fid.rsplit("FN", 1)[1],
            fn=fn,
            disasm_by_pc=disasm_by_pc,
            linkage=linkage_rows[fid],
            vectors=vectors,
            tier=tier,
            sfr_by_addr=sfr_by_addr,
            bit_by_addr=bit_by_addr,
            reference_hash=reference_hash,
            module_name=module,
        )
        match = re.search(r"^- Status: (locked|reviewed|draft)$", addition, re.M)
        expected = "locked" if tier == "A-core" else "reviewed"
        if not match or match.group(1) != expected:
            raise ValueError(f"{fid}: generated status is not {expected}")
        by_module[module].append(addition)

    # Сначала полностью проверить пакет, затем дописать module SPEC файлы.
    for module, additions in sorted(by_module.items()):
        path = SPEC / module / "SPEC.md"
        original = path.read_text(encoding="utf-8")
        atomic_write(path, original.rstrip() + "\n\n" + "\n".join(additions))
    print(
        f"applied={len(manifest['functions'])}; "
        + ", ".join(f"{module}:{len(items)}" for module, items in sorted(by_module.items()))
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
