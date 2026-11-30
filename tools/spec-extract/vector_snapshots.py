#!/usr/bin/env python3
"""Архивирует журналы векторов и обнаруживает регресс их покрытия."""

from __future__ import annotations

from datetime import datetime, timezone
import json
import re
from pathlib import Path
from typing import Any

from _common import atomic_write


_SNAPSHOT_RE = re.compile(r"^vectors-(\d{4}-\d{2}-\d{2}T\d{6}(?:\d{6})?Z)\.json$")
_PROFILES = (
    "reset_started",
    "reset_started_seeded",
    "entry_seeded",
    "unclassified",
)


def _snapshot_path(path: Path, now: datetime | None = None) -> Path:
    timestamp = (now or datetime.now(timezone.utc)).strftime("%Y-%m-%dT%H%M%S%fZ")
    return path.with_name(f"vectors-{timestamp}.json")


def preserve_before_overwrite(path: Path) -> Path | None:
    """Сохраняет точные прежние байты перед изменением module vectors.json."""
    if not path.is_file():
        return None
    current = path.read_bytes()
    snapshots = sorted(
        candidate
        for candidate in path.parent.glob("vectors-*.json")
        if _SNAPSHOT_RE.fullmatch(candidate.name)
    )
    if snapshots and snapshots[-1].read_bytes() == current:
        return snapshots[-1]
    target = _snapshot_path(path)
    while target.exists():
        target = _snapshot_path(path)
    atomic_write(target, current)
    return target


def _counts(
    document: dict[str, Any],
    retired_attributions: set[tuple[str, str]] | None = None,
) -> dict[str, dict[str, set[str]]]:
    from spec_completeness_check import vector_execution_profile, vector_function_ids

    retired_attributions = retired_attributions or set()
    result: dict[str, dict[str, set[str]]] = {}
    vectors = document.get("vectors", document.get("reference_bin_vectors", []))
    if not isinstance(vectors, list):
        raise ValueError("vectors.json must contain a vectors array")
    for vector in vectors:
        if vector.get("oracle_status") != "measured":
            continue
        vector_id = vector.get("id")
        if not vector_id:
            continue
        profile = vector_execution_profile(vector)
        for function_id in vector_function_ids(vector):
            if (str(vector_id), function_id) in retired_attributions:
                continue
            result.setdefault(
                function_id, {name: set() for name in _PROFILES}
            )[profile].add(str(vector_id))
    return result


def regressions_between(
    previous: dict[str, Any],
    current: dict[str, Any],
    retired_attributions: set[tuple[str, str]] | None = None,
) -> list[str]:
    """Выдаёт отдельный finding для каждого упавшего профиля функции."""
    before = _counts(previous, retired_attributions)
    after = _counts(current)
    errors = []
    for function_id in sorted(set(before) | set(after)):
        for profile in _PROFILES:
            old = len(before.get(function_id, {}).get(profile, set()))
            new = len(after.get(function_id, {}).get(profile, set()))
            if new < old:
                label = "natural" if profile == "reset_started" else profile
                errors.append(
                    f"{function_id}: vector snapshot regression {label} {old}->{new}"
                )
        old_total = sum(len(ids) for ids in before.get(function_id, {}).values())
        new_total = sum(len(ids) for ids in after.get(function_id, {}).values())
        if new_total < old_total:
            errors.append(
                f"{function_id}: vector snapshot regression measured total "
                f"{old_total}->{new_total}"
            )
    return errors


def check_spec_snapshots(spec_root: Path) -> list[str]:
    """Сверяет модульные журналы с последней сохранённой версией перед записью."""
    errors: list[str] = []
    corrections_path = spec_root / "vector-attribution-corrections.json"
    corrections: dict[str, list[dict[str, Any]]] = {}
    if corrections_path.exists():
        document = json.loads(corrections_path.read_text(encoding="utf-8-sig"))
        if document.get("schema") != "openj7.vector-attribution-corrections/v1":
            errors.append("vector-attribution-corrections.json: unsupported schema")
        rows = document.get("corrections", [])
        if not isinstance(rows, list):
            errors.append("vector-attribution-corrections.json: corrections must be a list")
            rows = []
        seen: set[tuple[str, str, str]] = set()
        for row in rows:
            if not isinstance(row, dict):
                errors.append("vector-attribution-corrections.json: invalid correction row")
                continue
            module_id = row.get("module_id")
            vector_id = row.get("vector_id")
            from_function_id = row.get("from_function_id")
            if not all(
                isinstance(value, str) and value
                for value in (module_id, vector_id, from_function_id)
            ):
                errors.append(
                    "vector-attribution-corrections.json: correction requires unique "
                    "module/vector/from IDs, reason, and evidence"
                )
                continue
            key = (module_id, vector_id, from_function_id)
            if (
                key in seen
                or not isinstance(row.get("reason"), str)
                or not row["reason"].strip()
                or not isinstance(row.get("evidence"), str)
                or not row["evidence"].strip()
            ):
                errors.append(
                    "vector-attribution-corrections.json: correction requires unique "
                    "module/vector/from IDs, reason, and evidence"
                )
                continue
            seen.add(key)
            corrections.setdefault(str(module_id), []).append(row)

    for current_path in sorted(spec_root.glob("*/vectors.json")):
        if current_path.parent.name in {"_generated", "unassigned"}:
            continue
        snapshots = sorted(
            candidate
            for candidate in current_path.parent.glob("vectors-*.json")
            if _SNAPSHOT_RE.fullmatch(candidate.name)
        )
        if not snapshots:
            continue
        previous = json.loads(snapshots[-1].read_text(encoding="utf-8-sig"))
        current = json.loads(current_path.read_text(encoding="utf-8-sig"))
        module_corrections = corrections.get(current_path.parent.name, [])
        previous_counts = _counts(previous)
        current_vectors = current.get("vectors", current.get("reference_bin_vectors", []))
        current_by_id = {
            str(vector.get("id")): vector
            for vector in current_vectors
            if isinstance(vector, dict) and vector.get("id")
        } if isinstance(current_vectors, list) else {}
        retired: set[tuple[str, str]] = set()
        for row in module_corrections:
            vector_id = str(row["vector_id"])
            function_id = str(row["from_function_id"])
            vector = current_by_id.get(vector_id)
            if vector is None or vector.get("oracle_status") != "measured":
                errors.append(
                    f"{current_path.parent.name}/{vector_id}: attribution correction "
                    "requires the measured vector to remain in the current journal"
                )
                continue
            from spec_completeness_check import vector_function_ids

            previous_ids = {
                vector_id
                for profile_ids in previous_counts.get(function_id, {}).values()
                for vector_id in profile_ids
            }
            if vector_id not in previous_ids:
                errors.append(
                    f"{current_path.parent.name}/{vector_id}: historical attribution "
                    f"to {function_id} is absent from the snapshot"
                )
                continue
            if function_id in vector_function_ids(vector):
                errors.append(
                    f"{current_path.parent.name}/{vector_id}: retired attribution "
                    f"to {function_id} is still present"
                )
                continue
            target = row.get("to_function_id")
            if target and str(target) not in vector_function_ids(vector):
                errors.append(
                    f"{current_path.parent.name}/{vector_id}: corrected attribution "
                    f"to {target} is absent from the current journal"
                )
                continue
            retired.add((vector_id, function_id))
        for error in regressions_between(previous, current, retired):
            errors.append(f"{current_path.parent.name}/{error}")
    return errors
