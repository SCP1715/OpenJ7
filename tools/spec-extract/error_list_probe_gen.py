#!/usr/bin/env python3
"""Генерирует граничные debugger-seeded пробы списка ошибок C509-L."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


ERROR_COUNT = 64
STATUS_BASE = 0xF512
OUTPUT_BASE = 0xF400
ERROR_CODE_BASE = 0xCA07


def build_scenarios(image: bytes) -> list[dict[str, object]]:
    if len(image) != 0x10000:
        raise ValueError(f"expected a 64-KiB BIN, got {len(image)} bytes")

    sparse = [0] * ERROR_COUNT
    sparse[0] = 0xA0
    sparse[7] = 0x0F
    sparse[17] = 0x20
    sparse[63] = 0xA0
    cases = (
        ("empty", [0] * ERROR_COUNT),
        ("sparse-high-nibble", sparse),
        ("full-64", [0xA0] * ERROR_COUNT),
    )

    scenarios: list[dict[str, object]] = []
    for case_id, statuses in cases:
        output: list[int] = []
        for index, status in enumerate(statuses):
            if status & 0xF0:
                code_address = ERROR_CODE_BASE + 2 * index
                output.extend(
                    (image[code_address], image[code_address + 1], status & 0xF0)
                )
        output.append(0)
        active_count = sum(bool(status & 0xF0) for status in statuses)
        terminator = OUTPUT_BASE + len(output) - 1
        output_expectation = (
            {f"X:0x{OUTPUT_BASE:04X}": output[0]}
            if len(output) == 1
            else {f"X:0x{OUTPUT_BASE:04X}..0x{terminator:04X}": output}
        )

        scenarios.append(
            {
                "id": f"ERROR-LIST-{case_id.upper()}",
                "function_id": "MOD00_FNC100",
                "spec_item": "SPEC-reset-033",
                "start": "reset",
                "checkpoint_sequence": [
                    {
                        "id": "before-list",
                        "breakpoint": "0x4556",
                        "actions_after_snapshot": {
                            "set_ram": [
                                {
                                    "space": "X",
                                    "address": f"0x{STATUS_BASE:04X}",
                                    "bytes": statuses,
                                }
                            ]
                        },
                    },
                    {
                        "id": "after-list",
                        "breakpoint": "0xC155",
                        "expected_snapshot": {
                            "I:0x0093": active_count,
                            **output_expectation,
                            "DPSEL": 0,
                            "DPH": 0xF5,
                            "DPL": 0x52,
                        },
                    },
                ],
                "snapshot": {
                    "pc": True,
                    "cycle": True,
                    "sfr": ["DPSEL", "DPL", "DPH"],
                    "ram": [
                        {"space": "I", "start": "0x93", "length": 1},
                        {"space": "X", "start": "0xF400", "length": len(output)},
                        {"space": "X", "start": "0xF4C9", "length": 1},
                        {"space": "X", "start": f"0x{STATUS_BASE:04X}", "length": ERROR_COUNT},
                    ],
                },
            }
        )
    return scenarios


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bin", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    image = args.bin.read_bytes()
    scenarios = build_scenarios(image)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(
        json.dumps(scenarios, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"OK: {len(scenarios)} C509-L error-list probes -> {args.out}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
