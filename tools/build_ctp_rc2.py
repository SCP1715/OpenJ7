#!/usr/bin/env python3
"""Собирает адресный CTP-вариант BIN/J7 с шаблоном идентификации."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import sys

from calibration_export_common import parse_ihx, sha256
from gen_calibration_fixed import CTP_IDENTITY_TEMPLATE, IDENT_END, IDENT_START
from ihx_to_bin import convert
from test_calibration_reader_ranges import (
    check_image as check_calibration_reader_ranges,
)

ROOT = Path(__file__).resolve().parents[1]
CODE_RESERVED_RANGES = ((0x6002, 0x600E), (0x6020, 0x6028),
                        (0x6030, 0x603A), (0x6040, 0x6044),
                        (0x8042, 0x804A), (0xFFFA, 0x10000))
FOOTER_START = 0xFFFA
FOOTER_LENGTH = 6
DEFAULT_CTP_PLACEMENT = ROOT / "tools" / "placements" / "ctp-rc5-reader-windows.json"
OLT_TRAMPOLINE = bytes.fromhex(
    "C2 AF 53 D0 E7 75 81 54 75 86 80 D2 AE D2 BE "
    "53 B2 FB 43 B2 81 43 B2 40 02 F4 00"
)


def ihex_record(address: int, record_type: int, data: bytes) -> str:
    body = bytes((len(data), address >> 8, address & 0xFF, record_type)) + data
    return ":" + (body + bytes(((-sum(body)) & 0xFF,))).hex().upper()


def add_footer_record(source: Path, destination: Path, footer: bytes) -> None:
    lines = source.read_text(encoding="ascii").splitlines()
    if not lines or not any(line.startswith(":00000001") for line in lines):
        raise ValueError("В линкерном HEX отсутствует EOF")
    memory = parse_ihx(source)
    if any(address in memory for address in range(FOOTER_START, 0x10000)):
        raise ValueError("Линкер занял зарезервированный хвост 0xFFFA–0xFFFF")
    eof_index = next(i for i, line in enumerate(lines) if line.startswith(":00000001"))
    lines[eof_index:eof_index] = [ihex_record(0, 4, b"\x00\x00"),
                                  ihex_record(FOOTER_START, 0, footer)]
    destination.write_text("\n".join(lines) + "\n", encoding="ascii", newline="\n")


def finalize_image(build: Path, name: str, build_date: str) -> dict:
    raw_ihx = build / "openj7-fixed.ihx"
    final_ihx = build / f"{name}.ihx"
    final_bin = build / f"{name}.bin"
    convert(raw_ihx, final_bin)
    image = bytearray(final_bin.read_bytes())
    if len(image) != 0x10000:
        raise ValueError("Итоговый BIN должен занимать 64 КиБ")

    # CTP суммирует всё тело образа и фиксированный маркер перед CS.
    image[0xFFFC:0xFFFE] = b"\x33\xF5"
    checksum_sum = sum(image[:FOOTER_START]) + sum(image[0xFFFC:0xFFFE])
    checksum = (0xFE01 - checksum_sum) & 0xFFFF
    checksum_low = checksum & 0xFF
    checksum_high = checksum >> 8
    footer = bytes((checksum_low, checksum_high, 0x33, 0xF5,
                    checksum_low ^ 0xFF, checksum_high ^ 0xFF))
    image[FOOTER_START:0x10000] = footer

    add_footer_record(raw_ihx, final_ihx, footer)
    used, digest = convert(final_ihx, final_bin)
    if final_bin.read_bytes() != bytes(image):
        raise ValueError("Финальный HEX и BIN расходятся")
    stored_checksum = image[0xFFFA] | (image[0xFFFB] << 8)
    checksum_total = (sum(image[:FOOTER_START]) + sum(image[0xFFFC:0xFFFE])
                      + stored_checksum) & 0xFFFF
    if checksum_total != 0xFE01:
        raise ValueError("16-битная контрольная сумма BIN не сошлась")
    if image[0xFFFE] != (image[0xFFFA] ^ 0xFF) or image[0xFFFF] != (image[0xFFFB] ^ 0xFF):
        raise ValueError("Байты дополнения хвоста не сошлись")

    layout = json.loads((build / "fixed-layout.json").read_text(encoding="utf-8"))
    if layout.get("identity_profile") != "ctp-identity-v1":
        raise ValueError("Сборка создана без профиля идентификации CTP")
    flags = json.loads((build / "compiler-flags.json").read_text(encoding="utf-8"))
    if "-DOPENJ7_XRAM_BOOTLOADER" in flags:
        raise ValueError(
            "Основной образ должен использовать отдельный XRAM-драйвер "
            "и обязательный OLT-трамплин"
        )
    placement_data = json.loads((build / "placement.json").read_text(encoding="utf-8"))
    function_segments = [
        segment for segment, function in placement_data["functions"].items()
        if function == "olt_jump_to_external_driver"
    ]
    if len(function_segments) != 1:
        raise ValueError("В раскладке не найден единственный OLT-трамплин")
    trampoline_segment = function_segments[0]
    trampoline_address = int(placement_data["placement"][trampoline_segment])
    if image[trampoline_address:trampoline_address + len(OLT_TRAMPOLINE)] != OLT_TRAMPOLINE:
        raise ValueError(
            f"В основном BIN отсутствует обязательный OLT-трамплин "
            f"LJMP 0xF400 по адресу 0x{trampoline_address:04X}"
        )
    expected = layout["expected_bytes"]
    for address in range(IDENT_START, IDENT_END):
        if image[address] != expected[str(address)]:
            raise ValueError(f"Идентификация BIN отличается по адресу 0x{address:04X}")
    if image[0x6002:0x600E] != b"I666X13J7.2\0":
        raise ValueError("Не совпадает диагностическая строка 0x6002")
    if image[0x6020:0x6028] != b"OpenJ7  ":
        raise ValueError("OpenJ7 не дополнено пробелами в поле 0x6020")
    if image[0x6030:0x603A] != build_date.encode("ascii"):
        raise ValueError("ProgrammingDate не совпадает с датой сборки")
    if image[0x6040:0x6044] != b"    " or image[0x8042:0x804A] != b"I666X13\0":
        raise ValueError("Не совпадают пустое поле или сигнатура OpenOLT")
    code_areas = json.loads((build / "verification.json").read_text(encoding="utf-8"))["code_areas"]
    for start, end in CODE_RESERVED_RANGES:
        for area_name, address, size in code_areas:
            if max(start, address) < min(end, address + size):
                raise ValueError(f"Код {area_name} попал в поле CTP 0x{start:04X}–0x{end - 1:04X}")

    result = {"name": name, "build_date": build_date,
              "identity_profile": layout["identity_profile"],
              "identity_bytes": IDENT_END - IDENT_START,
              "identity_sha256": sha256(bytes(image[IDENT_START:IDENT_END])),
              "identity_fields": layout["identity_fields"],
              "checksum_constant": "0xFE01",
              "checksum_coverage": ["0x0000-0xFFF9", "0xFFFC-0xFFFD"],
              "checksum_excluded": ["0xFFFA-0xFFFB", "0xFFFE-0xFFFF"],
              "checksum_endian": "little",
              "footer": footer.hex(" ").upper(),
              "footer_rule": (
                  "S=(sum(BIN[0x0000:0xFFFA])+BIN[0xFFFC]+BIN[0xFFFD]) mod 65536; "
                  "CS=(0xFE01-S) mod 65536; CS is little-endian at FFFA-FFFB; "
                  "FFFC-FFFD=33 F5; FFFE-FFFF=~CS."
              ),
              "identity_date_is_reference_date": build_date == "29.11.2026",
              "ihx_occupied_bytes": used, "bin_size": final_bin.stat().st_size,
              "bin_sha256": digest}
    (build / f"{name}.build.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build-dir", type=Path, default=ROOT / "build-v11-rc2-ctp")
    parser.add_argument("--name", default="OpenJ7-v1.1-RC2-ctp")
    parser.add_argument("--build-date", help="Дата ДД.ММ.ГГГГ; по умолчанию дата компиляции")
    parser.add_argument("--identity-template", type=Path, default=CTP_IDENTITY_TEMPLATE)
    parser.add_argument("--sdcc", type=Path, default=Path("C:/Program Files/SDCC/bin/sdcc.exe"))
    parser.add_argument("--make", default="make")
    parser.add_argument("--make-arg", action="append", default=[])
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--placement-file", type=Path,
                        help="JSON с проверенными адресами CODE-сегментов")
    args = parser.parse_args()

    embedded_bootloader_values = [
        value.partition("=")[2]
        for value in args.make_arg
        if value.partition("=")[0] == "OPENJ7_XRAM_BOOTLOADER"
    ]
    if any(value != "0" for value in embedded_bootloader_values):
        raise ValueError(
            "Для основного BIN XRAM-драйвер собирается отдельно; "
            "OPENJ7_XRAM_BOOTLOADER должен быть равен 0"
        )
    if not embedded_bootloader_values:
        args.make_arg.append("OPENJ7_XRAM_BOOTLOADER=0")

    build = args.build_dir.resolve()
    build_relative = build.relative_to(ROOT)
    build.mkdir(parents=True, exist_ok=True)
    fixed_command = [sys.executable, str(ROOT / "tools/build_fixed_layout.py"),
                     "--build-dir", str(build_relative), "--sdcc", str(args.sdcc),
                     "--make", args.make, "--jobs", str(args.jobs),
                     "--ctp-identity", "--identity-template", str(args.identity_template),
                     "--reserve-range", "0xFFFA:0x10000",
                     "--reserve-range", "0x5FE6:0x5FE7"]
    if args.build_date:
        fixed_command.extend(("--build-date", args.build_date))
    fixed_command.extend(f"--make-arg={value}" for value in args.make_arg)
    placements = {"J_sensors_016": 0x71C8}
    placement_path = args.placement_file
    if placement_path is None and DEFAULT_CTP_PLACEMENT.is_file():
        placement_path = DEFAULT_CTP_PLACEMENT
    if placement_path is not None:
        if not placement_path.is_absolute():
            placement_path = ROOT / placement_path
        placement_data = json.loads(
            placement_path.read_text(encoding="utf-8"))
        placement = placement_data.get("placement", placement_data)
        if not isinstance(placement, dict) or not placement:
            raise ValueError("Файл размещения не содержит таблицу сегментов")
        placements.update(placement)
        if "ROTARY_ENGINE=1" in args.make_arg:
            placements.update(placement_data.get("rotary_placement", {}))
        elif not {"OPENJ7_INJECTION_CONVENTION_SOI=1", "OPENJ7_8_CYLINDERS=1",
                  "OPENJ7_LARGE_PCN_MAPS=1", "OPENJ7_XRAM_BOOTLOADER=1"}.intersection(args.make_arg):
            # Окна вне поиска CTP занимают функции без читателей калибровок.
            placements.update(placement_data.get("production_placement", {}))
    # Это короткое чтение CTP-флага закреплено в исходном 16-байтовом окне.
    # Без закрепления жадная упаковка оставляет только фрагменты меньше 7 байт.
    for segment, address in placements.items():
        fixed_command.extend(("--place", f"{segment}=0x{int(address):04X}"))
    subprocess.run(fixed_command, cwd=ROOT, check=True)

    j7_command = [sys.executable, str(ROOT / "tools/gen_j7_fixed.py"),
                  "--build-dir", str(build_relative), "--name", args.name,
                  "--preserve-opaque-cs"]
    subprocess.run(j7_command, cwd=ROOT, check=True)

    date = json.loads((build / "fixed-layout.json").read_text(encoding="utf-8"))["build_date"]
    result = finalize_image(build, args.name, date)

    sys.path.insert(0, str(ROOT / "tools/spec-extract"))
    import j7_parser

    j7 = build / f"{args.name}.j7"
    parsed = j7_parser.parse_file(j7)
    warnings = parsed.get("warnings", [])
    if warnings:
        raise ValueError(f"Парсер .j7 сообщил предупреждения: {warnings}")
    result["j7_records"] = parsed["record_count"]
    result["j7_parser_warnings"] = len(warnings)
    result["cs"] = "opaque Cs preserved from J7ESA template; CTP validation required"
    address_report_path = build / f"{args.name}.addresses.json"
    address_report = json.loads(address_report_path.read_text(encoding="utf-8"))
    address_report["bin_sha256"] = result["bin_sha256"]
    address_report["bin_is_linker_image"] = False
    address_report["footer_reserved_for_postlink"] = True
    address_report["footer"] = result["footer"]
    address_report_path.write_text(
        json.dumps(address_report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    expected = len(address_report["bindings"]) + len(address_report["custom_bindings"])
    result["calibration_reader_sites"] = check_calibration_reader_ranges(
        build / f"{args.name}.bin",
        ROOT / "docs/spec/_generated/calibration_manifest.json", expected_count=expected, counts=result)
    (build / f"{args.name}.build.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
