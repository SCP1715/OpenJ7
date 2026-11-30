#!/usr/bin/env python3
"""Сводит обращения к SFR и их битам из дизассемблированного графа."""

from __future__ import annotations

import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

from _common import GENERATED, bit_location, read_disasm, read_json, write_json, atomic_write


DEFAULT_HEADER = Path(r"C:\Keil_v5\C51\INC\REG509.H")


def parse_header(path: Path | None) -> tuple[dict[int, set[str]], dict[int, set[str]]]:
    sfr: dict[int, set[str]] = defaultdict(set)
    bits: dict[int, set[str]] = defaultdict(set)
    if not path or not path.is_file():
        return sfr, bits
    for line in path.read_text(encoding="latin-1").splitlines():
        m = re.search(r"\bsfr\s+([A-Za-z_][\w]*)\s*=\s*(0x[0-9A-Fa-f]+|\d+)\s*;", line)
        if m:
            sfr[int(m.group(2), 0)].add(m.group(1))
            continue
        m = re.search(r"\bsbit\s+([A-Za-z_][\w]*)\s*=\s*(0x[0-9A-Fa-f]+|\d+)\s*;", line)
        if m:
            bits[int(m.group(2), 0)].add(m.group(1))
    return sfr, bits


def build(rows: list[dict[str, Any]], cfg: dict[str, Any], header: Path | None) -> dict[str, Any]:
    sfr_names, bit_names = parse_header(header)
    owners = cfg.get("instruction_owner", {})
    byte_acc: dict[int, dict[str, Any]] = {}
    bit_acc: dict[int, dict[str, Any]] = {}
    ram_acc: dict[int, dict[str, Any]] = {}
    for row in rows:
        address = row["address"]
        fids = owners.get(f"0x{address:04X}", [])
        for access in row["direct_access"]:
            raw_addr = int(access["address"])
            mode = access["mode"]
            if access.get("kind") == "bit":
                loc = bit_location(raw_addr)
                if loc is None:
                    continue
                byte_addr, bit_index = loc
                if byte_addr < 0x80:
                    target = ram_acc.setdefault(byte_addr, {"address": byte_addr, "reads": set(), "writes": set(), "instructions": set(), "bits": defaultdict(lambda: {"reads": set(), "writes": set(), "instructions": set()})})
                    b = target["bits"][bit_index]
                else:
                    target = bit_acc.setdefault(raw_addr, {"bit_address": raw_addr, "byte_address": byte_addr, "bit_index": bit_index, "names": sorted(bit_names.get(raw_addr, set())), "reads": set(), "writes": set(), "instructions": set()})
                    b = target
                if "R" in mode: b["reads"].update(fids)
                if "W" in mode: b["writes"].update(fids)
                b["instructions"].add(address)
                if byte_addr < 0x80:
                    target["instructions"].add(address)
                if byte_addr >= 0x80:
                    byte = byte_acc.setdefault(byte_addr, {"address": byte_addr, "names": sorted(sfr_names.get(byte_addr, set())), "reads": set(), "writes": set(), "instructions": set()})
                    if "R" in mode: byte["reads"].update(fids)
                    if "W" in mode: byte["writes"].update(fids)
                    byte["instructions"].add(address)
            elif raw_addr >= 0x80:
                target = byte_acc.setdefault(raw_addr, {"address": raw_addr, "names": sorted(sfr_names.get(raw_addr, set())), "reads": set(), "writes": set(), "instructions": set()})
                if "R" in mode: target["reads"].update(fids)
                if "W" in mode: target["writes"].update(fids)
                target["instructions"].add(address)
            else:
                target = ram_acc.setdefault(raw_addr, {"address": raw_addr, "reads": set(), "writes": set(), "instructions": set(), "bits": defaultdict(lambda: {"reads": set(), "writes": set(), "instructions": set()})})
                if "R" in mode: target["reads"].update(fids)
                if "W" in mode: target["writes"].update(fids)
                target["instructions"].add(address)

    def finish(item: dict[str, Any]) -> dict[str, Any]:
        out = {}
        for key, value in item.items():
            if isinstance(value, set): out[key] = sorted(value)
            elif key == "bits":
                out[key] = {str(k): finish(v) for k, v in sorted(value.items())}
            else: out[key] = value
        return out

    return {
        "schema": "openj7-sfr-map/v1",
        "header": str(header) if header and header.is_file() else None,
        "sfr": [finish(byte_acc[k]) for k in sorted(byte_acc)],
        "sfr_bits": [finish(bit_acc[k]) for k in sorted(bit_acc)],
        "internal_direct_ram": [finish(ram_acc[k]) for k in sorted(ram_acc)],
        "limits": ["Direct bytes 0x80..0xFF are mapped as SFR only when instruction addressing is direct; @R0/@R1 operands are deliberately not counted here.", "Hardware aliases come from the optional Keil REG509.H header; this header is parsed in place and is not copied into the project.", "Indirect and computed peripheral accesses are not statically resolved."],
    }


def markdown(model: dict[str, Any]) -> str:
    lines = ["# Автоматическая сводка SFR", "", "Функции указываются по сгенерированным `MOD00_FNxxxxx`; это статические обращения достижимого графа, не доказательство динамического исполнения.", "", "| SFR | Читают | Пишут | Инструкции |", "|---|---|---|---:|"]
    bits_by_addr: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for bit in model["sfr_bits"]:
        bits_by_addr[bit["byte_address"]].append(bit)
    for item in model["sfr"]:
        name = ", ".join(item["names"]) or "—"
        rd = ", ".join(item["reads"]) or "—"
        wr = ", ".join(item["writes"]) or "—"
        lines.append(f"| `{name} (0x{item['address']:02X})` | {rd} | {wr} | {len(item['instructions'])} |")
        for bit in bits_by_addr[item["address"]]:
            bname = ", ".join(bit["names"]) or f"bit{bit['bit_index']}"
            lines.append(f"| ↳ `{bname} (0x{bit['bit_address']:02X})` | {', '.join(bit['reads']) or '—'} | {', '.join(bit['writes']) or '—'} | — |")
    lines += ["", "## Ограничения", ""] + [f"- {x}" for x in model["limits"]]
    return "\n".join(lines) + "\n"


def main() -> int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--disasm",type=Path,default=GENERATED/"disasm.lst")
    parser.add_argument("--cfg",type=Path,default=GENERATED/"cfg.json")
    parser.add_argument("--header",type=Path,default=DEFAULT_HEADER)
    parser.add_argument("--out",type=Path,default=GENERATED/"sfr_map.json")
    parser.add_argument("--md",type=Path,default=GENERATED/"sfr_overview.md")
    args=parser.parse_args()
    model=build(read_disasm(args.disasm),read_json(args.cfg),args.header)
    write_json(args.out,model)
    atomic_write(args.md,markdown(model))
    print(f"OK: {len(model['sfr'])} SFR, {len(model['sfr_bits'])} SFR bits -> {args.out}")
    return 0


if __name__=="__main__":
    try: raise SystemExit(main())
    except (OSError,ValueError) as exc:
        print(f"ERROR: {exc}",file=sys.stderr); raise SystemExit(2)
