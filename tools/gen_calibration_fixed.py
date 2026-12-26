#!/usr/bin/env python3
"""Закрепляет физические области J7ESA до линковки, включая общие байты карт."""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
from datetime import datetime
from pathlib import Path

from gen_calibration import format_value, load_arrays, read_manifest, write_atomic
from injection_phase_calibration import (
    convert_start_soi_to_eoi,
    convert_soi_map_to_eoi,
    read_byte_include,
)
from calibration_export_common import (
    DMRV_CELL_COUNT, EXCLUDED_CALIBRATION_RECORD_INDICES)
from gen_j7 import get_records

ROOT = Path(__file__).resolve().parents[1]
IDENT_START, IDENT_END = 0xBE52, 0xBEFF
CTP_IDENTITY_TEMPLATE = ROOT / "calibration_data/identity_page_template.bin"
CTP_IDENTITY_TEMPLATE_SHA256 = "ED6A3C22B042C566A9EEF07CD3902C3C01601A5EC6953D5D1EAC7C64F2C47139"
DMRV_RECORD_INDEX = 452
DMRV_TABLE_START = 0xA358
DMRV_TABLE_BYTES = 512
# Штатные биты сохраняют свои адреса. В OpenJ7 эти мониторы подключены.
DTC_ENABLED_BITS = {0x60DA: 0x02, 0x5FAD: 0x01, 0x5FB2: 0x04}


def fixed_flag_value(address: int, value: int, large_pcn_maps: bool,
                     crank_interval_dtc: bool) -> int:
    if address == 0x5F03:
        value &= ~(0x08 | 0x10 | 0x80)
    if address == 0x5F02:
        if not large_pcn_maps:
            value &= ~0x18
    value |= DTC_ENABLED_BITS.get(address, 0)
    if address == 0x60DD and crank_interval_dtc:
        value |= 0x04
    return value & 0xFF


def csv_text(rows: list[dict]) -> str:
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue()


def make_ctp_identity(template: bytes, build_date: str) -> bytes:
    """Заполняет структуру полей по шаблону идентификации, сохраняя разделители."""
    if len(template) != IDENT_END - IDENT_START:
        raise ValueError("Шаблон идентификации CTP должен занимать 173 байта")
    if hashlib.sha256(template).hexdigest().upper() != CTP_IDENTITY_TEMPLATE_SHA256:
        raise ValueError("Шаблон идентификации изменился; его нужно отдельно проверить")
    parsed_date = datetime.strptime(build_date, "%d.%m.%Y")
    if parsed_date.strftime("%d.%m.%Y") != build_date:
        raise ValueError("Дата должна иметь формат ДД.ММ.ГГГГ")
    result = bytearray(template)

    def store(address: int, value: bytes) -> None:
        offset = address - IDENT_START
        result[offset:offset + len(value)] = value

    blank_ranges = ((0xBE5E, 0xBE6E), (0xBE75, 0xBE7F),
                    (0xBE86, 0xBE90), (0xBE97, 0xBEA6),
                    (0xBEC8, 0xBEDB), (0xBEDC, 0xBEE3),
                    (0xBEE4, 0xBEEB), (0xBEEC, 0xBEF3),
                    (0xBEF4, 0xBEFE))
    for start, end in blank_ranges:
        if result[start - IDENT_START:end - IDENT_START] != b" " * (end - start):
            raise ValueError(f"Поле идентификации не пустое: 0x{start:04X}-0x{end - 1:04X}")

    date_bytes = build_date.encode("ascii")
    if len(date_bytes) != 10:
        raise ValueError("Дата CTP должна занимать ровно 10 ASCII-байт")
    store(0xBEAD, date_bytes)
    store(0xBEB7, bytes(((sum(date_bytes) + 0x80) & 0xFF,)))
    ecu_id = b"OpenJ7  "
    store(0xBEBE, ecu_id)
    store(0xBEC6, bytes(((sum(ecu_id) + 0x7F) & 0xFF,)))
    return bytes(result)


