#!/usr/bin/env python3
"""Преобразование Intel HEX SDCC в полный 64-КиБ образ для симулятора."""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path


def convert(source: Path, destination: Path, capacity: int = 0x10000) -> tuple[int, str]:
    image = bytearray([0xFF]) * capacity
    occupied: set[int] = set()
    base = 0
    eof_seen = False
    for line_number, raw_line in enumerate(source.read_text(encoding="ascii").splitlines(), 1):
        line = raw_line.strip()
        if not line:
            continue
        if not line.startswith(":"):
            raise ValueError(f"Строка {line_number}: отсутствует префикс Intel HEX")
        try:
            record = bytes.fromhex(line[1:])
        except ValueError as exc:
            raise ValueError(f"Строка {line_number}: некорректный hex") from exc
        if len(record) < 5 or record[0] != len(record) - 5 or sum(record) & 0xFF:
            raise ValueError(f"Строка {line_number}: длина или checksum некорректны")
        length = record[0]
        address = (record[1] << 8) | record[2]
        kind = record[3]
        data = record[4:4 + length]
        if kind == 0:
            start = base + address
            end = start + length
            if end > capacity:
                raise ValueError(f"Строка {line_number}: адрес выходит за {capacity:#x}")
            for offset, value in enumerate(data):
                absolute = start + offset
                if absolute in occupied:
                    raise ValueError(f"Строка {line_number}: повторный адрес {absolute:#x}")
                image[absolute] = value
                occupied.add(absolute)
        elif kind == 1:
            eof_seen = True
            break
        elif kind == 2:
            base = int.from_bytes(data, "big") << 4
        elif kind == 4:
            base = int.from_bytes(data, "big") << 16
        else:
            raise ValueError(f"Строка {line_number}: неподдерживаемый record type {kind}")
    if not eof_seen:
        raise ValueError("В Intel HEX отсутствует EOF")
    output = bytes(image)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(output)
    digest = hashlib.sha256(output).hexdigest().upper()
    return len(occupied), digest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    used, digest = convert(args.source, args.destination)
    print(f"Преобразовано: {args.destination} ({used} занятых байт / 65536; SHA-256 {digest})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
