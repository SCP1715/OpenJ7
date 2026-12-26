#!/usr/bin/env python3
"""Строит проверяемые карту и таблицу раскладки 64-КиБ BIN OpenJ7."""

from __future__ import annotations

import argparse
import csv
import hashlib
import html
import json
from pathlib import Path
import re


ROM_SIZE = 0x10000
COLORS = {
    "Векторы прерываний": "#52677f",
    "Программный код": "#4e79a7",
    "Калибровки J7ESA": "#f2c14e",
    "Калибровки OpenJ7": "#f28e2b",
    "Идентификационные данные": "#8f6bb3",
    "Флаги и маски": "#e15759",
    "Служебные константы": "#76b7b2",
    "Метаданные OpenJ7": "#59a14f",
    "Заполнение между векторами": "#d8dee8",
    "Свободное окно упаковщика": "#8cd17d",
    "Не классифицировано": "url(#unknownPattern)",
}


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def parse_listing_bytes(text: str) -> list[tuple[int, bytes]]:
    result = []
    pattern = re.compile(
        r"^\s*([0-9A-F]{6})\s+((?:[0-9A-F]{2}\s+)+)\[\d+\]",
        re.MULTILINE,
    )
    for match in pattern.finditer(text):
        address = int(match.group(1), 16)
        values = bytes(int(value, 16) for value in match.group(2).split())
        result.append((address, values))
    return result


def symbol_address(text: str, symbol: str) -> int:
    match = re.search(
        rf"(?m)^\s*([0-9A-F]{{6}})\s+.*?\b{re.escape(symbol)}\s*:", text
    )
    if not match:
        raise ValueError(f"Не найдена метка {symbol} в листинге")
    return int(match.group(1), 16)


def mark(owners: list[tuple[str, str] | None], start: int, size: int,
         category: str, source: str, *, replace: bool = False) -> None:
    if size <= 0 or start < 0 or start + size > ROM_SIZE:
        raise ValueError(f"Недопустимый диапазон {start:#x}+{size:#x}")
    value = (category, source)
    for address in range(start, start + size):
        old = owners[address]
        if old is not None and old != value and not replace:
            raise ValueError(
                f"Пересечение 0x{address:04X}: {old[0]} / {category}"
            )
        owners[address] = value


def csv_rows(owners: list[tuple[str, str] | None]) -> list[dict[str, str | int]]:
    rows = []
    start = 0
    while start < ROM_SIZE:
        item = owners[start] or ("Не классифицировано", "Источник не подтверждает назначение")
        end = start + 1
        while end < ROM_SIZE and owners[end] == owners[start]:
            end += 1
        category, source = item
        linked = "—" if category == "Не классифицировано" else f"0x{start:04X}"
        rows.append({
            "Назначение": category,
            "Начало HEX": f"0x{start:04X}",
            "Конец HEX вкл.": f"0x{end - 1:04X}",
            "Размер, байт": end - start,
            "Адрес CODE": linked,
            "Источник": source,
        })
        start = end
    return rows


