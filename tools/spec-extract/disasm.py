#!/usr/bin/env python3
"""Извлекает достижимый дизассемблерный граф из 64-КиБ C509 BIN."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from _common import DEFAULT_BIN, GENERATED, sha256, write_disasm
from mcs51 import reachable_disassembly


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bin", type=Path, default=DEFAULT_BIN, help="контрольный бинарник")
    parser.add_argument("--out", type=Path, default=GENERATED / "disasm.lst")
    args = parser.parse_args()
    if not args.bin.is_file():
        parser.error(f"BIN не найден: {args.bin}")
    code = args.bin.read_bytes()
    if len(code) != 0x10000:
        parser.error(f"ожидался образ 65536 байт, получено {len(code)}")
    rows, vectors = reachable_disassembly(code)
    metadata = {
        "schema": "openj7-mcs51-disassembly/v1",
        "binary": str(args.bin.resolve()),
        "binary_size": len(code),
        "binary_sha256": sha256(args.bin),
        "decoder": "internal MCS-51 base-instruction decoder; no external package",
        "reachable_instruction_count": len(rows),
        "vector_slots": vectors,
        "coverage_note": "Only instruction addresses reachable from reset and documented C509-L interrupt slots via decoded direct control flow are emitted; any reached computed jump or table read remains unresolved.",
    }
    write_disasm(args.out, metadata, rows)
    print(f"OK: {len(rows)} reachable instructions -> {args.out}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
