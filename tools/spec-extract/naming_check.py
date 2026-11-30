#!/usr/bin/env python3
"""Ищет лексические совпадения и дубликаты известных форм таблиц."""

from __future__ import annotations

import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

from _common import GENERATED, read_json, write_json


IDENT=re.compile(r"\b[A-Za-z_][A-Za-z0-9_]*\b")
LABEL=re.compile(r"^\s*([A-Za-z_][A-Za-z0-9_]*)\s*:",re.M)
ADDRESS_ALIAS=re.compile(
    r"^(?:MOD\d+_(?:FN|VAR|TBL)|BB|AUTO_CODE|CODE|code|RAM|ROM_AT)_?[0-9A-F]+$",
    re.I,
)
M86A_IDENTIFIER=re.compile(r"\b[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+\b")


def _reference_names(source_root:Path,chm_text:Path|None)->set[str]:
    names=set()
    if source_root.exists():
        for path in source_root.rglob("*"):
            if not path.is_file() or path.suffix.lower() not in {".asm",".a51",".inc",".txt",".h"}:continue
            try:text=path.read_text(encoding="cp1251",errors="replace")
            except OSError:continue
            names.update(LABEL.findall(text))
            names.update(re.findall(r"\bRAM_[A-Z0-9_]+\b",text))
            names.update(re.findall(r"\b[A-Z][A-Z0-9]{2,}_[A-Z0-9_]+\b",text))
    return {x for x in names if len(x)>=3}


def _m86a_identifiers(chm_text:Path|None)->set[str]:
    if not chm_text or not chm_text.is_file():
        return set()
    text=chm_text.read_text(encoding="utf-8",errors="replace")
    # CHM prose is not a symbol table: only compare code-shaped names, not
    # every ordinary word in the manual.
    return set(M86A_IDENTIFIER.findall(text))


def _spec_identifiers(spec_root:Path)->dict[str,set[str]]:
    result={}
    for path in spec_root.glob("*/SPEC.md"):
        text=path.read_text(encoding="utf-8")
        # Inspect identifier-shaped tokens only; prose matches are too noisy.
        ids=set(IDENT.findall(text))
        ids={x for x in ids if "_" in x or (x.isupper() and len(x)>2)}
        result[str(path)]=ids
    return result


def _token_runs(name:str)->set[tuple[str,...]]:
    # Split identifiers on underscores/case boundaries and compare ordered runs.
    parts=[]
    for token in re.split(r"_+",name):
        parts.extend(re.findall(r"[A-Z]+(?=[A-Z][a-z]|\b)|[A-Z]?[a-z]+|[A-Z]+|\d+",token))
    normalized=[x.casefold() for x in parts if x]
    return {tuple(normalized[i:i+3]) for i in range(max(0,len(normalized)-2))}


def _cross_spec_duplicates(spec_names:dict[str,set[str]])->list[dict[str,Any]]:
    owners:dict[str,list[str]]=defaultdict(list)
    for path,names in spec_names.items():
        for name in names:
            if name.startswith("MOD"):
                owners[name].append(path)
    return [
        {"identifier":name,"spec_files":sorted(paths)}
        for name,paths in sorted(owners.items()) if len(paths)>1
    ]


def _dimension_overlap(shared:list[tuple[str,...]])->bool:
    return any(
        len(run)==3 and run[0].isdigit() and run[1]=="x" and run[2].isdigit()
        for run in shared
    )


