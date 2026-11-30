#!/usr/bin/env python3
"""Готовит векторный журнал из сценариев и снимков эмулятора."""

from __future__ import annotations

import argparse
from collections import Counter
import json
import re
import sys
from pathlib import Path
from typing import Any

from _common import DEFAULT_BIN, GENERATED, read_json, sha256, write_json
from emu import check, execute, execute_batch, expand_checkpoint_sequence
from emu import DEFAULT_WORK_DIR
from source_image_audit import parse_intel_hex
from vector_snapshots import preserve_before_overwrite


TRACEPOINT_INLINE_LIMIT = 2048


def summarize_tracepoints(tracepoints:list[dict[str,Any]])->dict[str,Any]:
    """Сжимает длинный список Keil-снимков до счётчиков и экстремумов."""
    event_counts=Counter(str(item.get("id","unnamed")) for item in tracepoints)
    extrema:dict[str,dict[str,dict[str,Any]]]={}
    for item in tracepoints:
        values=item.get("values",{})
        for key,value in values.items():
            if not isinstance(value,(int,float)):
                continue
            record={
                "value":value,
                "tracepoint_id":item.get("id"),
                "PC":values.get("PC"),
                "STATES":values.get("STATES"),
            }
            field=extrema.setdefault(key,{})
            if "minimum" not in field or value<field["minimum"]["value"]:
                field["minimum"]=record
            if "maximum" not in field or value>field["maximum"]["value"]:
                field["maximum"]=record
    return {
        "count":len(tracepoints),
        "unique_tracepoint_ids":len(event_counts),
        "event_counts":dict(sorted(event_counts.items())),
        "numeric_extrema":extrema,
    }


def compact_tracepoint_module(module_path:Path)->int:
    """Compacts trace arrays after validating their full Keil log hash."""
    module=json.loads(module_path.read_text(encoding="utf-8-sig"))
    vectors=module.get("vectors")
    if not isinstance(vectors,list):
        raise ValueError("module JSON has no vectors array")
    compacted=0
    for row in vectors:
        snapshot=row.get("snapshot_after")
        if not isinstance(snapshot,dict):
            continue
        embedded=snapshot.pop("tracepoints",None)
        inline=row.get("tracepoint_observations")
        if embedded is not None and inline is not None and embedded!=inline:
            raise ValueError(f"conflicting tracepoint copies in vector {row.get('id')}")
        tracepoints=inline if inline is not None else embedded
        if tracepoints is None:
            continue
        if not isinstance(tracepoints,list):
            raise ValueError(f"invalid tracepoint observations in vector {row.get('id')}")
        if embedded is not None:
            compacted+=1
        if len(tracepoints)<=TRACEPOINT_INLINE_LIMIT:
            row["tracepoint_observations"]=tracepoints
            row.pop("tracepoint_observation_summary",None)
            continue
        if embedded is None:
            compacted+=1
        trace=row.get("trace",{})
        log_path=Path(str(trace.get("log","")))
        expected_hash=str(trace.get("log_sha256","")).upper()
        if not log_path.is_file() or not expected_hash:
            raise ValueError(f"raw trace log/hash is missing for vector {row.get('id')}")
        if sha256(log_path)!=expected_hash:
            raise ValueError(f"raw trace log hash mismatch for vector {row.get('id')}")
        summary=summarize_tracepoints(tracepoints)
        summary["raw_log"]={"path":str(log_path),"sha256":expected_hash}
        row["tracepoint_observation_summary"]=summary
        row.pop("tracepoint_observations",None)
    if compacted:
        preserve_before_overwrite(module_path)
        write_json(module_path,module)
    return compacted


def branch_pc_check(scenario:dict[str,Any],snapshot:dict[str,Any])->dict[str,Any]|None:
    """Сверяет PC-снимок с выбранным исходом изолированной CFG-пробы."""
    stimulus=scenario.get("stimulus",{})
    selected=stimulus.get("selected_outcome")
    field={"taken":"branch_successor","fallthrough":"fallthrough_successor"}.get(selected)
    target=stimulus.get(field) if field else None
    values=snapshot.get("values",{})
    observed=values.get("PC")
    if target is None or observed is None:return None
    expected=int(str(target),0)
    observed=int(observed,0) if isinstance(observed,str) else int(observed)
    actual=observed & 0xFFFF
    return {"expected_pc":f"0x{expected:04X}","observed_pc":f"0x{actual:04X}","matches":actual==expected}


