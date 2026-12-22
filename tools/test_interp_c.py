#!/usr/bin/env python3
"""Собирает изолированный C reader harness и выполняет его в Keil C509."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "spec-extract"))
from _common import DEFAULT_BIN, write_json  # noqa: E402
from emu import DEFAULT_HEADER, DEFAULT_UV4, execute  # noqa: E402
from ihx_to_bin import convert  # noqa: E402


DEFAULT_PROJECT = ROOT / "docs/spec/_generated/emu-runs/reset-device-package2-20261030/openj7_CFG-MOD00_FNDF24-BB_DF24-TAKEN.uvproj"
DEFAULT_WORK_DIR = Path(r"C:\OpenJ7RefSimProbe\iter7_5_interp_c")
BUILD_DIR = ROOT / "build-iter7_5-interp"
VECTORS = ROOT / "tools/interpolation_test_vectors.json"
OUTPUT = ROOT / "tools/c_interp_results.json"


def read_byte(value: str | int) -> int:
    return value if isinstance(value, int) else int(value, 16)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdcc", type=Path, default=Path(shutil.which("sdcc") or r"C:\Program Files\SDCC\bin\sdcc.exe"))
    parser.add_argument("--project", type=Path, default=DEFAULT_PROJECT)
    parser.add_argument("--uv4", type=Path, default=DEFAULT_UV4)
    parser.add_argument("--header", type=Path, default=DEFAULT_HEADER)
    parser.add_argument("--work-dir", type=Path, default=DEFAULT_WORK_DIR)
    parser.add_argument("--out", type=Path, default=OUTPUT)
    args = parser.parse_args()

    vector_doc = json.loads(VECTORS.read_text(encoding="utf-8"))
    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    ihx = BUILD_DIR / "interp-test.ihx"
    image = BUILD_DIR / "interp-test.bin"
    flags = [
        str(args.sdcc), "-mmcs51", "--model-small", "--std-c99",
        "--opt-code-size", "--code-size", "65536", "-Iinc", "-Icfg",
        "-DOPENJ7_SMOKE_TEST", "-DTRIGGER_60_2",
    ]
    objects = []
    for source in ("tools/interp_test_main.c", "src/calibration.c",
                   "src/calibration_data.c"):
        obj = BUILD_DIR / (Path(source).stem + ".rel")
        subprocess.run(flags + ["-c", "-o", str(obj), source],
                       cwd=ROOT, check=True)
        objects.append(obj)
    subprocess.run(flags + ["-o", str(ihx), *(str(obj) for obj in objects)],
                   cwd=ROOT, check=True)
    used_bytes, image_sha256 = convert(ihx, image)

    input_bytes = []
    for vector in vector_doc["vectors"]:
        input_bytes.extend((
            (vector["x_index"] << 4) | vector["x_fraction"],
            (vector["y_index"] << 4) | vector["y_fraction"],
        ))
    scenario = {
        "id": "C-INTERPOLATION-HARNESS",
        "start": "reset",
        "single_step": 10000,
        "set_ram": [{"space": "X", "address": "0xE000", "bytes": input_bytes}],
        "snapshot": {
            "pc": True,
            "cycle": True,
            "ram": [
                {"space": "X", "start": "0xE020", "length": 20},
                {"space": "X", "start": "0xE034", "length": 1},
            ],
        },
    }
    result = execute(
        image, scenario, args.project, args.uv4, args.work_dir,
        args.header, timeout=180,
    )
    values = result["snapshot"]["values"]
    done = read_byte(values["X_E034"])
    if done != 0xA5:
        raise RuntimeError(f"C harness не завершён: marker=0x{done:02X}")

    rows = []
    for index, vector in enumerate(vector_doc["vectors"]):
        low = read_byte(values[f"X_{0xE020 + 2 * index:04X}"])
        high = read_byte(values[f"X_{0xE021 + 2 * index:04X}"])
        exact = vector["x_fraction"] == 0 and vector["y_fraction"] == 0
        rows.append({
            "id": vector["id"],
            "x_q4": (vector["x_index"] << 4) | vector["x_fraction"],
            "y_q4": (vector["y_index"] << 4) | vector["y_fraction"],
            "mode": "exact-cell" if exact else "Q8-weighted-sum",
            "value": low | (high << 8),
        })

    write_json(args.out, {
        "image": str(image),
        "image_sha256": image_sha256,
        "occupied_rom_bytes": used_bytes,
        "rows": rows,
    })
    for row in rows:
        print(f"{row['id']}: C=0x{row['value']:04X} ({row['mode']})")
    print(f"C harness ROM: {used_bytes} occupied bytes; saved: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
