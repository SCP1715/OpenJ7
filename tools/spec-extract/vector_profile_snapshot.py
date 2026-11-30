#!/usr/bin/env python3
"""Сохраняет ID measured-векторов по A-core функциям для аудита дрейфа."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from _common import atomic_write, write_json
from spec_completeness_check import vector_execution_profile, vector_function_ids


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def build_snapshot(spec_root: Path) -> dict[str, Any]:
    assignment_path = spec_root / "_generated" / "tier-assignment.json"
    assignment = json.loads(assignment_path.read_text(encoding="utf-8-sig"))
    a_core = {
        row["function_id"]
        for row in assignment.get("assignments", [])
        if row.get("tier") == "A-core" and row.get("function_id")
    }
    buckets: dict[str, dict[str, set[str]]] = {
        function_id: {
            "reset_started": set(),
            "reset_started_seeded": set(),
            "entry_seeded": set(),
            "unclassified": set(),
        }
        for function_id in a_core
    }
    source_hashes: dict[str, str] = {}

    for vector_path in sorted(spec_root.glob("*/vectors.json")):
        if vector_path.parent.name in {"_generated", "unassigned"}:
            continue
        raw = vector_path.read_bytes()
        source_hashes[vector_path.relative_to(spec_root).as_posix()] = (
            hashlib.sha256(raw).hexdigest().upper()
        )
        document = json.loads(raw.decode("utf-8-sig"))
        for vector in document.get("vectors", document.get("reference_bin_vectors", [])):
            if vector.get("oracle_status") != "measured":
                continue
            vector_id = vector.get("id")
            if not vector_id:
                vector_id = "sha256:" + hashlib.sha256(
                    json.dumps(vector, sort_keys=True, ensure_ascii=False).encode("utf-8")
                ).hexdigest().upper()
            profile = vector_execution_profile(vector)
            for function_id in vector_function_ids(vector):
                if function_id in buckets:
                    buckets[function_id][profile].add(str(vector_id))

    functions = {}
    for function_id in sorted(buckets):
        profile_ids = {
            profile: sorted(ids)
            for profile, ids in sorted(buckets[function_id].items())
        }
        natural_ids = profile_ids["reset_started"]
        seeded_ids = sorted(
            set(profile_ids["reset_started_seeded"]) | set(profile_ids["entry_seeded"])
        )
        functions[function_id] = {
            **profile_ids,
            "natural_ids": natural_ids,
            "seeded_ids": seeded_ids,
            "natural_count": len(natural_ids),
            "seeded_count": len(seeded_ids),
        }
    return {
        "schema": "openj7.a-core-vector-profile-snapshot.v1",
        "captured_at_utc": _utc_now(),
        "function_count": len(functions),
        "source_sha256": source_hashes,
        "functions": functions,
    }


def _profile_id_delta(
    previous: dict[str, Any], current: dict[str, Any]
) -> dict[str, dict[str, dict[str, list[str]]]]:
    delta = {}
    old_functions = previous.get("functions", {})
    new_functions = current.get("functions", {})
    for function_id in sorted(set(old_functions) | set(new_functions)):
        function_delta = {}
        for profile in (
            "reset_started",
            "reset_started_seeded",
            "entry_seeded",
            "unclassified",
        ):
            old = set(old_functions.get(function_id, {}).get(profile, []))
            new = set(new_functions.get(function_id, {}).get(profile, []))
            added, removed = sorted(new - old), sorted(old - new)
            if added or removed:
                function_delta[profile] = {"added": added, "removed": removed}
        if function_delta:
            delta[function_id] = function_delta
    return delta


def generate(spec_root: Path) -> dict[str, Any]:
    generated = spec_root / "_generated"
    current_path = generated / "vector-profile-current.json"
    previous_path = generated / "vector-profile-prev.json"
    previous = None
    if current_path.exists():
        previous_bytes = current_path.read_bytes()
        previous = json.loads(previous_bytes.decode("utf-8"))
        atomic_write(previous_path, previous_bytes)
    current = build_snapshot(spec_root)
    current["profile_id_delta"] = (
        _profile_id_delta(previous, current) if previous is not None else {}
    )
    write_json(current_path, current)
    return current


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--spec-root",
        type=Path,
        default=Path(__file__).resolve().parents[2] / "docs" / "spec",
    )
    args = parser.parse_args()
    snapshot = generate(args.spec_root)
    delta = snapshot["profile_id_delta"]
    removed = sum(
        len(change["removed"])
        for profiles in delta.values()
        for change in profiles.values()
    )
    added = sum(
        len(change["added"])
        for profiles in delta.values()
        for change in profiles.values()
    )
    print(
        f"OK: {snapshot['function_count']} A-core functions; "
        f"natural IDs added={added}, removed={removed}; "
        f"snapshot={args.spec_root / '_generated' / 'vector-profile-current.json'}"
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