def _expected_values_check(expected:dict[str,Any],values:dict[str,Any])->dict[str,Any]:
    checks={}
    address_pattern=re.compile(r"([DIX]):0x([0-9A-Fa-f]+)(?:\.\.0x([0-9A-Fa-f]+))?")
    for label,wanted in expected.items():
        match=address_pattern.fullmatch(str(label))
        if match:
            space,start_text,end_text=match.groups()
            start=int(start_text,16); end=int(end_text,16) if end_text else start
            if end<start:raise ValueError(f"invalid expected snapshot range: {label}")
            keys=[f"{space}_{address:04X}" for address in range(start,end+1)]
            requested=[wanted] if end==start else wanted
            if not isinstance(requested,(list,tuple)) or len(requested)!=len(keys):
                raise ValueError(f"expected snapshot range length mismatch: {label}")
        else:
            keys=[str(label).upper()]
            requested=[wanted]
        normalized=[int(value,0) if isinstance(value,str) else int(value) for value in requested]
        observed=[values.get(key) for key in keys]
        checks[str(label)]={"expected":normalized,"observed":observed,"matches":observed==normalized}
    return {"checks":checks,"matches":all(item["matches"] for item in checks.values())}


def expected_snapshot_check(scenario:dict[str,Any],snapshot:dict[str,Any])->dict[str,Any]|None:
    """Сверяет ожидаемые RAM/SFR/порты/PC для результата и каждого checkpoint."""
    expected=scenario.get("stimulus",{}).get("expected_snapshot")
    checkpoints=expand_checkpoint_sequence(scenario)
    actual_checkpoints={item.get("id"):item for item in snapshot.get("checkpoints",[])}
    checkpoint_checks={}
    for checkpoint in checkpoints:
        checkpoint_expected=checkpoint.get("expected_snapshot")
        if checkpoint_expected is None:continue
        actual=actual_checkpoints.get(checkpoint["id"])
        values=(actual or {}).get("values",{})
        result=_expected_values_check(checkpoint_expected,values)
        if actual is None:
            result["matches"]=False
        checkpoint_checks[checkpoint["id"]]=result
    if expected is None and not checkpoint_checks:return None
    checks=_expected_values_check(expected,snapshot.get("values",{}))["checks"] if expected is not None else {}
    matches=all(item["matches"] for item in checks.values()) and all(item["matches"] for item in checkpoint_checks.values())
    result={"checks":checks,"matches":matches}
    if checkpoint_checks:result["checkpoint_checks"]=checkpoint_checks
    return result


def checkpoint_pc_check(scenario:dict[str,Any],snapshot:dict[str,Any])->dict[str,Any]|None:
    """Проверяет, что Keil остановился на каждом заявленном адресе серии."""
    expected=expand_checkpoint_sequence(scenario)
    if not expected:return None
    observed=snapshot.get("checkpoints",[])
    checks=[]
    for index,checkpoint in enumerate(expected):
        actual=observed[index] if index<len(observed) else None
        actual_pc=(actual or {}).get("values",{}).get("PC")
        wanted_pc=int(str(checkpoint["breakpoint"]),0)
        actual_pc=int(actual_pc,0) if isinstance(actual_pc,str) else int(actual_pc) if actual_pc is not None else None
        actual_offset=actual_pc & 0xFFFF if actual_pc is not None else None
        checks.append({
            "id":checkpoint["id"],
            "expected_pc":f"0x{wanted_pc:04X}",
            "observed_pc":f"0x{actual_offset:04X}" if actual_offset is not None else None,
            "matches":actual_offset==wanted_pc,
        })
    return {
        "expected_count":len(expected),
        "observed_count":len(observed),
        "checkpoints":checks,
        "matches":len(expected)==len(observed) and all(item["matches"] for item in checks),
    }


