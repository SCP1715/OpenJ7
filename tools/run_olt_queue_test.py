"""Проверяет production TX/RX на ABI SDCC в uCsim с явными событиями TI."""
import argparse
import json
from pathlib import Path
import shlex
import subprocess

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--production-dir", type=Path)
parser.add_argument("--output-dir", type=Path, default=Path("build-test-olt-queue"))
parser.add_argument("--smoke", action="store_true",
                    help="дополнительно выполнить production OLT_Smoke_Check")
parser.add_argument("--bench", action="store_true",
                    help="выполнить OLT_Bench_Smoke_Check с тестовыми датчиками")
args = parser.parse_args()
if args.bench:
    args.smoke = True
args.output_dir.mkdir(parents=True, exist_ok=True)
if args.production_dir is not None:
    flags = json.loads((args.production_dir / "compiler-flags.json").read_text(
        encoding="utf-8"))
else:
    output = subprocess.check_output(
        ["make", "-s", "print-sdcc-flags"], cwd=ROOT, text=True)
    flag_line = next(line for line in output.splitlines()
                     if line.startswith("SDCC_FLAGS="))
    flags = shlex.split(flag_line.split("=", 1)[1])
flags += ["-DOPENJ7_FIXED_LAYOUT", "-DOPENJ7_TEST_EEPROM_OLT_PATH"]
if args.smoke:
    flags.append("-DOPENJ7_TEST_OLT")
if args.bench:
    flags += ["-DOPENJ7_TEST_BENCH", "-DOPENJ7_SOFTWARE_BENCH"]
obj = args.output_dir / "olt_queue_ucsim_test.rel"
image = obj.with_suffix(".ihx")
compiler = "C:/Program Files/SDCC/bin/sdcc.exe"
subprocess.run([compiler, *flags, "-c", "-o", str(obj), "tests/olt_queue_ucsim_test.c"], cwd=ROOT, check=True)
subprocess.run([compiler, *flags, "-o", str(image), str(obj)], cwd=ROOT, check=True)
subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                "tools/run_olt_ucsim.ps1", "-Image", str(image), "-Listing", str(obj.with_suffix(".rst")),
                "-CheckName", "OLT_Queue_Safety", "-CpuType", "52", "-TimeoutMilliseconds", "30000"], cwd=ROOT, check=True)
