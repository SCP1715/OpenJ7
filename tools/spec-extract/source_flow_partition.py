#!/usr/bin/env python3
"""Группирует ветви reset-root по физическим участкам закреплённого ASM."""

from __future__ import annotations

import argparse
from bisect import bisect_left
import hashlib
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

from _common import GENERATED, atomic_write, read_json


# Границы соответствуют закреплённому j7es.asm, а не адресам BIN.
SOURCE_REGIONS = (
    ("startup-init", "Инициализация старта и retained state", 4544, 5705),
    ("idle-preloop", "Предцикловое управление РХХ", 5706, 5738),
    ("rt-output", "Сигнал РТ на P5.1", 5739, 5762),
    ("hsp-setup", "Подготовка HSP", 5763, 5778),
    ("cycle-entry", "Вход в цикл 20 мс", 5779, 5798),
    ("launch-control", "Launch: входной gate и временная таблица отсечки", 5799, 5860),
    ("dad-acquisition", "Считывание ДАД и его диагностика", 5861, 5896),
    ("knock-engine-state", "Окно детонации, динамический УОЗ и состояние двигателя", 5897, 6505),
    ("throttle-filling", "ПЦН и динамическая коррекция наполнения по дросселю", 6506, 6560),
    ("air-charge", "Наполнение, коррекции и purge-переходы", 6561, 8665),
    ("injection-phase-idle", "Фаза впрыска и целевые обороты ХХ", 8666, 9700),
    ("decel-cut-purge", "Торможение топливом и адсорбер", 9701, 10635),
    ("fuel-ignition-events", "Фаза впрыска и события зажигания", 10636, 10972),
    ("accessory-outputs", "Кондиционер, вентиляторы и вспомогательные выходы", 10973, 11480),
    ("speed-fuel-lambda", "Расход, скорость и обучение по ДК", 11481, 11840),
    ("diagnostic-protocol-stop", "Диагностика, ошибки, протокол и reset", 11841, 12330),
)
RESET_SOURCE_RANGE = ("reset-memory-device", "Reset: OLT, XDATA и Dallas ID", 19929, 20018)
CAPTURE_MODE_RE = re.compile(r"^xrl\s+a\s*,\s*#capture_([a-z0-9_]+)_mode$", re.IGNORECASE)
GENERATED_LABEL_RE = re.compile(r"^jnz\s+\?\?\d+$", re.IGNORECASE)
MAX_NEIGHBOR_INSTRUCTION_SPAN = 0x100


def _candidate_region(file_name: str, line: int) -> str | None:
    if file_name != "j7es.asm":
        return None
    for region_id, _title, start, end in (*SOURCE_REGIONS, RESET_SOURCE_RANGE):
        if start <= line <= end:
            return region_id
    return None


def classify_branch(record: dict[str, Any]) -> tuple[str, str, list[int]]:
    """Returns region ID, display title, and matched physical source lines."""
    matches = record.get("source_file_matches", [])
    line_candidates = sorted(
        {
            int(match["line"])
            for match in matches
            if match.get("file") == "j7es.asm" and isinstance(match.get("line"), int)
        }
    )
    candidate_regions = {
        _candidate_region("j7es.asm", line) for line in line_candidates
    }
    candidate_regions.discard(None)
    if candidate_regions:
        if len(candidate_regions) != 1 or len(candidate_regions) != len(
            {_candidate_region("j7es.asm", line) for line in line_candidates}
        ):
            raise ValueError(
                f"source candidates cross region boundary at {record.get('pc')}: {line_candidates}"
            )
        region_id = next(iter(candidate_regions))
        definition = next(
            row for row in (*SOURCE_REGIONS, RESET_SOURCE_RANGE) if row[0] == region_id
        )
        return region_id, definition[1], line_candidates

    hip_matches = [
        match for match in matches if match.get("file") == "j7es_hip9011_m.asm"
    ]
    if hip_matches:
        if any(not 1 <= int(match.get("line", 0)) <= 300 for match in hip_matches):
            raise ValueError(f"unexpected HIP9011 source line at {record.get('pc')}")
        return "hip9011-adc-poll", "Опрос завершения ADC HIP9011", [int(m["line"]) for m in hip_matches]

    statement = " ".join((record.get("source_statement") or "").lower().split())
    previous = record.get("previous_instruction") or {}
    previous_statement = " ".join((previous.get("source_statement") or "").lower().split())
    capture_match = CAPTURE_MODE_RE.fullmatch(previous_statement)
    if GENERATED_LABEL_RE.fullmatch(statement) and capture_match:
        mode = capture_match.group(1).upper()
        return f"ram-capture-{mode.lower()}", f"RAM-захват: режим {mode}", []

    raise ValueError(f"branch has no source region: {record.get('pc')}")


