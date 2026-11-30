#!/usr/bin/env python3
"""Render the flat Tier-A ledger for reset/interrupt shared IDATA cells."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_INPUT = ROOT / "docs/spec/_generated/source-ram-owner-audit.json"
DEFAULT_OUTPUT = ROOT / "docs/spec/reset-and-startup/shared-state-unresolved-cells.md"


def render(source: Path) -> str:
    audit = json.loads(source.read_text(encoding="utf-8-sig"))
    cells = [
        row for row in audit["memory_cells"]
        if row.get("cross_root_dataflow_candidate")
    ]
    expected = audit["cross_root_dataflow_candidate_count"]
    if len(cells) != expected:
        raise ValueError(f"cross-root cell count mismatch: {len(cells)} != {expected}")
    owner_ids = {
        function_id
        for row in cells
        for field in ("reader_function_ids", "writer_function_ids")
        for function_id in row.get(field, [])
    }

    lines = [
        "# OQ-RESET-019 — unresolved reset/interrupt shared-state cells",
        "",
        "Generated flat inventory from `_generated/source-ram-owner-audit.json`;",
        f"{len(cells)} cells, {len(owner_ids)} distinct mapped CFG owners.",
        "This is an ownership-candidate set, not a claim that each cell is a race.",
        "Every row remains Tier A until its software lifecycle contract is closed.",
        "Static reader/writer IDs and root contexts are mapped. Per-cell reset/init",
        "value, lifetime across root handoffs, writer precedence, and reachable",
        "interleavings still need the joined source→CFG→listing→reference-BIN proof.",
        "Natural event reachability and target timing are separate Tier-B OQs.",
        "",
        "| Cell | Alias(es) | Readers (CFG function IDs) | Writers (CFG function IDs) | Roots / handoff | Tier-A remainder |",
        "|---|---|---|---|---|---|",
    ]
    for row in sorted(cells, key=lambda item: int(item["storage_address"], 16)):
        address = row["storage_address"]
        cell_name = f"IDATA[{address}]"
        aliases = ", ".join(f"`{name}`" for name in row.get("symbol_aliases", [])) or "—"
        readers = ", ".join(f"`{name}`" for name in row.get("reader_function_ids", [])) or "—"
        writers = ", ".join(f"`{name}`" for name in row.get("writer_function_ids", [])) or "—"
        roots = ", ".join(row.get("root_contexts", [])) or "—"
        directions = ", ".join(row.get("cross_root_handoff_directions", [])) or "—"
        lines.append(
            f"| `{cell_name}` | {aliases} | {readers} | {writers} | "
            f"{roots}; {directions} | Reset/init value per handoff; cross-root lifetime, "
            "precedence and transition semantics. |"
        )
    lines.extend([
        "",
        "## Facet classification",
        "",
        "- Writer/reader function ownership and root membership: statically mapped in the generated audit; this is not dynamic proof.",
        "- Initialization/reset: the full per-cell initial-value and first-writer relation is not yet joined to the cross-root ledger.",
        "- Lifetime/precedence: Tier A and unresolved for each row above; describe which value can be observed after each admitted interleaving.",
        "- Natural reachability, physical timing and board behavior: not part of these Tier-A software-cell claims; see `OQ-RESET-016/017/018`.",
        "- Closure requires each row to be resolved, explicitly excluded with source/BIN evidence, or split into a narrower named Tier-A item. Do not infer races from candidate membership.",
        "",
    ])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(render(args.input), encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
