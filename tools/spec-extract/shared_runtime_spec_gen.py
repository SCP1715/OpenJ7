#!/usr/bin/env python3
"""Формирует пять первых function contracts shared-runtime batch."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from _common import GENERATED, atomic_write, read_disasm, read_json
from diagnostics_pending_spec_gen import render_item


def main() -> int:
    work = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--roster", type=Path, default=work / "docs/spec/shared-runtime-roster.json")
    parser.add_argument("--spec", type=Path, default=work / "docs/spec/shared-runtime/SPEC.md")
    parser.add_argument("--cfg", type=Path, default=GENERATED / "cfg.json")
    parser.add_argument("--disasm", type=Path, default=GENERATED / "disasm.lst")
    parser.add_argument("--linkage", type=Path, default=GENERATED / "source-linkage-batch.json")
    parser.add_argument("--tiers", type=Path, default=GENERATED / "tier-assignment.json")
    parser.add_argument("--sfr", type=Path, default=GENERATED / "sfr_map.json")
    parser.add_argument("--vectors", type=Path, default=work / "docs/spec/shared-runtime/vectors.json")
    parser.add_argument("--bin-audit", type=Path, default=GENERATED / "source-image-audit.json")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()

    roster = read_json(args.roster)
    item_map = read_json(GENERATED / "shared-runtime-branch-scenarios.json")["item_map"]
    functions = {row["function_id"]: row for row in roster["functions"]}
    cfg_rows = {row["id"]: row for row in read_json(args.cfg).get("functions", [])}
    disasm = {row["address"]: row for row in read_disasm(args.disasm)}
    linkage = {row["function_id"]: row for row in read_json(args.linkage).get("functions", [])}
    tiers = {row["function_id"]: row["tier"] for row in read_json(args.tiers).get("assignments", [])}
    vectors = read_json(args.vectors).get("vectors", [])
    sfr = read_json(args.sfr)
    image = read_json(args.bin_audit)
    reference_hash = str(image.get("reference_bin_sha256", "")).upper()
    if not reference_hash:
        reference_hash = str(image.get("reference_bin", {}).get("sha256", "")).upper()
    if not reference_hash:
        raise ValueError("source-image-audit.json lacks pinned reference BIN hash")
    sfr_by_addr = {int(row["address"]): "/".join(row.get("names", [])) for row in sfr.get("sfr", [])}
    bit_by_addr = {int(row["bit_address"]): "/".join(row.get("names", [])) for row in sfr.get("sfr_bits", [])}

    spec_text = args.spec.read_text(encoding="utf-8") if args.spec.is_file() else "# Shared runtime — function contracts\n"
    existing = set(re.findall(r"^id:\s*(SPEC-[^\s]+)\s*$", spec_text, re.M))
    additions: list[str] = []
    for record in item_map:
        function_id = record["function_id"]
        item_id = record["item_id"]
        if item_id in existing:
            raise ValueError(f"SPEC item already exists: {item_id}")
        title = f"общий вычислительный узел 0x{function_id[-4:]}"
        neutral_name = f"shared_node_{function_id[-4:].lower()}"
        additions.append(render_item(
            function_id=function_id,
            item_id=item_id,
            title=title,
            neutral_name=neutral_name,
            fn=cfg_rows[function_id],
            disasm_by_pc=disasm,
            linkage=linkage[function_id],
            vectors=vectors,
            tier=tiers[function_id],
            sfr_by_addr=sfr_by_addr,
            bit_by_addr=bit_by_addr,
            reference_hash=reference_hash,
            module_name="shared-runtime",
        ))

    addition_text = "\n".join(additions)
    if args.apply:
        atomic_write(args.spec, spec_text.rstrip() + "\n\n" + addition_text)
    else:
        sys.stdout.write(addition_text)
    print("items=" + str(len(additions)) + "; statuses=" + ", ".join(
        f"{record['item_id']}:{re.search(r'(?m)^- Status: ([A-Za-z-]+)$', text).group(1)}"
        for record, text in zip(item_map, additions, strict=True)
    ), file=sys.stderr)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