def classify_instruction_source(record: dict[str, Any]) -> tuple[str, str] | None:
    """Возвращает область только при однозначной привязке инструкции к ASM."""
    matches = record.get("source_file_matches", [])
    candidates: set[str] = set()
    for match in matches:
        file_name = match.get("file")
        line = match.get("line")
        if file_name == "j7es.asm" and isinstance(line, int):
            region_id = _candidate_region(file_name, line)
            if region_id:
                candidates.add(region_id)
        elif file_name == "j7es_hip9011_m.asm":
            if not isinstance(line, int) or not 1 <= line <= 300:
                raise ValueError(f"unexpected HIP9011 source line at {record.get('pc')}")
            candidates.add("hip9011-adc-poll")
    if len(candidates) > 1:
        return None
    if not candidates:
        return None
    region_id = next(iter(candidates))
    if region_id == "hip9011-adc-poll":
        return region_id, "Опрос завершения ADC HIP9011"
    definition = next(
        row for row in (*SOURCE_REGIONS, RESET_SOURCE_RANGE)
        if row[0] == region_id
    )
    return region_id, definition[1]


def partition_crosswalk(
    crosswalk: dict[str, Any],
    source_audit: dict[str, Any] | None = None,
    crosswalk_sha256: str | None = None,
) -> dict[str, Any]:
    if crosswalk.get("schema") != "openj7-source-branch-crosswalk/v1":
        raise ValueError("unexpected source branch crosswalk schema")
    if crosswalk.get("function_id") != "MOD00_FNDF24":
        raise ValueError("flow partition is defined only for MOD00_FNDF24")

    grouped: dict[str, dict[str, Any]] = {}
    assigned_records = []
    seen_pcs: set[str] = set()
    for record in crosswalk.get("records", []):
        pc = record.get("pc")
        if not isinstance(pc, str) or pc in seen_pcs:
            raise ValueError(f"missing or duplicate branch PC: {pc}")
        seen_pcs.add(pc)
        region_id, title, source_lines = classify_branch(record)
        region = grouped.setdefault(
            region_id,
            {
                "id": region_id, "title": title, "pcs": [],
                "instruction_pcs": [], "source_lines": [], "byte_matches": 0,
            },
        )
        if region["title"] != title:
            raise ValueError(f"inconsistent title for source region {region_id}")
        region["pcs"].append(pc)
        region["source_lines"].extend(source_lines)
        region["byte_matches"] += int(bool(record.get("byte_match")))
        assigned_records.append(
            {
                "pc": pc,
                "region_id": region_id,
                "branch_targets": record.get("branch_targets", []),
                "fallthrough_targets": record.get("fallthrough_targets", []),
                "source_file_matches": record.get("source_file_matches", []),
            }
        )

    expected_count = int(crosswalk.get("branch_site_count", -1))
    if len(assigned_records) != expected_count:
        raise ValueError(
            f"partition total {len(assigned_records)} != crosswalk count {expected_count}"
        )
    seen_instruction_pcs: set[str] = set()
    unassigned_instruction_pcs = []
    ambiguous_instruction_pcs = []
    source_unmatched_instruction_pcs = []
    exact_instruction_regions: dict[int, str] = {}
    instruction_records_by_pc: dict[int, dict[str, Any]] = {}
    instruction_records = crosswalk.get("instruction_source_records", [])
    for record in instruction_records:
        pc = record.get("pc")
        if not isinstance(pc, str) or pc in seen_instruction_pcs:
            raise ValueError(f"missing or duplicate instruction PC: {pc}")
        seen_instruction_pcs.add(pc)
        address = int(pc, 16)
        instruction_records_by_pc[address] = record
        classification = classify_instruction_source(record)
        if classification is None:
            source_unmatched_instruction_pcs.append(pc)
            if record.get("source_file_match_status") == "AMBIGUOUS":
                ambiguous_instruction_pcs.append(pc)
            continue
        region_id, title = classification
        region = grouped.setdefault(
            region_id,
            {
                "id": region_id, "title": title, "pcs": [],
                "instruction_pcs": [], "source_lines": [], "byte_matches": 0,
            },
        )
        if region["title"] != title:
            raise ValueError(f"inconsistent title for source region {region_id}")
        region["instruction_pcs"].append(pc)
        region.setdefault("exact_instruction_pcs", []).append(pc)
        exact_instruction_regions[address] = region_id

    exact_addresses = sorted(exact_instruction_regions)
    inferred_instruction_pcs = []
    for pc in source_unmatched_instruction_pcs:
        record = instruction_records_by_pc[int(pc, 16)]
        if record.get("source_file_match_status") != "NOT_FOUND":
            unassigned_instruction_pcs.append(pc)
            continue
        address = int(pc, 16)
        right_index = bisect_left(exact_addresses, address)
        if right_index == 0 or right_index == len(exact_addresses):
            unassigned_instruction_pcs.append(pc)
            continue
        left_address = exact_addresses[right_index - 1]
        right_address = exact_addresses[right_index]
        if (
            right_address - left_address > MAX_NEIGHBOR_INSTRUCTION_SPAN
            or exact_instruction_regions[left_address] != exact_instruction_regions[right_address]
        ):
            unassigned_instruction_pcs.append(pc)
            continue
        region_id = exact_instruction_regions[left_address]
        region = grouped[region_id]
        region["instruction_pcs"].append(pc)
        region.setdefault("inferred_instruction_pcs", []).append(pc)
        inferred_instruction_pcs.append(pc)

    for region in grouped.values():
        pcs = sorted(region["pcs"], key=lambda value: int(value, 16))
        region["pcs"] = pcs
        region["count"] = len(pcs)
        region["pc_min"] = pcs[0] if pcs else None
        region["pc_max"] = pcs[-1] if pcs else None
        region["instruction_pcs"] = sorted(
            region["instruction_pcs"], key=lambda value: int(value, 16)
        )
        region["exact_instruction_pcs"] = sorted(
            region.get("exact_instruction_pcs", []), key=lambda value: int(value, 16)
        )
        region["inferred_instruction_pcs"] = sorted(
            region.get("inferred_instruction_pcs", []), key=lambda value: int(value, 16)
        )
        region["instruction_count"] = len(region["instruction_pcs"])
        region["exact_instruction_count"] = len(region["exact_instruction_pcs"])
        region["inferred_instruction_count"] = len(region["inferred_instruction_pcs"])
        region["source_lines"] = sorted(set(region["source_lines"]))
    regions = sorted(
        grouped.values(),
        key=lambda row: int(row["pc_min"] or row["instruction_pcs"][0], 16),
    )
    result = {
        "schema": "openj7-source-flow-partition/v1",
        "function_id": crosswalk["function_id"],
        "branch_site_count": len(assigned_records),
        "assigned_count": len(assigned_records),
        "instruction_source_record_count": len(instruction_records),
        "exact_source_mapped_instruction_count": len(exact_instruction_regions),
        "inferred_instruction_count": len(inferred_instruction_pcs),
        "assigned_instruction_count": len(exact_instruction_regions) + len(inferred_instruction_pcs),
        "source_unmatched_instruction_pcs": sorted(
            source_unmatched_instruction_pcs, key=lambda value: int(value, 16)
        ),
        "unassigned_instruction_pcs": sorted(
            unassigned_instruction_pcs, key=lambda value: int(value, 16)
        ),
        "ambiguous_instruction_pcs": sorted(
            ambiguous_instruction_pcs, key=lambda value: int(value, 16)
        ),
        "byte_matches": sum(region["byte_matches"] for region in regions),
        "regions": regions,
        "records": sorted(assigned_records, key=lambda row: int(row["pc"], 16)),
    }
    if source_audit is not None:
        if source_audit.get("schema") != "openj7-source-image-audit/v1":
            raise ValueError("unexpected source image audit schema")
        input_hashes = source_audit.get("input_hashes", {})
        if not input_hashes.get("source_sha256") or not source_audit.get("reference_bin_sha256"):
            raise ValueError("source image audit is missing source/BIN hashes")
        result["source_sha256"] = input_hashes["source_sha256"]
        result["reference_bin_sha256"] = source_audit["reference_bin_sha256"]
    if crosswalk_sha256 is not None:
        result["crosswalk_sha256"] = crosswalk_sha256
    return result


