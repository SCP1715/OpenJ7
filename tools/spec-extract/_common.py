"""Общие функции аналитических инструментов OpenJ7 Phase 1."""

from __future__ import annotations

import csv
import hashlib
import json
import os
import tempfile
from pathlib import Path
from typing import Any, Iterable


WORK_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_BIN = WORK_ROOT.parents[2] / "j7esa_v0.4.9.bin"
GENERATED = WORK_ROOT / "docs" / "spec" / "_generated"
DISASM_FIELDS = [
    "address", "bytes", "mnemonic", "operands", "flow", "targets",
    "direct_access", "decode_flags",
]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def atomic_write(path: Path, data: str | bytes) -> None:
    """Записывает результат через временный файл, не оставляя полувыхода."""
    path.parent.mkdir(parents=True, exist_ok=True)
    binary = isinstance(data, bytes)
    fd, temp_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        mode = "wb" if binary else "w"
        kwargs = {} if binary else {"encoding": "utf-8", "newline": ""}
        with os.fdopen(fd, mode, **kwargs) as stream:
            stream.write(data)
        os.replace(temp_name, path)
    except BaseException:
        try:
            os.unlink(temp_name)
        except OSError:
            pass
        raise


def write_json(path: Path, value: Any) -> None:
    atomic_write(path, json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def read_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8-sig") as stream:
        return json.load(stream)


def read_disasm(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader((line for line in stream if not line.startswith("#")), delimiter="\t")
        for row in reader:
            row["address"] = int(row["address"], 16)
            row["targets"] = json.loads(row["targets"])
            row["direct_access"] = json.loads(row["direct_access"])
            row["decode_flags"] = json.loads(row["decode_flags"])
            row["bytes"] = bytes.fromhex(row["bytes"])
            rows.append(row)
    return rows


def write_disasm(path: Path, metadata: dict[str, Any], rows: Iterable[dict[str, Any]]) -> None:
    import io

    buffer = io.StringIO(newline="")
    buffer.write("# OpenJ7 reachable MCS-51 disassembly; gaps are not assumed to be data.\n")
    buffer.write("# " + json.dumps(metadata, ensure_ascii=False, sort_keys=True) + "\n")
    writer = csv.DictWriter(buffer, fieldnames=DISASM_FIELDS, delimiter="\t", lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({
            **row,
            "address": f"{row['address']:04X}",
            "bytes": bytes(row["bytes"]).hex(" ").upper(),
            "targets": json.dumps(row["targets"], separators=(",", ":")),
            "direct_access": json.dumps(row["direct_access"], separators=(",", ":")),
            "decode_flags": json.dumps(row["decode_flags"], separators=(",", ":")),
        })
    atomic_write(path, buffer.getvalue())


def bit_location(bit_address: int) -> tuple[int, int] | None:
    """Возвращает байтовый direct-адрес и номер бита для битового операнда."""
    if not 0 <= bit_address <= 0xFF:
        return None
    if bit_address >= 0x80:
        return bit_address & 0xF8, bit_address & 7
    if bit_address >= 0x20:
        return 0x20 + ((bit_address - 0x20) // 8), (bit_address - 0x20) & 7
    return None


def instruction_map(rows: list[dict[str, Any]]) -> dict[int, dict[str, Any]]:
    return {row["address"]: row for row in rows}


def escaped(value: Any) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ").strip()

