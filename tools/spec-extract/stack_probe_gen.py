#!/usr/bin/env python3
"""Generate a bounded scenario that observes every decoded stack-growth event."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

from _common import GENERATED


DEFAULT_DISASM = GENERATED / "disasm.lst"
DEFAULT_STACK_AUDIT = GENERATED / "stack-audit.json"
DEFAULT_SCENARIO = Path(
    "docs/spec/reset-and-startup/probes/"
    "reset-stack-c04d-natural-50m-cap-scenario.json"
)
DEFAULT_OUT = GENERATED / "reset-stack-growth-scenario.json"
HEX_ADDRESS = re.compile(r"^0x[0-9A-Fa-f]{1,4}$")


def _address(value: Any, field: str) -> int:
    if isinstance(value, int):
        result = value
    elif isinstance(value, str) and HEX_ADDRESS.fullmatch(value):
        result = int(value, 16)
    else:
        raise ValueError(f"{field} must be a 16-bit integer or hexadecimal address")
    if not 0 <= result <= 0xFFFF:
        raise ValueError(f"{field} is outside the BIN address range")
    return result


def _read_disassembly(path: Path) -> tuple[dict[str, Any], dict[int, dict[str, Any]]]:
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    metadata_line = next((line[2:] for line in lines if line.startswith("# {")), None)
    if metadata_line is None:
        raise ValueError("disassembly metadata line is missing")
    metadata = json.loads(metadata_line)
    rows = csv.DictReader(
        (line for line in lines if line and not line.startswith("#")),
        delimiter="\t",
    )
    instructions: dict[int, dict[str, Any]] = {}
    for row in rows:
        address = int(row["address"], 16)
        if address in instructions:
            raise ValueError(f"duplicate disassembly address 0x{address:04X}")
        row["_address"] = address
        row["_bytes"] = bytes.fromhex(row["bytes"])
        row["_direct_access"] = json.loads(row["direct_access"])
        instructions[address] = row
    if not instructions:
        raise ValueError("disassembly has no instruction rows")
    return metadata, instructions


def _scenario_object(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    scenarios = data.get("scenarios") if isinstance(data, dict) else None
    if scenarios is not None:
        if not isinstance(scenarios, list) or len(scenarios) != 1:
            raise ValueError("base scenario wrapper must contain exactly one scenario")
        data = scenarios[0]
    if not isinstance(data, dict) or "id" not in data:
        raise ValueError("base scenario must be a scenario object with an id")
    if data.get("tracepoints"):
        raise ValueError("base scenario already has tracepoints")
    return dict(data)


def build_stack_probe(
    disasm_path: Path,
    stack_audit_path: Path,
    base_scenario_path: Path,
    *,
    scenario_id: str = "RESET-STACK-GROWTH-50M-01",
    mode: str = "candidate",
) -> dict[str, Any]:
    if mode not in {"candidate", "all-growth"}:
        raise ValueError("mode must be 'candidate' or 'all-growth'")
    metadata, instructions = _read_disassembly(disasm_path)
    audit = json.loads(stack_audit_path.read_text(encoding="utf-8-sig"))
    disasm_sha256 = hashlib.sha256(disasm_path.read_bytes()).hexdigest().upper()
    if audit.get("disasm_sha256", "").upper() != disasm_sha256:
        raise ValueError("stack audit does not match the selected disassembly")
    binary_sha256 = metadata.get("binary_sha256", "").upper()
    if not binary_sha256 or audit.get("binary_sha256", "").upper() != binary_sha256:
        raise ValueError("stack audit and disassembly refer to different BIN images")
    if not audit.get("stack_pointer_writes_are_literal_c3"):
        raise ValueError("stack-pointer writes are not fully classified as literal SP=0xC3")

    point_roles: dict[int, set[str]] = {}

    def add(address: int, role: str) -> None:
        if address not in instructions:
            raise ValueError(f"{role} points to undecoded address 0x{address:04X}")
        point_roles.setdefault(address, set()).add(role)

    for slot in metadata.get("vector_slots", []):
        add(_address(slot["address"], "vector slot"), f"vector:{slot['name']}")

    for root in audit.get("roots", []):
        root_name = str(root.get("name", "unnamed"))
        if root.get("entry") is not None:
            add(_address(root["entry"], f"{root_name} root entry"), f"root-entry:{root_name}")
        if root.get("peak_at") is not None:
            add(
                _address(root["peak_at"], f"{root_name} candidate peak"),
                f"root-candidate-peak:{root_name}",
            )

    call_targets: set[int] = set()
    push_sites = 0
    sp_write_sites = 0
    for address, row in instructions.items():
        mnemonic = row["mnemonic"].upper()
        if mnemonic in {"LCALL", "ACALL"}:
            if mode == "all-growth":
                target = _address(row["operands"], f"{mnemonic} target at 0x{address:04X}")
                call_targets.add(target)
        elif mnemonic == "PUSH":
            push_sites += 1
            if mode == "all-growth":
                successor = (address + len(row["_bytes"])) & 0xFFFF
                add(successor, f"after-push:0x{address:04X}")

        for access in row["_direct_access"]:
            if int(access.get("address", -1)) == 0x81 and access.get("mode") == "W":
                sp_write_sites += 1
                if row["operands"].replace(" ", "").upper() != "0X81,#0XC3":
                    raise ValueError(
                        f"unmodeled SP write at 0x{address:04X}: {row['operands']}"
                    )
                successor = (address + len(row["_bytes"])) & 0xFFFF
                add(successor, f"after-sp-reset:0x{address:04X}")

    for target in call_targets:
        add(target, "after-call-frame")

    audit_sites = audit.get("stack_pointer_write_sites", [])
    audited_write_addresses = {
        _address(item["pc"], "stack-pointer write site") for item in audit_sites
    }
    decoded_write_addresses = {
        address
        for address, row in instructions.items()
        if any(
            int(access.get("address", -1)) == 0x81 and access.get("mode") == "W"
            for access in row["_direct_access"]
        )
    }
    if audited_write_addresses != decoded_write_addresses:
        raise ValueError("decoded SP writes do not match the static stack-audit inventory")

    scenario = _scenario_object(base_scenario_path)
    scenario["id"] = scenario_id
    scenario["breakpoints"] = []
    scenario["tracepoints"] = [
        {
            "id": f"sp_{address:04X}",
            "address": f"0x{address:04X}",
            "snapshot": {"sfr": ["SP", "PSW", "IEN0", "IEN1", "IEN2", "IEN3"]},
        }
        for address in sorted(point_roles)
    ]
    scenario["stack_probe"] = {
        "mode": mode,
        "method": (
            "Trace every decoded CALL target and post-PUSH PC, plus vectors, root entries/peak candidates, and post-SP-write PCs."
            if mode == "all-growth"
            else "Trace each vector, root entry, static root peak candidate, and post-SP-write PC."
        ),
        "disasm_sha256": disasm_sha256,
        "binary_sha256": binary_sha256,
        "instruction_count": len(instructions),
        "unique_call_targets": len(call_targets),
        "push_sites": push_sites,
        "sp_write_sites": sp_write_sites,
        "tracepoint_count": len(point_roles),
        "tracepoint_roles": {
            f"0x{address:04X}": sorted(roles)
            for address, roles in sorted(point_roles.items())
        },
        "limitations": [
            "Bounded simulator profile only; absence of a hit does not prove unreachability.",
            (
                "All decoded direct calls and PUSH instructions are traced in all-growth mode; candidate mode samples only analyzer-selected root peaks. Undecoded/computed control flow remains outside both modes."
                if mode == "all-growth"
                else "Candidate mode is not a continuous stack scan: it may miss a lower non-peak branch that happens to be the runtime maximum in the bounded profile."
            ),
            "Listed interrupt vectors and inventoried direct SP writes are included in both modes.",
            "Tracepoint logging records stack-growth boundaries, not physical board timing or source-to-image provenance.",
        ],
    }
    return scenario


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--disasm", type=Path, default=DEFAULT_DISASM)
    parser.add_argument("--stack-audit", type=Path, default=DEFAULT_STACK_AUDIT)
    parser.add_argument("--base-scenario", type=Path, default=DEFAULT_SCENARIO)
    parser.add_argument("--id", default="RESET-STACK-GROWTH-50M-01")
    parser.add_argument("--mode", choices=("candidate", "all-growth"), default="candidate")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()
    scenario = build_stack_probe(
        args.disasm,
        args.stack_audit,
        args.base_scenario,
        scenario_id=args.id,
        mode=args.mode,
    )
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(
        json.dumps(scenario, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        f"OK: {scenario['stack_probe']['tracepoint_count']} stack-growth "
        f"tracepoints -> {args.out}"
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
