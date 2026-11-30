"""Проверка арифметических оптимизаций на полных диапазонах входов."""

import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


def extract_function(path, name):
    source = (ROOT / path).read_text(encoding="utf-8")
    match = re.search(r"(?:static\s+)?(?:u?int(?:8|16)_t)\s+"
                      + re.escape(name) + r"\s*\([^;{]*\)\s*\{", source)
    if not match:
        raise AssertionError(f"Function not found: {path}: {name}")
    start = source.index("{", match.start())
    depth = 1
    end = start + 1
    while depth:
        if source[end] == "{":
            depth += 1
        elif source[end] == "}":
            depth -= 1
        end += 1
    return source[match.start():end]


class RomOptimizationEquivalenceTest(unittest.TestCase):
    def test_full_arithmetic_ranges_and_average_history(self):
        compiler = os.environ.get("OPENJ7_HOST_CC")
        if not compiler:
            candidates = [Path("C:/msys64/mingw64/bin/gcc.exe"),
                          Path("C:/msys64/ucrt64/bin/gcc.exe")]
            compiler = next((str(path) for path in candidates if path.is_file()), None)
        compiler = compiler or shutil.which("gcc")
        if not compiler:
            self.skipTest("Host C compiler unavailable; set OPENJ7_HOST_CC")
        sensors = (ROOT / "src/sensors.c").read_text(encoding="utf-8")
        state = re.search(r"typedef struct \{[^{}]*\} Sensor_Average_State;", sensors)
        self.assertIsNotNone(state)
        functions = [state[0]] + [extract_function(path, name) for path, name in (
            ("src/idle.c", "idle_signed_q7_step"),
            ("src/calibration.c", "Calibration_Multiply_U16_Q8"),
            ("src/calibration.c", "Calibration_Signed_Q8_Step"),
            ("src/eeprom_store.c", "eeprom_store_crc_step"),
            ("src/sensors.c", "average_32"),
        )]
        with tempfile.TemporaryDirectory(prefix="openj7-rom-equivalence-") as directory:
            output = Path(directory)
            (output / "rom_optimization_functions.h").write_text(
                "\n\n".join(functions) + "\n", encoding="utf-8")
            executable = output / "equivalence.exe"
            environment = dict(os.environ)
            environment["PATH"] = str(Path(compiler).parent) + os.pathsep + environment.get("PATH", "")
            compile_result = subprocess.run([
                compiler, "-std=c99", "-O2", "-Wall", "-Wextra", "-Werror",
                "-I", str(output), str(ROOT / "tests/rom_optimization_equivalence_test.c"),
                "-o", str(executable),
            ], capture_output=True, text=True, env=environment)
            self.assertEqual(compile_result.returncode, 0,
                             compile_result.stdout + compile_result.stderr)
            result = subprocess.run([str(executable)], capture_output=True, text=True,
                                    timeout=60, env=environment)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("average32: PASS", result.stdout)
            print(result.stdout, end="")


if __name__ == "__main__":
    unittest.main()
