#!/usr/bin/env python3
"""Линкует отдельный XRAM-драйвер и проверяет его границы по IHX."""

import argparse
import os
from pathlib import Path
import re
import subprocess

from calibration_export_common import atomic_write, parse_ihx, sha256

ROOT = Path(__file__).resolve().parents[1]


def build_driver(sdcc: str, build: Path) -> None:
    layout = (ROOT / "cfg/xram_layout.h").read_text(encoding="utf-8")
    start, capacity = (int(re.search(
        rf"^#define OPENJ7_XRAM_BOOT_{field} (0x[0-9A-Fa-f]+)$",
        layout, re.M)[1], 16) for field in ("START", "SIZE"))
    build.mkdir(parents=True, exist_ok=True)
    build_arg = Path(os.path.relpath(build, ROOT))
    library = (ROOT / "src/flash_m29f200.c").read_text(encoding="utf-8")
    # На плате только одна шина. Прямые вызовы позволяют отключить
    # stack-auto и сохраняют алгоритм библиотеки без изменений в src.
    for call in ("read", "write"):
        library = library.replace(f"bus->{call}_byte(", f"flash_{call}(")
    library = library.replace(
        "return bus != 0 && bus->read_byte != 0 && bus->write_byte != 0;",
        "return bus != 0;")
    atomic_write(build / "flash_m29f200_bound.inc", library)

    flags = ["-mmcs51", "--model-small", "--std-c99", "--opt-code-size",
             "--fomit-frame-pointer", "--peep-return", "--no-xinit-opt",
             "--noinvariant", "--max-allocs-per-node", "10000",
             "--code-loc", f"0x{start:04X}", "--code-size", str(capacity),
             "-DTRIGGER_60_2", "-Iinc", "-Icfg", "-I" + str(build_arg)]
    obj = build_arg / "olt_driver.rel"
    image = obj.with_suffix(".ihx")
    subprocess.run([sdcc, *flags, "-c", "-o", str(obj), "olt_driver/driver.c"],
                   cwd=ROOT, check=True)
    subprocess.run([sdcc, *flags, "-Wl-mwxx", "-o", str(image), str(obj)],
                   cwd=ROOT, check=True)

    memory = parse_ihx(build / image.name)
    symbols = (build / image.with_suffix(".map").name).read_text(encoding="cp1252")
    entry = re.search(r"^C:\s+([0-9A-Fa-f]+)\s+_OltDriver_Entry\b", symbols, re.M)
    if not entry or int(entry[1], 16) != start or min(memory) != start:
        raise ValueError(f"Точка входа должна быть 0x{start:04X}")
    if max(memory) >= start + capacity:
        raise ValueError("Драйвер превышает выделенное окно XRAM")
    for size, area in re.findall(
            r"^C:\s+([0-9A-Fa-f]+)\s+l_(XSEG|XISEG|XINIT|XSTK|PSEG|GSINIT\d*|GSFINAL)\b",
            symbols, re.M):
        if int(size, 16):
            raise ValueError(f"{area} использует RAM или startup вне контракта драйвера")
    payload = bytes(memory.get(address, 0xFF)
                    for address in range(start, start + capacity))
    destination = build / "olt_driver.bin"
    atomic_write(destination, payload)
    print(f"{destination}: 0x{start:04X}, код и данные {len(memory)} Б, "
          f"образ {len(payload)} Б, SHA-256 {sha256(payload)}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdcc", default="C:/Program Files/SDCC/bin/sdcc.exe")
    parser.add_argument("--build-dir", type=Path, default=Path("build-olt-driver"))
    args = parser.parse_args()
    build_driver(args.sdcc, args.build_dir.resolve())


if __name__ == "__main__":
    main()
