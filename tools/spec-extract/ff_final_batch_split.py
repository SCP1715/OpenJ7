#!/usr/bin/env python3
"""Делит финальные branch scenarios на независимые function batches."""

from __future__ import annotations

import json
from collections import defaultdict

from _common import GENERATED, atomic_write


def main() -> int:
    prepared = GENERATED / "ff-final"
    output = prepared / "by-function"
    output.mkdir(parents=True, exist_ok=True)
    total = 0
    for path in sorted(prepared.glob("*-branch.json")):
        document = json.loads(path.read_text(encoding="utf-8"))
        grouped = defaultdict(list)
        for scenario in document.get("scenarios", []):
            grouped[scenario["function_id"]].append(scenario)
        for function_id, scenarios in grouped.items():
            target = output / f"{function_id}-branch.json"
            atomic_write(target, json.dumps({
                "schema": "openj7-final-branch-scenarios/v1",
                "function_id": function_id,
                "scenarios": scenarios,
            }, ensure_ascii=False, indent=2) + "\n")
            total += len(scenarios)
    print(f"functions={len(list(output.glob('*-branch.json')))}; scenarios={total}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