def generate(scenarios:list[dict[str,Any]],bin_path:Path,project:Path|None,uv4:Path,work_dir:Path,header:Path,execute_runs:bool,batch_execution:bool=False,timeout:int=120)->dict[str,Any]:
    batch_results=None
    if execute_runs and batch_execution:
        if not project:raise ValueError("--batch требует Keil --project")
        batch_results=execute_batch(bin_path,scenarios,project,uv4,work_dir,header)
    vectors=[]
    for index,scenario in enumerate(scenarios):
        row={"id":scenario.get("id","unnamed"),"function_id":scenario.get("function_id"),"spec_item":scenario.get("spec_item"),"branch":scenario.get("branch"),"source":"reference-bin-emulator" if execute_runs else "scenario-plan-not-executed","reference_image":{"sha256":sha256(bin_path)},"stimulus":scenario.get("stimulus",scenario),"snapshot_policy":"Only requested simulator fields are recorded; omitted state is unknown."}
        if scenario.get("spec_items"):
            row["spec_items"]=list(scenario["spec_items"])
        if execute_runs:
            if not project:raise ValueError("--execute требует Keil --project")
            result=batch_results[index] if batch_results is not None else execute(bin_path,scenario,project,uv4,work_dir,header,timeout)
            row["emulator_run"]={"exit_code":result["exit_code"],"ini":result["ini"],"log":result["log"]}
            if result.get("batch_id"):row["emulator_run"]["batch_id"]=result["batch_id"]
            snapshot_after=dict(result["snapshot"])
            tracepoint_observations=snapshot_after.pop("tracepoints",[])
            row["snapshot_after"]=snapshot_after
            if tracepoint_observations and len(tracepoint_observations)<=TRACEPOINT_INLINE_LIMIT:
                row["tracepoint_observations"]=tracepoint_observations
            branch_check=branch_pc_check(scenario,result["snapshot"])
            if branch_check is not None:row["branch_validation"]=branch_check
            checkpoint_check=checkpoint_pc_check(scenario,result["snapshot"])
            if checkpoint_check is not None:row["checkpoint_validation"]=checkpoint_check
            snapshot_check=expected_snapshot_check(scenario,result["snapshot"])
            if snapshot_check is not None:row["snapshot_validation"]=snapshot_check
            row["oracle_status"]=(
                "ran-without-parseable-snapshot" if not result["snapshot"]["snapshot_complete"] else
                "branch-mismatch" if branch_check is not None and not branch_check["matches"] else
                "checkpoint-mismatch" if checkpoint_check is not None and not checkpoint_check["matches"] else
                "snapshot-mismatch" if snapshot_check is not None and not snapshot_check["matches"] else
                "measured"
            )
            checkpoint_sequence=expand_checkpoint_sequence(scenario)
            checkpoint_actions=[
                {"checkpoint":checkpoint["id"],"actions":checkpoint["actions_after_snapshot"]}
                for checkpoint in checkpoint_sequence
                if any(
                    checkpoint.get("actions_after_snapshot",{}).get(key)
                    for key in ("set_ram","set_sfr","set_port")
                )
            ]
            checkpoint_control_actions=[
                {"checkpoint":checkpoint["id"],"actions":{"reset":True}}
                for checkpoint in checkpoint_sequence
                if checkpoint.get("actions_after_snapshot",{}).get("reset") is True
            ]
            row["preconditions"]={"start":scenario.get("start","reset"),"start_pc":scenario.get("start_pc"),"single_step":scenario.get("single_step",0),"configured_clock_mhz":scenario.get("configured_clock_mhz"),"simulator_analog_inputs":scenario.get("set_vtreg",[]),"debugger_state_writes":{"set_ram":scenario.get("set_ram",[]),"set_sfr":scenario.get("set_sfr",[]),"set_port":scenario.get("set_port",[]),"checkpoint_actions":checkpoint_actions},"checkpoint_control_actions":checkpoint_control_actions,"breakpoints":scenario.get("breakpoints",[])}
            if "run_cycles" in scenario:row["preconditions"]["run_cycles"]=scenario["run_cycles"]
            if scenario.get("serial0_input"):
                row["preconditions"]["serial0_input"]=scenario["serial0_input"]
            if scenario.get("tracepoints"):
                row["preconditions"]["tracepoints"]=scenario["tracepoints"]
            if scenario.get("stack_probe"):
                row["preconditions"]["stack_probe"]=scenario["stack_probe"]
            if scenario.get("function_ids"):
                row["function_ids"]=scenario["function_ids"]
            if checkpoint_check is not None:
                row["preconditions"]["checkpoint_sequence"]=expand_checkpoint_sequence(scenario)
            values=result["snapshot"].get("values",{})
            observed={key:(f"0x{value:08X}" if key=="PC" else value) for key,value in values.items()}
            has_debugger_seed=any(scenario.get(key) for key in ("set_ram","set_sfr","set_port")) or "start_pc" in scenario or bool(checkpoint_actions)
            natural_reset_start=scenario.get("start","reset")=="reset" and not has_debugger_seed and not checkpoint_control_actions
            if checkpoint_check is not None:
                row["observations"]=[
                    {
                        "checkpoint":checkpoint["id"],
                        "values":{
                            key:(f"0x{value:08X}" if key=="PC" else value)
                            for key,value in checkpoint_snapshot.get("values",{}).items()
                        },
                    }
                    for checkpoint,checkpoint_snapshot in zip(
                        expand_checkpoint_sequence(scenario),result["snapshot"].get("checkpoints",[])
                    )
                ]
            else:
                checkpoint=(
                    "post single-step instruction" if scenario.get("single_step") else
                    "reset-started checkpoint" if scenario.get("start","reset")=="reset" and not has_debugger_seed else
                    "instruction probe breakpoint"
                )
                row["observations"]=[{"checkpoint":checkpoint,"values":observed}]
            if checkpoint_check is not None:
                if checkpoint_actions:
                    row["coverage"]=[
                        f"Session matched all {checkpoint_check['expected_count']} requested PC checkpoints; debugger actions were injected after {len(checkpoint_actions)} checkpoint(s).",
                        "Captured state after injection is debugger-seeded evidence and does not prove natural marker retention or branch reachability.",
                        "The approximate Keil STATES counter and selected RAM/SFR values are retained at each checkpoint.",
                    ]
                elif checkpoint_control_actions:
                    row["coverage"]=[
                        f"Reset-started simulator session matched all {checkpoint_check['expected_count']} PC checkpoints and performed {len(checkpoint_control_actions)} commanded reset(s).",
                        "The sequence tests the simulator's reset/data-memory model; it does not identify a physical reset source or qualify a fitted ECU.",
                        "The approximate Keil STATES counter and selected RAM/SFR values are retained at each checkpoint.",
                    ]
                elif has_debugger_seed:
                    row["coverage"]=[
                        f"Run matched all {checkpoint_check['expected_count']} requested PC checkpoints with debugger-seeded initial state.",
                        "The seeded state does not establish the unseeded reset path or natural subsystem reachability.",
                        "The approximate Keil STATES counter and selected RAM/SFR values are retained at each checkpoint.",
                    ]
                else:
                    row["coverage"]=[
                        f"Reset-started run matched all {checkpoint_check['expected_count']} requested PC checkpoints.",
                        "The approximate Keil STATES counter and selected RAM/SFR values are retained at each checkpoint.",
                    ]
            elif branch_check is not None:
                row["coverage"]=[
                    f"Expected CFG successor {branch_check['expected_pc']}; simulator snapshot observed {branch_check['observed_pc']}.",
                    "Debugger-seeded instruction-level oracle only; this does not establish natural subsystem reachability.",
                ]
            elif natural_reset_start:
                analog_inputs=scenario.get("set_vtreg",[])
                if analog_inputs:
                    input_summary=", ".join(
                        f"{item['name'].upper()}={item['value']} V"
                        for item in analog_inputs
                    )
                    row["coverage"]= [
                        f"Reset-started run with simulator analog input(s) {input_summary} and no debugger RAM/SFR/port writes reached PC={observed.get('PC', 'unknown')}.",
                        "This records only the selected Keil VTREG stimulus; it does not identify a physical signal or qualify voltage, board behavior, or ECU timing.",
                    ]
                else:
                    row["coverage"]= [
                        f"Reset-started run with no debugger state writes reached PC={observed.get('PC', 'unknown')}.",
                        "This records the selected simulator default-input path only; it does not qualify physical inputs or ECU timing.",
                    ]
            else:
                row["coverage"]=[f"Simulator snapshot reached PC={observed.get('PC', 'unknown')} for requested CFG successor {scenario.get('branch', 'unspecified')}.","Debugger-seeded instruction-level oracle only; this does not establish natural subsystem reachability."]
            if checkpoint_actions:
                row["limitations"]=["Checkpoint state was debugger-injected; later observations do not establish natural marker retention, branch reachability, or hardware reset behavior.","Keil STATES is approximate and is not converted to ECU wall time without a qualified clock/timer model."]
            elif checkpoint_control_actions:
                row["limitations"]=["A commanded Keil RESET is not evidence of a particular physical reset cause or board power sequence; verify retention behavior against the C509-L manual and target hardware.","Keil STATES is approximate and is not converted to ECU wall time without a qualified clock/timer model."]
            elif natural_reset_start:
                if scenario.get("set_vtreg"):
                    row["limitations"]=["Configured analog VTREG values are simulator stimuli, not calibrated sensor/battery voltages or identified board signals; the result does not qualify physical startup behavior.","Keil STATES is approximate and is not converted to milliseconds without a qualified clock/timer model."]
                else:
                    row["limitations"]=["The result is limited to the reset-started Keil C509-L simulator profile; it does not establish ECU wall time or physical board behavior.","Keil STATES is approximate and is not converted to milliseconds without a qualified clock/timer model."]
            else:
                row["limitations"]=["PC/register/RAM state is debugger-seeded at an instruction boundary; this is not a reset-started system-path test.","Keil STATES is an approximate simulator count, not ECU wall time."]
            trace={"ini":result["ini"],"log":result["log"],"project":str(project.resolve()),"runner":"Keil µVision CLI (-j0 -d -t Simulator); exit code 0"}
            for key,path_text in (("ini_sha256",result["ini"]),("log_sha256",result["log"]),("project_sha256",str(project))):
                artifact=Path(path_text)
                if artifact.is_file():trace[key]=sha256(artifact)
            options=project.with_suffix(".uvopt")
            if not options.is_file():options=project.with_suffix(".uvoptx")
            if options.is_file():
                trace["project_options"]=str(options.resolve())
                trace["project_options_sha256"]=sha256(options)
            staged_project=Path(result.get("staged_project",""))
            if staged_project.is_file():
                trace["staged_project"]=str(staged_project.resolve())
                trace["staged_project_sha256"]=sha256(staged_project)
                staged_options=staged_project.with_suffix(".uvopt")
                if not staged_options.is_file():staged_options=staged_project.with_suffix(".uvoptx")
                if staged_options.is_file():
                    trace["staged_project_options"]=str(staged_options.resolve())
                    trace["staged_project_options_sha256"]=sha256(staged_options)
            if tracepoint_observations and len(tracepoint_observations)>TRACEPOINT_INLINE_LIMIT:
                summary=summarize_tracepoints(tracepoint_observations)
                summary["raw_log"]={"path":trace.get("log"),"sha256":trace.get("log_sha256")}
                row["tracepoint_observation_summary"]=summary
            row["trace"]=trace
        else:
            row["oracle_status"]="planned-not-executed"
        vectors.append(row)
    status="measured" if execute_runs and all(row.get("oracle_status")=="measured" for row in vectors) else "incomplete" if execute_runs else "plan-only"
    return {"schema":"openj7-generated-vectors/v1","module_id":"UNASSIGNED","oracle_kind":"reference-bin-emulator-only","reference_image":{"path":str(bin_path.resolve()),"sha256":sha256(bin_path)},"vectors":vectors,"count":len(vectors),"status":status}


