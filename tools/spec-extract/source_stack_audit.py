#!/usr/bin/env python3
"""Строит проверяемый stack-кандидат из pinned ASM-сборки ASEM-51."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

from _common import GENERATED, atomic_write, read_json, sha256
from cfg import build as build_cfg
from mcs51 import reachable_disassembly
from source_image_audit import (
    DEFAULT_ASEM_ROOT,
    DEFAULT_SOURCE_ROOT,
    assemble_candidate,
)
from stack_audit import analyze as analyze_stack


FLASH_BYTES = 0x10000
_IGNORED_PARTS = {".git", "__pycache__"}


def image_from_memory(memory: dict[int, int]) -> bytes:
    """Проверяет полный HEX-образ, не заполняя отсутствующие байты догадкой."""
    outside = sorted(address for address in memory if not 0 <= address < FLASH_BYTES)
    missing_count = FLASH_BYTES - len(memory)
    if outside or missing_count:
        examples = sorted(set(range(FLASH_BYTES)) - memory.keys())[:8]
        raise ValueError(
            "Ожидался полностью заданный 64-КиБ ASEM HEX: "
            f"missing={missing_count}; outside={outside[:8]}; "
            f"missing_examples={[f'0x{address:04X}' for address in examples]}"
        )
    if len(memory) != FLASH_BYTES:
        raise ValueError("HEX содержит повторные/неоднозначные адреса вне модели dict")
    return bytes(memory[address] for address in range(FLASH_BYTES))


def source_tree_digest(source_root: Path) -> tuple[str, int]:
    """Хеширует относительные имена и содержимое всей pinned source-папки."""
    if not source_root.is_dir():
        raise FileNotFoundError(source_root)
    files = sorted(
        path for path in source_root.rglob("*")
        if path.is_file() and not (_IGNORED_PARTS & set(path.relative_to(source_root).parts))
    )
    digest = hashlib.sha256()
    for path in files:
        relative = path.relative_to(source_root).as_posix().encode("utf-8")
        content = path.read_bytes()
        digest.update(len(relative).to_bytes(4, "big"))
        digest.update(relative)
        digest.update(len(content).to_bytes(8, "big"))
        digest.update(content)
    return digest.hexdigest().upper(), len(files)


def compare_stack_audits(
    source: dict[str, Any], reference: dict[str, Any], reference_hash: str
) -> dict[str, Any]:
    """Сверяет корни и глубины функций двух независимых стековых проходов."""
    source_stack = source["stack_audit"]
    source_functions = {row["id"]: row for row in source_stack["functions"]}
    reference_functions = {row["id"]: row for row in reference["functions"]}
    common_ids = set(source_functions) & set(reference_functions)
    function_differences = [
        {
            "id": function_id,
            "source_bytes": source_functions[function_id]["direct_cfg_peak_candidate_bytes"],
            "reference_bytes": reference_functions[function_id]["direct_cfg_peak_candidate_bytes"],
        }
        for function_id in sorted(common_ids)
        if source_functions[function_id]["direct_cfg_peak_candidate_bytes"]
        != reference_functions[function_id]["direct_cfg_peak_candidate_bytes"]
    ]
    source_roots = {row["name"]: row for row in source_stack["roots"]}
    reference_roots = {row["name"]: row for row in reference["roots"]}
    common_roots = set(source_roots) & set(reference_roots)
    root_differences = [
        {
            "name": root_name,
            "source_bytes": source_roots[root_name]["direct_cfg_peak_candidate_bytes"],
            "reference_bytes": reference_roots[root_name]["direct_cfg_peak_candidate_bytes"],
            "source_entry": source_roots[root_name]["entry"],
            "reference_entry": reference_roots[root_name]["entry"],
        }
        for root_name in sorted(common_roots)
        if source_roots[root_name]["direct_cfg_peak_candidate_bytes"]
        != reference_roots[root_name]["direct_cfg_peak_candidate_bytes"]
    ]
    root_entry_differences = [
        {
            "name": root_name,
            "source_entry": source_roots[root_name]["entry"],
            "reference_entry": reference_roots[root_name]["entry"],
        }
        for root_name in sorted(common_roots)
        if source_roots[root_name]["entry"] != reference_roots[root_name]["entry"]
    ]
    source_priority = source_stack["priority_nesting_candidate"]
    reference_priority = reference["priority_nesting_candidate"]
    source_complete = source_priority["complete"] and not any(
        row.get("incomplete", False) or row.get("unbounded_stack_cycle", False)
        for row in source_stack["functions"]
    )
    reference_complete = reference_priority["complete"] and not any(
        row.get("incomplete", False) or row.get("unbounded_stack_cycle", False)
        for row in reference["functions"]
    )
    source_sum = source_priority["conservative_sum_candidate_bytes"]
    reference_sum = reference_priority["conservative_sum_candidate_bytes"]
    comparison = {
        "reference_stack_audit_sha256": reference_hash,
        "reference_binary_sha256": reference.get("binary_sha256"),
        "source_cfg_complete": source_complete,
        "reference_cfg_complete": reference_complete,
        "source_function_count": len(source_functions),
        "reference_function_count": len(reference_functions),
        "source_root_count": len(source_roots),
        "reference_root_count": len(reference_roots),
        "function_id_overlap_count": len(common_ids),
        "source_only_function_ids": sorted(set(source_functions) - set(reference_functions)),
        "reference_only_function_ids": sorted(set(reference_functions) - set(source_functions)),
        "common_function_peak_differences": function_differences,
        "common_function_peaks_equal": not function_differences,
        "root_names_equal": set(source_roots) == set(reference_roots),
        "root_entry_differences": root_entry_differences,
        "root_peak_differences": root_differences,
        "common_root_peaks_equal": not root_differences,
        "source_priority_candidate_bytes": source_sum,
        "reference_priority_candidate_bytes": reference_sum,
        "priority_candidates_equal": source_sum == reference_sum,
        "source_candidate_headroom_bytes": source_priority["candidate_headroom_bytes"],
        "reference_candidate_headroom_bytes": reference_priority["candidate_headroom_bytes"],
    }
    comparison["source_candidate_fits_window"] = source_priority["candidate_headroom_bytes"] >= 0
    comparison["reference_candidate_fits_window"] = reference_priority["candidate_headroom_bytes"] >= 0
    comparison["comparison_passed"] = all((
        comparison["source_cfg_complete"],
        comparison["reference_cfg_complete"],
        comparison["common_function_peaks_equal"],
        comparison["root_names_equal"],
        comparison["common_root_peaks_equal"],
        comparison["priority_candidates_equal"],
    ))
    return comparison


def build_source_stack_audit(source_root: Path, asem_root: Path) -> dict[str, Any]:
    """Компилирует pinned ASM и оценивает все reset/ISR прямые CFG-корни."""
    memory, _labels, tool_hashes, _listing = assemble_candidate(source_root, asem_root)
    image = image_from_memory(memory)
    rows, vector_slots = reachable_disassembly(image)
    cfg = build_cfg(rows)
    stack = analyze_stack(cfg, rows)
    tree_hash, tree_file_count = source_tree_digest(source_root)
    image_hash = hashlib.sha256(image).hexdigest().upper()
    return {
        "schema": "openj7-source-stack-audit/v1",
        "source_root": str(source_root.resolve()),
        "asem_root": str(asem_root.resolve()),
        "source_tree_sha256": tree_hash,
        "source_tree_file_count": tree_file_count,
        "candidate_image_sha256": image_hash,
        "candidate_image_size": len(image),
        "assembler_inputs": tool_hashes,
        "vector_slots": vector_slots,
        "reachable_instruction_count": len(rows),
        "cfg_function_count": len(cfg.get("functions", [])),
        "stack_audit": stack,
        "interpretation": (
            "Кандидат максимальной глубины по прямому CFG собранного pinned ASM; "
            "это не динамический high-water и не измерение физического ЭБУ."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path, default=DEFAULT_SOURCE_ROOT)
    parser.add_argument("--asem-root", type=Path, default=DEFAULT_ASEM_ROOT)
    parser.add_argument(
        "--reference-stack-audit", type=Path, default=GENERATED / "stack-audit.json"
    )
    parser.add_argument("--out", type=Path, default=GENERATED / "source-stack-audit.json")
    args = parser.parse_args()
    result = build_source_stack_audit(args.source_root, args.asem_root)
    reference = read_json(args.reference_stack_audit)
    result["reference_comparison"] = compare_stack_audits(
        result, reference, sha256(args.reference_stack_audit)
    )
    result["reference_comparison"]["reference_stack_audit_path"] = str(
        args.reference_stack_audit.resolve()
    )
    atomic_write(args.out, json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    priority = result["stack_audit"]["priority_nesting_candidate"]
    comparison = result["reference_comparison"]
    if not priority["complete"]:
        raise ValueError("Source stack audit неполон: не классифицированы все CFG roots")
    if not comparison["comparison_passed"]:
        print("ERROR: source/reference stack CFG comparison failed", file=sys.stderr)
        return 1
    print(
        f"OK: {result['cfg_function_count']} functions; "
        f"{result['reachable_instruction_count']} instructions; "
        f"priority stack candidate {priority['conservative_sum_candidate_bytes']} B; "
        f"reference comparison PASS="
        f"{comparison['reference_priority_candidate_bytes']} B/"
        f"{comparison['function_id_overlap_count']} common function IDs; "
        f"source tree {result['source_tree_sha256']} -> {args.out}"
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