def resolve_audits(paths: list[Path], records: list[dict], items: list[dict]) -> list[dict]:
    """ID старого CTP-обхода смещены после папок; сверяем также имя и тип."""
    by_index = {int(item["record_index"]): item for item in items}
    rows = []
    excluded_audit_rows = 0
    for path in paths:
        for row in csv.DictReader(io.StringIO(path.read_text(encoding="utf-8-sig"))):
            name = row["Name"].strip()
            explicit = row.get("OriginalJ7RecordIndex")
            candidates = [record for record in records
                          if record.get("type") in (1, 2, 3)
                          and record["name"].strip().startswith(name)]
            if explicit:
                candidates = [record for record in candidates
                              if int(record["index"]) == int(explicit)]
            if len(candidates) > 1:
                candidates = sorted(candidates, key=lambda record:
                                    abs(int(record["index"]) - int(row["CalibrationId"])))
                if abs(int(candidates[0]["index"]) - int(row["CalibrationId"])) == abs(
                        int(candidates[1]["index"]) - int(row["CalibrationId"])):
                    raise ValueError(f"Неоднозначное имя в {path}: {name}")
                candidates = candidates[:1]
            if len(candidates) != 1:
                raise ValueError(f"Не найден исходный дескриптор: {name}")
            record = candidates[0]
            source_index = int(record["index"])
            if source_index in EXCLUDED_CALIBRATION_RECORD_INDICES:
                excluded_audit_rows += 1
                continue
            item = by_index.get(source_index)
            if item is None:
                raise ValueError(f"Запись {source_index} отсутствует в manifest")
            rows.append({"AuditId": row["CalibrationId"],
                         "SourceRecord": item["record_index"], "Name": item["name"],
                         "Symbol": item["symbol"], "DescriptorAddress": item["address"],
                         "PhysicalAddress": item["source_ranges"][0]["address"],
                         "Bytes": item["size_bytes"], "InputCsv": path.name})
    expected = 174 - excluded_audit_rows
    if len(rows) != expected or len({row["SourceRecord"] for row in rows}) != expected:
        raise ValueError(f"CSV должны однозначно описывать {expected} записей адресного аудита")
    return rows