def merge_measured_vectors(generated:dict[str,Any],module_path:Path,bin_path:Path)->int:
    """Добавляет измеренные строки vecgen в модульный журнал без перезаписи его истории."""
    rows=generated.get("vectors",[])
    measured=[row for row in rows if row.get("oracle_status")=="measured"]
    status=generated.get("status")
    if status not in {"measured","incomplete"} or not measured:
        raise ValueError("для слияния нужен хотя бы один измеренный сценарий")
    if status=="measured" and len(measured)!=len(rows):
        raise ValueError("полный результат содержит немаркированные измеренные строки")
    module=read_json(module_path)
    image=module.get("reference_image",{})
    expected=image.get("bin_sha256") or image.get("sha256")
    actual=sha256(bin_path)
    if expected and expected.upper()!=actual:
        reference_path=Path(str(image.get("path", "")))
        if reference_path.suffix.lower() not in {".hex", ".ihx"} or not reference_path.is_file():
            raise ValueError(f"BIN hash mismatch: module={expected}, current={actual}")
        if image.get("sha256") and sha256(reference_path)!=image["sha256"].upper():
            raise ValueError("reference HEX hash mismatch; canonical BIN was not updated")
        decoded=parse_intel_hex(reference_path.read_text(encoding="ascii"))
        if any(address<0 or address>=0x10000 for address in decoded):
            raise ValueError("reference HEX contains data outside the 64-KiB BIN")
        decoded_image=bytes(decoded.get(address, 0xFF) for address in range(0x10000))
        binary=bin_path.read_bytes()
        if len(binary)!=0x10000 or decoded_image!=binary:
            raise ValueError("reference HEX does not decode byte-for-byte to the current BIN")
        # Старый журнал хранит хеш сериализованного Intel HEX, а не исходного BIN.
        image["bin_path"]=str(bin_path.resolve())
        image["bin_sha256"]=actual
        image["encoding"]="Intel HEX"
    existing=module.get("vectors")
    if not isinstance(existing,list):
        raise ValueError("модульный JSON не содержит массив vectors")
    by_id={row.get("id"):row for row in existing}
    incoming=[]
    linked=0
    required_evidence_keys=(
        "function_id", "branch", "stimulus", "preconditions",
        "observations", "snapshot_after", "reference_image",
    )
    optional_evidence_keys=(
        "branch_validation", "checkpoint_validation", "snapshot_validation",
    )
    for row in measured:
        previous=by_id.get(row.get("id"))
        if previous is None:
            incoming.append(row)
            by_id[row.get("id")]=row
            continue
        if not all(key in previous and key in row for key in required_evidence_keys):
            raise ValueError(f"нельзя проверить повторный vector ID: {row.get('id')}")
        if any(previous[key]!=row[key] for key in required_evidence_keys) or any(
            previous.get(key)!=row.get(key) for key in optional_evidence_keys
        ):
            raise ValueError(f"конфликт измерений для vector ID: {row.get('id')}")
        item_ids=set(previous.get("spec_items",[]))
        if previous.get("spec_item"):
            item_ids.add(previous["spec_item"])
        item_ids.update(row.get("spec_items",[]))
        if row.get("spec_item"):
            item_ids.add(row["spec_item"])
        item_ids.discard(previous.get("spec_item"))
        if item_ids:
            previous["spec_items"]=sorted(item_ids)
            linked+=1
    module["vectors"].extend(incoming)
    if incoming or linked:
        preserve_before_overwrite(module_path)
        write_json(module_path,module)
    return len(incoming)


