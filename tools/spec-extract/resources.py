#!/usr/bin/env python3
"""Генерирует машинные приложения ресурсов, сохраняя ручные разделы файлов."""

from __future__ import annotations

import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

from _common import GENERATED, atomic_write, read_json


BEGIN = "<!-- BEGIN AUTO-RESOURCE-INVENTORY -->"
END = "<!-- END AUTO-RESOURCE-INVENTORY -->"
ITEM_RE = re.compile(
    r"^#{2,3} `(?P<item>SPEC-[^`]+)`[^\n]*\n(?P<body>.*?)(?=^#{2,3} `SPEC-|\Z)",
    re.M | re.S,
)
FUNCTION_RE = re.compile(r"\bMOD\d+_FN[0-9A-F]+\b", re.I)


def _spec_item_index(spec_root: Path) -> dict[str, list[dict[str, Any]]]:
    """Index explicit function links and address scopes declared by module SPECs."""
    by_function: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for path in spec_root.glob("*/SPEC.md"):
        module = path.parent.name
        if module in {"_generated", "unassigned"}:
            continue
        text = path.read_text(encoding="utf-8")
        for match in ITEM_RE.finditer(text):
            body = match.group("body")
            link = re.search(
                r"^-\s*(?:CFG Functions|Function ID):\s*(.*?)\s*$", body, re.M
            )
            if not link:
                continue
            function_ids = {function_id.upper() for function_id in FUNCTION_RE.findall(link.group(1))}
            if not function_ids:
                continue
            scopes: list[tuple[int, int]] = []
            declarations = re.findall(
                r"^-\s*CFG branch scope:\s*(.*?)\s*$", body, re.M | re.I
            )
            for declaration in declarations:
                ranges = re.findall(
                    r"0x([0-9A-Fa-f]+)\s*\.\.\s*0x([0-9A-Fa-f]+)",
                    declaration,
                )
                if ranges:
                    scopes.extend((int(start, 16), int(end, 16)) for start, end in ranges)
                else:
                    scopes.extend(
                        (int(address, 16), int(address, 16) + 1)
                        for address in re.findall(r"0x([0-9A-Fa-f]+)", declaration)
                    )
            resource_access_pcs = {
                int(address, 16)
                for declaration in re.findall(
                    r"^-\s*CFG resource access PCs:\s*(.*?)\s*$", body, re.M | re.I
                )
                for address in re.findall(r"0x([0-9A-Fa-f]+)", declaration)
            }
            record = {
                "item": match.group("item"),
                "module": module,
                "scopes": scopes,
                "resource_access_pcs": resource_access_pcs,
            }
            for function_id in function_ids:
                existing = next(
                    (
                        candidate
                        for candidate in by_function[function_id]
                        if candidate["module"] == module
                        and candidate["item"] == record["item"]
                    ),
                    None,
                )
                if existing is None:
                    by_function[function_id].append(record)
                    continue
                existing["scopes"] = sorted(
                    set(existing["scopes"]) | set(record["scopes"])
                )
                existing["resource_access_pcs"].update(resource_access_pcs)
    return by_function


def _site_owner(
    function_id: str,
    address: int,
    by_function: dict[str, list[dict[str, Any]]],
) -> dict[str, Any] | None:
    items = by_function.get(function_id, [])
    explicit = [item for item in items if address in item.get("resource_access_pcs", set())]
    if len(explicit) == 1:
        return explicit[0]
    if explicit:
        return None
    in_scope = [
        item
        for item in items
        if any(start <= address < end for start, end in item["scopes"])
    ]
    if len(in_scope) == 1:
        return in_scope[0]
    if (
        not in_scope
        and len(items) == 1
        and not items[0]["scopes"]
        and not items[0]["resource_access_pcs"]
    ):
        return items[0]
    return None


def _resolve_resource_owner(
    function_ids: list[str],
    addresses: list[int],
    cfg_functions: dict[str, dict[str, Any]],
    by_function: dict[str, list[dict[str, Any]]],
) -> dict[str, Any]:
    """Resolve all access sites; partial or overlapping evidence stays unassigned."""
    function_ids = sorted(set(function_ids))
    instruction_sets = {
        function_id: {
            int(address, 16)
            for block in cfg_functions.get(function_id, {}).get("blocks", [])
            for address in block.get("instructions", [])
        }
        for function_id in function_ids
    }
    owners: dict[tuple[str, str], dict[str, Any]] = {}
    resolved_sites = 0
    unresolved_sites: list[int] = []
    seen_functions: set[str] = set()
    for address in sorted(set(addresses)):
        candidates = [
            function_id
            for function_id, instruction_set in instruction_sets.items()
            if address in instruction_set
        ]
        if len(candidates) != 1:
            unresolved_sites.append(address)
            continue
        function_id = candidates[0]
        owner = _site_owner(function_id, address, by_function)
        if owner is None:
            unresolved_sites.append(address)
            continue
        key = (owner["module"], owner["item"])
        owners[key] = owner
        seen_functions.add(function_id)
        resolved_sites += 1

    unseen_functions = sorted(set(function_ids) - seen_functions)
    complete = bool(addresses) and not unresolved_sites and not unseen_functions
    return {
        "status": "resolved" if complete else "partial" if owners else "unassigned",
        "owners": sorted(owners.values(), key=lambda item: (item["module"], item["item"])),
        "site_count": len(set(addresses)),
        "resolved_site_count": resolved_sites,
        "unresolved_sites": unresolved_sites,
        "unseen_functions": unseen_functions,
    }


