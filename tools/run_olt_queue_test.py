"""Проверяет production TX/RX на ABI SDCC в uCsim с явными событиями TI."""
import argparse
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--production-dir", type=Path, required=True)
parser.add_argument("--output-dir", type=Path, default=Path("build-test-olt-queue"))
args = parser.parse_args()
args.output_dir.mkdir(parents=True, exist_ok=True)
flags = json.loads((args.production_dir / "compiler-flags.json").read_text(encoding="utf-8"))
flags += ["-DOPENJ7_TEST_EEPROM_OLT_PATH"]
obj = args.output_dir / "olt_queue_ucsim_test.rel"
image = obj.with_suffix(".ihx")
compiler = "C:/Program Files/SDCC/bin/sdcc.exe"
subprocess.run([compiler, *flags, "-c", "-o", str(obj), "tests/olt_queue_ucsim_test.c"], cwd=ROOT, check=True)
subprocess.run([compiler, *flags, "-o", str(image), str(obj)], cwd=ROOT, check=True)
subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                "tools/run_olt_ucsim.ps1", "-Image", str(image), "-Listing", str(obj.with_suffix(".rst")),
                "-CheckName", "OLT_Queue_Safety", "-CpuType", "52", "-TimeoutMilliseconds", "30000"], cwd=ROOT, check=True)