def main()->int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bin",type=Path,default=DEFAULT_BIN)
    parser.add_argument("--scenarios",type=Path,default=GENERATED/"scenarios.json")
    parser.add_argument("--project",type=Path)
    parser.add_argument("--uv4",type=Path,default=Path(r"C:\Keil_v5\UV4\UV4.exe"))
    parser.add_argument("--header",type=Path,default=Path(r"C:\Keil_v5\C51\INC\REG509.H"))
    parser.add_argument("--work-dir",type=Path,default=DEFAULT_WORK_DIR)
    parser.add_argument("--out",type=Path,default=GENERATED/"vectors.generated.json")
    parser.add_argument("--execute",action="store_true")
    parser.add_argument("--timeout",type=int,default=120,help="таймаут Keil CLI в секундах для каждого сценария")
    parser.add_argument("--batch",action="store_true",help="один headless Keil-сеанс для коротких локальных branch probes")
    parser.add_argument("--merge-into",type=Path,help="добавить только measured-строки в локальный vectors.json; непрошедшие сценарии останутся в отчёте")
    parser.add_argument("--compact-module",type=Path,help="сжать большие tracepoint-снимки в vectors.json после проверки hash полного Keil-лога")
    args=parser.parse_args()
    if args.compact_module:
        count=compact_tracepoint_module(args.compact_module)
        print(f"OK: compacted tracepoint vectors: {count} -> {args.compact_module}")
        return 0
    scenarios=json.loads(args.scenarios.read_text(encoding="utf-8-sig")) if args.scenarios.exists() else []
    if isinstance(scenarios,dict):
        scenarios=scenarios.get("scenarios",[scenarios] if "id" in scenarios else [])
    if args.batch and not args.execute:parser.error("--batch требует --execute")
    result=generate(scenarios,args.bin,args.project,args.uv4,args.work_dir,args.header,args.execute,args.batch,args.timeout)
    write_json(args.out,result)
    merged=merge_measured_vectors(result,args.merge_into,args.bin) if args.merge_into else 0
    print(f"OK: {result['count']} vectors ({result['status']}) -> {args.out}")
    if args.merge_into:
        excluded=sum(1 for row in result["vectors"] if row.get("oracle_status")!="measured")
        print(f"OK: merged {merged} measured vectors; excluded {excluded} non-measured -> {args.merge_into}")
    return 0


if __name__=="__main__":
    try:raise SystemExit(main())
    except (OSError,ValueError,RuntimeError,json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}",file=sys.stderr);raise SystemExit(2)
