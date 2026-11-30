"""Разрешает адресные области ветвей из конфигурации или source-flow."""

from __future__ import annotations

from typing import Any


def _address(value: Any) -> int:
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        return int(value, 0)
    raise ValueError(f"некорректный адрес ветви: {value!r}")


def resolve_scope(
    scope: dict[str, Any],
    source_flow_partition: dict[str, Any] | None = None,
) -> tuple[list[tuple[int, int]], set[int]]:
    """Возвращает непересекаемые диапазоны и точный набор branch-PC."""
    selector_keys = {
        "ranges", "start", "end_exclusive", "branch_pcs", "source_flow_region"
    }
    selectors = selector_keys.intersection(scope)
    if not selectors:
        return [], set()
    if "source_flow_region" in scope:
        if len(selectors) != 1:
            raise ValueError("source_flow_region нельзя смешивать с другими областями")
        if source_flow_partition is None:
            raise ValueError("для source_flow_region не загружен source-flow partition")
        region_id = scope["source_flow_region"]
        matches = [
            row for row in source_flow_partition.get("regions", [])
            if row.get("id") == region_id
        ]
        if len(matches) != 1:
            raise ValueError(f"source-flow region не найден или повторяется: {region_id}")
        points = {_address(value) for value in matches[0].get("pcs", [])}
        if not points:
            raise ValueError(f"source-flow region пуст: {region_id}")
        return [], points
    if "branch_pcs" in scope:
        if len(selectors) != 1:
            raise ValueError("branch_pcs нельзя смешивать с диапазонами")
        points = {_address(value) for value in scope["branch_pcs"]}
        if not points:
            raise ValueError("branch_pcs не должен быть пустым")
        return [], points
    if "ranges" in scope:
        if "start" in scope or "end_exclusive" in scope:
            raise ValueError("ranges нельзя смешивать с start/end_exclusive")
        ranges = [
            (_address(row["start"]), _address(row["end_exclusive"]))
            for row in scope["ranges"]
        ]
    else:
        if ("start" in scope) != ("end_exclusive" in scope):
            raise ValueError("start и end_exclusive должны задаваться вместе")
        ranges = [] if "start" not in scope else [
            (_address(scope["start"]), _address(scope["end_exclusive"]))
        ]
    if any(end <= start for start, end in ranges):
        raise ValueError("конец диапазона должен быть больше начала")
    return ranges, set()


def scope_contains(address: int, ranges: list[tuple[int, int]], points: set[int]) -> bool:
    return address in points or any(start <= address < end for start, end in ranges)


def render_scope_lines(
    ranges: list[tuple[int, int]], points: set[int], chunk_size: int = 12
) -> list[str]:
    if ranges:
        text = "; ".join(f"0x{start:04X}..0x{end:04X}" for start, end in ranges)
        return [f"- CFG branch scope: {text}"]
    if points:
        ordered = sorted(points)
        return [
            "- CFG branch scope: " + ", ".join(f"0x{address:04X}" for address in ordered[index:index + chunk_size])
            for index in range(0, len(ordered), chunk_size)
        ]
    return []
