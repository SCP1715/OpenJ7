#!/usr/bin/env python3
"""Compare the indexed raw-angle path against the pinned BIN in Keil."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "spec-extract"))
from _common import DEFAULT_BIN, sha256, write_json  # noqa: E402
from emu import DEFAULT_HEADER, DEFAULT_UV4, execute, execute_batch  # noqa: E402
from ihx_to_bin import convert  # noqa: E402
from ignition_function_vectors import VECTORS  # noqa: E402

DEFAULT_PROJECT = ROOT / "docs/spec/_generated/emu-runs/reset-device-package2-20261030/openj7_CFG-MOD00_FNDF24-BB_DF24-TAKEN.uvproj"
WORK_DIR = Path(r"C:\OpenJ7RefSimProbe\iter7_6_ignition_function")
BUILD_DIR = ROOT / "build-iter7_6-ignition-function"
ORIGINAL_OUT = ROOT / "tools/original_ignition_function_results.json"
C_OUT = ROOT / "tools/c_ignition_function_results.json"
EXPECTED_BIN_SHA256 = "64F8E9430E3B0063A4924A96699F10C58A6428F81C8F0CE8F2A009A46B606C7B"


def byte(value: str | int) -> int:
    return value if isinstance(value, int) else int(value, 16)


def run_original(args: argparse.Namespace) -> list[dict]:
    image = args.bin.read_bytes()
    if sha256(args.bin) != EXPECTED_BIN_SHA256:
        raise ValueError("Pinned reference BIN SHA-256 mismatch")
    scenarios = []
    for vector in VECTORS:
        (_, mode, rpm, throttle, pressure, bit_5a, state_6b, _,
         coolant_index, air_index, air_enabled) = vector["values"]
        correction = image[0x6EC8 + coolant_index]
        if air_enabled:
            correction = (correction + image[0x84BA + air_index]) & 0xFF
        scenarios.append({
            "id": vector["id"],
            "function_id": "MOD00_FNDE9E",
            "spec_item": "SPEC-ign-003",
            "start": "reset",
            "start_pc": "0xDE9E",
            "set_ram": [
                {"space": "D", "address": "0x52", "bytes": [throttle]},
                {"space": "D", "address": "0x57", "bytes": [rpm]},
                {"space": "D", "address": "0x6B", "bytes": [state_6b]},
                {"space": "D", "address": "0x2B", "bytes": [0x04 if bit_5a else 0]},
                {"space": "X", "address": "0xF832", "bytes": [mode]},
                {"space": "X", "address": "0xF89A", "bytes": [pressure]},
                {"space": "X", "address": "0xF802", "bytes": [correction]},
            ],
            "breakpoints": ["0xDEFB"],
            "snapshot": {"pc": True, "ram": [
                {"space": "D", "start": "0x62", "length": 1},
            ]},
        })
    results = execute_batch(args.bin, scenarios, args.project, args.uv4,
                            args.work_dir, args.header, timeout=240)
    rows = []
    for vector, result in zip(VECTORS, results, strict=True):
        values = result["snapshot"]["values"]
        rows.append({"id": vector["id"], "raw": byte(values["D_0062"]),
                     "correction_f802": correction_for_vector(image, vector),
                     "pc": values.get("PC")})
    write_json(args.original_out, {
        "reference_bin_sha256": sha256(args.bin), "rows": rows,
    })
    return rows


def run_c(args: argparse.Namespace) -> list[dict]:
    args.build_dir.mkdir(parents=True, exist_ok=True)
    ihx = args.build_dir / "ignition-function-test.ihx"
    image = args.build_dir / "ignition-function-test.bin"
    flags = [str(args.sdcc), "-mmcs51", "--model-small", "--std-c99",
             "--opt-code-size", "--code-size", "65536", "-Iinc", "-Icfg"]
    objects = []
    for source in ("tools/ignition_function_test_main.c", "src/ignition.c",
                   "src/calibration.c", "src/calibration_data.c"):
        obj = args.build_dir / (Path(source).stem + ".rel")
        subprocess.run(flags + ["-c", "-o", str(obj), source],
                       cwd=ROOT, check=True)
        objects.append(obj)
    subprocess.run(flags + ["-o", str(ihx), *(str(obj) for obj in objects)],
                   cwd=ROOT, check=True)
    occupied, binary_hash = convert(ihx, image)
    inputs = [value for vector in VECTORS for value in vector["values"]]
    scenario = {
        "id": "C-IGNITION-FUNCTION-HARNESS",
        "start": "reset",
        "single_step": 50000,
        "set_ram": [{"space": "X", "address": "0xE000", "bytes": inputs}],
        "snapshot": {"pc": True, "ram": [
            {"space": "X", "start": "0xE100", "length": 13},
        ]},
    }
    result = execute(image, scenario, args.project, args.uv4, args.work_dir,
                     args.header, timeout=240)
    values = result["snapshot"]["values"]
    rows = [{"id": vector["id"],
             "correction_f802": byte(values[f"X_{0xE100 + index * 2:04X}"]),
             "raw": byte(values[f"X_{0xE101 + index * 2:04X}"])}
            for index, vector in enumerate(VECTORS)]
    if byte(values["X_E10C"]) != 0xA5:
        raise RuntimeError("C ignition harness did not finish")
    write_json(args.c_out, {
        "binary_sha256": binary_hash, "occupied_rom_bytes": occupied,
        "rows": rows,
    })
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bin", type=Path, default=DEFAULT_BIN)
    parser.add_argument("--project", type=Path, default=DEFAULT_PROJECT)
    parser.add_argument("--uv4", type=Path, default=DEFAULT_UV4)
    parser.add_argument("--header", type=Path, default=DEFAULT_HEADER)
    parser.add_argument("--work-dir", type=Path, default=WORK_DIR)
    parser.add_argument("--build-dir", type=Path, default=BUILD_DIR)
    parser.add_argument("--sdcc", type=Path, default=Path(shutil.which("sdcc") or r"C:\Program Files\SDCC\bin\sdcc.exe"))
    parser.add_argument("--original-out", type=Path, default=ORIGINAL_OUT)
    parser.add_argument("--c-out", type=Path, default=C_OUT)
    args = parser.parse_args()
    original = run_original(args)
    c_rows = run_c(args)
    c_index = {row["id"]: row for row in c_rows}
    all_pass = True
    print("Scenario | BIN/C F802 | BIN/C raw | delta F802/raw | status")
    for row in original:
        c_row = c_index[row["id"]]
        delta_correction = (c_row["correction_f802"]
                            - row["correction_f802"]) & 0xFF
        delta_raw = (c_row["raw"] - row["raw"]) & 0xFF
        status = "PASS" if delta_correction == 0 and delta_raw == 0 else "FAIL"
        all_pass &= status == "PASS"
        print(f"{row['id']} | {row['correction_f802']}/"
              f"{c_row['correction_f802']} | {row['raw']}/{c_row['raw']} | "
              f"{delta_correction}/{delta_raw} | {status}")
    print(f"C image ROM: {json_rom(args.c_out)} bytes")
    return 0 if all_pass else 1


def json_rom(path: Path) -> int:
    import json
    return int(json.loads(path.read_text(encoding="utf-8"))["occupied_rom_bytes"])


def correction_for_vector(image: bytes, vector: dict) -> int:
    values = vector["values"]
    coolant_index, air_index, air_enabled = values[8:11]
    correction = image[0x6EC8 + coolant_index]
    if air_enabled:
        correction = (correction + image[0x84BA + air_index]) & 0xFF
    return correction


if __name__ == "__main__":
    raise SystemExit(main())
