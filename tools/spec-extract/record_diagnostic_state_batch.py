#!/usr/bin/env python3
"""Сохраняет измеренные entry-seeded снимки диагностических функций."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from _common import write_json


def digest(path: Path) -> str | None:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper() if path.is_file() else None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenarios", required=True, type=Path)
    parser.add_argument("--vectors", required=True, type=Path)
    parser.add_argument("--results", required=True, type=Path)
    parser.add_argument("--bin", required=True, type=Path)
    parser.add_argument("--project", required=True, type=Path)
    parser.add_argument("--uv4", required=True, type=Path)
    parser.add_argument("--header", required=True, type=Path)
    parser.add_argument("--work-dir", required=True, type=Path)
    parser.add_argument("--timeout", type=int, default=900)
    args = parser.parse_args()
    if args.timeout <= 0:
        parser.error("--timeout должен быть положительным числом секунд")

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import emu

    scenarios = json.loads(args.scenarios.read_text(encoding="utf-8"))["scenarios"]
    if not scenarios:
        raise SystemExit("batch не должен быть пустым")
    measured = emu.execute_batch(
        args.bin, scenarios, args.project, args.uv4, args.work_dir, args.header,
        timeout=args.timeout,
    )
    document = json.loads(args.vectors.read_text(encoding="utf-8"))
    existing = {item.get("id") for item in document.get("vectors", [])}
    reference_hash = hashlib.sha256(args.bin.read_bytes()).hexdigest().upper()
    vectors: list[dict[str, Any]] = []

    for scenario, result in zip(scenarios, measured, strict=True):
        scenario_id = str(scenario["id"])
        if scenario_id in existing:
            raise ValueError(f"vector ID already exists: {scenario_id}")
        expected_pc = str(scenario["stimulus"]["expected_pc"]).upper()
        values = result["snapshot"].get("values", {})
        if "PC" not in values:
            raise ValueError(f"{scenario_id}: Keil snapshot has no PC")
        observed_pc = f"0x{int(values['PC']) & 0xFFFF:04X}"
        matches = observed_pc.upper() == expected_pc
        if not matches:
            raise ValueError(
                f"{scenario_id}: expected PC {expected_pc}, observed {observed_pc}"
            )

        log_path = Path(result["log"])
        ini_path = Path(result["ini"])
        staged_project = Path(result["staged_project"])
        vector = {
            "id": scenario_id,
            "function_id": scenario["function_id"],
            "spec_item": scenario["spec_item"],
            "source": "reference-bin-emulator",
            "reference_image": {"sha256": reference_hash},
            "stimulus": scenario["stimulus"],
            "snapshot_policy": (
                "Only requested simulator fields are recorded; omitted state is unknown."
            ),
            "emulator_run": {
                "exit_code": result["exit_code"],
                "ini": str(ini_path),
                "log": str(log_path),
                "batch_id": result["batch_id"],
            },
            "snapshot_after": result["snapshot"],
            "checkpoint_validation": {
                "expected_pc": expected_pc,
                "observed_pc": observed_pc,
                "matches": matches,
            },
            "preconditions": {
                "start": scenario["start"],
                "start_pc": scenario["start_pc"],
                "single_step": scenario.get("single_step", 0),
                "configured_clock_mhz": None,
                "simulator_analog_inputs": scenario.get("set_vtreg", []),
                "debugger_state_writes": {
                    "set_ram": scenario.get("set_ram", []),
                    "set_sfr": scenario.get("set_sfr", []),
                    "set_port": scenario.get("set_port", []),
                    "checkpoint_actions": [],
                },
                "checkpoint_control_actions": [],
                "breakpoints": scenario.get("breakpoints", []),
            },
            "observations": [{
                "checkpoint": "function-specific pre-RET state",
                "values": values,
            }],
            "coverage": [
                f"Expected function checkpoint {expected_pc}; observed {observed_pc}."
            ],
            "limitations": [
                "Entry-seeded function-state probe; natural caller reachability is not established.",
                "Debugger-written port latch is not an electrical pin stimulus.",
                "Keil STATES is an emulator count, not ECU wall time.",
            ],
            "oracle_status": "measured",
            "measured_at_utc": datetime.now(timezone.utc).isoformat(),
            "trace": {
                "ini": str(ini_path),
                "log": str(log_path),
                "project": str(staged_project),
                "runner": "Keil µVision CLI (-j0 -d -t Simulator); exit code 0",
                "ini_sha256": digest(ini_path),
                "log_sha256": digest(log_path),
                "project_sha256": digest(staged_project),
            },
        }
        vectors.append(vector)
        existing.add(scenario_id)

    document["vectors"].extend(vectors)
    write_json(args.vectors, document)
    write_json(args.results, {
        "schema": "openj7-measured-diagnostic-state-batch/v1",
        "reference_bin_sha256": reference_hash,
        "matched": len(vectors),
        "vectors": vectors,
    })
    print(f"OK: {len(vectors)}/{len(vectors)} diagnostic state probes measured and matched")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