def analyze(spec_root:Path,source_root:Path,chm_text:Path|None,tables:dict[str,Any])->dict[str,Any]:
    refs=_reference_names(source_root,None)
    m86a_refs=_m86a_identifiers(chm_text)
    ref_runs={name:_token_runs(name) for name in refs}
    collisions=[]
    suppressed_address_overlaps=0
    suppressed_dimension_overlaps=0
    spec_names=_spec_identifiers(spec_root)
    for path,names in spec_names.items():
        for name in sorted(names):
            if name in refs:
                collisions.append({"spec_file":path,"spec_identifier":name,"reference_identifier":name,"reference_source":"j7esa","kind":"exact-identifier"})
            if name in m86a_refs:
                collisions.append({"spec_file":path,"spec_identifier":name,"reference_identifier":name,"reference_source":"m86a-chm","kind":"exact-m86a-identifier"})
            if name in refs or name in m86a_refs:
                continue
            runs=_token_runs(name)
            if not runs:continue
            for ref_name,known_runs in ref_runs.items():
                shared=sorted(runs & known_runs)
                if not shared:
                    continue
                # Адресные суффиксы часто дают случайное совпадение трёх
                # шестнадцатеричных токенов и не являются именами алгоритмов.
                if ADDRESS_ALIAS.fullmatch(name) or ADDRESS_ALIAS.fullmatch(ref_name):
                    suppressed_address_overlaps+=1
                    continue
                if _dimension_overlap(shared):
                    suppressed_dimension_overlaps+=1
                    continue
                collisions.append({"spec_file":path,"spec_identifier":name,"reference_identifier":ref_name,"kind":"three-token-run","shared_tokens":[list(x) for x in shared]})
    structures=defaultdict(list)
    for item in tables.get("table_candidates",[]):
        shape=item.get("shape_hypothesis")
        size=item.get("size_bytes_candidate")
        if shape not in (None,"unknown") and size is not None:
            structures[(shape,size,item.get("element_type"))].append(item["id"])
    duplicates=[{"signature":{"shape":key[0],"size_bytes":key[1],"element_type":key[2]},"tables":value} for key,value in structures.items() if len(value)>1]
    exact=[item for item in collisions if item["kind"]=="exact-identifier"]
    address_aliases=[item for item in exact if ADDRESS_ALIAS.fullmatch(item["spec_identifier"])]
    m86a_exact=[item for item in collisions if item["kind"]=="exact-m86a-identifier"]
    cross_spec_duplicates=_cross_spec_duplicates(spec_names)
    return {
        "schema":"openj7-naming-audit/v2",
        "reference_identifier_count":len(refs|m86a_refs),
        "reference_identifier_counts":{"j7esa":len(refs),"m86a_code_shaped":len(m86a_refs)},
        "spec_files":len(spec_names),
        "collisions":collisions,
        "collision_count":len(collisions),
        "collision_categories":{
            "exact_reference_identifier":len(exact),
            "exact_address_alias":len(address_aliases),
            "three_token_non_address_overlap":sum(item["kind"]=="three-token-run" for item in collisions),
            "cross_spec_reused_internal_identifiers":len(cross_spec_duplicates),
            "exact_m86a_reference_identifier":len(m86a_exact),
            "m86a_reference_scan":"complete-code-shaped-identifiers" if chm_text and chm_text.is_file() else "not-provided",
        },
        "suppressed_overlap_counts":{
            "address_suffix_coincidences":suppressed_address_overlaps,
            "shared_numeric_dimensions":suppressed_dimension_overlaps,
        },
        "cross_spec_duplicates":cross_spec_duplicates,
        "identical_known_table_shapes":duplicates,
        "table_shape_review":"No identical known shapes can be asserted when dimensions/element types remain unknown.",
        "sources":{"source_root":str(source_root),"chm_text":str(chm_text) if chm_text else None},
        "limitations":[
            "This is a lexical alert tool, not a legal determination or proof of copying.",
            "CHM content is checked only when a separately extracted UTF-8 text file is supplied.",
            "Three-token overlap is suppressed when either identifier is an address alias; exact-name matches remain actionable.",
            "M86A CHM comparison uses code-shaped uppercase underscore identifiers only; ordinary prose words are excluded.",
            "Prose token overlap is intentionally excluded; the check focuses on identifiers and table metadata.",
        ],
    }


def main()->int:
    work=Path(__file__).resolve().parents[2]
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec-root",type=Path,default=work/"docs"/"spec")
    parser.add_argument("--source-root",type=Path,default=work.parent/"j7esa-v0.4.9-git"/"source")
    parser.add_argument("--chm-text",type=Path)
    parser.add_argument("--tables",type=Path,default=GENERATED/"tables.json")
    parser.add_argument("--naming-map",type=Path,default=work/"docs"/"spec"/"naming-map.yaml")
    parser.add_argument("--out",type=Path,default=GENERATED/"naming-audit.json")
    args=parser.parse_args()
    result=analyze(args.spec_root,args.source_root,args.chm_text,read_json(args.tables) if args.tables.exists() else {"table_candidates":[]})
    result["naming_map_path"]=str(args.naming_map)
    write_json(args.out,result)
    print(f"OK: {result['reference_identifier_count']} ref identifiers; {result['collision_count']} lexical alerts -> {args.out}")
    return 0


if __name__=="__main__":
    try:raise SystemExit(main())
    except (OSError,ValueError,KeyError) as exc:
        print(f"ERROR: {exc}",file=sys.stderr);raise SystemExit(2)
