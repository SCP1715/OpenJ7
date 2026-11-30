#!/usr/bin/env python3
"""Создаёт проверяемый, поэтапно уточняемый реестр Tier для CFG."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

from _common import GENERATED


HELPER_BASIS = {
    "MOD00_FNAF3F": "Листовой регистровый арифметический helper; не читает и не пишет общую RAM.",
    "MOD00_FNAF4D": "Листовой регистровый арифметический helper; не читает и не пишет общую RAM.",
    "MOD00_FNAF69": "Листовой регистровый арифметический helper; не читает и не пишет общую RAM.",
    "MOD00_FNAF82": "Листовой регистровый арифметический helper; не читает и не пишет общую RAM.",
    "MOD00_FNAF91": "Листовой регистровый арифметический helper; не читает и не пишет общую RAM.",
    "MOD00_FNAFAC": "Листовой регистровый арифметический helper; не читает и не пишет общую RAM.",
    "MOD00_FNAFCD": "Листовой регистровый арифметический helper; не читает и не пишет общую RAM.",
    "MOD00_FNAF5B": "Листовой регистровый сдвиговый helper; состояние ограничено активным банком и PSW.",
    "MOD00_FNAF8C": "Листовой регистровый сдвиговый helper; состояние ограничено активным банком и PSW.",
    "MOD00_FNAFB6": "Листовой регистровый predicate-helper; общее состояние и SFR не затрагиваются.",
    "MOD00_FNAF37": "Листовой регистровый арифметический helper; не читает и не пишет общую RAM.",
    "MOD00_FNAF9D": "Листовой регистровый арифметический helper; не читает и не пишет общую RAM.",
    "MOD00_FNAFA4": "Листовой регистровый арифметический helper; не читает и не пишет общую RAM.",
    "MOD00_FNAF7A": "Листовой регистровый арифметический helper; не читает и не пишет общую RAM.",
}

# Явные назначения по проверенным call-graph, SFR и state-write evidence.
# Классификация существует до завершения SPEC; completeness guard независимо
# проверяет контракт, измерения и source/listing/BIN evidence.
CORE_BASIS = {
    "MOD00_FNAE83": "ADC-helper записывает регистры периферии и использует общий latch повторной выборки.",
    "MOD00_FNDCD7": "ADC-helper selector 2 публикует packed-результат и участвует в общем retry-state.",
    "MOD00_FNDDF4": "Событийный тракт дросселя вызывает общий ADC-helper и публикует состояние.",
    "MOD00_FNE727": "Пишет входной байт в XDATA; это состояние потребителя, не чистое преобразование.",
    "MOD00_FN4666": "Обновляет выходные XDATA области и имеет вложенный вызов.",
    "MOD00_FNDCF9": "Настраивает аппаратные регистры из общего reset/config пути.",
    "MOD00_FNDD48": "Настраивает аппаратные регистры из общего reset/config пути.",
    "MOD00_FNDD7B": "Настраивает аппаратные регистры из общего reset/config пути.",
    "MOD00_FNDDC2": "Сводит аппаратные конфигураторы и меняет общее состояние запуска.",
    "MOD00_FNC100": "Формирует общий список диагностики и изменяет его указатель.",
    "MOD00_FNC008": "Сбрасывает общие счётчики/указатель очереди и выбирает DPSEL.",
    "MOD00_FNBFD6": "Инициализирует UART/SFR и общее состояние буферов.",
    "MOD00_FNAEA0": "Очищает XDATA-поля, читаемые другими рабочими функциями.",
    "MOD00_FNAEB4": "Обновляет общие RAM/XDATA поля расчётных функций.",
    "MOD00_FNB116": "Меняет память через переданный указатель; это не чистый helper.",
    "MOD00_FNAE94": "Инициализатор reset-пути: заполнение XDATA перед рабочим циклом.",
    "MOD00_FNB1CF": "Reset/mainline-контракт температурной коррекции общей смеси.",
    "MOD00_FNB987": "Reset-ветвь очищает XDATA[0xF813..0xF822]; это общие данные, не register-only helper.",
    "MOD00_FNAC05": "Reset-ветвь очищает XDATA[0xF851..0xF855]; это общие данные, не register-only helper.",
    "MOD00_FND8C9": "Timer-1 путь записывает S0RELL и передаёт выполнение обработчику буфера.",
    "MOD00_FNBFFA": "Timer-1 путь сбрасывает общий счётчик и выбирает DPTR буфера.",
}
ITEM_RE = re.compile(
    r"^### `(?P<item>SPEC-[^`]+)`[^\n]*\n(?P<body>.*?)(?=^### `SPEC-|\Z)",
    re.M | re.S,
)
FUNCTION_RE = re.compile(r"\bMOD\d+_FN[0-9A-F]+\b", re.I)
SEMANTIC_RE = {
    key: re.compile(rf"<!-- SEMANTIC:{key}:BEGIN -->(.*?)<!-- SEMANTIC:{key}:END -->", re.S)
    for key in ("contract", "algorithm")
}

CPU_CONTEXT_SFR = {
    "A", "ACC", "B", "DPH", "DPL", "PSW", "SP", "DPSEL",
    "MD0", "MD1", "MD2", "MD3", "MD4", "MD5",
}
TIMING_SFR = {
    "TCON", "TMOD", "TH0", "TL0", "TH1", "TL1", "TH2", "TL2",
    "CTCON", "CTRELH", "CTRELL", "CT1CON", "CT1RELH", "CT1RELL",
    "CCEN", "CC4EN", "CC1EN", "CMEN", "CMSEL", "COMCLRH", "COMCLRL",
    "COMSETH", "COMSETL", "CRCH", "CRCL",
    *(f"CC1H{index}" for index in range(8)),
    *(f"CC1L{index}" for index in range(8)),
    *(f"CMH{index}" for index in range(8)),
    *(f"CML{index}" for index in range(8)),
}


def _item_records(spec_root: Path) -> dict[str, list[dict[str, Any]]]:
    records: dict[str, list[dict[str, Any]]] = {}
    for path in spec_root.glob("*/SPEC.md"):
        if path.parent.name == "unassigned":
            continue
        text = path.read_text(encoding="utf-8")
        vector_path = path.parent / "vectors.json"
        vectors = json.loads(vector_path.read_text(encoding="utf-8-sig")).get("vectors", []) if vector_path.exists() else []
        for match in ITEM_RE.finditer(text):
            body = match.group("body")
            link = re.search(r"^-\s*(?:CFG Functions|Function ID):\s*(.*?)\s*$", body, re.M)
            function_ids = FUNCTION_RE.findall(link.group(1)) if link else []
            if not function_ids:
                continue
            item_id = match.group("item")
            item_vector_ids = {
                vector.get("id")
                for vector in vectors
                if vector.get("oracle_status") == "measured"
                and item_id in ({vector.get("spec_item")} | set(vector.get("spec_items", [])))
                and set(function_ids) & ({vector.get("function_id")} | set(vector.get("function_ids", [])))
            }
            semantics = {
                key: (found.group(1).strip() if (found := pattern.search(body)) else "")
                for key, pattern in SEMANTIC_RE.items()
            }
            record = {
                "item_id": item_id,
                "function_ids": function_ids,
                "body": body,
                "status": (re.search(r"^-\s*Status:\s*(draft|reviewed|locked)", body, re.M | re.I) or [None, "draft"])[1].lower(),
                "tier": (re.search(r"^-\s*Tier:\s*([A-Za-z-]+)", body, re.M) or [None, ""])[1],
                "semantics": semantics,
                "vector_count": len(item_vector_ids),
            }
            for function_id in function_ids:
                records.setdefault(function_id, []).append(record)
    return records


def _shared_ram_functions(ram_audit: dict[str, Any]) -> set[str]:
    result: set[str] = set()
    for cell in ram_audit.get("memory_cells", []):
        result.update(cell.get("writer_function_ids", []))
        result.update(cell.get("reader_function_ids", []))
    return result


def _all_ram_writers(ram_audit: dict[str, Any]) -> set[str]:
    return {
        function_id
        for cell in ram_audit.get("memory_cells", [])
        for function_id in cell.get("writer_function_ids", [])
    }


def _batch_first_pass(
    cfg: dict[str, Any], assignments: list[dict[str, Any]],
    spec_root: Path, ram_audit: dict[str, Any], sfr_map: dict[str, Any],
) -> Counter[str]:
    """Заполняет первый эвристический проход для ещё не назначенных CFG ID."""
    functions = {item["id"]: item for item in cfg.get("functions", [])}
    by_entry = {item.get("entry", "").upper(): item["id"] for item in functions.values()}
    callers: dict[str, set[str]] = {function_id: set() for function_id in functions}
    for function in functions.values():
        for target in function.get("calls", []) + function.get("tail_calls", []):
            owner = by_entry.get(str(target).upper())
            if owner:
                callers[owner].add(function["id"])

    all_writers = _all_ram_writers(ram_audit)
    cross_root_writers = {
        function_id
        for cell in ram_audit.get("memory_cells", [])
        if cell.get("cross_root_dataflow_candidate")
        for function_id in cell.get("writer_function_ids", [])
    }
    sfr_writers: dict[str, set[str]] = {}
    for register in sfr_map.get("sfr", []):
        names = set(register.get("names", []))
        for function_id in register.get("writes", []):
            sfr_writers.setdefault(function_id, set()).update(names)

    existing_items = _item_records(spec_root)
    counts: Counter[str] = Counter()
    for row in assignments:
        if row.get("tier") != "UNASSIGNED":
            continue
        function_id = row["function_id"]
        writes = sfr_writers.get(function_id, set())
        hardware_writes = writes - CPU_CONTEXT_SFR
        timing_writes = hardware_writes & TIMING_SFR
        non_timing_writes = hardware_writes - TIMING_SFR
        items = existing_items.get(function_id, [])

        if items:
            overlap_tiers = {item.get("tier", "") for item in items}
            if "A-core" in overlap_tiers or "A" in overlap_tiers:
                tier, category = "A-core", "overlap-with-existing"
            elif "A-helper" in overlap_tiers:
                tier, category = "A-helper", "overlap-with-existing"
            elif "B" in overlap_tiers:
                tier, category = "B", "overlap-with-existing"
            else:
                tier, category = "C", "overlap-with-existing"
            basis = "CFG ID уже указан в нормативном SPEC item; требуется cross-reference, не второй item."
            evidence: dict[str, Any] = {"spec_items": [item["item_id"] for item in items]}
        elif function_id in all_writers or non_timing_writes:
            tier, category = "A-core", "new-A-core"
            basis = "Первый проход: CFG-функция пишет RAM состояния либо аппаратный SFR вне чисто timing-профиля."
            evidence = {}
        elif timing_writes:
            tier, category = "B", "new-B"
            basis = "Первый проход: найдена только прямая запись timing/compare SFR; редкие временные ветви требуют уточнения."
            evidence = {}
        elif callers.get(function_id):
            tier, category = "A-helper", "new-A-helper"
            basis = "Первый проход: функция вызывается из CFG call-graph и не имеет выявленной записи общего RAM или аппаратного SFR."
            evidence = {}
        else:
            tier, category = "C", "new-C"
            basis = "Первый проход: CFG не даёт caller/state-write evidence для более сильной категории."
            evidence = {}

        evidence.update({
            "callers": sorted(callers.get(function_id, set())),
            "cross_root_ram_writer": function_id in cross_root_writers,
            "ram_writer": function_id in all_writers,
            "sfr_writes": sorted(writes),
            "classification": "эвристика cfg.json + source-ram-owner-audit.json + sfr_map.json; provisional",
        })
        row.update({
            "tier": tier,
            "basis": basis,
            "evidence": evidence,
            "first_pass_category": category,
            "assignment_status": "provisional",
        })
        counts[category] += 1
    return counts


def build_assignment(
    cfg: dict[str, Any], cfg_bytes: bytes, spec_root: Path,
    ram_audit: dict[str, Any], sfr_map: dict[str, Any] | None = None,
    batch_first_pass: bool = False,
) -> dict[str, Any]:
    functions = {fn["id"]: fn for fn in cfg.get("functions", [])}
    if len(functions) != len(cfg.get("functions", [])):
        raise ValueError("CFG содержит повторяющиеся function ID")

    root_by_entry: dict[str, list[dict[str, str]]] = {}
    for root in cfg.get("vector_roots", []):
        root_by_entry.setdefault(root["entry"].upper(), []).append(root)
    evidence = _item_records(spec_root)
    shared_ram = _shared_ram_functions(ram_audit)
    assignments = []

    for function_id, function in sorted(functions.items()):
        roots = root_by_entry.get(function.get("entry", "").upper(), [])
        if roots:
            reset_root = any(root.get("name") == "reset" for root in roots)
            tier = "A-core"
            basis = "Корень reset/main-loop." if reset_root else "Непосредственный обработчик аппаратного вектора."
            assignment_evidence = [
                {"vector_slot": root.get("slot"), "name": root.get("name"), "entry": root.get("entry")}
                for root in roots
            ]
        elif function_id in CORE_BASIS:
            tier = "A-core"
            basis = CORE_BASIS[function_id]
            assignment_evidence = [item["item_id"] for item in evidence.get(function_id, [])]
        elif function_id in HELPER_BASIS:
            if function_id not in functions:
                raise ValueError("В CFG отсутствует helper " + function_id)
            if function.get("calls") or function.get("tail_calls"):
                raise ValueError(function_id + ": helper не является листовой функцией")
            if function_id in shared_ram:
                raise ValueError(function_id + ": RAM-аудит показывает общие данные; A-helper не подтверждён")
            tier = "A-helper"
            basis = HELPER_BASIS[function_id]
            assignment_evidence = [item["item_id"] for item in evidence.get(function_id, [])]
        else:
            tier = "UNASSIGNED"
            basis = "Требуется проверить роль в reset/ISR-пути и влияние на состояние главного цикла; Tier не выведен только из достижимости."
            assignment_evidence = []

        assignments.append({
            "function_id": function_id,
            "entry": function.get("entry"),
            "tier": tier,
            "basis": basis,
            "evidence": assignment_evidence,
        })

    first_pass_counts: Counter[str] = Counter()
    if batch_first_pass:
        if sfr_map is None:
            raise ValueError("batch first pass требует sfr_map.json")
        first_pass_counts = _batch_first_pass(
            cfg, assignments, spec_root, ram_audit, sfr_map
        )

    counts = Counter(item["tier"] for item in assignments)
    result = {
        "schema": "openj7-tier-assignment/v1",
        "cfg_sha256": hashlib.sha256(cfg_bytes).hexdigest().upper(),
        "function_count": len(functions),
        "counts": {tier: counts.get(tier, 0) for tier in ("A-core", "A-helper", "B", "C", "UNASSIGNED")},
        "assignments": assignments,
        "limitations": [
            "UNASSIGNED означает, что роль ещё не проверена; это не исключение из обязательного охвата.",
            "Классификация A-helper проверена для листовых регистровых арифметических функций; остальные записи требуют анализа writer/reader, SFR, call graph и роли калибровок.",
        ],
    }
    if batch_first_pass:
        result["first_pass"] = {
            "status": "provisional",
            "categories": {
                name: first_pass_counts.get(name, 0)
                for name in (
                    "overlap-with-existing", "new-A-core", "new-A-helper",
                    "new-B", "new-C",
                )
            },
            "unassigned_after_pass": counts.get("UNASSIGNED", 0),
            "rule": "Call graph, shared-RAM writer evidence and direct SFR writes; refine when normative SPEC items are written.",
        }
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cfg", type=Path, default=GENERATED / "cfg.json")
    parser.add_argument("--tables", type=Path, default=GENERATED / "source-ram-owner-audit.json")
    parser.add_argument("--sfr-map", type=Path, default=GENERATED / "sfr_map.json")
    parser.add_argument("--spec-root", type=Path, default=GENERATED.parent)
    parser.add_argument("--out", type=Path, default=GENERATED / "tier-assignment.json")
    parser.add_argument("--batch-first-pass", action="store_true")
    args = parser.parse_args()
    cfg_bytes = args.cfg.read_bytes()
    cfg = json.loads(cfg_bytes.decode("utf-8"))
    ram_audit = json.loads(args.tables.read_text(encoding="utf-8"))
    sfr_map = json.loads(args.sfr_map.read_text(encoding="utf-8")) if args.batch_first_pass else None
    result = build_assignment(
        cfg, cfg_bytes, args.spec_root, ram_audit, sfr_map,
        batch_first_pass=args.batch_first_pass,
    )
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("CFG functions: {}; Tier assignment: {}".format(result["function_count"], result["counts"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