def generate(args: argparse.Namespace) -> dict:
    manifest = read_manifest(args.manifest)
    source = args.reference.read_bytes()
    if hashlib.sha256(source).hexdigest().upper() != manifest["reference_bin"]["sha256"]:
        raise ValueError("SHA-256 исходного BIN не совпадает с manifest")
    if args.tree:
        tree = json.loads(args.tree.read_text(encoding="utf-8"))["files"][0]["records"]
    else:
        report, _ = get_records(args.template)
        if report["sha256"] != manifest["j7"]["sha256"]:
            raise ValueError("SHA-256 исходной .j7 не совпадает с manifest")
        tree = report["records"]
    items = load_arrays(manifest, args.data_dir)
    audits = resolve_audits([args.audit, args.recovered], tree, items)
    active = [item for item in items if not item.get("compile_flag") or args.large_pcn_maps]
    if args.map_7650_rpm and args.map_7470_rpm:
        raise ValueError("Профили RPM 7650 и 7470 взаимоисключающие")
    rpm_quantizer_7650 = read_byte_include(
        ROOT / "calibration_data/rpm_quantizer_7650.inc")
    rpm_quantizer_7470 = read_byte_include(
        ROOT / "calibration_data/rpm_quantizer_7470.inc")
    for profile, quantizer in (("7650", rpm_quantizer_7650),
                               ("7470", rpm_quantizer_7470)):
        if (len(quantizer) != 256 or quantizer != sorted(quantizer)
                or quantizer[0] != 0 or max(quantizer) != 240):
            raise ValueError(f"Некорректный квантователь RPM профиля {profile}")
    rpm_quantizer_10200 = next(
        item["values"] for item in items
        if item["symbol"] == "Map_Rpm_Quantizer_256")
    rpm_maximum = (7650 if args.map_7650_rpm else
                   7470 if args.map_7470_rpm else 10200)
    rpm_quantizer = (rpm_quantizer_7650 if args.map_7650_rpm else
                     rpm_quantizer_7470 if args.map_7470_rpm else
                     rpm_quantizer_10200)
    phase_map_values = next(
        item["values"] for item in active
        if item["symbol"] == "Map_J7_195_faza_vpryska")
    start_phase_conversions = {
        7650: convert_start_soi_to_eoi(
            next(item["values"][0] for item in active
                 if item["symbol"] ==
                    "Calibration_Scalar_J7_020_faza_vpryska_na_puske"),
            7650, rpm_quantizer_7650,
            {item["symbol"]: item["values"] for item in active}),
        7470: convert_start_soi_to_eoi(
            next(item["values"][0] for item in active
                 if item["symbol"] ==
                    "Calibration_Scalar_J7_020_faza_vpryska_na_puske"),
            7470, rpm_quantizer_7470,
            {item["symbol"]: item["values"] for item in active}),
        10200: convert_start_soi_to_eoi(
            next(item["values"][0] for item in active
                 if item["symbol"] ==
                    "Calibration_Scalar_J7_020_faza_vpryska_na_puske"),
            10200, rpm_quantizer_10200,
            {item["symbol"]: item["values"] for item in active}),
    }
    start_phase_values = {
        profile: converted[0]
        for profile, converted in start_phase_conversions.items()
    }
    start_phase_details = start_phase_conversions[rpm_maximum][1]
    start_phase_source_value = next(
        item["values"][0] for item in active
        if item["symbol"] ==
            "Calibration_Scalar_J7_020_faza_vpryska_na_puske")
    injection_phase_details = None
    if args.injection_convention == "eoi":
        phase_map_values, injection_phase_details = convert_soi_map_to_eoi(
            phase_map_values, rpm_maximum, rpm_quantizer,
            {item["symbol"]: item["values"] for item in active})
    phase_map_bytes = bytes(value & 0xFF for value in phase_map_values)
    cells: dict[int, int] = {}
    physical = []
    for item in active:
        separated = item.get("source_encoding") == "uint16-separated"
        if separated:
            low, high = [int(part["address"], 16) for part in item["source_ranges"]]
            values = [source[low + i] | source[high + i] << 8 for i in range(256)]
            if int(item["record_index"]) == DMRV_RECORD_INDEX:
                if (low != DMRV_TABLE_START or high != DMRV_TABLE_START + DMRV_CELL_COUNT
                        or int(item["size_bytes"]) != DMRV_TABLE_BYTES):
                    raise ValueError("Unexpected physical layout for the MAF table")
                physical.append({"start": low,
                                 "end": low + DMRV_TABLE_BYTES,
                                 "item": item, "part": 0})
                for address in range(low, low + DMRV_CELL_COUNT):
                    cells[address] = source[address]
                for address in range(high, high + DMRV_CELL_COUNT):
                    cells[address] = source[address]
            else:
                for index, part in enumerate(item["source_ranges"]):
                    start = int(part["address"], 16)
                    end = start + int(part["size_bytes"])
                    physical.append({"start": start, "end": end,
                                     "item": item, "part": index})
                    for address in range(start, end):
                        cells[address] = source[address]
        else:
            for index, part in enumerate(item["source_ranges"]):
                start = int(part["address"], 16)
                end = start + int(part["size_bytes"])
                physical.append({"start": start, "end": end, "item": item, "part": index})
                for address in range(start, end):
                    cells[address] = source[address]
            start = int(item["source_ranges"][0]["address"], 16)
            size = 2 if "16" in item["c_type"] else 1
            values = [int.from_bytes(source[start + i:start + i + size], "little",
                                     signed=item["c_type"].startswith("int"))
                      for i in range(0, item["size_bytes"], size)]
        if values != item["values"]:
            raise ValueError(f"Raw-значения не совпадают: {item['symbol']}")
    # Только реально перекрывающиеся карты объединяются; соседние сохраняют имена.
    groups: list[dict] = []
    for part in sorted(physical, key=lambda p: (p["start"], p["end"])):
        if not groups or part["start"] >= groups[-1]["end"]:
            groups.append({"start": part["start"], "end": part["end"], "parts": [part]})
        else:
            groups[-1]["end"] = max(groups[-1]["end"], part["end"])
            groups[-1]["parts"].append(part)

    header = ['#ifndef OPENJ7_CALIBRATION_FIXED_H', '#define OPENJ7_CALIBRATION_FIXED_H',
              '#include "common.h"', '#define OPENJ7_CALIBRATION_ROM __code',
              '/* Автогенерация: tools/gen_calibration_fixed.py. */']
    code = ['#include "calibration_fixed.h"',
            '/* Автогенерация из manifest и CSV; вручную не редактировать. */']
    bindings = {}
    declarations = 0
    for group in groups:
        first = group["parts"][0]
        item = first["item"]
        canonical = next((p for p in group["parts"] if p["start"] == group["start"]
                          and p["end"] == group["end"]), None)
        if canonical and canonical["item"].get("source_encoding") != "uint16-separated":
            symbol = canonical["item"]["symbol"]
            c_type = canonical["item"]["c_type"]
        elif int(item["record_index"]) == DMRV_RECORD_INDEX:
            symbol = item["symbol"]
            c_type = "uint8_t"
        elif len(group["parts"]) == 1 and item.get("source_encoding") == "uint16-separated":
            symbol = item["symbol"] + ("_Low" if first["part"] == 0 else "_High")
            c_type = "uint8_t"
        else:
            symbol = f"Calibration_Fixed_Block_{group['start']:04X}"
            c_type = "uint8_t"
        size = 2 if "16" in c_type else 1
        count = (group["end"] - group["start"]) // size
        declaration = f"__code __at (0x{group['start']:04X}) const {c_type} {symbol}[{count}]"
        header.append("extern " + declaration + ";")
        values = ([byte for value in item["values"]
                   for byte in ((value >> 8) & 0xFF, value & 0xFF)]
                  if first.get("packed")
                  else [int.from_bytes(source[i:i + size], "little",
                                       signed=c_type.startswith("int"))
                        for i in range(group["start"], group["end"], size)])
        code.append(declaration + " = {")
        if symbol == "Map_Rpm_Quantizer_256":
            code.extend(['#if defined(OPENJ7_MAP_7650_RPM)',
                         '#include "../calibration_data/rpm_quantizer_7650.inc"',
                         '#elif defined(OPENJ7_MAP_7470_RPM)',
                         '#include "../calibration_data/rpm_quantizer_7470.inc"',
                         '#else'])
            if args.map_7650_rpm:
                cells.update(enumerate(rpm_quantizer_7650, start=group["start"]))
            elif args.map_7470_rpm:
                cells.update(enumerate(rpm_quantizer_7470, start=group["start"]))
        if symbol == "Map_Ignition_Dwell_Paired_16x16" and args.rotary_engine:
            values = [int(value) for value in (ROOT / "calibration_data/rpd_trailing_delay.inc")
                      .read_text(encoding="ascii").strip().rstrip(",").split(",")]
            if len(values) != count:
                raise ValueError("Карта запаздывания РПД должна содержать 256 значений")
            cells.update(enumerate(values, start=group["start"]))
        if symbol == "Map_J7_195_faza_vpryska":
            phase_quantizers = (
                ("OPENJ7_MAP_7650_RPM", 7650, rpm_quantizer_7650),
                ("OPENJ7_MAP_7470_RPM", 7470, rpm_quantizer_7470),
                (None, 10200, rpm_quantizer_10200),
            )
            code.append("#if defined(OPENJ7_INJECTION_CONVENTION_EOI)")
            calibrations = {item["symbol"]: item["values"] for item in active}
            for index, (macro, maximum, quantizer) in enumerate(phase_quantizers):
                directive = "#if" if index == 0 else "#elif"
                if macro is None:
                    code.append("#else")
                else:
                    code.append(f"{directive} defined({macro})")
                converted, _ = convert_soi_map_to_eoi(
                    next(item["values"] for item in active
                         if item["symbol"] == symbol),
                    maximum, quantizer, calibrations)
                for offset in range(0, len(converted), 12):
                    code.append("    " + ", ".join(
                        str(v) for v in converted[offset:offset + 12]) + ",")
            code.append("#endif")
            code.append("#else")
            for offset in range(0, len(values), 12):
                code.append("    " + ", ".join(
                    str(v) for v in values[offset:offset + 12]) + ",")
            code.append("#endif")
            if args.injection_convention == "eoi":
                cells.update({group["start"] + index: value & 0xFF
                              for index, value in enumerate(phase_map_values)})
        elif symbol == "Calibration_Scalar_J7_020_faza_vpryska_na_puske":
            code.append("#if defined(OPENJ7_INJECTION_CONVENTION_EOI)")
            code.extend([
                "#if defined(OPENJ7_MAP_7650_RPM)",
                f"    {start_phase_values[7650]},",
                "#elif defined(OPENJ7_MAP_7470_RPM)",
                f"    {start_phase_values[7470]},",
                "#else",
                f"    {start_phase_values[10200]},",
                "#endif",
                "#else",
                f"    {start_phase_source_value},",
                "#endif",
            ])
            if args.injection_convention == "eoi":
                cells[group["start"]] = start_phase_values[rpm_maximum] & 0xFF
        else:
            for offset in range(0, len(values), 12):
                code.append("    " + ", ".join(str(v) for v in values[offset:offset + 12]) + ",")
        if symbol == "Map_Rpm_Quantizer_256":
            code.append("#endif")
        code.append("};")
        declarations += 1
        for part in group["parts"]:
            target = part["item"]
            name = target["symbol"]
            if (target.get("source_encoding") == "uint16-separated"
                    and int(target["record_index"]) != DMRV_RECORD_INDEX):
                name += "_Low" if part["part"] == 0 else "_High"
            elif name != symbol:
                offset = part["start"] - group["start"]
                header.append(f"#define {name} ((__code const {target['c_type']} *)"
                              f"((__code const uint8_t *){symbol} + {offset}u))")
            bindings[name] = {"address": part["start"], "size": part["end"] - part["start"],
                              "storage": symbol, "storage_address": group["start"],
                              "source_record": target["record_index"]}
    for item in active:
        header.append(f"#define {item['symbol']}_COUNT {len(item['values'])}u")
    header.append('uint16_t Calibration_Fixed_MAF_Read(uint8_t index);')
    code.extend([
        '/* CTP 3.21 распознаёт эту выборку и извлекает из MOV DPTR адрес A358. */',
        '/* B хранит ноль, затем младший байт. Читатель не использует IDATA. */',
        'uint16_t Calibration_Fixed_MAF_Read(uint8_t index) __naked',
        '{',
        '    __asm',
        '        mov r7,dpl',
        '        mov b,#0x00',
        '        push 0xA8',
        '        mov a,r7',
        '        mov dptr,#0xA358',
        '        movc a,@a+dptr',
        '        clr c',
        '        clr 0xAF',
        '        add a,0xF0',
        '        xch a,0xF0',
        '        inc 0x83',
        '        mov a,r7',
        '        movc a,@a+dptr',
        '        mov 0x83,a',
        '        mov 0x82,0xF0',
        '        pop 0xA8',
        '        ret',
        '    __endasm;',
        '}',
    ])

    # Маски из исходной .j7 также являются данными ROM и защищаются от кода.
    flags = {}
    for record in tree:
        if record.get("type") == 4:
            for address_text in record.get("address_entries_nonempty", []):
                address = int(address_text, 16)
                value = fixed_flag_value(address, source[address],
                    args.large_pcn_maps, args.crank_interval_dtc)
                if address in cells and cells[address] != value:
                    raise ValueError(f"Флаг пересекает карту: 0x{address:04X}")
                if address not in cells:
                    code.append(f"__code __at (0x{address:04X}) const uint8_t "
                                f"Calibration_Fixed_Flag_{address:04X} = {value}u;")
                cells[address] = value
                flags[f"0x{address:04X}"] = value

    identity_profile = None
    build_date = None
    identity_fields = []
    if args.ctp_identity:
        build_date = args.build_date or datetime.now().astimezone().strftime("%d.%m.%Y")
        template = args.identity_template.read_bytes()
        ident = make_ctp_identity(template, build_date)
        identity_profile = "ctp-identity-v1"
        fields = [
            (0x6002, b"I666X13J7.2\0", "openj7_ctp_signature"),
            (0x6020, b"OpenJ7  ", "openj7_ctp_vehicle_identifier"),
            (0x6030, build_date.encode("ascii"), "openj7_ctp_programming_date"),
            (0x6040, b"    ", "openj7_ctp_blank_supplier_number"),
            (0x8042, b"I666X13\0", "openj7_ctp_openolt_signature"),
        ]
        for address, values, symbol in fields:
            if any(address + i in cells for i in range(len(values))):
                raise ValueError(f"Поле CTP пересекает закреплённые данные: {symbol}")
            declaration = (f"__code __at (0x{address:04X}) const uint8_t "
                           f"{symbol}[{len(values)}]")
            header.append("extern " + declaration + ";")
            code.append(declaration + " = {"
                        + ", ".join(f"0x{value:02X}u" for value in values) + "};")
            cells.update({address + i: value for i, value in enumerate(values)})
            identity_fields.append({"address": f"0x{address:04X}",
                                    "bytes": values.hex().upper(), "symbol": symbol})
    else:
        ident = source[IDENT_START:IDENT_END]
        if len(ident) != 173 or any(source[0xBEC8:IDENT_END]):
            raise ValueError("Эталонная идентификация имеет неожиданную структуру")
    code.append('__code __at (0xBE52) const uint8_t j7esa_ident[173] = {')
    for offset in range(0, len(ident), 12):
        code.append("    " + ", ".join(f"0x{v:02X}u" for v in ident[offset:offset + 12]) + ",")
    code.append('};')
    cells.update({IDENT_START + i: value for i, value in enumerate(ident)})
    for item in manifest.get("openj7_calibrations", []):
        values = item.get("values_by_cylinder_count", {}).get(str(args.cylinder_count), item["values"])
        if args.rotary_engine and item["symbol"] == "Map_Firing_Order":
            values = [1, 2, 3, 4]
        c_type = item["c_type"]
        value_text = [f"{value}u" if c_type == "uint8_t"
                      else format_value(value, c_type) for value in values]
        header.extend([f"#define {item['symbol']}_COUNT {len(values)}u",
                       f"extern __code const {c_type} {item['symbol']}[{len(values)}];"])
        code.append(f"__code const {c_type} {item['symbol']}[{len(values)}] = {{"
                    + ", ".join(value_text)
                    + "};")
    header.extend(['#endif', ''])
    code.append('')
    write_atomic(ROOT / "inc/calibration_fixed.h", "\n".join(header))
    write_atomic(ROOT / "src/calibration_fixed.c", "\n".join(code))
    report = {"schema": "openj7-fixed-layout/v1", "arrays": len(active),
              "absolute_arrays": declarations, "audit_count": len(audits),
              "fixed_bytes": len(cells), "bindings": bindings,
              "flags": flags, "identity_sha256": hashlib.sha256(ident).hexdigest(),
              "identity_profile": identity_profile, "build_date": build_date,
              "identity_fields": identity_fields,
              "expected_bytes": {str(k): v for k, v in sorted(cells.items())},
              "cylinder_count": args.cylinder_count, "large_pcn_maps": args.large_pcn_maps,
              "rotary_engine": args.rotary_engine,
              "rpm_map_input_max": rpm_maximum}
    report["injection_phase_convention"] = args.injection_convention.upper()
    report["injection_phase_map_sha256"] = hashlib.sha256(
        phase_map_bytes).hexdigest().upper()
    report["injection_phase_conversion"] = injection_phase_details
    report["injection_start_phase_conversion"] = (
        start_phase_details if args.injection_convention == "eoi" else None)
    args.output.mkdir(parents=True, exist_ok=True)
    write_atomic(args.output / "fixed-layout.json", json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    write_atomic(args.output / f"{len(audits)}-address-audit.csv", csv_text(audits))
    print(f"Fixed layout: {len(active)} records, {declarations} absolute arrays, "
          f"{len(cells)} physical bytes; address audits {len(audits)}; identity 173/173")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=ROOT / "docs/spec/_generated/calibration_manifest.json")
    parser.add_argument("--reference", type=Path, default=ROOT.parents[2] / "ref/j7esa_v0.4.9_ram.bin")
    parser.add_argument("--data-dir", type=Path, default=ROOT / "calibration_data/all_maps")
    parser.add_argument("--tree", type=Path)
    parser.add_argument("--template", type=Path, default=ROOT.parents[2] / "ref/j7esa_v0.4.9.j7")
    parser.add_argument("--audit", type=Path, default=ROOT / "calibration_data/address_audit/158-address-audit.csv")
    parser.add_argument("--recovered", type=Path, default=ROOT / "calibration_data/address_audit/16-recovered-addresses.csv")
    parser.add_argument("--output", type=Path, default=ROOT / "build-fixed-rc2")
    parser.add_argument("--cylinder-count", type=int, choices=(4, 8), default=4)
    parser.add_argument("--large-pcn-maps", action="store_true")
    parser.add_argument("--map-7650-rpm", action="store_true")
    parser.add_argument("--map-7470-rpm", action="store_true")
    parser.add_argument("--injection-convention", choices=("soi", "eoi"),
                        default="eoi")
    parser.add_argument("--rotary-engine", action="store_true")
    parser.add_argument("--crank-interval-dtc", action="store_true",
                        help="Включить монитор 3999 для декодера 60-2")
    parser.add_argument("--ctp-identity", action="store_true",
                        help="Собрать идентификационные поля по закреплённому шаблону CTP")
    parser.add_argument("--identity-template", type=Path, default=CTP_IDENTITY_TEMPLATE)
    parser.add_argument("--build-date", help="Дата ДД.ММ.ГГГГ; по умолчанию дата сборки")
    generate(parser.parse_args())


if __name__ == "__main__":
    main()
