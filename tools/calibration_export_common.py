#!/usr/bin/env python3
"""Общие проверки адресов C509 для экспорта калибровок."""

from __future__ import annotations

import collections
import hashlib
import json
import os
import re
import tempfile
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_REF = ROOT.parents[2] / "ref" / "j7esa_v0.4.9.j7"
DEFAULT_SOURCE_BIN = DEFAULT_REF.with_name("j7esa_v0.4.9_ram.bin")
DEFAULT_MANIFEST = ROOT / "docs/spec/_generated/calibration_manifest.json"
DEFAULT_BUILD = ROOT / "build-iter11-clean-prod"
DEFAULT_LINK_MAP = DEFAULT_BUILD / "openj7-stage3-calibration.map"
DEFAULT_SYMBOLS = DEFAULT_BUILD / "calibration_data.sym"
DEFAULT_IHX = DEFAULT_BUILD / "openj7-stage3-calibration.ihx"
DMRV_RECORD_INDEX = 452
DMRV_SOURCE_LOW_BYTE = 0xA358
DMRV_SOURCE_HIGH_BYTE = 0xA458
DMRV_CELL_COUNT = 256
# Запись 325 объединена с полноценным 16-битным полем 324 по адресу 0x5F24.
# У записи 428 нет runtime-потребителя; её адрес занят RET-трамплином.
EXCLUDED_CALIBRATION_RECORD_INDICES = {325, 428}
CALIBRATION_EXCLUSION_REASONS = {
    325: ("Объединена с записью 324: единое 16-битное поле хранится по "
          "0x5F24–0x5F25; reader адреса 0x6057 в ASM нет."),
    428: "Нет runtime-reader; запись удалена из BIN/.j7, по адресу 0x5FE6 размещён кодовый RET-трамплин.",
}
# EOI-образ занимает CODE по 0xFFC7; ниже оставляем общий хвост для флагов.
FLAG_STORAGE_BASE = 0xFFC8
# Эти ID намеренно используют один физический массив через макросы в C.
CALIBRATION_LINKER_ALIASES = {
    208: 203,
    255: 246,
    256: 246,
    267: 240,
    276: 254,
    302: 203,
    315: 254,
    316: 254,
    334: 135,
}


def relocated_flag_addresses(records: list[dict[str, Any]],
                             flag_base: int = FLAG_STORAGE_BASE) -> dict[int, int]:
    """Строит единое соответствие исходных флагов адресам в экспортном BIN."""
    addresses: dict[int, int] = {}
    for record in records:
        if record.get("type") != 4:
            continue
        for encoded in record.get("address_entries_decoded", []):
            source_address = int(encoded, 16)
            if source_address in (0, 0xFFFFFFFF):
                continue
            addresses.setdefault(source_address, flag_base + len(addresses))

    if flag_base + len(addresses) > 0x10000:
        raise ValueError("Область перенесённых флагов выходит за пределы CODE")
    return addresses


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def read_manifest(path: Path, template: Path) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    manifest = json.loads(path.read_text(encoding="utf-8"))
    if manifest.get("schema") != "openj7-calibration-complete-export/v1":
        raise ValueError("Ожидалась полная calibration_manifest.json версии v1")
    if sha256(template.read_bytes()) != manifest["j7"]["sha256"].upper():
        raise ValueError("SHA-256 шаблона .j7 не совпадает с manifest")
    # Флаги комплектации не являются калибровочными характеристиками A2L;
    # сюда попадают только карты и скалярные параметры из manifest.
    items = list(manifest.get("maps", [])) + list(manifest.get("parameters", []))
    if len(items) != 424:
        raise ValueError(f"В manifest ожидалось 424 карты/параметра, найдено {len(items)}")
    record_ids = [item.get("record_index") for item in items]
    symbols = [item.get("symbol") for item in items]
    if len(set(record_ids)) != len(items) or len(set(symbols)) != len(items):
        raise ValueError("В manifest дублируются record_index или symbol")
    for item in items:
        if item.get("status") != "extracted":
            raise ValueError(f"Неизвлечённая запись в manifest: {item.get('name')}")
        expected = int(item["size_bytes"])
        width = int(item.get("width", 1))
        height = int(item.get("height", 1))
        if expected <= 0 or int(item["cell_count"]) != width * height:
            raise ValueError(f"Некорректная размерность: {item.get('symbol')}")
    return manifest, items


