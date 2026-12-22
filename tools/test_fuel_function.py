#!/usr/bin/env python3
"""Compare source-visible MOD00_FNE2A5 stages with the pinned BIN."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "spec-extract"))
from _common import DEFAULT_BIN, sha256, write_json  # noqa: E402
from emu import DEFAULT_HEADER, DEFAULT_UV4, execute, execute_batch  # noqa: E402
from ihx_to_bin import convert  # noqa: E402
from function_harness_build import build_function_harness  # noqa: E402

VECTORS_PATH = ROOT / "docs/spec/load-fuel/vectors.json"
WORK_DIR = Path(r"C:\OpenJ7RefSimProbe\iter7_6_fuel_function")
BUILD_DIR = ROOT / "build-iter7_6-fuel-function"
OUTPUT = ROOT / "tools/fuel_function_comparison.json"
EXPECTED_BIN_SHA256 = "64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B"
FUNCTION_VECTOR_IDS = [
    "LOAD-DAD-GBC-MID-STATE-01",
    "LOAD-DAD-GBC-HIGH-IDLE-FILTER-01",
    "LOAD-DAD-GBC-ZERO-RPM-01",
    "LOAD-DAD-GBC-MID-THROTTLE-32-01",
    "LOAD-DAD-GBC-HIGH-THROTTLE-80-01",
    "LOAD-DAD-GBC-ZERO-RPM-THROTTLE-16-01",
]
OUTPUT_FIELDS = [
    ("combined_fill", "X_F869", "X_F86A", 0),
    ("filtered_fill", "X_F82C", "X_F82D", 0),
    ("throttle_factor", "X_F945", None, 4),
    ("pressure_factor", "X_F8B9", None, 5),
    ("temperature_fraction", "X_F979", None, 6),
    ("temperature_state", "X_F99A", None, 7),
    ("derived_fill", "X_F808", "X_F809", 10),
    ("output_byte", "X_FF48", None, 12),
]


def byte(value: str | int) -> int:
    return value if isinstance(value, int) else int(value, 16)


def load_vectors() -> list[dict]:
    doc = json.loads(VECTORS_PATH.read_text(encoding="utf-8"))
    by_id = {item["id"]: item for item in doc["vectors"]}
    vectors = [by_id[vector_id] for vector_id in FUNCTION_VECTOR_IDS]
    if any(item["source"] != "reference-bin-emulator" for item in vectors):
        raise ValueError("Fuel reference vectors are not measured BIN outputs")
    return vectors


def seed_dict(vector: dict) -> tuple[dict[int, int], dict[int, int]]:
    direct: dict[int, int] = {}
    xdata: dict[int, int] = {}
    for region in vector["stimulus"]["debugger_seed"]["direct_bytes"]:
        memory = direct if region["space"] == "D" else xdata
        start = int(region["address"], 16)
        for offset, value in enumerate(region["bytes"]):
            memory[start + offset] = int(value)
    return direct, xdata


def make_source_inputs(vector: dict, image: bytes) -> list[int]:
    direct, xdata = seed_dict(vector)
    # Эти raw-entry векторы проверяют MAP/GBC-ветку, а не режим из BIN.
    options = image[0x5F02] | 0x01
    rpm_coordinate = direct.get(0x57, 0)
    air_temperature = xdata.get(0xF87B, 0)
    coolant_temperature = direct.get(0x4E, 0)
    crank_interval = direct.get(0x38, 0) | (direct.get(0x39, 0) << 8)
    return [
        options,
        rpm_coordinate,
        direct.get(0x55, 0),
        direct.get(0x65, 0),
        direct.get(0x47, 0), direct.get(0x48, 0), 0,
        xdata.get(0xF98C, 0), xdata.get(0xF89A, 0),
        (rpm_coordinate + 4) >> 3,
        air_temperature, xdata.get(0xF93B, 0),
        xdata.get(0xF99B, 0), min(0x26, air_temperature), 1,
        xdata.get(0xF887, 0), xdata.get(0xF888, 0), coolant_temperature,
        xdata.get(0xF82C, 0), xdata.get(0xF82D, 0),
        image[0x5F07], image[0x5F08], image[0x5F09],
        (direct.get(0x2B, 0) >> 1) & 1,
        crank_interval & 0xFF, crank_interval >> 8,
        xdata.get(0xF832, 0), 0, 0, 0,
    ]


def run_original(args: argparse.Namespace, vectors: list[dict]) -> list[dict]:
    image = args.bin.read_bytes()
    scenarios = []
    for vector in vectors:
        seed = vector["stimulus"]["debugger_seed"]
        scenarios.append({
            "id": vector["id"],
            "function_id": "MOD00_FNE2A5",
            "spec_item": "SPEC-load-017",
            "start": "reset",
            "start_pc": "0xE2A5",
            "set_ram": seed["direct_bytes"],
            "set_sfr": seed.get("sfr", []),
            "breakpoints": ["0xE49A"],
            "snapshot": {"pc": True, "sfr": [
                "MD0", "MD1", "MD2", "MD3", "MD4", "MD5", "ARCON",
            ], "ram": [
                {"space": "X", "start": address, "length": length}
                for address, length in (("0xF869", 2), ("0xF82C", 2),
                                        ("0xF945", 1), ("0xF8B9", 1),
                                        ("0xF979", 1), ("0xF99A", 1),
                                        ("0xF808", 2), ("0xFF48", 1))
            ]},
        })
    results = execute_batch(args.bin, scenarios, args.project, args.uv4,
                            args.work_dir, args.header, timeout=240)
    rows = []
    for vector, result in zip(vectors, results, strict=True):
        values = result["snapshot"]["values"]
        rows.append({
            "id": vector["id"],
            "original": {
                "combined_fill": byte(values["X_F869"]) |
                    (byte(values["X_F86A"]) << 8),
                "filtered_fill": byte(values["X_F82C"]) |
                    (byte(values["X_F82D"]) << 8),
                "throttle_factor": byte(values["X_F945"]),
                "pressure_factor": byte(values["X_F8B9"]),
                "temperature_fraction": byte(values["X_F979"]),
                "temperature_state": byte(values["X_F99A"]),
                "derived_fill": byte(values["X_F808"]) |
                    (byte(values["X_F809"]) << 8),
                "output_byte": byte(values["X_FF48"]),
            },
            "mdu_state_at_return": {
                name: byte(values[name])
                for name in ("MD0", "MD1", "MD2", "MD3", "MD4", "MD5", "ARCON")
            },
            "measured_vector_expected": {
                key: byte(value) for key, value in vector["observed"].items()
                if key in {"X_F869", "X_F86A", "X_F82C", "X_F82D",
                           "X_F945", "X_F8B9", "X_F979", "X_F99A"}
            },
        })
    return rows


def run_c(args: argparse.Namespace, vectors: list[dict]) -> dict[str, dict]:
    image_source = args.bin.read_bytes()
    args.build_dir.mkdir(parents=True, exist_ok=True)
    ihx = args.build_dir / "fuel-function-test.ihx"
    image = args.build_dir / "fuel-function-test.bin"
    build_function_harness(args.sdcc, args.build_dir,
                           "tools/fuel_function_test_main.c", ihx,
                           test_bench=False, reference_bin=args.bin)
    occupied, binary_hash = convert(ihx, image)
    inputs = [value for vector in vectors
              for value in make_source_inputs(vector, image_source)]
    scenario = {
        "id": "C-FUEL-FUNCTION-HARNESS",
        "start": "reset",
        "single_step": 80000,
        "set_ram": [{"space": "X", "address": "0xE000", "bytes": inputs}],
        "snapshot": {"pc": True, "ram": [
            {"space": "X", "start": "0xE100", "length": 79},
        ]},
    }
    result = execute(image, scenario, args.project, args.uv4, args.work_dir,
                     args.header, timeout=240)
    values = result["snapshot"]["values"]
    if byte(values["X_E14E"]) != 0xA5:
        raise RuntimeError("C fuel harness did not finish")
    output = {}
    for index, vector in enumerate(vectors):
        base = 0xE100 + index * 13
        get = lambda offset: byte(values[f"X_{base + offset:04X}"])
        output[vector["id"]] = {
            "combined_fill": get(0) | (get(1) << 8),
            "filtered_fill": get(2) | (get(3) << 8),
            "throttle_factor": get(4),
            "pressure_factor": get(5),
            "temperature_fraction": get(6),
            "temperature_state": get(7),
            "temperature_curve_factor": get(8),
            "valid": get(9),
            "derived_fill": get(10) | (get(11) << 8),
            "output_byte": get(12),
        }
    return {"rows": output, "rom_bytes": occupied,
            "binary_sha256": binary_hash}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bin", type=Path, default=DEFAULT_BIN)
    parser.add_argument("--project", type=Path, default=ROOT / "docs/spec/_generated/emu-runs/reset-device-package2-20261030/openj7_CFG-MOD00_FNDF24-BB_DF24-TAKEN.uvproj")
    parser.add_argument("--uv4", type=Path, default=DEFAULT_UV4)
    parser.add_argument("--header", type=Path, default=DEFAULT_HEADER)
    parser.add_argument("--work-dir", type=Path, default=WORK_DIR)
    parser.add_argument("--build-dir", type=Path, default=BUILD_DIR)
    parser.add_argument("--sdcc", type=Path, default=Path(shutil.which("sdcc") or r"C:\Program Files\SDCC\bin\sdcc.exe"))
    parser.add_argument("--out", type=Path, default=OUTPUT)
    args = parser.parse_args()
    if sha256(args.bin) != EXPECTED_BIN_SHA256:
        raise ValueError("Pinned reference BIN SHA-256 mismatch")
    vectors = load_vectors()
    original = run_original(args, vectors)
    c_run = run_c(args, vectors)
    c_rows = c_run["rows"]
    all_pass = True
    rows = []
    excluded = []
    print("Scenario | component | BIN | C | delta | status")
    for item in original:
        c_values = c_rows[item["id"]]
        vector = next(value for value in vectors if value["id"] == item["id"])
        _, xdata = seed_dict(vector)
        curve_index = xdata.get(0xF887, 0)
        curve_fraction = xdata.get(0xF888, 0)
        in_descriptor = curve_index < 38 or (
            curve_index == 38 and curve_fraction == 0
        )
        row = {"id": item["id"], "components": {},
               "mdu_state_at_return": item["mdu_state_at_return"],
               "source_curve_coordinate": [curve_index, curve_fraction]}
        if not in_descriptor:
            if c_values["valid"]:
                raise AssertionError(f"{item['id']}: invalid coordinate accepted")
            row["status"] = "OUT_OF_DESCRIPTOR"
            excluded.append(item["id"])
            print(f"{item['id']} | source coordinate {curve_index}:{curve_fraction} "
                  "| n/a | n/a | n/a | OUT_OF_DESCRIPTOR")
            rows.append(row)
            continue
        if not c_values["valid"]:
            raise AssertionError(f"{item['id']}: calculation rejected")
        row["status"] = "PASS"
        for name, *_ in OUTPUT_FIELDS:
            expected = item["original"][name]
            actual = c_values[name]
            passed = expected == actual
            all_pass &= passed
            if not passed:
                row["status"] = "FAIL"
            row["components"][name] = {
                "original": expected, "c": actual,
                "delta": actual - expected,
                "status": "PASS" if passed else "FAIL",
            }
            print(f"{item['id']} | {name} | {expected} | {actual} | "
                  f"{actual - expected} | {'PASS' if passed else 'FAIL'}")
        rows.append(row)
    write_json(args.out, {
        "reference_bin_sha256": sha256(args.bin),
        "c_rom_bytes": c_run["rom_bytes"],
        "c_binary_sha256": c_run["binary_sha256"],
        "rows": rows,
        "out_of_descriptor_vectors": excluded,
        "all_pass": all_pass,
        "limitation": "This compares the source MOD00_FNE2A5 outputs for in-descriptor seeded coordinates. MOD06 injector duration and timer ticks remain unresolved.",
    })
    compared = sum(row["status"] == "PASS" for row in rows)
    print(f"Fuel C harness ROM: {c_run['rom_bytes']} bytes; "
          f"in-descriptor: {compared}/{len(rows) - len(excluded)} "
          f"{'PASS' if all_pass else 'FAIL'}; "
          f"out-of-descriptor excluded: {len(excluded)}")
    return 0 if all_pass else 1


if __name__ == "__main__":
    raise SystemExit(main())
