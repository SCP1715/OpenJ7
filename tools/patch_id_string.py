#!/usr/bin/env python3
"""Безопасно размещает ID OpenJ7 только в области, свободной по карте линкера."""

from __future__ import annotations

import argparse
from pathlib import Path

from fill_empty_areas import parse_ihex, parse_map_code_end


def patch_id(source: Path, linker_map: Path, ihex: Path, destination: Path, text: str, offset: int) -> None:
    if source.resolve() == destination.resolve():
        raise ValueError("Input and output must differ; the source image is never overwritten")
    image = bytearray(source.read_bytes())
    if len(image) != 0x10000:
        raise ValueError(f"Expected a 64-KiB BIN, got {len(image)} bytes")

    linked_image, occupied = parse_ihex(ihex, len(image))
    if image != linked_image:
        raise ValueError("BIN does not exactly match the supplied Intel HEX image")
    code_end = parse_map_code_end(linker_map)

    payload = text.encode("ascii") + b"\0"
    end = offset + len(payload)
    if offset < 0 or end > len(image):
        raise ValueError("ID string falls outside the BIN")

    emitted_collisions = sorted(address for address in range(offset, end) if address in occupied)
    if offset < code_end:
        emitted = ", ".join(f"0x{address:04X}" for address in emitted_collisions[:8]) or "none"
        raise ValueError(
            f"Refusing ID patch: 0x{offset:04X}..0x{end - 1:04X} is inside the linked CODE extent "
            f"(end 0x{code_end:04X}); emitted HEX bytes in that window: {emitted}. "
            "Rebuild with a reserved ID region instead of modifying this BIN."
        )
    if any(value != 0xFF for value in image[offset:end]):
        raise ValueError("Refusing ID patch: destination is not erased (0xFF)")

    image[offset:end] = payload
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(image)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("linker_map", type=Path)
    parser.add_argument("ihex", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--text", default="openj7_v0.1")
    parser.add_argument("--offset", type=lambda value: int(value, 0), default=0x0030)
    args = parser.parse_args()
    patch_id(args.source, args.linker_map, args.ihex, args.destination, args.text, args.offset)
    print(f"Patched {args.text!r} at 0x{args.offset:04X} in {args.destination}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
