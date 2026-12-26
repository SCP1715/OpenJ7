"""Сборка изолированных функциональных harness-образов OpenJ7."""

from __future__ import annotations

import shlex
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CALIBRATION_MANIFEST = ROOT / "docs/spec/_generated/calibration_manifest.json"

# Набор закрывает реальные зависимости топлива и зажигания, не включая main
# и загрузчик. Калибровки оставлены настоящими, поскольку harness сравнивает
# результат расчёта с эталонным BIN.
MODULES = (
    "hal", "eeprom_24lc04", "eeprom_store", "sensors",
    "pressure_axis_coordinate", "calibration", "calibration_data",
    "fuel", "ccu_event_value", "ignition", "lambda", "gtc", "knock",
    "start", "fan", "cutoff", "idle", "diagnostics", "olt",
)


def build_function_harness(sdcc: Path, build_dir: Path, main_source: str,
                           image_path: Path, test_bench: bool,
                           reference_bin: Path,
                           modules: tuple[str, ...] | None = None,
                           extra_sources: tuple[str, ...] = ()) -> None:
    """Собирает стенд с тем же ABI, что и production-модули SDCC."""
    make_args = [
        "make", "-s", "print-sdcc-flags",
        "OPENJ7_ALLOW_UNMASKED_DTC=1",
        "OPENJ7_SMOKE_TEST=0",
        f"OPENJ7_TEST_BENCH={1 if test_bench else 0}",
        "TRIGGER_PROFILE=60_2",
    ]
    output = subprocess.check_output(make_args, cwd=ROOT, text=True,
                                     encoding="utf-8")
    flags_line = next(line for line in output.splitlines()
                      if line.startswith("SDCC_FLAGS="))
    flags = shlex.split(flags_line.partition("=")[2])
    flags.extend(("-DOPENJ7_SMOKE_TEST", "-DOPENJ7_FUNCTION_PROBE"))

    build_dir.mkdir(parents=True, exist_ok=True)
    calibration_source = build_dir / "calibration_data_reference.c"
    calibration_source.write_text(
        calibration_source_for_bin(reference_bin), encoding="utf-8")
    objects = []
    selected_modules = MODULES if modules is None else modules
    for module in selected_modules:
        obj = build_dir / f"{module}.rel"
        source = ROOT / "src" / f"{module}.c"
        if module == "calibration_data":
            source = calibration_source
        subprocess.run([str(sdcc), *flags, "-c", "-o", str(obj), str(source)],
                       cwd=ROOT, check=True)
        objects.append(obj)

    for source_name in extra_sources:
        source = ROOT / source_name
        obj = build_dir / f"{source.stem}.rel"
        subprocess.run([str(sdcc), *flags, "-c", "-o", str(obj), str(source)],
                       cwd=ROOT, check=True)
        objects.append(obj)

    main_obj = build_dir / f"{Path(main_source).stem}.rel"
    subprocess.run([str(sdcc), *flags, "-c", "-o", str(main_obj), main_source],
                   cwd=ROOT, check=True)
    subprocess.run([str(sdcc), *flags, "-o", str(image_path),
                    str(main_obj), *(str(obj) for obj in objects)],
                   cwd=ROOT, check=True)


def calibration_source_for_bin(reference_bin: Path) -> str:
    """Подставляет таблицы ровно из BIN, с которым сверяются векторы."""
    image = reference_bin.read_bytes()
    if len(image) != 0x10000:
        raise ValueError("Эталонный BIN для функциональных тестов должен быть 64 КБ")

    manifest = json.loads(CALIBRATION_MANIFEST.read_text(encoding="utf-8"))
    records = {record["symbol"]: record
               for group in ("maps", "parameters")
               for record in manifest[group]}
    source_path = ROOT / "src/calibration_data.c"
    source = source_path.read_text(encoding="utf-8")
    header = (ROOT / "inc/calibration_data.h").read_text(encoding="utf-8")

    for symbol, record in records.items():
        declaration = re.compile(
            r"(?P<prefix>OPENJ7_CALIBRATION_ROM\s+const\s+"
            r"(?P<ctype>u?int(?:8|16)_t)\s+" + re.escape(symbol)
            + r"\s*\[[^]]+\]\s*=\s*\{)(?P<body>.*?)(?P<suffix>\};)",
            re.DOTALL,
        )
        match = declaration.search(source)
        if match is None:
            alias = re.search(
                r"^#define\s+" + re.escape(symbol) + r"\s+(\w+)\s*$",
                header, re.MULTILINE)
            if alias is not None:
                continue
            raise ValueError(f"Не найдена таблица калибровки {symbol}")

        comment_start = source.rfind("/*", 0, match.start())
        comment_end = source.find("*/", comment_start, match.start())
        comment = source[comment_start:comment_end + 2] if comment_end >= 0 else ""
        address_match = re.search(r"BIN CODE\[0x([0-9A-Fa-f]+)\]", comment)
        if address_match is None:
            raise ValueError(f"У {symbol} нет адреса BIN в комментарии")
        address = int(address_match.group(1), 16)
        size = int(record["size_bytes"])
        c_type = match.group("ctype")
        element_bytes = 2 if c_type.endswith("16_t") else 1
        if size % element_bytes != 0:
            raise ValueError(f"Неверная ширина элемента {symbol}")
        ranges = record.get("source_ranges", [])
        if ranges and address != int(ranges[0]["address"], 16):
            raise ValueError(f"Адрес manifest не совпадает с исходником: {symbol}")
        if len(ranges) == 2 and element_bytes == 2:
            low_range, high_range = ranges
            low = image[int(low_range["address"], 16):
                        int(low_range["address"], 16) + int(low_range["size_bytes"])]
            high = image[int(high_range["address"], 16):
                         int(high_range["address"], 16) + int(high_range["size_bytes"])]
            if len(low) != size // 2 or len(high) != size // 2:
                raise ValueError(f"Неверные плоскости калибровки {symbol}")
            values = bytes(cell for pair in zip(low, high) for cell in pair)
        else:
            values = image[address:address + size]
        if len(values) != size:
            raise ValueError(f"Калибровка выходит за BIN: {symbol}")

        cells = []
        for offset in range(0, size, element_bytes):
            value = values[offset]
            if element_bytes == 2:
                value |= values[offset + 1] << 8
            if c_type.startswith("int"):
                sign_bit = 1 << (element_bytes * 8 - 1)
                if value & sign_bit:
                    value -= 1 << (element_bytes * 8)
                cells.append(str(value))
            else:
                cells.append(str(value) + "u")
        rows = ["    " + ", ".join(cells[index:index + 12]) + ","
                for index in range(0, len(cells), 12)]
        replacement = (match.group("prefix") + "\n"
                       + "\n".join(rows) + "\n" + match.group("suffix"))
        source = source[:match.start()] + replacement + source[match.end():]

    return source
