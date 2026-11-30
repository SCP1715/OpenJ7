#!/usr/bin/env python3
"""Собирает контракт для измеренного follow-up CFG пакета output-drivers."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from _common import GENERATED, atomic_write, read_disasm, read_json
from diagnostics_pending_spec_gen import render_item


def main() -> int:
    work = Path(__file__).resolve().parents[2]
    roster_path = work / "docs/spec/output-driver-followup-roster.json"
    roster = read_json(roster_path)
    record = roster["functions"][0]
    function_id = record["function_id"]
    item_id = "SPEC-output-followup-001"
    spec_path = work / "docs/spec/output-drivers-followup/SPEC.md"
    if spec_path.exists():
        raise ValueError(f"SPEC already exists: {spec_path}")

    cfg_rows = {row["id"]: row for row in read_json(GENERATED / "cfg.json")["functions"]}
    linkage_rows = {
        row["function_id"]: row
        for row in read_json(GENERATED / "source-linkage-batch.json")["functions"]
    }
    tiers = {
        row["function_id"]: row["tier"]
        for row in read_json(GENERATED / "tier-assignment.json")["assignments"]
    }
    sfr = read_json(GENERATED / "sfr_map.json")
    sfr_by_addr = {int(row["address"]): "/".join(row.get("names", [])) for row in sfr.get("sfr", [])}
    bit_by_addr = {int(row["bit_address"]): "/".join(row.get("names", [])) for row in sfr.get("sfr_bits", [])}
    image = read_json(GENERATED / "source-image-audit.json")
    reference_hash = str(image.get("reference_bin_sha256", "")).upper()
    if not reference_hash:
        reference_hash = str(image.get("reference_bin", {}).get("sha256", "")).upper()
    vectors = read_json(work / "docs/spec/output-drivers-followup/vectors.json")["vectors"]
    text = render_item(
        function_id=function_id,
        item_id=item_id,
        title="короткий расчётный переход 0x49D1",
        neutral_name="output_followup_49d1",
        fn=cfg_rows[function_id],
        disasm_by_pc={row["address"]: row for row in read_disasm(GENERATED / "disasm.lst")},
        linkage=linkage_rows[function_id],
        vectors=vectors,
        tier=tiers[function_id],
        sfr_by_addr=sfr_by_addr,
        bit_by_addr=bit_by_addr,
        reference_hash=reference_hash,
        module_name="output-drivers-followup",
    )
    atomic_write(spec_path, "# Output drivers — дополнение\n\n" + text)
    print(f"{item_id}: {function_id}; status rendered from {len(vectors)} measured vectors")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