def render_report(result: dict[str, Any]) -> str:
    lines = [
        f"# Первый проход разбиения `{result['function_id']}` по source flow",
        "",
        "> Это индекс структуры закреплённого ASM. Название участка и соседние комментарии не заменяют контракт ветви, не доказывают динамическую достижимость и не меняют статус сценариев.",
        "",
        f"Распределено {result['assigned_count']}/{result['branch_site_count']} точек; ASEM/BIN byte-match: {result['byte_matches']}/{result['branch_site_count']}. Сопоставление покрывает каждую точку ровно один раз; полный перечень PC и CFG-дуг находится в JSON рядом.",
        "",
        "| Source-flow region | Ветвей | Инструкций CFG: exact / bounded | PC-диапазон ветвей | Source lines |",
        "|---|---:|---:|---|---|",
    ]
    for region in result["regions"]:
        if region["source_lines"]:
            source_lines = (
                f"{region['source_lines'][0]}..{region['source_lines'][-1]} "
                f"({len(region['source_lines'])} unique lines)"
            )
        else:
            source_lines = "macro expansion"
        lines.append(
            f"| `{region['id']}` — {region['title']} | {region['count']} | {region['exact_instruction_count']} / {region['inferred_instruction_count']} | `{region['pc_min'] or '—'}..{region['pc_max'] or '—'}` | {source_lines} |"
        )
    capture_count = sum(
        region["count"] for region in result["regions"]
        if region["id"].startswith("ram-capture-")
    )
    main_source_count = sum(
        region["count"] for region in result["regions"]
        if any(region["id"] == definition[0] for definition in SOURCE_REGIONS)
    )
    hip_count = sum(
        region["count"] for region in result["regions"]
        if region["id"] == "hip9011-adc-poll"
    )
    reset_device_count = sum(
        region["count"] for region in result["regions"]
        if region["id"] == RESET_SOURCE_RANGE[0]
    )
    lines.extend(
        [
            "",
            f"По контексту исходников: {main_source_count} branch sites распределены между {len(SOURCE_REGIONS)} участками `j7es.asm:4544..12330`; {result['exact_source_mapped_instruction_count']} инструкции CFG имеют уникальную привязку к строкам ASM, ещё {result['inferred_instruction_count']} ограниченно привязаны к общей области по ближайшим уникальным соседям в пределах 0x{MAX_NEIGHBOR_INSTRUCTION_SPAN:X} байт. Не назначены {len(result['unassigned_instruction_pcs'])} инструкции, включая {len(result['ambiguous_instruction_pcs'])} с неоднозначным совпадением. {capture_count} ветвей — проверки режима RAM-захвата; {hip_count} — опрос ADC HIP9011; {reset_device_count} — reset/OLT/Dallas ID. `pcs` содержит только branch PCs; `instruction_pcs` — объединение точных и ограниченно выведенных адресов, а `exact_instruction_pcs` и `inferred_instruction_pcs` сохраняют происхождение отдельно. Поле `source_lines` — номера строк ASM, а не индексы строк ASEM-листинга.",
            "",
            "Идентификаторы входов: "
            + "; ".join(
                f"`{key}={result[key]}`"
                for key in ("source_sha256", "reference_bin_sha256", "crosswalk_sha256")
                if key in result
            )
            + ".",
            "",
            "Нулевая или малочисленная строка не означает отсутствие работы соответствующей подсистемы: учитываются только branch PC, входящие в эту CFG-функцию. PC-диапазон — min/max, а не непрерывный адресный scope.",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input",
        type=Path,
        default=GENERATED / "source-branch-crosswalk-MOD00_FNDF24.json",
    )
    parser.add_argument(
        "--source-audit",
        type=Path,
        default=GENERATED / "source-image-audit.json",
    )
    parser.add_argument("--json-out", type=Path)
    parser.add_argument("--report-out", type=Path)
    args = parser.parse_args()

    try:
        crosswalk_bytes = args.input.read_bytes()
        crosswalk = json.loads(crosswalk_bytes.decode("utf-8"))
        result = partition_crosswalk(
            crosswalk,
            read_json(args.source_audit),
            hashlib.sha256(crosswalk_bytes).hexdigest(),
        )
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    json_out = args.json_out or GENERATED / "source-flow-partition-MOD00_FNDF24.json"
    report_out = args.report_out or GENERATED / "source-flow-partition-MOD00_FNDF24.md"
    atomic_write(json_out, json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    atomic_write(report_out, render_report(result))
    print(
        f"OK: {result['function_id']} assigned={result['assigned_count']}/"
        f"{result['branch_site_count']} regions={len(result['regions'])} "
        f"byte_matches={result['byte_matches']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
