"""Проверяет исходные C-функции standalone-драйвера с моделью Flash."""
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


def function_source(source, name):
    match = re.search(r"^static [^\n]+ " + name + r"\([^;]+?\)\n\{", source, re.M)
    if not match:
        raise AssertionError(name)
    end, depth = match.end(), 1
    while depth:
        depth += (source[end] == "{") - (source[end] == "}")
        end += 1
    return source[match.start():end]


class OltDriverTest(unittest.TestCase):
    def test_driver_logic(self):
        compiler = os.environ.get("OPENJ7_HOST_CC") or shutil.which("gcc")
        preferred = Path("C:/msys64/mingw64/bin/gcc.exe")
        if preferred.exists():
            compiler = str(preferred)
        if not compiler:
            self.skipTest("Нужен host C compiler gcc")
        source = (ROOT / "olt_driver/driver.c").read_text(encoding="utf-8")
        definitions = "\n".join((line for line in re.findall(r"^#define .+$", source, re.M)
                               if not line.startswith("#define OPENJ7_XDATA")))
        logic = "\n".join(function_source(source, name) for name in (
            "crc_update", "flash_image_crc", "flash_wait", "handle_request", "finish_request"))
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            (folder / "olt_driver_logic.inc").write_text(definitions + "\n" + logic, encoding="utf-8")
            # Native common.h заменён stdint: unsigned int на host имеет 32 бита.
            (folder / "native.h").write_text(
                "#include <stdint.h>\n#define OPENJ7_COMMON_H\n#define OPENJ7_XDATA\n", encoding="ascii")
            image = folder / "driver-test.exe"
            subprocess.run([compiler, "-std=c99", "-O2", "-include", str(folder / "native.h"),
                            "-I" + str(ROOT / "inc"), "-I" + str(folder),
                            str(ROOT / "tests/support/olt_driver_host_test.c"),
                            "-o", str(image)], check=True)
            subprocess.run([str(image)], check=True, timeout=30)


if __name__ == "__main__":
    unittest.main()
