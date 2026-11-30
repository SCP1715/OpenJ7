#!/usr/bin/env python3
"""Запускает локальные function probes в Keil CLI и сохраняет измерения."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from _common import write_json


def sha256(path: Path) -> str | None:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper() if path.is_file() else None


def hex_values(values: dict[str, int]) -> dict[str, str]:
    return {
        key: (f"0x{value & 0xFFFF:04X}" if key == "PC" else f"0x{value:X}")
        for key, value in values.items()
    }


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
    parser.add_argument("--timeout", type=int, default=120)
    args = parser.parse_args()

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import emu

    scenarios = json.loads(args.scenarios.read_text(encoding="utf-8"))["scenarios"]
    measured = emu.execute_batch(
        args.bin,
        scenarios,
        args.project,
        args.uv4,
        args.work_dir,
        args.header,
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
        if not result["snapshot"]["snapshot_complete"]:
            raise ValueError(f"Keil snapshot пуст: {scenario['id']}")
        expected_pc = int(scenario["breakpoints"][0], 16) | 0xFF000000
        observed_pc = int(values["PC"])
        if observed_pc != expected_pc:
            raise ValueError(
                f"{scenario['id']}: ожидалась остановка PC=0x{expected_pc:08X}, "
                f"получен 0x{observed_pc:08X}"
            )

        log_path = Path(result["log"])
        ini_path = Path(result["ini"])
        staged_project = Path(result["staged_project"])
        observed = hex_values(values)
        vectors.append(
            {
                "id": scenario["id"],
                "function_id": scenario["function_id"],
                "spec_item": scenario["spec_item"],
                "source": "reference-bin-emulator",
                "reference_image": {"sha256": sha256(args.bin)},
                "path_kind": "seeded direct-entry function outcome",
                "stimulus": {
                    "entry_pc": scenario["start_pc"],
                    "stop_pc": scenario["breakpoints"][0],
                    "selected_outcome": scenario.get("selected_outcome"),
                    "debugger_seed": {
                        "direct_bytes": scenario.get("set_ram", []),
                        "sfr": scenario.get("set_sfr", []),
                    },
                },
                "snapshot_policy": "Only requested simulator fields are recorded; omitted state is unknown.",
                "snapshot_after": result["snapshot"],
                "observed": observed,
                "outcome_validation": {
                    "expected_stop_pc": f"0x{expected_pc:08X}",
                    "observed_stop_pc": f"0x{observed_pc:08X}",
                    "matches": True,
                },
                "preconditions": {
                    "start": scenario.get("start", "reset"),
                    "start_pc": scenario["start_pc"],
                    "configured_clock_mhz": None,
                    "debugger_state_writes": {
                        "set_ram": scenario.get("set_ram", []),
                        "set_sfr": scenario.get("set_sfr", []),
                    },
                    "breakpoints": scenario["breakpoints"],
                },
                "trace": {
                    "ini": str(ini_path),
                    "log": str(log_path),
                    "project": str(staged_project),
                    "runner": "Keil µVision CLI (-j0 -d -t Simulator); exit code 0",
                    "ini_sha256": sha256(ini_path),
                    "log_sha256": sha256(log_path),
                    "project_sha256": sha256(staged_project),
                },
                "oracle_status": "measured",
                "measured_at_utc": datetime.now(timezone.utc).isoformat(),
                "limitations": [
                    "Debugger-seeded direct-entry BIN probe; natural caller reachability is not established.",
                    "Keil STATES is an emulator count, not ECU wall time.",
                ],
            }
        )

    ids = {item["id"] for item in vectors}
    if len(vectors) != len(scenarios) or len(ids) != len(vectors):
        raise ValueError("scenario batch contains duplicate or missing IDs")
    duplicates = existing & ids
    if duplicates:
        raise ValueError(f"vector IDs already exist: {sorted(duplicates)}")

    document[vector_key].extend(vectors)
    write_json(args.vectors, document)
    function_ids = sorted({scenario["function_id"] for scenario in scenarios})
    batch_result = {
        "schema": "openj7-measured-function-batch/v1",
        "reference_image_sha256": sha256(args.bin),
        "matched": len(vectors),
        "vectors": vectors,
    }
    if len(function_ids) == 1:
        batch_result["function_id"] = function_ids[0]
    else:
        batch_result["function_ids"] = function_ids
    write_json(args.results, batch_result)
    print(f"OK: {len(vectors)}/{len(vectors)} function probes measured and matched")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, json.JSONDecodeError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