def _owner_note(base: str, resolution: dict[str, Any]) -> str:
    if resolution["status"] == "resolved":
        return f"{base}; CFG owner verified at {resolution['site_count']} access sites"
    details = []
    if resolution["unresolved_sites"]:
        details.append(
            "unresolved PC="
            + ",".join(f"0x{pc:04X}" for pc in resolution["unresolved_sites"][:5])
        )
    if resolution["unseen_functions"]:
        details.append("unseen=" + ",".join(resolution["unseen_functions"][:4]))
    candidates = ",".join(item["item"] for item in resolution["owners"][:5])
    if candidates:
        details.append("candidate owners=" + candidates)
    suffix = "; ".join(details) if details else "no uniquely scoped CFG site"
    return f"{base}; {resolution['status']} owner resolution: {suffix}"


def _variable_id(address: int) -> str:
    """Use the same address-stable ID format as skeleton_gen.py."""
    return f"MOD00_VAR{address:02X}"


def _auto_section(module: str, items: list[dict[str, Any]], pending: int) -> str:
    lines = [BEGIN, "", "<!-- Generated by resources.py. SPEC links require unique CFG access sites; ambiguity stays unassigned. -->", "", "## Автоматическая инвентаризация ресурсов", "", "| Тип | Ресурс | Доступ | Функции-графа | Spec-item обращения | Граница |", "|---|---|---|---|---|---|"]
    if items:
        for item in items:
            lines.append("| {kind} | `{name}` | {access} | {functions} | {owner} | {note} |".format(
                kind=item["kind"], name=item["name"], access=item["access"],
                functions=", ".join(item["functions"]) or "—",
                owner=item["owner"], note=item["note"],
            ))
    else:
        lines.append("| — | — | — | — | `UNASSIGNED` | Нет ресурсов, назначенных этому модулю автоматически. |")
    lines += ["", f"Нераспределённых CFG-функций: **{pending}**. Их модуль/владелец нельзя вывести из адресного графа без семантической классификации; скрипт не приписывает их случайному модулю.", "", END]
    return "\n".join(lines) + "\n"


def _replace_generated(path: Path, block: str, title: str) -> None:
    current = path.read_text(encoding="utf-8") if path.exists() else f"# Ресурсы — {title}\n\n"
    pattern = re.compile(re.escape(BEGIN) + r".*?" + re.escape(END), re.S)
    if pattern.search(current):
        updated = pattern.sub(block.rstrip(), current)
    else:
        updated = current.rstrip() + "\n\n" + block
    atomic_write(path, updated)


