#!/usr/bin/env python3
# OpenJ7 OQ Scenario Runner
# Copyright (C) 2026 Constantin Veltmann
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License.

"""Пакетный запуск reset-started OQ-сценариев в Keil и сверка tracepoints."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

from emu import DEFAULT_BIN, DEFAULT_HEADER, DEFAULT_UV4, execute, sha256, write_json


SCHEMA = "openj7-reset-oq-batch/v1"
MAX_BATCH_SIZE = 15


def _number(value: Any) -> int:
    if isinstance(value, bool):
        raise ValueError("булево значение нельзя использовать как ожидаемый байт")
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        return int(value, 0)
    raise ValueError(f"ожидается целое число, получено {type(value).__name__}")


def validate_batch(batch: dict[str, Any]) -> list[dict[str, Any]]:
    """Проверяет, что каждый сценарий начинается reset и имеет oracle."""
    if batch.get("schema") != SCHEMA:
        raise ValueError(f"schema должен быть {SCHEMA}")
    scenarios = batch.get("scenarios")
    if not isinstance(scenarios, list) or not 1 <= len(scenarios) <= MAX_BATCH_SIZE:
        raise ValueError(f"batch должен содержать от 1 до {MAX_BATCH_SIZE} сценариев")

    seen_ids: set[str] = set()
    for index, entry in enumerate(scenarios):
        if not isinstance(entry, dict):
            raise ValueError(f"scenarios[{index}] должен быть объектом")
        identifier = str(entry.get("id", "")).strip()
        if not identifier or identifier in seen_ids:
            raise ValueError(f"пустой или повторный scenario id: {identifier!r}")
        seen_ids.add(identifier)

        scenario = entry.get("scenario")
        if not isinstance(scenario, dict):
            raise ValueError(f"{identifier}: scenario должен быть объектом")
        if scenario.get("start", "reset") != "reset" or "start_pc" in scenario:
            raise ValueError(f"{identifier}: требуется RESET; start_pc запрещён")
        if _number(scenario.get("run_cycles", 0)) <= 0:
            raise ValueError(f"{identifier}: run_cycles должен быть положительным")
        if not any(scenario.get(key) for key in ("inject_interrupt", "serial0_input", "set_vtreg")):
            raise ValueError(f"{identifier}: задайте входной стимул/IRQ для интеграционного прогона")

        configured = scenario.get("tracepoints", [])
        if not isinstance(configured, list):
            raise ValueError(f"{identifier}: tracepoints должен быть массивом")
        configured_ids = {str(item.get("id", "")) for item in configured if isinstance(item, dict)}
        expected = entry.get("expect_tracepoints", [])
        if not isinstance(expected, list):
            raise ValueError(f"{identifier}: expect_tracepoints должен быть списком")
        absent = entry.get("expect_absent", [])
        if not isinstance(absent, list) or any(not isinstance(item, str) for item in absent):
            raise ValueError(f"{identifier}: expect_absent должен быть списком строк")
        final_values = entry.get("expect_final", {})
        if not isinstance(final_values, dict):
            raise ValueError(f"{identifier}: expect_final должен быть объектом")
        if not expected and not absent:
            raise ValueError(f"{identifier}: нужен позитивный или отрицательный tracepoint oracle")
        if not expected and not final_values:
            raise ValueError(f"{identifier}: expect_absent-only требует непустой expect_final")
        expected_ids: set[str] = set()
        for point in expected:
            if not isinstance(point, dict) or not isinstance(point.get("values"), dict):
                raise ValueError(f"{identifier}: каждый expected tracepoint требует values")
            trace_id = str(point.get("id", ""))
            if not trace_id or trace_id in expected_ids or trace_id not in configured_ids:
                raise ValueError(f"{identifier}: ожидаемый tracepoint {trace_id!r} не уникален или не настроен")
            expected_ids.add(trace_id)
            for value in point["values"].values():
                _number(value)

        if not set(absent).issubset(configured_ids):
            raise ValueError(f"{identifier}: каждый expect_absent должен иметь настроенный tracepoint")

        for value in final_values.values():
            _number(value)
    return scenarios


def _compare_values(expected: dict[str, Any], actual: dict[str, Any]) -> list[str]:
    failures = []
    for key, expected_value in expected.items():
        if key not in actual:
            failures.append(f"{key}: отсутствует в снимке")
            continue
        wanted = _number(expected_value)
        observed = _number(actual[key])
        if observed != wanted:
            failures.append(f"{key}: ожидалось 0x{wanted:X}, получено 0x{observed:X}")
    return failures


def _check_snapshot(entry: dict[str, Any], snapshot: dict[str, Any]) -> list[str]:
    failures = []
    observed_points = snapshot.get("tracepoints", [])
    points_by_id: dict[str, list[dict[str, Any]]] = {}
    for point in observed_points:
        points_by_id.setdefault(str(point.get("id", "")), []).append(point.get("values", {}))

    for expected in entry["expect_tracepoints"]:
        trace_id = str(expected["id"])
        matches = points_by_id.get(trace_id, [])
        if not matches:
            failures.append(f"tracepoint {trace_id}: не достигнут")
            continue
        if not any(not _compare_values(expected["values"], values) for values in matches):
            failures.append(f"tracepoint {trace_id}: значения не совпали")
            failures.extend(
                f"{trace_id}: {item}"
                for values in matches
                for item in _compare_values(expected["values"], values)
            )

    for trace_id in entry.get("expect_absent", []):
        if points_by_id.get(trace_id):
            failures.append(f"tracepoint {trace_id}: ожидалось отсутствие, но он достигнут")

    failures.extend(_compare_values(entry.get("expect_final", {}), snapshot.get("values", {})))
    return failures


def run_batch(
    batch: dict[str, Any],
    bin_path: Path,
    project: Path,
    uv4: Path,
    work_dir: Path,
    header: Path | None,
    timeout: int = 120,
) -> dict[str, Any]:
    scenarios = validate_batch(batch)
    if not bin_path.is_file() or bin_path.stat().st_size != 0x10000:
        raise ValueError(f"требуется 64-КиБ reference BIN: {bin_path}")

    results = []
    for entry in scenarios:
        scenario = dict(entry["scenario"])
        scenario["id"] = str(entry["id"])
        # Keil RESET направляет выполнение через штатный reset-вектор BIN.
        scenario["start"] = "reset"
        try:
            run = execute(bin_path, scenario, project, uv4, work_dir, header, timeout)
            snapshot = run.get("snapshot", {})
            failures = _check_snapshot(entry, snapshot)
            seeded = bool(scenario.get("set_ram") or scenario.get("set_sfr") or scenario.get("set_port"))
            results.append({
                "id": entry["id"],
                "oq_ids": entry.get("oq_ids", []),
                "status": "pass" if not failures else "fail",
                "path_kind": "reset-started with debugger state seeds" if seeded else "reset-started with simulator stimulus",
                "run_cycles": _number(scenario["run_cycles"]),
                "tracepoints": snapshot.get("tracepoints", []),
                "final_snapshot": snapshot.get("values", {}),
                "failures": failures,
                "log": run.get("log"),
                "cli_log": run.get("cli_log"),
            })
        except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as exc:
            results.append({
                "id": entry["id"],
                "oq_ids": entry.get("oq_ids", []),
                "status": "error",
                "path_kind": "reset-started simulator run",
                "run_cycles": _number(scenario["run_cycles"]),
                "failures": [str(exc)],
            })

    passed = sum(result["status"] == "pass" for result in results)
    return {
        "schema": "openj7-reset-oq-batch-result/v1",
        "batch_id": batch.get("batch_id"),
        "reference_bin_sha256": sha256(bin_path),
        "scenario_count": len(results),
        "passed": passed,
        "failed": sum(result["status"] == "fail" for result in results),
        "errors": sum(result["status"] == "error" for result in results),
        "oq_closures": 0,
        "note": "Результаты сценариев сами по себе не закрывают OQ; статус повышается только после проверки полного acceptance конкретного OQ.",
        "results": results,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--batch", type=Path, required=True)
    parser.add_argument("--bin", type=Path, default=DEFAULT_BIN)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--uv4", type=Path, default=DEFAULT_UV4)
    parser.add_argument("--header", type=Path, default=DEFAULT_HEADER)
    parser.add_argument("--work-dir", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--timeout", type=int, default=120)
    args = parser.parse_args(argv)

    batch = json.loads(args.batch.read_text(encoding="utf-8-sig"))
    result = run_batch(batch, args.bin, args.project, args.uv4, args.work_dir, args.header, args.timeout)
    write_json(args.out, result)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["passed"] == result["scenario_count"] else 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, RuntimeError, json.JSONDecodeError, subprocess.TimeoutExpired) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
