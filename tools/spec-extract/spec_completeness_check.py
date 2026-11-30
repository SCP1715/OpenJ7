#!/usr/bin/env python3
"""Проверяет Tier-aware связность CFG, SPEC items и измеренных векторов."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

from _common import GENERATED, read_json
from semantic_markers import extract_semantic_block
from vector_snapshots import check_spec_snapshots


FRONTMATTER_FIELDS = {
    "id", "module", "tier", "status", "address_bin", "address_listing",
    "source_file", "reference_name", "openj7_name", "parent", "depends_on",
    "sfrs", "vars", "tables",
}

ASM_TRANSLITERATION = re.compile(
    r"\b(?:MOVX?|MOVC|CLR|CPL|SETB|INC|DEC|PUSH|POP|NOP|ADD|ADDC|"
    r"JNZ|JZ|JNB|JB|JBC|DJNZ|SJMP|AJMP|LJMP|ACALL|LCALL|CJNE|SUBB|"
    r"XRL|ANL|ORL|RLC|RRC|RL|RR|SWAP|MUL|DIV|XCHD?|DA|RETI?)\b|"
    r"@DPTR|#\s*0x",
    re.I,
)


def check_algorithm_language(item_id: str, algorithm: str) -> list[str]:
    """Reject instruction-level transcription in normative algorithms."""
    match = ASM_TRANSLITERATION.search(algorithm)
    return [f"ASM-transliteration detected in {item_id}: {match.group(0)}"] if match else []

# Scope фиксирован отдельно от категорий roster: изменение эвристики P1–P4
# не должно незаметно уменьшить множество функций, которое проверяет guard.
RESET_FUNCTION_IDS = (
    "MOD00_FN000B", "MOD00_FN0013", "MOD00_FN002B", "MOD00_FN0043",
    "MOD00_FN004B", "MOD00_FN0053", "MOD00_FN005B", "MOD00_FN0063",
    "MOD00_FN0083", "MOD00_FN009B", "MOD00_FN00AB", "MOD00_FN00D3",
    "MOD00_FN00DB", "MOD00_FN0105", "MOD00_FN061D", "MOD00_FN08F1",
    "MOD00_FN4A6C", "MOD00_FNAE94", "MOD00_FNB1CF", "MOD00_FNB9A7",
    "MOD00_FNCB05", "MOD00_FNDF24", "MOD00_FNAF3F", "MOD00_FNAF4D",
    "MOD00_FNAF69", "MOD00_FNAF82", "MOD00_FNAF91", "MOD00_FNAFAC",
    "MOD00_FNAFCD", "MOD00_FNA5B6", "MOD00_FNAAC9", "MOD00_FNA817",
    "MOD00_FNE5B9", "MOD00_FNB516", "MOD00_FN4882", "MOD00_FNB63A",
    "MOD00_FNAD09",
)


def check_reset_roster(
    cfg: dict[str, Any], roster: dict[str, Any]
) -> list[str]:
    """Require every in-scope reset CFG function to have a roster entry.

    Categories and statuses are deliberately not validated here: the roster is
    incremental and those labels may be corrected while contracts are reviewed.
    """
    cfg_ids = {
        str(function.get("id"))
        for function in cfg.get("functions", [])
        if function.get("id")
    }
    roster_ids = set(roster) if isinstance(roster, dict) else set()
    errors = []
    for function_id in RESET_FUNCTION_IDS:
        if function_id not in cfg_ids:
            errors.append(
                f"Reset roster scope function {function_id} is absent from cfg.json"
            )
        if function_id not in roster_ids:
            errors.append(
                f"CFG-функция {function_id} из reset отсутствует в roster"
            )
    return errors


def item_frontmatter(text: str, heading_start: int) -> dict[str, str]:
    """Read item-level YAML bounded by `---` immediately before its heading."""
    lines = text[:heading_start].splitlines()
    while lines and not lines[-1].strip():
        lines.pop()
    if not lines or lines[-1].strip() != "---":
        return {}
    closing = len(lines) - 1
    opening = next(
        (index for index in range(closing - 1, -1, -1) if lines[index].strip() == "---"),
        None,
    )
    if opening is None:
        return {}
    values: dict[str, str] = {}
    for line in lines[opening + 1 : closing]:
        key_value = re.fullmatch(r"([a-z0-9_]+):\s*(.*?)\s*", line)
        if key_value:
            key, value = key_value.groups()
            if key in values:
                return {}
            values[key] = value
    return values


def vector_execution_profile(vector: dict[str, Any]) -> str:
    """Separate natural reset paths, reset-rooted seeded paths and entry probes."""
    stimulus = vector.get("stimulus", {})
    preconditions = vector.get("preconditions", {})
    if stimulus.get("instruction_pc") or preconditions.get("start_pc"):
        return "entry_seeded"
    state_writes = preconditions.get("debugger_state_writes")
    if isinstance(state_writes, dict):
        has_state_writes = any(bool(value) for value in state_writes.values())
    else:
        has_state_writes = bool(state_writes)
    explicit_writes = any(
        str(stimulus.get(key, "")).strip().lower() not in {"", "none", "no", "false"}
        for key in ("debugger_pc_seed", "debugger_data_writes")
    )
    seeded_actions = bool(re.search(
        r"debugger[- ]seed(?:ed)?|debugger writes|debugger sets",
        " ".join([
            str(preconditions.get("external_stimulus", "")),
            str(stimulus.get("actions", "")),
            str(stimulus.get("debugger_data_writes", "")),
        ]),
        re.I,
    ))
    seeded = has_state_writes or explicit_writes or seeded_actions
    if preconditions.get("start") == "reset":
        return "reset_started_seeded" if seeded else "reset_started"
    if seeded:
        return "entry_seeded"
    return "unclassified"


def vector_function_ids(vector: dict[str, Any]) -> list[str]:
    """Return each function linked by either supported vector field once."""
    function_id = vector.get("function_id")
    function_ids = [function_id] if function_id else []
    function_ids.extend(vector.get("function_ids", []))
    return list(dict.fromkeys(str(value) for value in function_ids if value))


def parse_cfg_branch_scope(body: str) -> dict[str, Any]:
    """Parse explicit source-address ranges/lists declared by a SPEC item."""
    ranges: list[tuple[int, int]] = []
    sources: set[int] = set()
    invalid: list[str] = []
    declarations = re.findall(r"^-\s*CFG branch scope:\s*(.*?)\s*$", body, re.M | re.I)
    for declaration in declarations:
        range_matches = re.findall(
            r"0x([0-9A-Fa-f]+)\s*\.\.\s*0x([0-9A-Fa-f]+)", declaration
        )
        if range_matches:
            for start_text, end_text in range_matches:
                start, end = int(start_text, 16), int(end_text, 16)
                if end <= start:
                    invalid.append(declaration)
                else:
                    ranges.append((start, end))
            continue
        addresses = re.findall(r"0x([0-9A-Fa-f]+)", declaration)
        if addresses:
            sources.update(int(address, 16) for address in addresses)
        else:
            invalid.append(declaration)
    return {
        "declared": bool(declarations),
        "ranges": ranges,
        "sources": sources,
        "invalid": invalid,
    }


def scoped_branch_edges(fn: dict[str, Any], scope: dict[str, Any]) -> set[tuple[str, str]]:
    selected: set[tuple[str, str]] = set()
    for block in fn.get("blocks", []):
        try:
            branch_pc = int((block.get("instructions") or [block["start"]])[-1], 16)
        except (KeyError, TypeError, ValueError):
            continue
        in_scope = branch_pc in scope["sources"] or any(
            range_start <= branch_pc < range_end
            for range_start, range_end in scope["ranges"]
        )
        if not in_scope:
            continue
        selected.update(
            (block["id"], edge["to"])
            for edge in block.get("successors", [])
            if edge.get("kind") == "branch"
        )
    return selected


def scoped_conditional_successors(fn: dict[str, Any], scope: dict[str, Any]) -> set[tuple[str, str]]:
    """Select both explicit and fall-through successors of scoped decisions."""
    selected: set[tuple[str, str]] = set()
    for block in fn.get("blocks", []):
        successors = block.get("successors", [])
        if not any(edge.get("kind") == "branch" for edge in successors):
            continue
        try:
            branch_pc = int((block.get("instructions") or [block["start"]])[-1], 16)
        except (KeyError, TypeError, ValueError):
            continue
        in_scope = branch_pc in scope["sources"] or any(
            range_start <= branch_pc < range_end
            for range_start, range_end in scope["ranges"]
        )
        if in_scope:
            selected.update(
                (block["id"], edge["to"])
                for edge in successors
                if edge.get("kind") in {"branch", "fallthrough"}
            )
    return selected


def unscoped_branch_sites(
    fn: dict[str, Any], scopes: list[dict[str, Any]], vectors: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    """List branch PCs outside formal scopes and link only matching evidence."""
    result: list[dict[str, Any]] = []
    for block in fn.get("blocks", []):
        if not any(edge.get("kind") == "branch" for edge in block.get("successors", [])):
            continue
        try:
            branch_pc = int((block.get("instructions") or [block["start"]])[-1], 16)
        except (KeyError, TypeError, ValueError):
            continue
        in_scope = any(
            branch_pc in scope["sources"]
            or any(start <= branch_pc < end for start, end in scope["ranges"])
            for scope in scopes
        )
        if in_scope:
            continue
        matching_vectors = []
        candidate_items: set[str] = set()
        for vector in vectors:
            stimulus_pc = vector.get("stimulus", {}).get("instruction_pc")
            try:
                matches_pc = int(stimulus_pc, 16) == branch_pc
            except (TypeError, ValueError):
                matches_pc = False
            if not matches_pc:
                continue
            matching_vectors.append(vector)
            if vector.get("spec_item"):
                candidate_items.add(vector["spec_item"])
            candidate_items.update(vector.get("spec_items", []))
        outcomes = sorted({
            vector.get("stimulus", {}).get("selected_outcome")
            for vector in matching_vectors
            if vector.get("stimulus", {}).get("selected_outcome")
        })
        result.append({
            "block_id": block.get("id", ""),
            "branch_pc": f"0x{branch_pc:04X}",
            "candidate_spec_items": sorted(candidate_items),
            "matching_vector_count": len(matching_vectors),
            "measured_matching_vector_count": sum(
                vector.get("oracle_status") == "measured"
                and vector.get("branch_validation", {}).get("matches") is True
                for vector in matching_vectors
            ),
            "observed_outcomes": outcomes,
        })
    return result


def algorithm_step_blocks(algorithm: str) -> list[str]:
    """Return numbered algorithm steps together with wrapped continuation lines."""
    blocks: list[str] = []
    for line in algorithm.splitlines():
        if re.match(r"^\s*\d+\.\s+", line):
            blocks.append(line)
        elif blocks:
            blocks[-1] += "\n" + line
    return blocks


def named_branch_is_explicit(block: str, branch_id: str) -> bool:
    """Require a named condition and explicit taken/fall-through targets."""
    tagged = block[block.find(f"BR-{branch_id}") :]
    if_count = len(re.findall(r"\bесли\b", tagged, re.I))
    when_count = len(re.findall(r"\bпри\b", tagged, re.I))
    step_target_count = len(re.findall(r"шаг(?:у|а)?\s+\d+", tagged, re.I))
    if step_target_count >= 2 and (
        if_count >= 2
        or (if_count >= 1 and re.search(r"\bиначе\b", tagged, re.I))
        or when_count >= 2
    ):
        return True
    if not re.search(r"(?:условие|если|при\s+(?:true|false))", tagged, re.I):
        return False
    taken = re.search(
        r"\btaken\b\s*(?:→|—|-)\s*(.+?)(?=\bfallthrough\b)",
        tagged,
        re.I | re.S,
    )
    fallthrough = re.search(
        r"\bfallthrough\b\s*(?:→|—|-)\s*(.+?)(?:[.;]|$)",
        tagged,
        re.I | re.S,
    )
    target = re.compile(r"(?:шаг(?:у|а)?\s+\d+|0x[0-9a-f]+|\breturn\b|\bвозврат\b)", re.I)
    return bool(taken and fallthrough and target.search(taken.group(1)) and target.search(fallthrough.group(1)))


def inspect(
    cfg: dict[str, Any],
    tables: dict[str, Any],
    spec_root: Path,
    tier_assignment: dict[str, Any] | None = None,
    reset_roster: dict[str, Any] | None = None,
    g2_scope: dict[str, Any] | None = None,
) -> dict[str, Any]:
    files=list(spec_root.glob("*/SPEC.md"))
    errors=[]
    errors.extend(check_spec_snapshots(spec_root))
    if reset_roster is not None:
        errors.extend(check_reset_roster(cfg, reset_roster))
    function_items:dict[str,tuple[str,str,str,str,int]]={}
    item_ids=set()
    vectors_by_fn:dict[str,list[dict[str,Any]]]={}
    vectors_by_id:dict[str,dict[str,Any]]={}
    vector_profile_counts={
        "reset_started":0,
        "reset_started_seeded":0,
        "entry_seeded":0,
        "unclassified":0,
    }
    module_item_records:dict[str,dict[str,Any]]={}
    for path in files:
        # Каркасы — это инвентарь функций, а не семантическое покрытие.
        if path.parent.name=="unassigned":
            continue
        text=path.read_text(encoding="utf-8")
        for vector_path in (path.parent/"vectors.json",):
            if vector_path.exists():
                try:
                    vector_document=json.loads(vector_path.read_text(encoding="utf-8-sig"))
                    vectors=vector_document.get(
                        "vectors", vector_document.get("reference_bin_vectors", [])
                    )
                    for vector in vectors:
                        vector_id = vector.get("id")
                        if vector_id:
                            vectors_by_id[vector_id] = vector
                            if vector.get("oracle_status") == "measured":
                                vector_profile_counts[vector_execution_profile(vector)] += 1
                        for fid in vector_function_ids(vector):
                            vectors_by_fn.setdefault(fid,[]).append(vector)
                except (ValueError,AttributeError): pass
        pattern=re.compile(r"^### `(?P<item>SPEC-[^`]+)`[^\n]*\n(?P<body>.*?)(?=^### `SPEC-|\Z)",re.M|re.S)
        for match in pattern.finditer(text):
            body=match.group("body")
            fid_match=re.search(r"Function ID:\s*`([^`]+)`",body)
            if not fid_match: continue
            fid=fid_match.group(1); item=match.group("item"); item_ids.add(item)
            tier_m=re.search(r"^- Tier:\s*([ABC])",body,re.M); status_m=re.search(r"^- Status:\s*(draft|reviewed|locked)",body,re.M)
            tier=tier_m.group(1) if tier_m else "A"; status=status_m.group(1) if status_m else "draft"
            semantics={}
            for field in ("contract","algorithm","conditions","notes","vectors"):
                semantic_text, marker_error = extract_semantic_block(body, field)
                if marker_error:
                    marker_message = f"{item}: {marker_error}"
                    if marker_message not in errors:
                        errors.append(marker_message)
                semantics[field] = semantic_text
            errors.extend(check_algorithm_language(item, semantics["algorithm"]))
            function_items[fid]=(item,tier,status,path.as_posix(),sum(1 for v in vectors_by_fn.get(fid,[]) if v.get("spec_item")==item or not v.get("spec_item")))
            function_items[fid+"#semantic"]=(semantics.get("contract",""),semantics.get("algorithm",""),semantics.get("conditions",""),"",0)
    cfg_functions={item["id"]:item for item in cfg.get("functions",[])}
    tier_by_function: dict[str, str] = {}
    tier_assignment_counts: dict[str, int] = {}
    if tier_assignment is not None:
        for row in tier_assignment.get("assignments", []):
            function_id = row.get("function_id")
            if not function_id or function_id in tier_by_function:
                errors.append("tier-assignment contains a missing or duplicate function ID")
                continue
            tier_by_function[function_id] = row.get("tier", "UNASSIGNED")
        verified_hash = tier_assignment.get("_verified_cfg_sha256")
        if verified_hash and tier_assignment.get("cfg_sha256") != verified_hash:
            errors.append("tier-assignment cfg_sha256 does not match cfg.json")
        if set(tier_by_function) != set(cfg_functions):
            errors.append(
                "tier-assignment function IDs differ from cfg.json: {} missing, {} extra".format(
                    len(set(cfg_functions) - set(tier_by_function)),
                    len(set(tier_by_function) - set(cfg_functions)),
                )
            )
        tier_assignment_counts = {
            tier: sum(1 for value in tier_by_function.values() if value == tier)
            for tier in ("A-core", "A-helper", "B", "C", "UNASSIGNED")
        }

    # Не считать автоматические скелеты из `unassigned` семантическим описанием.
    # Целевые модульные контракты явно связываются строкой `CFG Functions:`.
    module_item_count=0
    module_items_without_cfg_link=[]
    unknown_cfg_links=[]
    cfg_links:dict[str,set[str]]={}
    item_pattern=re.compile(r"^### `(?P<item>SPEC-[^`]+)`[^\n]*\n(?P<body>.*?)(?=^### `SPEC-|\Z)",re.M|re.S)
    for path in files:
        if path.parent.name=="unassigned":
            continue
        text=path.read_text(encoding="utf-8")
        for match in item_pattern.finditer(text):
            module_item_count+=1
            item_id=match.group("item")
            body=match.group("body")
            link_match=re.search(r"^-\s*(?:CFG Functions|Function ID):\s*(.*?)\s*$",body,re.M)
            linked_ids=re.findall(r"\bMOD\d+_FN[0-9A-F]+\b",link_match.group(1),re.I) if link_match else []
            valid_ids=[]
            for linked_id in linked_ids:
                if linked_id in cfg_functions:
                    valid_ids.append(linked_id)
                    cfg_links.setdefault(linked_id,set()).add(item_id)
                else:
                    unknown_cfg_links.append({"item":item_id,"function_id":linked_id,"file":path.as_posix()})
            if not valid_ids:
                module_items_without_cfg_link.append({"item":item_id,"file":path.as_posix()})
            tier_m=re.search(r"^- Tier:\s*(A-core|A-helper|[ABC])\s*$",body,re.M|re.I)
            status_m=re.search(r"^- Status:\s*(draft|reviewed|locked)",body,re.M)
            complexity_line=re.search(r"^- Complexity:\s*(.*?)\s*$",body,re.M|re.I)
            complexity_m=re.fullmatch(r"(trivial|medium|complex)",complexity_line.group(1),re.I) if complexity_line else None
            semantics={}
            for field in ("contract","algorithm","conditions","notes","vectors"):
                semantic_text, marker_error = extract_semantic_block(body, field)
                if marker_error:
                    marker_message = f"{item_id}: {marker_error}"
                    if marker_message not in errors:
                        errors.append(marker_message)
                semantics[field] = semantic_text
            frontmatter=item_frontmatter(text, match.start())
            vector_ref_line=re.search(r"^-\s*Vectors ref:\s*(.*?)\s*$",body,re.M|re.I)
            vector_refs=re.findall(r"`([^`]+)`",vector_ref_line.group(1)) if vector_ref_line else []
            raw_tier = tier_m.group(1) if tier_m else "A"
            legacy_tier = {"A": "A-core", "B": "B", "C": "C"}.get(raw_tier.upper(), raw_tier)
            linked_tiers = {tier_by_function.get(function_id, "UNASSIGNED") for function_id in valid_ids} if tier_assignment is not None else set()
            effective_tier = next(iter(linked_tiers)) if len(linked_tiers) == 1 else ("MIXED" if linked_tiers else legacy_tier)
            if tier_assignment is not None and linked_tiers and legacy_tier != effective_tier:
                errors.append("{}/{}: SPEC Tier {} conflicts with tier-assignment {}".format(item_id, ",".join(valid_ids), legacy_tier, effective_tier))
            module_item_records[item_id]={
                "tier":effective_tier if tier_assignment is not None else legacy_tier,
                "raw_tier":raw_tier,
                "body":body,
                "status":status_m.group(1) if status_m else "draft",
                "complexity":complexity_m.group(1).lower() if complexity_m else None,
                "complexity_invalid":complexity_line is not None and complexity_m is None,
                "semantics":semantics,
                "branch_scope":parse_cfg_branch_scope(body),
                "frontmatter":frontmatter,
                "linked_ids":valid_ids,
                "vector_refs":vector_refs,
                "path":path.as_posix(),
            }

    unlinked_cfg_functions=sorted(set(cfg_functions)-set(cfg_links))
    for fid,item_set in cfg_links.items():
        linked_items=sorted(item_set)
        records=[(item_id,module_item_records[item_id]) for item_id in linked_items]
        for item_id,record in records:
            prefix=f"{fid}/{item_id}"
            tier = record["tier"]
            if tier == "UNASSIGNED":
                errors.append(f"{prefix}: function has no Tier assignment")
                continue
            if tier == "MIXED" or tier not in {"A-core", "A-helper", "B", "C"}:
                errors.append(f"{prefix}: invalid or mixed Tier assignment {tier}")
                continue
            required_status={"A-core":"locked","A-helper":"reviewed","B":None,"C":"draft"}[tier]
            if required_status and record["status"]!=required_status:
                errors.append(f"{prefix}: Tier {tier} status is {record['status']}; expected {required_status}")
            if tier == "B" and record["status"] not in {"draft", "reviewed"}:
                errors.append(f"{prefix}: Tier B status must be draft or reviewed")
            bin_only_profile = bool(re.search(
                r"^-\s*Evidence profile:\s*BIN-only\s*$",
                record["body"],
                re.M | re.I,
            ))
            if bin_only_profile and tier != "A-core":
                errors.append(f"{prefix}: BIN-only evidence profile is restricted to A-core")
            sem=record["semantics"]
            if tier in {"A-core", "A-helper", "B", "C"} and (not sem["contract"] or "Требуется заполнить" in sem["contract"]):
                errors.append(f"{prefix}: empty contract")
            if tier in {"A-core", "A-helper"} and (not sem["algorithm"] or "Требуется заполнить" in sem["algorithm"]):
                errors.append(f"{prefix}: empty algorithm")
            if tier in {"A-core", "A-helper"} or (tier == "B" and record["status"] == "reviewed"):
                labels = ("BIN",) if bin_only_profile else ("Source", "Listing", "BIN")
                for label in labels:
                    if not re.search(r"^-\s*" + label + r" evidence:", record["body"], re.M | re.I):
                        errors.append(f"{prefix}: missing {label} evidence")
                if bin_only_profile:
                    source_note = re.search(
                        r"^-\s*Source evidence:\s*(.*?)\s*$", record["body"], re.M | re.I
                    )
                    listing_note = re.search(
                        r"^-\s*Listing evidence:\s*(.*?)\s*$", record["body"], re.M | re.I
                    )
                    if not source_note or "not available" not in source_note.group(1).lower():
                        errors.append(f"{prefix}: BIN-only profile must explicitly state source evidence is unavailable")
                    if not listing_note or "not used" not in listing_note.group(1).lower():
                        errors.append(f"{prefix}: BIN-only profile must explicitly state listing evidence is not used")
            metadata = record["frontmatter"]
            missing_metadata = sorted(FRONTMATTER_FIELDS - set(metadata))
            if missing_metadata:
                errors.append(f"{prefix}: incomplete YAML frontmatter ({', '.join(missing_metadata)})")
            else:
                if metadata["id"] != item_id:
                    errors.append(f"{prefix}: frontmatter id does not match spec-item ID")
                if metadata["module"] != Path(record["path"]).parent.name:
                    errors.append(f"{prefix}: frontmatter module does not match module directory")
                if metadata["tier"] != tier or metadata["status"] != record["status"]:
                    errors.append(f"{prefix}: frontmatter tier/status disagree with item fields")
                if not re.fullmatch(r"0x[0-9A-Fa-f]{4,8}", metadata["address_bin"]):
                    errors.append(f"{prefix}: invalid address_bin in frontmatter")
                if bin_only_profile:
                    if metadata["address_listing"].lower() != "null":
                        errors.append(f"{prefix}: BIN-only frontmatter must use null address_listing")
                    if metadata["source_file"].lower() != "null" or metadata["reference_name"].lower() != "null":
                        errors.append(f"{prefix}: BIN-only frontmatter must use null source_file/reference_name")
                else:
                    if not re.fullmatch(r"0x[0-9A-Fa-f]{4,8}", metadata["address_listing"]):
                        errors.append(f"{prefix}: invalid address_listing in frontmatter")
                    if not metadata["source_file"] or not metadata["reference_name"]:
                        errors.append(f"{prefix}: missing source_file or reference_name in frontmatter")
                if not re.fullmatch(r"MOD\d+_FN[0-9A-F]+", metadata["openj7_name"], re.I):
                    errors.append(f"{prefix}: invalid openj7_name in frontmatter")
                if metadata["parent"] != "null" and not re.fullmatch(r"SPEC-[A-Za-z0-9-]+", metadata["parent"]):
                    errors.append(f"{prefix}: invalid parent in frontmatter")
                for key in ("depends_on", "sfrs", "vars", "tables"):
                    if not re.fullmatch(r"\[[^\]]*\]", metadata[key]):
                        errors.append(f"{prefix}: {key} must be a YAML inline list")
                primary_function_id = re.search(
                    r"^\s*-\s*Function ID:\s*`([^`]+)`", record["body"], re.M
                )
                if primary_function_id:
                    if metadata["openj7_name"] != primary_function_id.group(1):
                        errors.append(f"{prefix}: openj7_name does not match Function ID")
                elif len(record["linked_ids"]) == 1 and metadata["openj7_name"] != record["linked_ids"][0]:
                    errors.append(f"{prefix}: openj7_name does not match Function ID")
                elif len(record["linked_ids"]) > 1 and metadata["openj7_name"] not in record["linked_ids"]:
                    errors.append(f"{prefix}: openj7_name is not among linked CFG functions")
                cfg_entry = cfg_functions.get(fid, {}).get("entry")
                if cfg_entry and metadata["address_bin"].upper() != str(cfg_entry).upper():
                    errors.append(f"{prefix}: address_bin does not match cfg.json entry")
                listing_line = re.search(r"^-\s*Listing evidence:.*?PC\s+`?(0x[0-9A-Fa-f]+)", record["body"], re.M)
                if listing_line and metadata["address_listing"].upper() != listing_line.group(1).upper():
                    errors.append(f"{prefix}: address_listing does not match listing evidence")
            algorithm = sem["algorithm"]
            complexity = record["complexity"]
            if record["complexity_invalid"]:
                errors.append(f"{prefix}: invalid Complexity classification")
            if complexity == "trivial":
                function = cfg_functions.get(fid, {})
                has_conditional = any(
                    edge.get("kind") == "branch"
                    for block in function.get("blocks", [])
                    for edge in block.get("successors", [])
                )
                has_calls = bool(function.get("calls") or function.get("tail_calls"))
                instruction_count = int(function.get("instruction_count", 0) or 0)
                if has_conditional or has_calls or instruction_count > 8:
                    errors.append(
                        f"{prefix}: trivial complexity requires a branchless, call-free function of at most 8 instructions"
                    )
            numbered_steps = algorithm_step_blocks(algorithm)
            if tier in {"A-core", "A-helper"}:
                if not numbered_steps:
                    errors.append(f"{prefix}: algorithm has no numbered steps")
                elif any("Побочные эффекты:" not in step for step in numbered_steps):
                    errors.append(f"{prefix}: every numbered step must state side effects")
                branch_ids = sorted(set(re.findall(r"\bBR-(\d{3})\b", algorithm)))
                for branch_id in branch_ids:
                    branch_steps = [
                        block for block in numbered_steps
                        if f"BR-{branch_id}" in block
                    ]
                    if not any(named_branch_is_explicit(block, branch_id) for block in branch_steps):
                        errors.append(f"{prefix}: BR-{branch_id} lacks condition and taken/fallthrough targets")
                if not branch_ids and scoped_conditional_successors(
                    cfg_functions.get(fid, {}), {"declared": False, "ranges": [], "sources": set(), "invalid": []}
                ):
                    # Для функции-помощника ветви могли быть уже формально
                    # описаны в теле без адресного scope; тогда BR-ID обязателен.
                    if any(edge.get("kind") == "branch" for block in cfg_functions.get(fid, {}).get("blocks", []) for edge in block.get("successors", [])):
                        errors.append(f"{prefix}: CFG branch exists but algorithm has no named BR-ID")
            summary = re.search(r"^#### user_summary\s*\n([^\n]+)", record["body"], re.M)
            if tier in {"A-core", "A-helper"} and (not summary or not summary.group(1).strip()):
                errors.append(f"{prefix}: missing user_summary")
            item_vectors={
                vector.get("id",json.dumps(vector,sort_keys=True))
                for vector in vectors_by_fn.get(fid,[])
                if item_id in set(vector.get("spec_items",[])) | ({vector["spec_item"]} if vector.get("spec_item") else set())
                and vector.get("oracle_status") == "measured"
            }
            minimum_vectors = (
                1
                if tier == "A-core" and complexity == "trivial"
                else {"A-core": 3, "A-helper": 1, "B": 1, "C": 0}[tier]
            )
            if len(item_vectors)<minimum_vectors:
                errors.append(f"{prefix}: Tier {tier} vectors {len(item_vectors)}/{minimum_vectors}")
            if tier in {"A-core", "A-helper", "B"} and not item_vectors:
                errors.append(f"{prefix}: no vectors")
            if tier in {"A-core", "A-helper"} and not record["vector_refs"]:
                errors.append(f"{prefix}: missing vectors-ref")
            for vector_id in record["vector_refs"]:
                vector = vectors_by_id.get(vector_id)
                if not vector or vector.get("oracle_status") != "measured":
                    errors.append(f"{prefix}: vectors-ref {vector_id} is missing or not measured")
                else:
                    vector_functions=set(vector.get("function_ids", []))
                    if vector.get("function_id"):
                        vector_functions.add(vector["function_id"])
                    vector_items=set(vector.get("spec_items", []))
                    if vector.get("spec_item"):
                        vector_items.add(vector["spec_item"])
                    if fid not in vector_functions or item_id not in vector_items:
                        errors.append(f"{prefix}: vectors-ref {vector_id} is linked to another item/function")
        tier=min((record["tier"] for _,record in records),key={"A-core":0,"A-helper":1,"B":2,"C":3,"UNASSIGNED":4,"MIXED":5}.get)
        status_rank={"draft":0,"reviewed":1,"locked":2}
        status=min((record["status"] for _,record in records if record["tier"]==tier),key=status_rank.get)
        source=records[0][1]["path"]
        semantics={
            field:"\n".join(record["semantics"][field] for _,record in records if record["semantics"][field])
            for field in ("contract","algorithm","conditions","notes","vectors")
        }
        vector_count=len({
            vector.get("id",json.dumps(vector,sort_keys=True))
            for vector in vectors_by_fn.get(fid,[])
            if set(linked_items) & (set(vector.get("spec_items",[])) | ({vector["spec_item"]} if vector.get("spec_item") else set()))
        })
        function_items[fid]=(", ".join(linked_items),tier,status,source,vector_count)
        function_items[fid+"#semantic"]=(semantics["contract"],semantics["algorithm"],semantics["conditions"],source,vector_count)
    missing=[fid for fid in cfg_functions if fid not in function_items]
    if unlinked_cfg_functions:
        errors.append(f"CFG functions without semantic module SPEC linkage: {len(unlinked_cfg_functions)}/{len(cfg_functions)}")
    if unknown_cfg_links:
        errors.append(f"module SPEC contains {len(unknown_cfg_links)} CFG function links absent from cfg.json")
    branch_scope_audit: dict[str, dict[str, int]] = {}
    conditional_successor_audit: dict[str, dict[str, int]] = {}
    for fid,fn in cfg_functions.items():
        if fid not in function_items: continue
        item,tier,status,source,count=function_items[fid]
        sem=function_items.get(fid+"#semantic",("","","","",0))
        contract,algorithm=sem[0],sem[1]
        if fid not in cfg_links:
            required_status={"A-core":"locked","A-helper":"reviewed","B":None,"C":"draft","UNASSIGNED":None,"MIXED":None}.get(tier)
            if required_status and status!=required_status: errors.append(f"{fid}: Tier {tier} status is {status}; expected {required_status}")
            if tier in {"A-core","A-helper","B","C"} and (not contract or "Требуется заполнить" in contract): errors.append(f"{fid}: empty contract")
            if tier in {"A-core","A-helper"} and (not algorithm or "Требуется заполнить" in algorithm): errors.append(f"{fid}: empty algorithm")
            minimum={"A-core":3,"A-helper":1,"B":1,"C":0}.get(tier,0)
            if count<minimum: errors.append(f"{fid}: Tier {tier} vectors {count}/{minimum}")
            if tier in {"A-core","A-helper","B"} and count<1: errors.append(f"{fid}: no vectors")
        if tier=="A-core":
            branch_edges={
                (b["id"],e["to"])
                for b in fn.get("blocks",[])
                for e in b.get("successors",[])
                if e["kind"]=="branch"
            }
            if branch_edges:
                records=[module_item_records[item_id] for item_id in cfg_links.get(fid,[])]
                declared_scopes=[record["branch_scope"] for record in records]
                if declared_scopes and all(scope["declared"] for scope in declared_scopes):
                    required_edges=set().union(*(scoped_branch_edges(fn,scope) for scope in declared_scopes))
                    for item_id in cfg_links[fid]:
                        scope=module_item_records[item_id]["branch_scope"]
                        if scope["invalid"]:
                            errors.append(f"{fid}/{item_id}: invalid CFG branch scope: {scope['invalid']}")
                        if scope["declared"] and not scoped_branch_edges(fn,scope):
                            errors.append(f"{fid}/{item_id}: CFG branch scope matches no branch edges")
                    unscoped_edges=branch_edges-required_edges
                    if unscoped_edges:
                        errors.append(
                            f"{fid}: {len(unscoped_edges)}/{len(branch_edges)} branch edges remain outside SPEC CFG scopes"
                        )
                else:
                    # Until every linked item declares a scope, preserve the legacy whole-function gate.
                    required_edges=branch_edges
                    unscoped_edges=set()
                covered=set()
                for v in vectors_by_fn.get(fid,[]):
                    vector_items=set(v.get("spec_items",[]))
                    if v.get("spec_item"):
                        vector_items.add(v["spec_item"])
                    if fid not in cfg_links or vector_items & cfg_links[fid]:
                        if v.get("branch"):
                            covered.add(v["branch"])
                        covered.update(v.get("branches",[]))
                covered_edges=set()
                for branch in required_edges:
                    label=f"{branch[0]}->{branch[1]}"
                    if label in covered or branch[1] in covered:
                        covered_edges.add(branch)
                    else:
                        errors.append(f"{fid}: uncovered top-level branch {label}")
                branch_scope_audit[fid]={
                    "total":len(branch_edges),
                    "scoped":len(required_edges),
                    "covered":len(covered_edges),
                    "unscoped":len(unscoped_edges),
                }
                conditional_edges={
                    (block["id"],edge["to"])
                    for block in fn.get("blocks",[])
                    if any(item.get("kind")=="branch" for item in block.get("successors",[]))
                    for edge in block.get("successors",[])
                    if edge.get("kind") in {"branch","fallthrough"}
                }
                if declared_scopes and all(scope["declared"] for scope in declared_scopes):
                    required_conditional=set().union(*(
                        scoped_conditional_successors(fn,scope)
                        for scope in declared_scopes
                    ))
                    unscoped_conditional=conditional_edges-required_conditional
                else:
                    required_conditional=conditional_edges
                    unscoped_conditional=set()
                covered_conditional={
                    edge for edge in required_conditional
                    if f"{edge[0]}->{edge[1]}" in covered or edge[1] in covered
                }
                conditional_successor_audit[fid]={
                    "total":len(conditional_edges),
                    "scoped":len(required_conditional),
                    "covered":len(covered_conditional),
                    "uncovered":len(required_conditional-covered_conditional),
                    "unscoped":len(unscoped_conditional),
                }
                branch_scope_audit[fid]["unscoped_branch_sites"] = (
                    unscoped_branch_sites(
                        fn, declared_scopes, vectors_by_fn.get(fid, [])
                    )
                    if declared_scopes and all(scope["declared"] for scope in declared_scopes)
                    else []
                )
    full_functions = []
    for fid in cfg_functions:
        if fid not in cfg_links:
            continue
        tier = tier_by_function.get(fid, function_items.get(fid, ("", "A-core", "draft", "", 0))[1])
        if tier not in {"A-core", "A-helper", "B"}:
            continue
        if any(error.startswith(fid + "/") or error.startswith(fid + ":") for error in errors):
            continue
        full_functions.append(fid)
    full_by_tier = {
        tier: sum(
            1 for fid in full_functions
            if tier_by_function.get(fid, function_items.get(fid, ("", "A-core", "draft", "", 0))[1]) == tier
        )
        for tier in ("A-core", "A-helper", "B")
    }
    eligible_functions = [
        fid for fid in cfg_functions
        if tier_by_function.get(
            fid, function_items.get(fid, ("", "A-core", "draft", "", 0))[1]
        ) in {"A-core", "A-helper"}
    ]
    g2_excluded_ids = sorted(set((g2_scope or {}).get("excluded_function_ids", [])))
    g2_exclusion_basis = (g2_scope or {}).get("exclusion_basis_by_id", {})
    unknown_g2_exclusions = sorted(set(g2_excluded_ids) - set(cfg_functions))
    noneligible_g2_exclusions = sorted(set(g2_excluded_ids) - set(eligible_functions))
    if unknown_g2_exclusions:
        errors.append("G2 scope references unknown CFG functions: " + ", ".join(unknown_g2_exclusions))
    if noneligible_g2_exclusions:
        errors.append("G2 exclusions are not A-core/A-helper eligible: " + ", ".join(noneligible_g2_exclusions))
    if len(g2_excluded_ids) != len((g2_scope or {}).get("excluded_function_ids", [])):
        errors.append("G2 scope contains duplicate excluded function IDs")
    if g2_scope is not None:
        missing_g2_basis = sorted(set(g2_excluded_ids) - set(g2_exclusion_basis))
        extra_g2_basis = sorted(set(g2_exclusion_basis) - set(g2_excluded_ids))
        if missing_g2_basis:
            errors.append("G2 exclusions lack per-function rationale: " + ", ".join(missing_g2_basis))
        if extra_g2_basis:
            errors.append("G2 rationale references non-excluded functions: " + ", ".join(extra_g2_basis))
    f_scope_functions = set(eligible_functions) - set(g2_excluded_ids)
    # Accepted G2 exclusions are outside both sides of F: they are carried in
    # the audit, but Tier-B work must not inflate the Tier-A/A-helper score.
    f_numerator_ids = sorted(set(full_functions) & f_scope_functions)
    g2_excluded_full_ids = sorted(set(full_functions) & set(g2_excluded_ids))
    g2_excluded_incomplete_ids = sorted(set(g2_excluded_ids) - set(full_functions))
    g2_exclusion_audit = [
        {
            "function_id": fid,
            "basis_oq_ids": g2_exclusion_basis.get(fid, []),
            "full_spec_contract": fid in full_functions,
            "counted_in_f_numerator": fid in f_numerator_ids,
            "excluded_from_f_denominator": fid not in f_scope_functions,
            "incomplete_findings": [
                error for error in errors
                if error.startswith(fid + "/") or error.startswith(fid + ":")
            ],
        }
        for fid in g2_excluded_ids
    ]
    f_numerator = len(f_numerator_ids)
    f_denominator = len(f_scope_functions) if tier_assignment is not None else len(cfg_functions) - len(g2_excluded_ids)
    expected_g2_denominator = (g2_scope or {}).get("expected_eligible_count")
    if expected_g2_denominator is not None and f_denominator != expected_g2_denominator:
        errors.append(
            f"G2 eligible count is {f_denominator}, expected {expected_g2_denominator}"
        )
    vector_profile_counts_by_function = {}
    for fid in cfg_functions:
        profile_ids = {name: set() for name in vector_profile_counts}
        for vector in vectors_by_fn.get(fid, []):
            if vector.get("oracle_status") != "measured":
                continue
            profile = vector_execution_profile(vector)
            vector_id = vector.get("id", json.dumps(vector, sort_keys=True))
            profile_ids[profile].add(str(vector_id))
        vector_profile_counts_by_function[fid] = {
            name: len(ids) for name, ids in profile_ids.items()
        }
    return {
        "cfg_function_count":len(cfg_functions),
        "eligible_function_count":f_denominator,
        "g2_excluded_function_ids":g2_excluded_ids,
        "g2_excluded_function_count":len(g2_excluded_ids),
        "g2_excluded_full_function_ids":g2_excluded_full_ids,
        "g2_excluded_full_function_count":len(g2_excluded_full_ids),
        "g2_excluded_incomplete_function_ids":g2_excluded_incomplete_ids,
        "g2_exclusion_audit":g2_exclusion_audit,
        "f_numerator_function_ids":f_numerator_ids,
        "spec_function_count":len([k for k in function_items if "#semantic" not in k]),
        "module_spec_item_count":module_item_count,
        "module_linked_function_count":len(cfg_links),
        "module_linked_functions":{key:sorted(value) for key,value in sorted(cfg_links.items())},
        "unlinked_cfg_functions":unlinked_cfg_functions,
        "module_items_without_cfg_link":module_items_without_cfg_link,
        "unknown_cfg_links":unknown_cfg_links,
        "missing_function_items":missing,
        "branch_scope_audit":branch_scope_audit,
        "conditional_successor_audit":conditional_successor_audit,
        "tier_assignment_counts":tier_assignment_counts,
        "vector_profile_counts":vector_profile_counts,
        "vector_profile_counts_by_function":vector_profile_counts_by_function,
        "full_function_count":len(full_functions),
        "full_function_ids":sorted(full_functions),
        "full_function_counts_by_tier":full_by_tier,
        "F":{"numerator":f_numerator,"denominator":f_denominator,"percent":round(100*f_numerator/f_denominator,1) if f_denominator else 0.0},
        "errors":errors,
        "complete":not errors,
    }


def main()->int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cfg",type=Path,default=GENERATED/"cfg.json")
    parser.add_argument("--tables",type=Path,default=GENERATED/"tables.json")
    parser.add_argument("--spec-root",type=Path,default=GENERATED.parent)
    parser.add_argument("--out",type=Path,default=GENERATED/"spec-completeness.json")
    parser.add_argument("--tiers",type=Path,default=GENERATED/"tier-assignment.json")
    parser.add_argument("--g2-scope",type=Path,default=None,
                        help="G2-denominator and accepted Stage-1 exclusions")
    parser.add_argument(
        "--reset-roster",
        type=Path,
        default=None,
        help="инкрементальный roster CFG-функций reset-and-startup",
    )
    args=parser.parse_args()
    cfg=read_json(args.cfg)
    tier_assignment=read_json(args.tiers) if args.tiers.exists() else None
    if tier_assignment is not None:
        tier_assignment["_verified_cfg_sha256"]=hashlib.sha256(args.cfg.read_bytes()).hexdigest().upper()
    g2_scope_path = args.g2_scope or (args.spec_root / "g2-scope.json")
    g2_scope = read_json(g2_scope_path) if g2_scope_path.exists() else None
    reset_roster_path = args.reset_roster or (
        args.spec_root / "reset-and-startup" / "reset-roster.json"
    )
    if reset_roster_path.exists():
        reset_roster = read_json(reset_roster_path)
    else:
        reset_roster = {}
        print(f"ERROR: reset roster not found: {reset_roster_path}", file=sys.stderr)
    result=inspect(
        cfg, read_json(args.tables), args.spec_root, tier_assignment, reset_roster,
        g2_scope
    )
    from _common import write_json
    write_json(args.out,result)
    print(
        f"CFG functions: {result['cfg_function_count']}; module-linked: "
        f"{result['module_linked_function_count']}; module SPEC items: "
        f"{result['module_spec_item_count']}; F: {result['F']['numerator']}/{result['F']['denominator']} "
        f"({result['F']['percent']}%); errors: {len(result['errors'])}"
    )
    for error in result["errors"][:80]: print(f"- {error}")
    if len(result["errors"])>80:print(f"... and {len(result['errors'])-80} more")
    return 0 if result["complete"] else 1


if __name__=="__main__":
    try: raise SystemExit(main())
    except (OSError,ValueError,KeyError,json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}",file=sys.stderr); raise SystemExit(2)