def generate(sfr: dict[str, Any], tables: dict[str, Any], cfg: dict[str, Any], spec_root: Path, module_map: Path | None) -> dict[str, Any]:
    manual_mapping = read_json(module_map) if module_map and module_map.is_file() else {}
    by_function = _spec_item_index(spec_root)
    cfg_functions = {item["id"]: item for item in cfg.get("functions", [])}
    module_dirs = sorted(
        p for p in spec_root.iterdir()
        if p.is_dir() and p.name not in {"_generated", "unassigned"}
    )
    modules = [p.name for p in module_dirs]
    modules.append("unassigned")
    assigned: dict[str, list[dict[str, Any]]] = defaultdict(list)
    owner_counts: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))

    def append_resource(kind: str, name: str, access: str, function_ids: list[str],
                        addresses: list[int], note: str) -> None:
        resolution = _resolve_resource_owner(function_ids, addresses, cfg_functions, by_function)
        owner_counts[kind][resolution["status"]] += 1
        base_note = _owner_note(note, resolution)
        if resolution["status"] == "resolved":
            by_module: dict[str, list[str]] = defaultdict(list)
            for owner in resolution["owners"]:
                by_module[owner["module"]].append(owner["item"])
            for module, item_ids in by_module.items():
                assigned[module].append({
                    "kind": kind, "name": name, "access": access,
                    "functions": sorted(set(function_ids)),
                    "owner": ", ".join(f"`{item_id}`" for item_id in sorted(set(item_ids))),
                    "note": base_note,
                })
            return
        candidates = ", ".join(
            f"{owner['module']}/{owner['item']}" for owner in resolution["owners"]
        ) or "none"
        assigned["unassigned"].append({
            "kind": kind, "name": name, "access": access,
            "functions": sorted(set(function_ids)), "owner": "`UNASSIGNED`",
            "note": f"{base_note}; resolved candidates: {candidates}",
        })

    for item in sfr.get("sfr", []):
        fids = sorted(set(item.get("reads", [])) | set(item.get("writes", [])))
        modes = []
        if item.get("reads"): modes.append("R")
        if item.get("writes"): modes.append("W")
        names = "/".join(item.get("names") or [f"SFR_0x{item['address']:02X}"])
        append_resource("SFR", f"{names} 0x{item['address']:02X}", "".join(modes) or "?",
                        fids, [int(address) for address in item.get("instructions", [])],
                        "direct-address census")
    for item in sfr.get("sfr_bits", []):
        fids = sorted(set(item.get("reads", [])) | set(item.get("writes", [])))
        modes=[]
        if item.get("reads"): modes.append("R")
        if item.get("writes"): modes.append("W")
        names="/".join(item.get("names") or [f"bit{item['bit_index']}"])
        append_resource("SFR bit", f"{names} 0x{item['bit_address']:02X}", "".join(modes) or "?",
                        fids, [int(address) for address in item.get("instructions", [])],
                        f"byte 0x{item['byte_address']:02X}, bit {item['bit_index']}")
    var_ids = {
        item["address"]: _variable_id(item["address"])
        for item in sfr.get("internal_direct_ram", [])
    }
    for item in sfr.get("internal_direct_ram", []):
        fids=sorted(set(item.get("reads",[]))|set(item.get("writes",[])))
        modes=[]
        if item.get("reads"): modes.append("R")
        if item.get("writes"): modes.append("W")
        append_resource("direct RAM", f"{var_ids[item['address']]} at 0x{item['address']:02X}",
                        "".join(modes) or "?", fids,
                        [int(address) for address in item.get("instructions", [])],
                        "register/direct operand only")
    for item in tables.get("table_candidates", []):
        fids=item.get("function_ids",[])
        size=item["size_bytes_candidate"]
        size_label=size if size is not None else "unknown"
        append_resource("table candidate", f"{item['id']} {item['address']}",
                        item["access_type"], fids,
                        [int(address, 16) for address in item.get("references", [])],
                        f"size={size_label}; shape={item['shape_hypothesis']}; candidate extent only")

    total_functions=len(cfg.get("functions",[]))
    mapped_count=sum(1 for item in cfg.get("functions",[]) if item.get("id") in by_function)
    pending=total_functions-mapped_count
    written=[]
    for module in modules:
        path=spec_root/module/"resources.md"
        block=_auto_section(module,assigned.get(module,[]),pending)
        _replace_generated(path,block,module)
        written.append(str(path))
    report={"schema":"openj7-resource-inventory/v2","manual_function_module_mapping":str(module_map) if module_map else None,"manual_mapping_entries_not_used_as_spec_item_owners":len(manual_mapping),"functions":total_functions,"functions_assigned_to_modules":mapped_count,"functions_pending_assignment":pending,"resource_owner_resolution":{kind:dict(counts) for kind,counts in sorted(owner_counts.items())},"resources_total":sum(sum(counts.values()) for counts in owner_counts.values()),"resources_unassigned_or_partial":len(assigned.get("unassigned",[])),"output_files":written}
    return report


def main()->int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sfr",type=Path,default=GENERATED/"sfr_map.json")
    parser.add_argument("--tables",type=Path,default=GENERATED/"tables.json")
    parser.add_argument("--cfg",type=Path,default=GENERATED/"cfg.json")
    parser.add_argument("--spec-root",type=Path,default=GENERATED.parent)
    parser.add_argument("--module-map",type=Path,default=GENERATED/"function-module-map.json")
    parser.add_argument("--out",type=Path,default=GENERATED/"resources-report.json")
    args=parser.parse_args()
    report=generate(read_json(args.sfr),read_json(args.tables),read_json(args.cfg),args.spec_root,args.module_map)
    # Mapping ledger is an explicit empty file only when absent; it is not an inferred module assignment.
    if args.module_map and not args.module_map.exists():
        from _common import write_json
        write_json(args.module_map,{})
    from _common import write_json
    write_json(args.out,report)
    print(f"OK: updated generated resource sections in {len(report['output_files'])} module files; {report['functions_pending_assignment']} functions awaiting module ownership")
    return 0


if __name__=="__main__":
    try: raise SystemExit(main())
    except (OSError,ValueError,KeyError) as exc:
        print(f"ERROR: {exc}",file=sys.stderr); raise SystemExit(2)
