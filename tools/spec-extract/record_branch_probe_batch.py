#!/usr/bin/env python3
"""Измеряет изолированные ветви в Keil CLI и добавляет трассы в vectors.json."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from _common import write_json


def digest(path: Path) -> str | None:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper() if path.is_file() else None


def cjne_seed_value(operand: str, scenario: dict[str, Any]) -> int:
    """Читает операнд CJNE из явных debugger-seed записей сценария."""
    value = operand.strip().upper()
    if value.startswith("#"):
        return int(value[1:], 0)

    sfr = {
        str(row["name"]).upper(): int(str(row["value"]), 0)
        for row in scenario.get("set_sfr", [])
    }
    data: dict[tuple[str, int], int] = {}
    for row in scenario.get("set_ram", []):
        space = str(row.get("space", "D")).upper()
        start = int(str(row["address"]), 0)
        for offset, byte in enumerate(row.get("bytes", [])):
            data[(space, start + offset)] = int(byte) & 0xFF

    def direct(address: int) -> int:
        return data.get(("D", address), data.get(("I", address), 0))

    psw = sfr.get("PSW", direct(0xD0))
    bank = (psw >> 3) & 0x03
    if value in {"A", "ACC"}:
        return sfr.get("ACC", direct(0xE0))
    register = re.fullmatch(r"R([0-7])", value)
    if register:
        return direct(bank * 8 + int(register.group(1)))
    indirect = re.fullmatch(r"@R([01])", value)
    if indirect:
        pointer = direct(bank * 8 + int(indirect.group(1)))
        return data.get(("I", pointer), direct(pointer))
    if value.startswith("0X"):
        address = int(value, 16)
        return sfr.get(value, direct(address))
    raise ValueError(f"неподдерживаемый CJNE-операнд для carry oracle: {operand}")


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
    measured = emu.execute_batch(
        args.bin, scenarios, args.project, args.uv4, args.work_dir, args.header,
        timeout=args.timeout,
    )
    document = json.loads(args.vectors.read_text(encoding="utf-8"))
    vector_key = (
        "vectors" if "vectors" in document
        else "reference_bin_vectors" if "reference_bin_vectors" in document
        else None
    )
    if vector_key is None:
        raise ValueError("vectors JSON must contain vectors or reference_bin_vectors")
    existing = {item["id"] for item in document[vector_key]}
    vectors: list[dict[str, Any]] = []

    for scenario, result in zip(scenarios, measured, strict=True):
        values = result["snapshot"]["values"]
        outcome = scenario["stimulus"]["selected_outcome"]
        expected_pc = (
            scenario["stimulus"]["branch_successor"]
            if outcome == "taken"
            else scenario["stimulus"]["fallthrough_successor"]
        )
        observed_pc = f"0x{int(values['PC']) & 0xFFFF:04X}"
        matches = observed_pc.upper() == expected_pc.upper()
        branch_validation: dict[str, Any] = {
            "expected_pc": expected_pc,
            "observed_pc": observed_pc,
            "matches": matches,
        }
        condition_note = None
        if scenario["stimulus"]["instruction"].upper().startswith("CJNE "):
            operands = scenario["stimulus"]["instruction"].split(None, 1)[1].split(",")
            if len(operands) != 3:
                raise ValueError(f"неподдерживаемый CJNE: {scenario['stimulus']['instruction']}")
            left = cjne_seed_value(operands[0], scenario)
            right = cjne_seed_value(operands[1], scenario)
            expected_carry = int(left < right)
            observed_carry = (int(values.get("PSW", 0)) >> 7) & 1
            carry_matches = expected_carry == observed_carry
            branch_validation.update(
                expected_carry=expected_carry,
                observed_carry=observed_carry,
                carry_matches=carry_matches,
            )
            matches = matches and carry_matches
            condition_note = (
                f"CJNE CY expected {expected_carry}; observed {observed_carry}."
            )
        branch_validation["matches"] = matches

        log_path = Path(result["log"])
        ini_path = Path(result["ini"])
        staged_project = Path(result["staged_project"])
        observations = {
            key: (f"0x{int(value) & 0xFFFF:04X}" if key == "PC" else f"0x{int(value):X}")
            for key, value in values.items()
        }
        vector = {
            "id": scenario["id"],
            "function_id": scenario["function_id"],
            "spec_item": scenario["spec_item"],
            "branch": scenario["branch"],
            "source": "reference-bin-emulator",
            "reference_image": {
                "sha256": hashlib.sha256(args.bin.read_bytes()).hexdigest().upper()
            },
            "stimulus": {
                **scenario["stimulus"],
                "debugger_seed": {
                    "direct_bytes": scenario.get("set_ram", []),
                    "sfr": scenario.get("set_sfr", []),
                },
            },
            "snapshot_policy": "Only requested simulator fields are recorded; omitted state is unknown.",
            "emulator_run": {
                "exit_code": result["exit_code"],
                "ini": str(ini_path),
                "log": str(log_path),
                "batch_id": result["batch_id"],
            },
            "snapshot_after": result["snapshot"],
            "branch_validation": branch_validation,
            "preconditions": {
                "start": scenario["start"],
                "start_pc": scenario["start_pc"],
                "single_step": scenario.get("single_step", 0),
                "configured_clock_mhz": None,
                "simulator_analog_inputs": [],
                "debugger_state_writes": {
                    "set_ram": scenario.get("set_ram", []),
                    "set_sfr": scenario.get("set_sfr", []),
                    "set_port": [],
                    "checkpoint_actions": [],
                },
                "checkpoint_control_actions": [],
                "breakpoints": scenario.get("breakpoints", []),
            },
            "observations": [
                {"checkpoint": "single conditional instruction", "values": observations}
            ],
            "coverage": [
                f"Expected successor {expected_pc}; observed {observed_pc}."
            ] + ([condition_note] if condition_note else []),
            "limitations": [
                "Debugger-seeded instruction-edge probe; natural caller reachability is not established.",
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

    ids = {item["id"] for item in vectors}
    if len(vectors) != len(scenarios) or len(ids) != len(vectors):
        raise ValueError("scenario batch contains duplicate or missing IDs")
    duplicates = existing & ids
    if duplicates:
        raise ValueError(f"vector IDs already exist: {sorted(duplicates)}")
    failures = [item["id"] for item in vectors if not item["branch_validation"]["matches"]]
    if failures:
        raise ValueError(f"measured branch mismatch: {failures}")

    document[vector_key].extend(vectors)
    write_json(args.vectors, document)
    write_json(
        args.results,
        {
            "schema": "openj7-measured-branch-batch/v1",
            "function_id": scenarios[0]["function_id"],
            "reference_image_sha256": hashlib.sha256(args.bin.read_bytes()).hexdigest().upper(),
            "matched": len(vectors),
            "vectors": vectors,
        },
    )
    print(f"OK: {len(vectors)}/{len(vectors)} branch probes measured and matched")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
