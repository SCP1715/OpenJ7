#!/usr/bin/env python3
"""Связывает уже измеренные branch-edge vectors с diagnostics SPEC batch."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


BATCH = {
    "MOD00_FNB284": "SPEC-diagnostics-025",
    "MOD00_FNB6F4": "SPEC-diagnostics-026",
    "MOD00_FNB765": "SPEC-diagnostics-027",
    "MOD00_FNC156": "SPEC-diagnostics-028",
    "MOD00_FNCBBC": "SPEC-diagnostics-029",
    "MOD00_FNCBFE": "SPEC-diagnostics-030",
    "MOD00_FNCC26": "SPEC-diagnostics-031",
    "MOD00_FNCFC4": "SPEC-diagnostics-032",
    "MOD00_FNB2CB": "SPEC-diagnostics-034",
    "MOD00_FNC097": "SPEC-diagnostics-035",
    "MOD00_FNCC84": "SPEC-diagnostics-037",
    "MOD00_FNCE8C": "SPEC-diagnostics-039",
    "MOD00_FNCEFB": "SPEC-diagnostics-040",
    "MOD00_FND11A": "SPEC-diagnostics-041",
    "MOD00_FND1E1": "SPEC-diagnostics-042",
    "MOD00_FND967": "SPEC-diagnostics-044",
    "MOD00_FNDA50": "SPEC-diagnostics-045",
    "MOD00_FNC0C2": "SPEC-diagnostics-036",
    "MOD00_FNCE75": "SPEC-diagnostics-038",
    "MOD00_FND251": "SPEC-diagnostics-043",
}


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--source",
        type=Path,
        default=Path("docs/spec/_generated/all-tier-a-branch-vectors.generated.json"),
    )
    parser.add_argument(
        "--target", type=Path, default=Path("docs/spec/diagnostics/vectors.json")
    )
    parser.add_argument(
        "--cfg", type=Path, default=Path("docs/spec/_generated/cfg.json")
    )
    args = parser.parse_args()

    source = read_json(args.source)
    target = read_json(args.target)
    cfg = read_json(args.cfg)
    selected: dict[str, list[dict[str, Any]]] = {function_id: [] for function_id in BATCH}
    for vector in source.get("vectors", []):
        function_id = vector.get("function_id")
        if function_id not in selected:
            continue
        if vector.get("oracle_status") != "measured":
            continue
        if vector.get("branch_validation", {}).get("matches") is not True:
            continue
        selected[function_id].append(vector)

    functions = {row["id"]: row for row in cfg.get("functions", [])}
    existing = {
        vector.get("id"): vector for vector in target.get("vectors", [])
        if vector.get("id")
    }
    appended: list[dict[str, Any]] = []
    for function_id, item_id in BATCH.items():
        vectors = selected[function_id]
        if not vectors:
            raise SystemExit(f"{function_id}: no measured branch vectors")
        fn = functions.get(function_id)
        if not fn:
            raise SystemExit(f"{function_id}: missing from cfg.json")
        required_edges = {
            f"{block['id']}->{edge['to']}"
            for block in fn.get("blocks", [])
            for edge in block.get("successors", [])
            if edge.get("kind") == "branch"
        }
        observed_edges = {str(vector.get("branch", "")) for vector in vectors}
        missing = sorted(required_edges - observed_edges)
        if missing:
            raise SystemExit(f"{function_id}: uncovered CFG branch edges: {missing}")
        for vector in vectors:
            vector_id = vector.get("id")
            if not vector_id:
                raise SystemExit("missing vector ID")
            if vector_id in existing:
                previous = existing[vector_id]
                previous_items = set(previous.get("spec_items", []))
                if previous.get("spec_item"):
                    previous_items.add(previous["spec_item"])
                if item_id in previous_items and previous.get("function_id") == function_id:
                    continue
                raise SystemExit(f"vector ID already belongs elsewhere: {vector_id}")
            row = dict(vector)
            row["spec_item"] = item_id
            appended.append(row)
            existing[vector_id] = row

    target["vectors"].extend(appended)
    args.target.write_text(
        json.dumps(target, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    for function_id, item_id in BATCH.items():
        linked = sum(1 for vector in target["vectors"] if vector.get("spec_item") == item_id)
        print(f"{function_id} -> {item_id}: {linked} linked measured edges")
    print(f"appended={len(appended)} total={len(target['vectors'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
