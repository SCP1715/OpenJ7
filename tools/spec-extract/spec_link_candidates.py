#!/usr/bin/env python3
"""Ищет кандидаты CFG-связей по адресам, явно упомянутым в SPEC-item."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

from _common import GENERATED, read_json, write_json


ITEM_PATTERN = re.compile(
    r"^### `(?P<item>SPEC-[^`]+)`[^\n]*\n(?P<body>.*?)(?=^### `SPEC-|\Z)",
    re.M | re.S,
)
ADDRESS_PATTERN = re.compile(r"(?<![0-9A-Fa-f])0x(?P<address>[0-9A-Fa-f]{4})(?![0-9A-Fa-f])")
PC_ADDRESS_PATTERN = re.compile(r"0x(?P<address>[0-9A-Fa-f]{4,8})")
CFG_ID_PATTERN = re.compile(r"\bMOD\d+_FN[0-9A-F]+\b", re.I)


def _pc_addresses(value: Any) -> set[str]:
    found: set[str] = set()
    if isinstance(value, dict):
        for key, nested in value.items():
            key_text = str(key)
            if key_text.casefold() in {"pc", "program_counter"}:
                match = PC_ADDRESS_PATTERN.search(str(nested))
                if match:
                    found.add(f"0X{int(match.group('address'), 16) & 0xFFFF:04X}")
                elif isinstance(nested, int):
                    found.add(f"0X{nested & 0xFFFF:04X}")
            elif re.search(r"(?i)pc[_:-]?0x", key_text):
                match = PC_ADDRESS_PATTERN.search(key_text)
                if match:
                    found.add(f"0X{int(match.group('address'), 16) & 0xFFFF:04X}")
            found.update(_pc_addresses(nested))
    elif isinstance(value, list):
        for nested in value:
            found.update(_pc_addresses(nested))
    return found


def inspect(cfg: dict[str, Any], spec_root: Path) -> dict[str, Any]:
    functions = {item["id"]: item for item in cfg.get("functions", [])}
    address_owners: dict[str, set[str]] = defaultdict(set)
    for function_id, function in functions.items():
        for block in function.get("blocks", []):
            for address in block.get("instructions", []):
                address_owners[address.upper()].add(function_id)

    module_specs = [
        (path, path.read_text(encoding="utf-8"))
        for path in sorted(spec_root.glob("*/SPEC.md"))
        if path.parent.name not in {"unassigned", "_generated"}
    ]
    vectors_by_item: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for vector_path in sorted(spec_root.glob("*/vectors.json")):
        document = json.loads(vector_path.read_text(encoding="utf-8-sig"))
        for vector in document.get("vectors", document.get("reference_bin_vectors", [])):
            item_ids = set(vector.get("spec_items", []))
            if vector.get("spec_item"):
                item_ids.add(vector["spec_item"])
            observed: set[str] = set()
            for field in ("observations", "observed"):
                observed.update(_pc_addresses(vector.get(field, [])))
            observed = sorted(observed)
            if not observed:
                continue
            record = {"id": vector.get("id", ""), "addresses": observed}
            for item_id in item_ids:
                vectors_by_item[item_id].append(record)

    explicit_links: set[str] = set()
    for _, text in module_specs:
        for match in ITEM_PATTERN.finditer(text):
            body = match.group("body")
            link_match = re.search(r"^-\s*(?:CFG Functions|Function ID):\s*(.*?)\s*$", body, re.M)
            if link_match:
                explicit_links.update(
                    function_id.upper() for function_id in CFG_ID_PATTERN.findall(link_match.group(1))
                    if function_id.upper() in functions
                )

    module_items = []
    for path, text in module_specs:
        for match in ITEM_PATTERN.finditer(text):
            body = match.group("body")
            mentioned = sorted({("0x" + m.group("address")).upper() for m in ADDRESS_PATTERN.finditer(body)})
            matched: dict[str, set[str]] = defaultdict(set)
            for address in mentioned:
                for function_id in address_owners.get(address, set()):
                    matched[function_id].add(address)

            observed: dict[str, list[dict[str, Any]]] = defaultdict(list)
            observed_addresses: dict[str, set[str]] = defaultdict(set)
            for vector in vectors_by_item.get(match.group("item"), []):
                for address in vector["addresses"]:
                    for function_id in address_owners.get(address, set()):
                        observed[function_id].append({"id": vector["id"], "address": address})
                        observed_addresses[function_id].add(address)

            candidates = []
            for function_id in set(matched) | set(observed):
                addresses = matched.get(function_id, set())
                entry = functions[function_id].get("entry", "").upper()
                observed_entries = {address.upper() for address in observed_addresses.get(function_id, set())}
                candidates.append({
                    "function_id": function_id,
                    "entry": entry,
                    "matched_addresses": sorted(addresses),
                    "entry_mentioned": entry in addresses,
                    "observed_pc_addresses": sorted(observed_addresses.get(function_id, set())),
                    "observed_entry_pc": entry in observed_entries,
                    "observed_pc_vectors": sorted(observed.get(function_id, []), key=lambda item: (item["id"], item["address"])),
                    "already_linked": function_id in explicit_links,
                })
            candidates.sort(key=lambda item: (
                not item["entry_mentioned"], not item["observed_entry_pc"],
                -len(item["observed_pc_vectors"]), -len(item["matched_addresses"]), item["function_id"]
            ))
            module_items.append({
                "module": path.parent.name,
                "item_id": match.group("item"),
                "file": path.relative_to(spec_root).as_posix(),
                "mentioned_code_addresses": mentioned,
                "candidates": candidates,
            })

    mentioned_functions = {
        candidate["function_id"]
        for item in module_items
        for candidate in item["candidates"]
        if candidate["matched_addresses"]
    }
    observed_functions = {
        candidate["function_id"]
        for item in module_items
        for candidate in item["candidates"]
        if candidate["observed_pc_vectors"]
    }
    return {
        "schema": "openj7-spec-link-candidates/v2",
        "cfg_function_count": len(functions),
        "module_spec_item_count": len(module_items),
        "explicitly_linked_cfg_function_count": len(explicit_links),
        "cfg_functions_mentioned_by_module_specs": len(mentioned_functions),
        "cfg_functions_with_observed_pc_vectors": len(observed_functions),
        "unmentioned_cfg_functions": sorted(set(functions) - mentioned_functions),
        "items": module_items,
        "warning": "Текстовые совпадения и PC из записанных наблюдений — только кандидаты; перед ручной связью проверьте владельца контракта и точную семантику трассы. Breakpoint-планы не считаются наблюдением. Автоматическая запись CFG Functions не выполняется.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cfg", type=Path, default=GENERATED / "cfg.json")
    parser.add_argument("--spec-root", type=Path, default=GENERATED.parent)
    parser.add_argument("--out", type=Path, default=GENERATED / "spec-link-candidates.json")
    args = parser.parse_args()
    result = inspect(read_json(args.cfg), args.spec_root)
    write_json(args.out, result)
    print(
        f"CFG functions: {result['cfg_function_count']}; module SPEC items: "
        f"{result['module_spec_item_count']}; explicit links: "
        f"{result['explicitly_linked_cfg_function_count']}; text candidates: "
        f"{result['cfg_functions_mentioned_by_module_specs']}; functions with observed PC: "
        f"{result['cfg_functions_with_observed_pc_vectors']}"
    )
    print(f"Candidate report: {args.out}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