def load_linked_addresses(map_path: Path, symbols_path: Path,
                          items: list[dict[str, Any]]) -> dict[str, int]:
    """Восстанавливает адреса из SDCC map + object symbol table.

    SDCC обрезает длинные имена в map и .sym. Адресная база определяется
    большинством однозначно сопоставленных символов, а не предположением о
    BIN offset.
    """
    by_record_index = {int(item["record_index"]): item for item in items
                       if "record_index" in item}
    linker_items = [item for item in items
                    if int(item.get("record_index", -1))
                    not in CALIBRATION_LINKER_ALIASES]
    required = {str(item["symbol"]) for item in linker_items}
    sym_offsets: dict[str, int] = {}
    for line in symbols_path.read_text(encoding="cp1252").splitlines():
        parts = line.split()
        if len(parts) >= 4 and parts[1].startswith("_") and parts[3] == "GR":
            token = parts[1][1:]
            try:
                offset = int(parts[2], 16)
            except ValueError:
                continue
            candidates = [name for name in required if name.startswith(token)]
            if len(candidates) == 1:
                sym_offsets[candidates[0]] = offset

    missing = required - sym_offsets.keys()
    if missing:
        sample = ", ".join(sorted(missing)[:5])
        raise ValueError(f"В calibration_data.sym нет однозначных символов ({len(missing)}): {sample}")

    map_rows: list[tuple[int, str]] = []
    for line in map_path.read_text(encoding="cp1252").splitlines():
        parts = line.split()
        if (len(parts) >= 4 and parts[0] == "C:" and len(parts[1]) == 8
                and parts[2].startswith("_") and parts[3] == "calibration_data"):
            try:
                map_rows.append((int(parts[1], 16), parts[2][1:]))
            except ValueError:
                continue

    votes: collections.Counter[int] = collections.Counter()
    for linked_address, map_token in map_rows:
        for name, offset in sym_offsets.items():
            if name.startswith(map_token):
                votes[linked_address - offset] += 1
    if not votes:
        raise ValueError("Не удалось связать символы .sym с секцией calibration_data в .map")
    base, score = votes.most_common(1)[0]
    if len(votes) > 1 and votes.most_common(2)[1][1] == score:
        raise ValueError("Адресная база linker map неоднозначна")
    if score < max(10, len(required) // 2):
        raise ValueError(f"Слишком мало подтверждений адресной базы: {score}/{len(required)}")

    addresses = {name: base + offset for name, offset in sym_offsets.items()}
    for alias_index, target_index in CALIBRATION_LINKER_ALIASES.items():
        alias = by_record_index.get(alias_index)
        target = by_record_index.get(target_index)
        if alias is None or target is None:
            continue
        if (alias["address"] != target["address"]
                or alias.get("c_type") != target.get("c_type")
                or int(alias["size_bytes"]) > int(target["size_bytes"])):
            raise ValueError(
                f"Alias {alias_index} несовместим с физической таблицей "
                f"{target_index}")
        if target["symbol"] not in addresses:
            raise ValueError(
                f"Целевой linker-символ alias {alias_index} отсутствует")
        addresses[alias["symbol"]] = addresses[target["symbol"]]
    for item in items:
        address = addresses[item["symbol"]]
        end = address + int(item["size_bytes"])
        if address < 0 or end > 0x10000:
            raise ValueError(f"{item['symbol']} выходит из CODE 16-bit: 0x{address:X}+{item['size_bytes']}")
    return addresses


def parse_ihx(path: Path) -> dict[int, int]:
    memory: dict[int, int] = {}
    base = 0
    eof = False
    for line_number, raw in enumerate(path.read_text(encoding="ascii").splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        if not line.startswith(":"):
            raise ValueError(f"IHX строка {line_number}: нет ':'")
        try:
            record = bytes.fromhex(line[1:])
        except ValueError as exc:
            raise ValueError(f"IHX строка {line_number}: некорректный hex") from exc
        if len(record) < 5 or record[0] != len(record) - 5 or sum(record) & 0xFF:
            raise ValueError(f"IHX строка {line_number}: неверная длина/checksum")
        count = record[0]
        offset = (record[1] << 8) | record[2]
        kind = record[3]
        data = record[4:4 + count]
        if kind == 0:
            for index, value in enumerate(data):
                address = base + offset + index
                if address in memory and memory[address] != value:
                    raise ValueError(f"IHX содержит конфликтующий адрес 0x{address:X}")
                memory[address] = value
        elif kind == 1:
            eof = True
            break
        elif kind == 2:
            if count != 2:
                raise ValueError(f"IHX строка {line_number}: неверный segment base")
            base = int.from_bytes(data, "big") << 4
        elif kind == 4:
            if count != 2:
                raise ValueError(f"IHX строка {line_number}: неверный linear base")
            base = int.from_bytes(data, "big") << 16
        elif kind not in (3, 5):
            raise ValueError(f"IHX строка {line_number}: неизвестный record type {kind}")
    if not eof:
        raise ValueError("В IHX отсутствует EOF record")
    return memory


def validate_image_extents(items: list[dict[str, Any]], addresses: dict[str, int],
                           ihx: dict[int, int]) -> None:
    for item in items:
        start = addresses[item["symbol"]]
        end = start + int(item["size_bytes"])
        missing = next((address for address in range(start, end)
                        if address not in ihx), None)
        if missing is not None:
            raise ValueError(f"{item['symbol']} отсутствует в IHX с 0x{missing:04X}")


def atomic_write(path: Path, data: bytes | str, *, encoding: str = "utf-8") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    binary = isinstance(data, bytes)
    fd, temporary = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp",
                                     dir=path.parent)
    try:
        mode = "wb" if binary else "w"
        kwargs = {} if binary else {"encoding": encoding, "newline": ""}
        with os.fdopen(fd, mode, **kwargs) as stream:
            stream.write(data)
        os.replace(temporary, path)
    except BaseException:
        try:
            os.unlink(temporary)
        except OSError:
            pass
        raise


def collect_linked_image(manifest_path: Path, template_path: Path,
                         map_path: Path, symbols_path: Path,
                         ihx_path: Path,
                         flag_base: int = FLAG_STORAGE_BASE,
                         enabled_compile_flags: set[str] | None = None
                         ) -> tuple[dict[str, Any], list[dict[str, Any]], dict[str, int], dict[str, Any]]:
    manifest, items = read_manifest(manifest_path, template_path)
    linked_items = [item for item in items
                    if not item.get("compile_flag")
                    or enabled_compile_flags is None
                    or item["compile_flag"] in enabled_compile_flags]
    addresses = load_linked_addresses(map_path, symbols_path, linked_items)
    ihx = parse_ihx(ihx_path)
    validate_image_extents(linked_items, addresses, ihx)
    linked_last_address = max(ihx) if ihx else -1
    dmrv_item = next(item for item in items
                     if int(item["record_index"]) == DMRV_RECORD_INDEX)
    dmrv_code_address = addresses[dmrv_item["symbol"]]
    if flag_base <= linked_last_address:
        raise ValueError("Резерв флагов должен начинаться после линкерного образа")
    dense_image = bytearray([0xFF]) * 0x10000
    for address, value in ihx.items():
        if address >= len(dense_image):
            raise ValueError(f"IHX address 0x{address:X} exceeds 64-KiB C509 CODE")
        dense_image[address] = value
    details = {
        "link_map": str(map_path.resolve()),
        "symbols": str(symbols_path.resolve()),
        "ihx": str(ihx_path.resolve()),
        "image_sha256": sha256(ihx_path.read_bytes()),
        "bin_sha256": sha256(bytes(dense_image)),
        "symbols_count": len(addresses),
        "mapped_bytes": sum(int(item["size_bytes"]) for item in linked_items),
        "address_min": min(addresses.values()),
        "address_max_exclusive": max(addresses[item["symbol"]] + int(item["size_bytes"]) for item in linked_items),
        "compiler_ihx_last_address": f"0x{linked_last_address:04X}",
        "dmrv_code_address": f"0x{dmrv_code_address:04X}",
        "excluded_compile_flag_maps": [
            item["symbol"] for item in items
            if item not in linked_items and item.get("compile_flag")
        ],
    }
    return manifest, items, addresses, details


def parse_a2l_scopes(text: str) -> int:
    """Проверяет сбалансированность блоков /begin и /end."""
    stack: list[str] = []
    for line_number, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        if stripped.startswith("/*") or stripped.startswith("*") or stripped.startswith("//"):
            continue
        begin = re.match(r"/begin\s+([A-Za-z0-9_]+)\b", stripped)
        end = re.match(r"/end\s+([A-Za-z0-9_]+)\b", stripped)
        if begin:
            stack.append(begin.group(1))
        elif end:
            name = end.group(1)
            if not stack or stack.pop() != name:
                raise ValueError(f"A2L scope mismatch at line {line_number}: /end {name}")
    if stack:
        raise ValueError("Незакрытые A2L блоки: " + ", ".join(stack[-5:]))
    return 0