def write_svg(path: Path, rows: list[dict[str, str | int]], *, name: str,
              profile: str, sha: str) -> None:
    width = 1360
    margin = 96
    bar_width = 1168
    height = 960
    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<defs><pattern id="unknownPattern" width="8" height="8" patternUnits="userSpaceOnUse">',
        '<rect width="8" height="8" fill="#f2f2f2"/><path d="M-2 2L2 -2M0 8L8 0M6 10L10 6" stroke="#9b9b9b" stroke-width="1"/></pattern></defs>',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        f'<text x="{margin}" y="38" font-family="Arial,sans-serif" font-size="24" font-weight="bold">OpenJ7 RC6 · раскладка BIN {html.escape(profile)}</text>',
        f'<text x="{margin}" y="63" font-family="Arial,sans-serif" font-size="14">{html.escape(name)} · 65 536 байт · SHA-256 {sha}</text>',
        f'<text x="{margin}" y="88" font-family="Arial,sans-serif" font-size="13">Смещение BIN и адрес CODE совпадают в этом плоском 64-КиБ образе</text>',
    ]

    # Основная полоса сохраняет точную долю каждого участка от 0x0000 до 0xFFFF.
    y = 112
    parts.append(f'<rect x="{margin}" y="{y}" width="{bar_width}" height="48" fill="#fff" stroke="#333"/>')
    for row in rows:
        start = int(str(row["Начало HEX"]), 16)
        size = int(row["Размер, байт"])
        x = margin + start * bar_width / ROM_SIZE
        w = size * bar_width / ROM_SIZE
        category = str(row["Назначение"])
        title = f'{category}; {row["Начало HEX"]}–{row["Конец HEX вкл."]}; {size} Б; {row["Источник"]}'
        parts.append(
            f'<rect x="{x:.5f}" y="{y}" width="{w:.5f}" height="48" '
            f'fill="{COLORS[category]}" stroke="#ffffff" stroke-width="0.35">'
            f'<title>{html.escape(title)}</title></rect>'
        )
    for address in range(0, ROM_SIZE + 1, 0x1000):
        x = margin + address * bar_width / ROM_SIZE
        parts.append(f'<path d="M{x:.2f} {y + 48}v7" stroke="#333"/>')
        parts.append(f'<text x="{x:.2f}" y="{y + 72}" text-anchor="middle" font-family="Arial,sans-serif" font-size="11">0x{address:04X}</text>')
    parts.append(f'<text x="{margin}" y="{y + 94}" font-family="Arial,sans-serif" font-size="12">Вся прошивка, пропорционально размеру участков; наведите курсор на участок для источника</text>')

    legend = [
        "Программный код", "Калибровки J7ESA", "Калибровки OpenJ7",
        "Идентификационные данные", "Флаги и маски", "Служебные константы",
        "Метаданные OpenJ7", "Векторы прерываний",
        "Заполнение между векторами", "Свободное окно упаковщика",
        "Не классифицировано",
    ]
    lx = margin
    ly = 230
    for index, label in enumerate(legend):
        col = index % 4
        row_num = index // 4
        x = lx + col * 295
        yy = ly + row_num * 25
        parts.append(f'<rect x="{x}" y="{yy - 12}" width="18" height="14" fill="{COLORS[label]}" stroke="#555"/>')
        parts.append(f'<text x="{x + 25}" y="{yy}" font-family="Arial,sans-serif" font-size="12">{html.escape(label)}</text>')

    panels = [
        (0x0000, 0x0200, "Увеличено: векторы, старт и атомарные операции", 0x20),
        (0x5E00, 0x6300, "Увеличено: калибровки, флаги и идентификация CTP", 0x100),
        (0xBE00, 0xBF20, "Увеличено: идентификационная область J7ESA", 0x20),
        (0xFA00, 0x10000, "Увеличено: константы, пользовательские калибровки и хвост", 0x100),
    ]
    panel_y = 320
    panel_height = 54
    panel_gap = 130
    for low, high, label, tick in panels:
        yy = panel_y
        parts.append(f'<text x="{margin}" y="{yy}" font-family="Arial,sans-serif" font-size="14" font-weight="bold">{html.escape(label)} · 0x{low:04X}–0x{high - 1:04X}</text>')
        yy += 16
        parts.append(f'<rect x="{margin}" y="{yy}" width="{bar_width}" height="{panel_height}" fill="#fff" stroke="#333"/>')
        span = high - low
        for row in rows:
            start = int(str(row["Начало HEX"]), 16)
            end = start + int(row["Размер, байт"])
            clipped_start = max(start, low)
            clipped_end = min(end, high)
            if clipped_start >= clipped_end:
                continue
            x = margin + (clipped_start - low) * bar_width / span
            w = (clipped_end - clipped_start) * bar_width / span
            category = str(row["Назначение"])
            title = f'{category}; 0x{clipped_start:04X}–0x{clipped_end - 1:04X}; {clipped_end - clipped_start} Б; {row["Источник"]}'
            parts.append(f'<rect x="{x:.4f}" y="{yy}" width="{w:.4f}" height="{panel_height}" fill="{COLORS[category]}" stroke="#fff" stroke-width="0.4"><title>{html.escape(title)}</title></rect>')
            if w >= 74:
                parts.append(f'<text x="{x + 4:.2f}" y="{yy + panel_height / 2 + 4:.2f}" font-family="Arial,sans-serif" font-size="11">{html.escape(category)}</text>')
        address = ((low + tick - 1) // tick) * tick
        while address < high:
            x = margin + (address - low) * bar_width / span
            parts.append(f'<path d="M{x:.2f} {yy + panel_height}v5" stroke="#333"/>')
            parts.append(f'<text x="{x:.2f}" y="{yy + panel_height + 20}" text-anchor="middle" font-family="Arial,sans-serif" font-size="10">0x{address:04X}</text>')
            address += tick
        panel_y += panel_gap

    parts.append(f'<text x="{margin}" y="{height - 24}" font-family="Arial,sans-serif" font-size="12">«Не классифицировано» означает, что использованные артефакты не подтверждают назначение байта; классификация по одному значению BIN не выполнялась.</text>')
    parts.append("</svg>")
    path.write_text("\n".join(parts) + "\n", encoding="utf-8")


def render(build: Path, name: str, csv_path: Path, svg_path: Path) -> None:
    binary_path = build / f"{name}.bin"
    j7_path = build / f"{name}.j7"
    verification = load_json(build / "verification.json")
    fixed = load_json(build / "fixed-layout.json")
    address_report = load_json(build / f"{name}.addresses.json")
    manifest = load_json(build / f"{name}.build.json")
    binary = binary_path.read_bytes()
    sha = hashlib.sha256(binary).hexdigest().upper()
    if len(binary) != ROM_SIZE or sha != manifest["bin_sha256"]:
        raise ValueError("BIN не совпадает с размером или манифестом этой сборки")
    if sha != address_report["bin_sha256"]:
        raise ValueError("BIN не совпадает с отчётом привязок")
    if hashlib.sha256(j7_path.read_bytes()).hexdigest().upper() != address_report["j7_sha256"]:
        raise ValueError(".j7 не совпадает с отчётом адресов этой сборки")
    if manifest["j7_records"] != 505 or manifest["j7_parser_warnings"] != 0:
        raise ValueError("Проверка количества или разбора записей .j7 не прошла")
    if (manifest["calibration_reader_count"] != manifest["calibration_expected_count"]
            or manifest["calibration_reader_count"] != 426):
        raise ValueError("Число читателей калибровок отличается от ожидаемых 426")

    owners: list[tuple[str, str] | None] = [None] * ROM_SIZE
    for area, start, size in verification["code_areas"]:
        if area == "CONST":
            category = "Служебные константы"
            source = "openj7-fixed.map · CONST · openj7_metadata.rst"
        else:
            category = "Программный код"
            source = "openj7-fixed.map · verification.code_areas"
        mark(owners, start, size, category, source)
    for address_text, symbol in verification.get("code_overlay_bytes", {}).items():
        mark(owners, int(address_text, 16), 1, "Программный код",
             f"verification.json code_overlay_bytes · {symbol}")

    main_listing = (build / "main.rst").read_text(encoding="utf-8")
    vector_section = main_listing.split("__interrupt_vect:", 1)[1].split(
        "; restartable atomic support routines", 1
    )[0]
    vector_bytes = parse_listing_bytes(vector_section)
    for address, values in vector_bytes:
        mark(owners, address, len(values), "Векторы прерываний",
             "main.rst · VECTORS")
    atomic_section = main_listing.split(
        "; restartable atomic support routines", 1
    )[1].split("; global & static initialisations", 1)[0]
    atomic_bytes = parse_listing_bytes(atomic_section)
    if not atomic_bytes:
        raise ValueError("В main.rst не найдены байты атомарных операций")
    atomic_start = min(address for address, _ in atomic_bytes)
    atomic_end = max(address + len(values) for address, values in atomic_bytes)
    for address, values in atomic_bytes:
        mark(owners, address, len(values), "Программный код",
             "main.rst · restartable atomic support")
    for address in range(atomic_start):
        if owners[address] is None:
            mark(owners, address, 1, "Заполнение между векторами",
                 "main.rst · .org vector gaps")

    for binding in address_report["bindings"]:
        symbol = binding["symbol"]
        layout = fixed["bindings"].get(symbol)
        if layout is None:
            raise ValueError(f"Нет фиксированной записи для {symbol}")
        reported_address = int(binding["address"], 16)
        address = layout["address"]
        if reported_address <= 0xFFFF and reported_address != address:
            raise ValueError(f"Адрес {symbol} не совпадает с fixed-layout.json")
        mark(owners, address, layout["size"], "Калибровки J7ESA",
             "fixed-layout.json · addresses.json · .j7 · calibration_fixed.rst",
             replace=True)
    for binding in address_report["custom_bindings"]:
        address = int(binding["address"], 16)
        mark(owners, address, binding["size_bytes"], "Калибровки OpenJ7",
             "addresses.json custom_bindings · .j7 · calibration_fixed.rst",
             replace=True)

    for address_text in fixed["flags"]:
        mark(owners, int(address_text, 16), 1, "Флаги и маски",
             "fixed-layout.json flags · .j7", replace=True)
    for field in manifest["identity_fields"]:
        raw = bytes.fromhex(field["bytes"])
        address = int(field["address"], 16)
        if binary[address:address + len(raw)] != raw:
            raise ValueError(f"Идентификация {field['symbol']} не совпала с BIN")
        mark(owners, address, len(raw), "Идентификационные данные",
             "build.json identity_fields · .j7 · linker map", replace=True)

    linker_map = (build / "openj7-fixed.map").read_text(encoding="utf-8", errors="replace")
    identity_match = re.search(r"(?m)^C:\s+([0-9A-F]{8})\s+_j7esa_ident\b", linker_map)
    if not identity_match:
        raise ValueError("В linker map нет _j7esa_ident")
    j7esa_identity = int(identity_match.group(1), 16)
    mark(owners, j7esa_identity, manifest["identity_bytes"],
         "Идентификационные данные", "openj7-fixed.map · _j7esa_ident · build.json",
         replace=True)

    metadata_listing = (build / "openj7_metadata.rst").read_text(encoding="utf-8")
    metadata_symbols = [
        ("_OpenJ7_Ram_Capture_Support", 1),
        ("_OpenJ7_Version_Major_Tens", 1),
        ("_OpenJ7_Version_Major_Ones", 1),
        ("_OpenJ7_Version_Minor", 1),
        ("_OpenJ7_Identity_Signature", 4),
    ]
    for symbol, size in metadata_symbols:
        address = symbol_address(metadata_listing, symbol)
        mark(owners, address, size, "Метаданные OpenJ7",
             "openj7_metadata.rst · symbol address and emitted bytes",
             replace=True)

    if binary[0xFFFA:0x10000] != bytes.fromhex(manifest["footer"]):
        raise ValueError("Контрольный хвост BIN отличается от build.json")
    for address, label in ((0xFFFA, "Контрольная сумма"),
                           (0xFFFC, "Метка хвоста"),
                           (0xFFFE, "Инверсия суммы")):
        mark(owners, address, 2, "Служебные константы",
             f"build.json footer_rule · BIN · {label}", replace=True)

    for start, end in verification["free_windows"]:
        for address in range(start, end):
            if owners[address] is None:
                mark(owners, address, 1, "Свободное окно упаковщика",
                     "verification.json free_windows · linker map")

    rows = csv_rows(owners)
    cursor = 0
    for row in rows:
        start = int(str(row["Начало HEX"]), 16)
        end = int(str(row["Конец HEX вкл."]), 16) + 1
        if start != cursor or end - start != int(row["Размер, байт"]):
            raise ValueError("Таблица не покрывает BIN подряд без пересечений")
        cursor = end
    if cursor != ROM_SIZE or sum(int(row["Размер, байт"]) for row in rows) != ROM_SIZE:
        raise ValueError("Сумма таблицы не равна 65 536 байтам")

    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), delimiter=";")
        writer.writeheader()
        writer.writerows(rows)
    write_svg(svg_path, rows, name=name, profile=manifest["name"], sha=sha)
    print(json.dumps({
        "bin": str(binary_path), "sha256": sha, "size": len(binary),
        "rows": len(rows), "coverage": cursor,
        "reader_count": manifest["calibration_reader_count"],
        "csv": str(csv_path), "svg": str(svg_path),
    }, ensure_ascii=False))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build-dir", type=Path, required=True)
    parser.add_argument("--name", required=True)
    parser.add_argument("--csv", type=Path, required=True)
    parser.add_argument("--svg", type=Path, required=True)
    args = parser.parse_args()
    render(args.build_dir, args.name, args.csv, args.svg)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
