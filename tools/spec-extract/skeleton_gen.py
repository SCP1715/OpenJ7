#!/usr/bin/env python3
"""Обновляет function-spec каркасы по CFG, сохраняя отмеченную семантику."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Any

from _common import GENERATED, atomic_write, read_disasm, read_json
from _scope import render_scope_lines, resolve_scope, scope_contains


BEGIN="<!-- BEGIN GENERATED FUNCTION SKELETONS -->"
END="<!-- END GENERATED FUNCTION SKELETONS -->"
SEMANTIC_FIELDS=("contract","algorithm","conditions","notes","vectors")


def _generated_items(path:Path)->tuple[str,list[tuple[str,str,str]]]:
    if not path.exists(): return "",[]
    text=path.read_text(encoding="utf-8")
    marker=re.search(re.escape(BEGIN)+r"(.*?)"+re.escape(END),text,re.S)
    if not marker: return "",[]
    body=marker.group(1)
    headings=list(re.finditer(r"^### `(?P<item>SPEC-[^`]+)`[^\n]*$",body,re.M))
    if not headings: return body.strip(),[]
    header=body[:headings[0].start()].strip()
    items=[]
    for index,heading in enumerate(headings):
        end=headings[index+1].start() if index+1<len(headings) else len(body)
        block=body[heading.start():end].strip()
        block=re.sub(r"(?:\r?\n)*---\s*$","",block).strip()
        function=re.search(r"^- Function ID:\s*`?([^`\n]+)`?\s*$",block,re.M)
        if function:
            items.append((heading.group("item"),function.group(1).strip(),block))
    return header,items


def _old_blocks(path:Path)->dict[str,dict[str,Any]]:
    if not path.exists(): return {}
    text=path.read_text(encoding="utf-8")
    result={}
    pattern=re.compile(r"^### `(?P<item>SPEC-[^`]+)`[^\n]*\n(?P<body>.*?)(?=^### `SPEC-|\Z)",re.M|re.S)
    for match in pattern.finditer(text):
        body=match.group("body")
        fid=re.search(r"(?:Function ID|CFG Functions):\s*`?([^`\n]+)`?",body)
        if not fid: continue
        values={}
        for name in SEMANTIC_FIELDS:
            m=re.search(rf"<!-- SEMANTIC:{name}:BEGIN -->(.*?)<!-- SEMANTIC:{name}:END -->",body,re.S)
            values[name]=m.group(1).strip() if m else ""
        status=re.search(r"^- Status:\s*(draft|reviewed|locked)\s*$",body,re.M)
        linkage=[line for line in body.splitlines() if line.startswith("- Linkage:")]
        result[match.group("item")]={"function_id":fid.group(1).strip(),"semantics":values,"status":status.group(1) if status else "draft","linkage":linkage}
    return result


def _placeholder(value:str)->str:
    return value if value and "Требуется заполнить" not in value else "Требуется заполнить семантически в пакете соответствующего модуля."


def generate(cfg:dict[str,Any],sfr:dict[str,Any],tables:dict[str,Any],disasm:list[dict[str,Any]],out:Path,split_config:dict[str,Any]|None=None,function_ids:set[str]|None=None,source_flow_partition:dict[str,Any]|None=None)->int:
    old=_old_blocks(out)
    instruction_owners=cfg.get("instruction_owner",{})
    def belongs_to_function(address:int,function_id:str)->bool:
        return function_id in instruction_owners.get(f"0x{address:04X}",[])

    calls_by_fn:dict[str,list[tuple[int,str]]]={}
    for row in disasm:
        if row.get("flow")!="call": continue
        for fid in instruction_owners.get(f"0x{row['address']:04X}",[]):
            targets=", ".join(f"0x{target:04X}" for target in row.get("targets",[])) or "indirect"
            calls_by_fn.setdefault(fid,[]).append((row["address"],targets))

    sfr_by_fn:dict[str,list[tuple[int,str]]]={}
    bit_by_fn:dict[str,set[tuple[int,str]]]={}
    for item in sfr.get("sfr",[]):
        names=item.get("names") or [f"SFR_0x{item['address']:02X}"]
        text=f"{'/'.join(names)}@0x{item['address']:02X}"
        for fid in set(item.get("reads",[]))|set(item.get("writes",[])):
            for address in item.get("instructions",[]):
                if belongs_to_function(address,fid): sfr_by_fn.setdefault(fid,[]).append((address,text))
    for item in sfr.get("sfr_bits",[]):
        names=item.get("names") or [f"bit{item['bit_index']}"]
        text=f"{'/'.join(names)}@0x{item['bit_address']:02X}"
        for fid in set(item.get("reads",[]))|set(item.get("writes",[])):
            for address in item.get("instructions",[]):
                if belongs_to_function(address,fid): bit_by_fn.setdefault(fid,set()).add((address,text))
    vars_by_fn:dict[str,list[tuple[int,str]]]={}
    for item in sfr.get("internal_direct_ram",[]):
        var=f"MOD00_VAR{item['address']:02X}@IDATA:0x{item['address']:02X}"
        owners=set(item.get("reads",[]))|set(item.get("writes",[]))
        for bit in item.get("bits",{}).values(): owners.update(bit.get("reads",[])); owners.update(bit.get("writes",[]))
        for fid in owners:
            for address in item.get("instructions",[]):
                if belongs_to_function(address,fid): vars_by_fn.setdefault(fid,[]).append((address,var))
    tables_by_fn:dict[str,list[tuple[set[int],str]]]={}
    for item in tables.get("table_candidates",[]):
        size=item["size_bytes_candidate"]
        size_label=size if size is not None else "unknown"
        label=f"{item['id']}@{item['address']} size?={size_label}"
        addresses={int(address,16) for address in item.get("references",[]) if isinstance(address,str) and address.startswith("0x")}
        for fid in item.get("function_ids",[]):
            owned={address for address in addresses if belongs_to_function(address,fid)}
            if owned: tables_by_fn.setdefault(fid,[]).append((owned,label))

    resource_instruction_addresses = {
        address
        for collection in (sfr.get("sfr", []), sfr.get("sfr_bits", []), sfr.get("internal_direct_ram", []))
        for item in collection
        for address in item.get("instructions", [])
    }
    resource_instruction_addresses.update(
        int(address, 16)
        for item in tables.get("table_candidates", [])
        for address in item.get("references", [])
        if isinstance(address, str) and address.startswith("0x")
    )

    functions=cfg.get("functions",[])
    blocks=[]
    for fn in functions:
        fid=fn["id"]
        if function_ids and fid not in function_ids: continue
        item_id=f"SPEC-auto-{fn['entry'][2:]}"
        scopes=(split_config or {}).get("functions",{}).get(fid)
        if not scopes:
            scopes=[{"item_id":item_id,"title":f"функция по адресу {fn['entry']}","tier":fn.get("tier","A")}]
        for scope in scopes:
            scoped_id=scope["item_id"]
            prior=old.get(scoped_id,{})
            sem=prior.get("semantics",{})
            ranges,points=resolve_scope(scope,source_flow_partition)
            flow_instruction_points:set[int]=set()
            if scope.get("source_flow_region") and source_flow_partition:
                region_id=scope["source_flow_region"]
                regions=[row for row in source_flow_partition.get("regions",[]) if row.get("id")==region_id]
                if len(regions)!=1:
                    raise ValueError(f"source-flow region не найден или повторяется: {region_id}")
                flow_instruction_points={int(address,16) for address in regions[0].get("instruction_pcs",[])}
            resource_points={int(address,16) for address in scope.get("resource_access_pcs",[])}
            resource_points.update(flow_instruction_points & resource_instruction_addresses)
            scoped_points=points | flow_instruction_points | resource_points
            in_scope=lambda address: not (ranges or scoped_points) or scope_contains(address,ranges,scoped_points)
            scope_lines=render_scope_lines(ranges,points)
            branches=[]
            for block in fn.get("blocks",[]):
                if not block.get("successors") or not in_scope(int(block["instructions"][-1],16)): continue
                for edge in block.get("successors",[]):
                    if edge["kind"]=="branch": branches.append(f"{block['id']} -> {edge['to']}")
            if scope_lines and not branches: raise ValueError(f"scope {scoped_id} contains no CFG branch edges")
            branch_text="; ".join(sorted(set(branches))) or "Нет прямой условной дуги в статически восстановленном графе; косвенный поток отдельно не разрешён."
            sfr_names={name for address,name in sfr_by_fn.get(fid,[]) if in_scope(address)}
            bit_names={name for address,name in bit_by_fn.get(fid,set()) if in_scope(address)}
            var_names={name for address,name in vars_by_fn.get(fid,[]) if in_scope(address)}
            table_names={name for addresses,name in tables_by_fn.get(fid,[]) if not addresses or any(in_scope(address) or address in resource_points for address in addresses)}
            call_names={f"0x{address:04X}→{target}" for address,target in calls_by_fn.get(fid,[]) if in_scope(address)}
            lines=[f"### `{scoped_id}` — {scope.get('title',fn['entry'])}","",f"- Function ID: `{fid}`",f"- Entry: `{fn['entry']}`",f"- Tier: {scope.get('tier',fn.get('tier','A'))}",f"- Status: {prior.get('status','draft')}"]
            lines.extend(prior.get("linkage",[]))
            lines.extend(scope_lines)
            if resource_points:
                ordered_resource_points=sorted(resource_points)
                lines.extend(
                    "- CFG resource access PCs: " + ", ".join(f"0x{address:04X}" for address in ordered_resource_points[index:index+20])
                    for index in range(0,len(ordered_resource_points),20)
                )
            lines.extend([f"- SFR/биты: {', '.join(sorted(sfr_names|bit_names)) or '—'}",f"- Переменные: {', '.join(sorted(var_names)) or '—'}",f"- Таблицы: {', '.join(sorted(table_names)) or '—'}",f"- Вызовы: {', '.join(sorted(call_names)) or '—'}",f"- Ветви CFG области: {branch_text}","", "#### Контракт",f"<!-- SEMANTIC:contract:BEGIN -->{_placeholder(sem.get('contract',''))}<!-- SEMANTIC:contract:END -->","", "#### Алгоритм",f"<!-- SEMANTIC:algorithm:BEGIN -->{_placeholder(sem.get('algorithm',''))}<!-- SEMANTIC:algorithm:END -->","", "#### Условия вызова",f"<!-- SEMANTIC:conditions:BEGIN -->{_placeholder(sem.get('conditions',''))}<!-- SEMANTIC:conditions:END -->","", "#### Примечания",f"<!-- SEMANTIC:notes:BEGIN -->{_placeholder(sem.get('notes',''))}<!-- SEMANTIC:notes:END -->","", "#### Векторы",f"<!-- SEMANTIC:vectors:BEGIN -->{_placeholder(sem.get('vectors',''))}<!-- SEMANTIC:vectors:END -->"])
            blocks.append("\n".join(lines))

    current=out.read_text(encoding="utf-8") if out.exists() else "# Автоматические каркасы функций — ожидает распределения по модулям\n\n"
    header,existing_items=_generated_items(out)
    if function_ids:
        replaced_ids={scope["item_id"] for fn in functions if fn["id"] in function_ids
                      for scope in ((split_config or {}).get("functions",{}).get(fn["id"]) or [{"item_id":f"SPEC-auto-{fn['entry'][2:]}"}])}
        preserved=[block for item_id,fid,block in existing_items if fid not in function_ids and item_id not in replaced_ids]
        blocks.extend(preserved)
    blocks.sort(key=lambda block: re.search(r"^### `(?P<item>SPEC-[^`]+)`",block,re.M).group("item"))
    header=header or "> Автоматические каркасы из reset/vector CFG. Крупные функции при наличии конфигурации разделяются на адресные sub-spec-item; список branch-блоков и аппаратных ресурсов вычисляется по машинным индексам."
    generated=f"{BEGIN}\n\n{header}\n\n"+"\n\n---\n\n".join(blocks)+f"\n\n{END}"
    marker=re.compile(re.escape(BEGIN)+r".*?"+re.escape(END),re.S)
    result=marker.sub(generated,current) if marker.search(current) else current.rstrip()+"\n\n"+generated+"\n"
    atomic_write(out,result)
    return len(blocks)


def main()->int:
    work=Path(__file__).resolve().parents[2]
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cfg",type=Path,default=GENERATED/"cfg.json")
    parser.add_argument("--sfr",type=Path,default=GENERATED/"sfr_map.json")
    parser.add_argument("--tables",type=Path,default=GENERATED/"tables.json")
    parser.add_argument("--disasm",type=Path,default=GENERATED/"disasm.lst")
    parser.add_argument("--out",type=Path,default=GENERATED/"function-skeletons.generated.md")
    parser.add_argument("--split-config",type=Path,help="JSON-карта sub-spec-item по адресным диапазонам CFG")
    parser.add_argument("--function-id",action="append",help="Ограничить генерацию одной или несколькими CFG-функциями")
    args=parser.parse_args()
    split_config=read_json(args.split_config) if args.split_config else None
    source_flow_partition=None
    if split_config and split_config.get("source_flow_partition"):
        source_path=(args.split_config.parent/split_config["source_flow_partition"]).resolve()
        source_flow_partition=read_json(source_path)
    count=generate(read_json(args.cfg),read_json(args.sfr),read_json(args.tables),read_disasm(args.disasm),args.out,split_config,set(args.function_id or []),source_flow_partition)
    print(f"OK: {count} function skeletons -> {args.out}")
    return 0


if __name__=="__main__":
    try: raise SystemExit(main())
    except (OSError,ValueError,KeyError) as exc:
        print(f"ERROR: {exc}",file=sys.stderr); raise SystemExit(2)
