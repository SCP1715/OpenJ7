#!/usr/bin/env python3
"""Экспортирует A2L для точного BIN fixed-layout сборки RC5."""

from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/spec-extract"))

import gen_a2l  # noqa: E402
import j7_parser  # noqa: E402
from calibration_export_common import (  # noqa: E402
    DEFAULT_MANIFEST,
    DEFAULT_REF,
    parse_ihx,
    sha256,
)


def map_source_record_indices(source_records: list[dict],
                              custom_bindings: list[dict],
                              insertion_groups: list[dict] | None = None
                              ) -> dict[int, int]:
    """Map source .j7 indices to the indices after inserted custom records."""
    groups = insertion_groups or []
    if not groups and custom_bindings:
        # Старые отчёты RC5 содержат одну группу пользовательских записей.
        first_target = min(int(item['record_index']) for item in custom_bindings)
        groups = [{'source_record_index': first_target,
                   'record_count': len(custom_bindings)}]

    ordered_groups = sorted(
        groups, key=lambda group: int(group['source_record_index']))
    previous_source_index = -1
    inserted_before = 0
    for group in ordered_groups:
        source_index = int(group['source_record_index'])
        count = int(group['record_count'])
        if source_index < 0 or count <= 0 or source_index <= previous_source_index:
            raise ValueError('Некорректные группы вставки записей .j7')
        if ('target_record_index' in group
                and int(group['target_record_index']) != source_index + inserted_before):
            raise ValueError('Индекс группы .j7 расходится с порядком вставки')
        previous_source_index = source_index
        inserted_before += count
    if inserted_before != len(custom_bindings):
        raise ValueError('Число пользовательских записей .j7 не совпадает с группами')

    result = {}
    for filtered_index, record in enumerate(source_records):
        shift = sum(int(group['record_count']) for group in ordered_groups
                    if int(group['source_record_index']) <= filtered_index)
        result[int(record['index'])] = filtered_index + shift
    return result


