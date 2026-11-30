#!/usr/bin/env python3
"""Создаёт диагностический BIN с заполнением хвоста, свободного по карте линкера."""

from __future__ import annotations

import argparse
import hashlib
import re
from pathlib import Path


CODE_AREA_RE = re.compile(
    r"^\s*[A-Za-z0-9_]+\s+([0-9A-Fa-f]{8})\s+([0-9A-Fa-f]{8})\s*=.*\(.*\bCODE\)\s*$"
)


def parse_map_code_end(map_path: Path) -> int:
    code_end = 0
    for line_number, line in enumerate(map_path.read_text(encoding="ascii").splitlines(), 1):
        match = CODE_AREA_RE.match(line)
        if match is None:
            continue
        start, size = (int(value, 16) for value in match.groups())
        code_end = max(code_end, start + size)
    if code_end == 0:
        raise ValueError(f"No CODE areas found in linker map: {map_path}")
    return code_end


def parse_ihex(path: Path, capacity: int) -> tuple[bytearray, set[int]]:
    image = bytearray([0xFF]) * capacity
    occupied: set[int] = set()
    base = 0
    eof_seen = False

    for line_number, raw_line in enumerate(path.read_text(encoding="ascii").splitlines(), 1):
        line = raw_line.strip()
        if not line:
            continue
        if not line.startswith(":"):
            raise ValueError(f"{path}:{line_number}: not an Intel HEX record")
        try:
            record = bytes.fromhex(line[1:])
        except ValueError as exc:
            raise ValueError(f"{path}:{line_number}: malformed hex record") from exc
        if len(record) < 5 or record[0] != len(record) - 5 or sum(record) & 0xFF:
            raise ValueError(f"{path}:{line_number}: invalid record length/checksum")

        length = record[0]
        address = (record[1] << 8) | record[2]
        record_type = record[3]
        data = record[4 : 4 + length]
        if record_type == 0:
            start = base + address
            end = start + length
            if end > capacity:
                raise ValueError(f"{path}:{line_number}: data exceeds {capacity:#x}-byte image")
            for offset, value in enumerate(data):
                absolute = start + offset
                if absolute in occupied:
                    raise ValueError(f"{path}:{line_number}: overlapping address {absolute:#x}")
                image[absolute] = value
                occupied.add(absolute)
        elif record_type == 1:
            eof_seen = True
            break
        elif record_type == 2:
            base = int.from_bytes(data, "big") << 4
        elif record_type == 4:
            base = int.from_bytes(data, "big") << 16
        else:
            raise ValueError(f"{path}:{line_number}: unsupported record type {record_type}")

    if not eof_seen:
        raise ValueError(f"{path}: missing EOF record")
    return image, occupied


def create_image(source: Path, map_path: Path, ihex_path: Path, destination: Path, fill: int) -> dict[str, int | str]:
    source_resolved = source.resolve()
    destination_resolved = destination.resolve()
    if source_resolved == destination_resolved:
        raise ValueError("Input and output must differ; the source image is never overwritten")

    image = bytearray(source.read_bytes())
    if len(image) != 0x10000:
        raise ValueError(f"Expected a 64-KiB BIN, got {len(image)} bytes")

    linked_image, occupied = parse_ihex(ihex_path, len(image))
    if image != linked_image:
        raise ValueError("BIN does not exactly match the supplied Intel HEX image")

    code_end = parse_map_code_end(map_path)
    if code_end > len(image):
        raise ValueError(f"Linker CODE end {code_end:#x} exceeds BIN size")
    outside_code = [address for address in occupied if address >= code_end]
    if outside_code:
        raise ValueError(f"Intel HEX contains data beyond linker CODE end: {max(outside_code):#x}")

    original = bytes(image)
    replacements = 0
    for address in range(code_end, len(image)):
        if image[address] == 0xFF and image[address] != fill:
            image[address] = fill
            replacements += 1

    if image[:code_end] != original[:code_end]:
        raise AssertionError("Internal error: linked code/data prefix changed")

    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(image)
    return {
        "code_end": code_end,
        "replacements": replacements,
        "size": len(image),
        "non_ff": sum(value != 0xFF for value in image),
        "sha256": hashlib.sha256(image).hexdigest().upper(),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("linker_map", type=Path)
    parser.add_argument("ihex", type=Path, help="matching SDCC Intel HEX used to verify occupied bytes")
    parser.add_argument("destination", type=Path)
    parser.add_argument("--fill", type=lambda value: int(value, 0), default=0x00)
    args = parser.parse_args()
    if not 0 <= args.fill <= 0xFF:
        parser.error("--fill must be in range 0..255")

    result = create_image(args.source, args.linker_map, args.ihex, args.destination, args.fill)
    print(
        f"CODE end=0x{result['code_end']:04X}; replaced={result['replacements']} bytes; "
        f"BIN={result['size']} bytes; non-FF={result['non_ff']}; SHA-256={result['sha256']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