def export(build_dir: Path, name: str, template: Path, manifest_path: Path,
           output_path: Path) -> dict:
    build = build_dir.resolve()
    binary_path = build / f"{name}.bin"
    j7_path = build / f"{name}.j7"
    addresses_path = build / f"{name}.addresses.json"
    layout_path = build / "fixed-layout.json"
    ihx_path = build / "openj7-fixed.ihx"
    for path in (binary_path, j7_path, addresses_path, layout_path, ihx_path,
                 template, manifest_path):
        if not path.is_file():
            raise FileNotFoundError(path)

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if sha256(template.read_bytes()) != manifest["j7"]["sha256"].upper():
        raise ValueError("Шаблон .j7 не совпадает с закреплённым manifest")
    source_report = j7_parser.parse_file(template)
    source_records = {int(record["index"]): record
                      for record in source_report["records"]}

    linked = json.loads(layout_path.read_text(encoding="utf-8"))
    address_report = json.loads(addresses_path.read_text(encoding="utf-8"))
    binary = binary_path.read_bytes()
    if len(binary) != 0x10000:
        raise ValueError(f"BIN должен занимать 65536 байт, найдено {len(binary)}")
    binary_sha = sha256(binary)
    if address_report.get("bin_sha256", "").upper() != binary_sha:
        raise ValueError("SHA-256 BIN не совпадает с отчётом привязок")

    target_report = j7_parser.parse_file(j7_path)
    if target_report.get("warnings"):
        raise ValueError(f"Сгенерированный .j7 содержит предупреждения: {target_report['warnings']}")
    target_by_index = {int(record["index"]): record
                       for record in target_report["records"]}
    custom_bindings = address_report.get("custom_bindings", [])
    custom_insertion_groups = address_report.get("custom_insertion_groups", [])
    excluded = {int(index) for index in address_report.get(
        "excluded_source_records", [])}
    retained_source = [record for record in source_report["records"]
                       if int(record["index"]) not in excluded]
    source_to_target_index = map_source_record_indices(
        retained_source, custom_bindings, custom_insertion_groups)

    items = []
    addresses: dict[str, int] = {}
    omitted = []
    for original in manifest["maps"] + manifest["parameters"]:
        symbol = original["symbol"]
        if int(original["record_index"]) == 452:
            omitted.append({"symbol": symbol,
                            "reason": "split low/high planes have no direct UWORD A2L layout"})
            continue
        binding = linked.get("bindings", {}).get(symbol)
        if binding is None:
            omitted.append({"symbol": symbol,
                            "reason": "not linked in this build profile"})
            continue
        source_record = source_records.get(int(original["record_index"]))
        target_index = source_to_target_index.get(int(original["record_index"]))
        target_record = target_by_index.get(target_index) if target_index is not None else None
        if (target_record is None or source_record is None
                or target_record.get("compare_id") != source_record.get("compare_id")):
            raise ValueError(f"Запись {symbol} отсутствует в сгенерированном .j7")
        linked_address = int(binding["address"])
        j7_address = int(target_record["address_decoded"], 16)
        if linked_address != j7_address:
            raise ValueError(
                f"Адрес {symbol} расходится: BIN 0x{linked_address:04X}, "
                f".j7 0x{j7_address:04X}")
        item = copy.deepcopy(original)
        item["record_index"] = int(target_record["index"])
        items.append(item)
        addresses[symbol] = linked_address

    custom_by_symbol = {item["symbol"]: item
                        for item in manifest.get("openj7_calibrations", [])}
    for binding in custom_bindings:
        symbol = binding["symbol"]
        custom = custom_by_symbol.get(symbol)
        if custom is None:
            raise ValueError(f"Нет manifest для пользовательской калибровки {symbol}")
        target_record = target_by_index.get(int(binding["record_index"]))
        if target_record is None:
            raise ValueError(f"Пользовательская запись {symbol} отсутствует в .j7")
        linked_address = int(binding["address"], 16)
        j7_address = int(target_record["address_decoded"], 16)
        if linked_address != j7_address:
            raise ValueError(
                f"Адрес {symbol} расходится: BIN 0x{linked_address:04X}, "
                f".j7 0x{j7_address:04X}")
        items.append({
            "record_index": int(binding["record_index"]),
            "name": custom.get("display_name", custom["name"]),
            "symbol": symbol,
            "c_type": custom["c_type"],
            "size_bytes": int(custom["size_bytes"]),
            "width": int(custom["width"]),
            "height": int(custom["height"]),
        })
        addresses[symbol] = linked_address

    ihx_memory = parse_ihx(ihx_path)
    for item in items:
        start = addresses[item["symbol"]]
        end = start + int(item["size_bytes"])
        if start < 0 or end > len(binary):
            raise ValueError(f"Диапазон {item['symbol']} выходит за пределы BIN")
        missing = next((address for address in range(start, end)
                        if address not in ihx_memory), None)
        if missing is not None:
            raise ValueError(
                f"{item['symbol']} отсутствует в linked IHX по 0x{missing:04X}")

    # Флаги в RC5 остаются по исходным адресам, поэтому не экспортируем их
    # как relocated-поля Stage 3 с базой в конце BIN.
    gen_a2l.A2L_CONFIGURATION_FLAGS = ()
    details = {
        "image_sha256": sha256(ihx_path.read_bytes()),
        "bin_sha256": binary_sha,
        "export_bin_sha256": binary_sha,
    }
    text, counts = gen_a2l.generate_a2l(
        j7_path, manifest, items, addresses, details)
    text = text.replace(
        "ADDRESS_SOURCE=SDCC linker map + calibration_data.sym",
        "ADDRESS_SOURCE=SDCC fixed-layout binding manifest")
    profile_note = (
        f"   PROFILE={name}\n"
        f"   NOT_EXPORTED={len(omitted)} records; see release README.md\n")
    text = text.replace("*/\nASAP2_VERSION", profile_note + "*/\nASAP2_VERSION", 1)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(text, encoding="utf-8-sig", newline="")
    gen_a2l.parse_a2l_scopes(output_path.read_text(encoding="utf-8-sig"))

    report = {
        "profile": name,
        "bin_sha256": binary_sha,
        "included_records": len(items),
        "counts": counts,
        "omitted": omitted,
    }
    report_path = output_path.with_suffix(".report.json")
    report_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build-dir", type=Path, required=True)
    parser.add_argument("--name", required=True)
    parser.add_argument("--template", type=Path, default=DEFAULT_REF)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    build_dir = args.build_dir if args.build_dir.is_absolute() else ROOT / args.build_dir
    output = args.output or (build_dir / f"{args.name}.a2l")
    report = export(build_dir, args.name, args.template, args.manifest, output)
    print(
        f"OK: {output}; BIN SHA-256={report['bin_sha256']}; "
        f"objects={report['included_records']}; "
        f"maps={report['counts']['maps']}; "
        f"scalars={report['counts']['scalar_characteristics']}; "
        f"omitted={len(report['omitted'])}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        raise SystemExit(2)
