#!/usr/bin/env python3
"""Headless Keil µVision adapter and declarative C509 simulator API."""

from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import subprocess
import sys
import uuid
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from _common import DEFAULT_BIN, GENERATED, atomic_write, sha256, write_json
from sfr_map import parse_header, DEFAULT_HEADER


DEFAULT_UV4=Path(r"C:\Keil_v5\UV4\UV4.exe")
DEFAULT_WORK_DIR=Path(r"C:\OpenJ7RefSimProbe\openj7_phase1_tooling")


def parse_int(value:Any)->int:
    if isinstance(value,int):return value
    return int(str(value),0)


def to_hex(image:bytes)->str:
    """Строит временный Intel HEX без изменения контрольного BIN."""
    lines=[]
    for start in range(0,len(image),32):
        chunk=image[start:start+32]
        fields=bytes((len(chunk),(start>>8)&0xff,start&0xff,0))+chunk
        checksum=(-sum(fields))&0xff
        lines.append(":"+(fields+bytes((checksum,))).hex().upper())
    lines.append(":00000001FF")
    return "\r\n".join(lines)+"\r\n"


def _keil_path(path:Path)->str:
    """Экранирует разделители пути для командного языка отладчика Keil."""
    return str(path).replace("\\", "\\\\")


def _timed_stimulus_commands(scenario:dict[str,Any])->list[str]:
    lines=[]
    events=scenario.get("inject_interrupt",[])
    if isinstance(events,dict):events=[events]
    for event in events:
        if not event.get("signal_expr"):
            raise ValueError("inject_interrupt требует signal_expr для VTREG/вывода; запись в вектор PC не считается прерыванием")
        at=parse_int(event["at_cycle"])
        label=re.sub(r"\W+","_",str(event.get("name","irq")))
        lines += [f"SIGNAL void OPENJ7_{label}(void) {{",f"  twatch({at});",f"  {event['signal_expr']}","}",f"OPENJ7_{label}()"]
    cycles=scenario.get("run_cycles")
    if cycles is not None:
        cycles=parse_int(cycles)
        if cycles<0:raise ValueError("run_cycles не может быть отрицательным")
        lines += [
            "SIGNAL void OPENJ7_RUN(void) {",
            f"  twatch({cycles});",
            '  printf("OPENJ7_RUN_DONE\\n");',
            "  _break_ = 1;",
            "}",
            "OPENJ7_RUN()",
        ]
    return lines


def _serial0_commands(scenario:dict[str,Any])->tuple[list[str],list[str],list[str]]:
    """Формирует setup, начальную паузу и пошаговый поток UART0."""
    stimulus=scenario.get("serial0_input")
    if stimulus is None:return [],[],[]
    if not isinstance(stimulus,dict):
        raise ValueError("serial0_input должен быть объектом")
    values=stimulus.get("bytes",[])
    gaps=stimulus.get("gaps_after",[])
    if not isinstance(values,list) or not values:
        raise ValueError("serial0_input.bytes должен быть непустым массивом")
    if not isinstance(gaps,list) or len(gaps)!=len(values)-1:
        raise ValueError("serial0_input.gaps_after должен задавать паузу между каждой парой байтов")
    initial_delay=parse_int(stimulus.get("initial_delay",0))
    if not 0<=initial_delay<=0x7FFFFFFF:
        raise ValueError("serial0_input.initial_delay должен быть в диапазоне 0..2147483647 Keil states")
    normalized=[]
    for value in values:
        byte=parse_int(value)
        if not 0<=byte<=255:raise ValueError("байт UART0 вне диапазона 0..255")
        normalized.append(byte)
    delays=[]
    for gap in gaps:
        delay=parse_int(gap)
        if not 1<=delay<=0x7FFFFFFF:
            raise ValueError("пауза UART0 должна быть в диапазоне 1..2147483647 Keil states")
        delays.append(delay)
    setup=["ASSIGN WIN <S0IN >S0OUT","S0TIME = 0"]
    initial=[f"T {initial_delay}"] if initial_delay else []
    events=[]
    for index,byte in enumerate(normalized):
        events.append(f"S0IN = 0x{byte:02X}")
        if index<len(delays):events.append(f"T {delays[index]}")
    return setup,initial,events


def _tracepoint_commands(scenario:dict[str,Any],header:Path|None)->list[str]:
    """Добавляет снимки на execution breakpoints без остановки программы."""
    tracepoints=scenario.get("tracepoints",[])
    if not isinstance(tracepoints,list):raise ValueError("tracepoints должен быть массивом")
    if tracepoints and scenario.get("checkpoint_sequence"):
        raise ValueError("tracepoints нельзя совмещать с checkpoint_sequence")
    if tracepoints and parse_int(scenario.get("single_step",0)):
        raise ValueError("tracepoints нельзя совмещать с single_step")
    sfr_names,_=parse_header(header)
    name_to_addr={name.upper():addr for addr,names in sfr_names.items() for name in names}
    lines=[]
    ids=set()
    function_ids=set()
    addresses=set()
    for tracepoint in tracepoints:
        if not isinstance(tracepoint,dict) or "id" not in tracepoint or "address" not in tracepoint:
            raise ValueError("каждая tracepoint требует id и address")
        identifier=str(tracepoint["id"])
        if not re.fullmatch(r"[A-Za-z0-9_-]+",identifier):
            raise ValueError("tracepoint.id допускает только ASCII-буквы, цифры, дефис и подчёркивание")
        function_id=re.sub(r"\W+","_",identifier)
        address=parse_int(tracepoint["address"])
        if not 0<=address<=0xFFFF:raise ValueError("tracepoint.address должен быть смещением BIN 0..0xFFFF")
        if identifier in ids or function_id in function_ids or address in addresses:
            raise ValueError("tracepoint id и адреса должны быть уникальны")
        ids.add(identifier);function_ids.add(function_id);addresses.add(address)
        fields=[("PC","PC"),("STATES","states")]
        snapshot=tracepoint.get("snapshot",{})
        if not isinstance(snapshot,dict):raise ValueError("tracepoint.snapshot должен быть объектом")
        for item in snapshot.get("ram",[]):
            space=str(item.get("space","X")).upper()
            if space not in {"D","I","X"}:raise ValueError(f"неподдерживаемое tracepoint RAM-пространство {space}")
            start=parse_int(item["start"]);length=parse_int(item.get("length",1))
            if start<0 or length<1 or start+length>0x10000:
                raise ValueError("tracepoint RAM-диапазон должен целиком помещаться в 16-битное пространство")
            for offset in range(length):
                fields.append((f"{space}_{start+offset:04X}",f"_RBYTE({space}:0x{start+offset:X})"))
        for name in snapshot.get("sfr",[]):
            key=str(name).upper()
            if key not in name_to_addr:raise ValueError(f"неизвестный tracepoint SFR {key}")
            fields.append((key,f"_RBYTE(D:0x{name_to_addr[key]:02X})"))
        for name in snapshot.get("ports",[]):
            key=str(name).upper()
            if key not in name_to_addr:raise ValueError(f"неизвестный tracepoint порт {key}")
            fields.append((key,f"_RBYTE(D:0x{name_to_addr[key]:02X})"))
        keys=[key for key,_ in fields]
        if len(keys)!=len(set(keys)):raise ValueError(f"повтор поля в tracepoint {identifier}")
        fmt="OPENJ7_TRACE "+identifier+" "+" ".join(f"{key}=%X" for key,_ in fields)+"\\n"
        args=",".join(expr for _,expr in fields)
        escaped_fmt=fmt.replace("\\","\\\\").replace('"','\\"')
        command=f'printf(\\"{escaped_fmt}\\",{args})'
        lines.append(f'BS 0x{address:04X},1,"{command}"')
    if addresses.intersection(parse_int(value) for value in scenario.get("breakpoints",[])):
        raise ValueError("tracepoint не может совпадать с останавливающим breakpoint")
    return lines


def _writes_to_ini(scenario:dict[str,Any],header:Path|None,*,include_timed_stimuli:bool=True)->list[str]:
    lines=[]
    for item in scenario.get("set_vtreg",[]):
        name=str(item["name"]).upper()
        if not re.fullmatch(r"AIN[0-7]",name):
            raise ValueError(f"неподдерживаемый аналоговый VTREG {name}; ожидается AIN0..AIN7")
        try:
            value=float(item["value"])
        except (TypeError,ValueError) as exc:
            raise ValueError(f"значение {name} должно быть числом в диапазоне 0..5 В") from exc
        if not math.isfinite(value) or not 0.0<=value<=5.0:
            raise ValueError(f"значение {name} должно быть конечным числом в диапазоне 0..5 В")
        lines.append(f"{name} = {format(value,'.15g')}")
    for item in scenario.get("set_ram",[]):
        space=str(item.get("space","X")).upper()
        if space not in {"D","I","X"}:raise ValueError(f"неподдерживаемое адресное пространство {space}")
        start=parse_int(item["address"])
        for offset,value in enumerate(item.get("bytes",[])):
            if not 0<=int(value)<=255:raise ValueError("байт RAM вне диапазона 0..255")
            address=start+offset
            lines.append(f"EVAL _WBYTE({space}:0x{address:X},0x{int(value):02X})")
    sfr_names,_=parse_header(header)
    name_to_addr={name.upper():addr for addr,names in sfr_names.items() for name in names}
    for item in scenario.get("set_sfr",[]):
        name=str(item["name"]).upper()
        if name not in name_to_addr:raise ValueError(f"неизвестный SFR {name}; укажите Keil REG509.H через --header")
        value=parse_int(item["value"])
        if not 0<=value<=255:raise ValueError(f"SFR {name}: значение вне диапазона байта")
        lines.append(f"EVAL _WBYTE(D:0x{name_to_addr[name]:02X},0x{value:02X})")
    for item in scenario.get("set_port",[]):
        name=str(item["name"]).upper()
        if name not in name_to_addr or not name.startswith("P"):
            raise ValueError(f"неизвестный порт {name}; ожидается аппаратный порт из REG509.H")
        value=parse_int(item["value"])
        if not 0<=value<=255:raise ValueError(f"порт {name}: значение вне диапазона байта")
        lines.append(f"EVAL _WBYTE(D:0x{name_to_addr[name]:02X},0x{value:02X})")
    if include_timed_stimuli:
        lines.extend(_timed_stimulus_commands(scenario))
    return lines


def _snapshot_commands(scenario:dict[str,Any],header:Path|None,checkpoint_id:str|None=None)->list[str]:
    snap=scenario.get("snapshot",{})
    fields=[]
    sfr_names,_=parse_header(header)
    name_to_addr={name.upper():addr for addr,names in sfr_names.items() for name in names}
    if snap.get("pc",True):fields.append(("PC","$"))
    if snap.get("cycle",True):fields.append(("CYCLE","states"))
    for item in snap.get("ram",[]):
        space=str(item.get("space","X")).upper()
        start=parse_int(item["start"]); length=parse_int(item.get("length",1))
        if length<0 or length>4096:raise ValueError("диапазон snapshot должен быть 0..4096 байт")
        for i in range(length):fields.append((f"{space}_{start+i:04X}",f"_RBYTE({space}:0x{start+i:X})"))
    for name in snap.get("sfr",[]):
        key=str(name).upper()
        if key not in name_to_addr:raise ValueError(f"неизвестный SFR snapshot {key}")
        fields.append((key,f"_RBYTE(D:0x{name_to_addr[key]:02X})"))
    for name in snap.get("ports",[]):
        key=str(name).upper()
        if key not in name_to_addr:raise ValueError(f"неизвестный порт snapshot {key}")
        fields.append((key,f"_RBYTE(D:0x{name_to_addr[key]:02X})"))
    lines=[]
    if checkpoint_id is not None:
        safe_id=re.sub(r"[^A-Za-z0-9_-]+","_",checkpoint_id)
        if not safe_id:
            raise ValueError("checkpoint id должен содержать ASCII-буквы, цифры, дефис или подчёркивание")
        lines.append(f'printf("OPENJ7_CHECKPOINT {safe_id}\\n");')
    lines.append("printf(\"OPENJ7_SNAPSHOT_BEGIN\\n\");")
    for key,expr in fields:
        lines.append(f"printf(\"OPENJ7_VALUE {key}=%X\\n\",{expr});")
    lines.append("printf(\"OPENJ7_SNAPSHOT_END\\n\");")
    return lines


def expand_checkpoint_sequence(scenario:dict[str,Any])->list[dict[str,Any]]:
    """Разворачивает повторные остановки Keil в последовательность снимков."""
    groups=scenario.get("checkpoint_sequence",[])
    if not isinstance(groups,list):
        raise ValueError("checkpoint_sequence должен быть массивом")
    checkpoints=[]
    for group in groups:
        if not isinstance(group,dict) or "id" not in group or "breakpoint" not in group:
            raise ValueError("каждый checkpoint_sequence требует id и breakpoint")
        repeat=parse_int(group.get("repeat",1))
        if repeat<1 or repeat>1000:
            raise ValueError("checkpoint repeat должен быть в диапазоне 1..1000")
        expected_snapshots=group.get("expected_snapshots")
        if expected_snapshots is not None and (not isinstance(expected_snapshots,list) or len(expected_snapshots)!=repeat):
            raise ValueError("expected_snapshots должен содержать один снимок на каждое повторение")
        for index in range(repeat):
            checkpoint=dict(group)
            checkpoint.pop("repeat",None)
            checkpoint.pop("expected_snapshots",None)
            if repeat>1:
                checkpoint["id"]=f"{group['id']}-{index+1:02d}"
            if expected_snapshots is not None:
                checkpoint["expected_snapshot"]=expected_snapshots[index]
            checkpoints.append(checkpoint)
    return checkpoints


def create_ini(scenario:dict[str,Any],bin_path:Path,work_dir:Path,header:Path|None=None)->tuple[Path,Path]:
    image=bin_path.read_bytes()
    if len(image)!=0x10000:raise ValueError(f"ожидался 64-КиБ BIN, получено {len(image)}")
    work_dir.mkdir(parents=True,exist_ok=True)
    safe_id=re.sub(r"[^A-Za-z0-9_-]+","_",str(scenario.get("id","scenario"))).strip("_")[:48] or "scenario"
    stem=f"{bin_path.stem}_{safe_id}"
    hex_path=work_dir/(stem+".hex")
    log_path=work_dir/(stem+".log")
    ini_path=work_dir/(stem+".ini")
    atomic_write(hex_path,to_hex(image))
    lines=[f"LOG > {_keil_path(log_path)}",f'LOAD "{_keil_path(hex_path)}"']
    if scenario.get("start","reset")=="reset":lines.append("RESET")
    single_step=parse_int(scenario.get("single_step",0))
    if single_step<0 or single_step>1000000:raise ValueError("single_step должен быть в диапазоне 0..1000000")
    pc_command=None
    if "start_pc" in scenario:
        address=parse_int(scenario["start_pc"])
        if 0<=address<=0xFFFF:address|=0xFF000000
        if not 0xFF000000<=address<=0xFF00FFFF:
            raise ValueError("start_pc должен быть смещением BIN или адресом 0xFF000000..0xFF00FFFF")
        pc_command=f"PC = 0x{address:08X}"
    if single_step:
        if pc_command:lines.append(pc_command)
        lines.extend(_writes_to_ini(scenario,header))
    else:
        lines.extend(_writes_to_ini(scenario,header,include_timed_stimuli=False))
        if pc_command and scenario.get("serial0_input"):
            raise ValueError("serial0_input разрешён только в reset-started сценариях")
        serial_setup,serial_initial,serial_events=_serial0_commands(scenario)
        lines.extend(serial_setup)
        lines.extend(serial_initial)
        lines.extend(_tracepoint_commands(scenario,header))
        lines.extend(serial_events)
        if pc_command:
            lines.append(pc_command)
        lines.extend(_timed_stimulus_commands(scenario))
    checkpoint_sequence=expand_checkpoint_sequence(scenario)
    breakpoints=scenario.get("breakpoints",[])
    if single_step:
        if checkpoint_sequence:
            raise ValueError("single_step нельзя совмещать с checkpoint_sequence")
        lines.append(f"T {single_step}")
    elif checkpoint_sequence:
        def segment_breakpoints(checkpoints:list[dict[str,Any]])->list[int]:
            addresses=[]
            for checkpoint in checkpoints:
                actions=checkpoint.get("actions_after_snapshot",{})
                if not isinstance(actions,dict):
                    raise ValueError("actions_after_snapshot должен быть объектом")
                address=parse_int(checkpoint["breakpoint"])
                if not 0<=address<=0xFFFF:
                    raise ValueError("checkpoint breakpoint должен быть смещением BIN 0..0xFFFF")
                if address not in addresses:
                    addresses.append(address)
                if actions.get("reset") is True:
                    break
            return addresses

        sequence_breakpoints=segment_breakpoints(checkpoint_sequence)
        active_breakpoints=list(sequence_breakpoints)
        for breakpoint in sequence_breakpoints:
            lines.append(f"BS 0x{breakpoint:04X}")
        for checkpoint_index,checkpoint in enumerate(checkpoint_sequence):
            lines.append("G")
            lines.extend(_snapshot_commands(scenario,header,str(checkpoint["id"])))
            actions=checkpoint.get("actions_after_snapshot",{})
            if not isinstance(actions,dict):
                raise ValueError("actions_after_snapshot должен быть объектом")
            unsupported=set(actions)-{"set_ram","set_sfr","set_port","reset","clear_current_breakpoint"}
            if unsupported:
                names=", ".join(sorted(str(name) for name in unsupported))
                raise ValueError(f"неподдерживаемые действия checkpoint: {names}")
            reset_requested=actions.get("reset",False)
            if not isinstance(reset_requested,bool):
                raise ValueError("checkpoint reset должен иметь булево значение")
            clear_current=actions.get("clear_current_breakpoint",False)
            if clear_current is not True and clear_current is not False:
                raise ValueError("clear_current_breakpoint должен иметь булево значение")
            if reset_requested and clear_current:
                raise ValueError("checkpoint reset нельзя совмещать с очисткой breakpoint")
            state_writes=any(actions.get(name) for name in ("set_ram","set_sfr","set_port"))
            if reset_requested and state_writes:
                raise ValueError("checkpoint reset нельзя совмещать с записью состояния")
            if actions and checkpoint_index==len(checkpoint_sequence)-1:
                raise ValueError("последний checkpoint не может иметь непроверенное действие")
            if reset_requested:
                lines.extend(["RESET","BK *"])
                active_breakpoints=segment_breakpoints(checkpoint_sequence[checkpoint_index+1:])
                lines.extend(f"BS 0x{address:04X}" for address in active_breakpoints)
            else:
                if clear_current:
                    address=parse_int(checkpoint["breakpoint"])
                    if address not in active_breakpoints:
                        raise ValueError("текущий breakpoint уже очищен или не установлен")
                    breakpoint_number=active_breakpoints.index(address)
                    lines.append(f"BK {breakpoint_number}")
                    active_breakpoints.pop(breakpoint_number)
                lines.extend(_writes_to_ini(actions,header))
    else:
        for breakpoint in breakpoints:
            lines.append(f"BS 0x{parse_int(breakpoint):04X}")
        lines.append("G")
    if not checkpoint_sequence:
        lines.extend(_snapshot_commands(scenario,header))
    lines += ["EVAL PC","SIGNAL STATE","LOG OFF","EXIT"]
    atomic_write(ini_path,"\r\n".join(lines)+"\r\n")
    return ini_path,log_path


def create_batch_ini(scenarios:list[dict[str,Any]],bin_path:Path,work_dir:Path,header:Path|None=None)->tuple[Path,Path,dict[str,str]]:
    """Собирает локальные instruction-probes в один Keil CLI сеанс."""
    image=bin_path.read_bytes()
    if len(image)!=0x10000:raise ValueError(f"ожидался 64-КиБ BIN, получено {len(image)}")
    if not scenarios:raise ValueError("batch не должен быть пустым")
    work_dir.mkdir(parents=True,exist_ok=True)
    run_id=uuid.uuid4().hex[:12]
    stem=f"{bin_path.stem}_branch_batch_{run_id}"
    hex_path=work_dir/(stem+".hex")
    log_path=work_dir/(stem+".log")
    ini_path=work_dir/(stem+".ini")
    atomic_write(hex_path,to_hex(image))
    lines=[f"LOG > {_keil_path(log_path)}"]
    checkpoint_ids:dict[str,str]={}
    seen_markers:set[str]=set()
    for index,scenario in enumerate(scenarios):
        scenario_id=str(scenario.get("id",f"scenario-{index}"))
        if scenario.get("start","reset")!="reset" or "start_pc" not in scenario:
            raise ValueError(f"batch допускает только reset-started local probes: {scenario_id}")
        if scenario.get("checkpoint_sequence") or "run_cycles" in scenario or scenario.get("inject_interrupt"):
            raise ValueError(f"batch не поддерживает временные стимулы: {scenario_id}")
        safe_id=re.sub(r"[^A-Za-z0-9_-]+","_",scenario_id).strip("_")[:36] or "scenario"
        marker=f"B{index:04d}_{safe_id}"
        if marker in seen_markers:raise ValueError(f"повтор checkpoint id: {marker}")
        seen_markers.add(marker)
        checkpoint_ids[scenario_id]=marker
        lines.extend([f'LOAD "{_keil_path(hex_path)}"',"RESET"])
        single_step=parse_int(scenario.get("single_step",0))
        if single_step<0 or single_step>1000000:raise ValueError("single_step должен быть в диапазоне 0..1000000")
        address=parse_int(scenario["start_pc"])
        if address<0 or address>0xFFFF:raise ValueError("batch start_pc должен быть смещением BIN 0..0xFFFF")
        pc_command=f"PC = 0x{address|0xFF000000:08X}"
        breakpoints=scenario.get("breakpoints",[])
        if single_step:
            if breakpoints:raise ValueError(f"single-step probe не должен иметь breakpoint: {scenario_id}")
            lines.append(pc_command)
            lines.extend(_writes_to_ini(scenario,header))
            lines.append(f"T {single_step}")
        else:
            if len(breakpoints)!=1:raise ValueError(f"batch требует ровно один breakpoint: {scenario_id}")
            bp=parse_int(breakpoints[0])
            if bp<0 or bp>0xFFFF:raise ValueError(f"breakpoint вне BIN: {scenario_id}")
            lines.extend(_writes_to_ini(scenario,header))
            lines.extend([pc_command,f"BS 0x{bp:04X}","G"])
        lines.extend(_snapshot_commands(scenario,header,marker))
        if not single_step:lines.append("BK *")
    lines += ["EVAL PC","SIGNAL STATE","LOG OFF","EXIT"]
    atomic_write(ini_path,"\r\n".join(lines)+"\r\n")
    return ini_path,log_path,checkpoint_ids


def snapshot_from_log(path:Path)->dict[str,Any]:
    values={}
    checkpoints=[]
    tracepoints=[]
    current=None
    if path.exists():
        for line in path.read_text(encoding="latin-1",errors="replace").splitlines():
            marker=re.match(r"\s*OPENJ7_CHECKPOINT\s+([A-Za-z0-9_-]+)\s*$",line)
            if marker:
                current={"id":marker.group(1),"values":{}}
                checkpoints.append(current)
            m=re.search(r"OPENJ7_VALUE\s+([A-Z0-9_]+)=([0-9A-Fa-f]+)",line)
            if m:
                value=int(m.group(2),16)
                values[m.group(1)]=value
                if current is not None:
                    current["values"][m.group(1)]=value
            trace=re.search(r"OPENJ7_TRACE\s+([A-Za-z0-9_-]+)\s+(.+)",line)
            if trace:
                observed={
                    key:int(value,16)
                    for key,value in re.findall(r"([A-Z0-9_]+)=([0-9A-Fa-f]+)",trace.group(2))
                }
                if observed:
                    tracepoints.append({"id":trace.group(1),"values":observed})
    if checkpoints:
        values=checkpoints[-1]["values"]
    return {"values":values,"checkpoints":checkpoints,"tracepoints":tracepoints,"snapshot_complete":bool(values or tracepoints)}


def diff(before:dict[str,Any],after:dict[str,Any])->dict[str,dict[str,Any]]:
    left=before.get("values",before);right=after.get("values",after)
    return {key:{"before":left.get(key),"after":right.get(key)} for key in sorted(set(left)|set(right)) if left.get(key)!=right.get(key)}


def check(bin_path:Path,uv4:Path,project:Path|None)->dict[str,Any]:
    if not bin_path.is_file():raise FileNotFoundError(bin_path)
    size=bin_path.stat().st_size
    if size!=0x10000:raise ValueError(f"ожидался 64-КиБ reference BIN, найдено {size}")
    exe=uv4 if uv4.is_file() else Path(shutil.which("UV4.exe") or "")
    return {
        "schema": "openj7-emu-adapter-check/v1",
        "binary": str(bin_path.resolve()),
        "binary_sha256": sha256(bin_path),
        "binary_size": size,
        "keil_uv4": str(exe.resolve()) if exe.is_file() else None,
        "keil_cli_available": exe.is_file(),
        "project": str(project.resolve()) if project and project.is_file() else None,
        "project_available": bool(project and project.is_file() and project.stat().st_size > 0),
        "headless_command_supported": True,
        "execution_ready": bool(exe.is_file() and project and project.is_file() and project.stat().st_size > 0),
        "api": {
            "load": "validates image and stages an Intel HEX copy for Keil; source BIN remains unchanged",
            "set_ram": "writes explicit D/I/X bytes through debugger EVAL",
            "set_sfr": "maps named SFR via REG509.H then writes direct space",
            "set_port": "writes port latch; does not claim external pin stimulus",
            "set_vtreg": "sets supported C509-L analog inputs AIN0..AIN7 to 0..5 V",
            "start_pc": "allows a debugger-seeded entry only inside the mapped 64-KiB BIN window; does not prove natural reachability",
            "inject_interrupt": "requires explicit simulator VTREG signal expression; no synthetic PC jump is accepted",
            "run": "Keil SIGNAL twatch delay with configured project",
            "snapshot": "records selected RAM/SFR/ports, PC and Keil STATES cycle estimate through simulator log",
            "diff": "compares captured key/value maps",
        },
        "limitations": [
            "A Keil project and simulator target are required for execution; --check itself is headless and non-mutating.",
            "A port SFR write is not equivalent to an electrical pin/interrupt event.",
            "Keil STATES is an approximate instruction-state counter; simulated memory-system wait cycles are excluded.",
            "Simulator snapshots contain only selected fields; omitted state is unknown.",
            "start_pc changes debugger execution state and is only an instruction-level probe, not evidence that reset naturally reaches that code.",
        ],
    }


def _stage_project(project:Path,ini_path:Path,work_dir:Path,scenario_id:str)->Path:
    """Копирует только конфигурацию проекта и указывает ему новый debug INI."""
    safe_id=re.sub(r"[^A-Za-z0-9_-]+","_",scenario_id).strip("_")[:48] or "scenario"
    staged=work_dir/("openj7_"+safe_id+project.suffix)
    tree=ET.parse(project)
    root=tree.getroot()
    target=None
    for candidate in root.findall(".//Target"):
        name=candidate.findtext("TargetName",default="")
        if name=="Simulator":
            target=candidate
            break
    if target is None:
        raise ValueError("Keil project не содержит target с именем Simulator")
    device=target.findtext("./TargetOption/TargetCommonOption/Device",default="").strip()
    vendor=target.findtext("./TargetOption/TargetCommonOption/Vendor",default="").strip()
    if device.upper()=="C509-L" and vendor.lower()=="infineon":
        cpu=target.find("./TargetOption/TargetCommonOption/Cpu")
        dlls=target.find("./TargetOption/DllOption")
        if cpu is None or dlls is None:
            raise ValueError("target C509-L не содержит CPU/DLL-настроек для профиля Keil")
        cpu_parts=(cpu.text or "").split()
        for extension in ("MOD517DP","MOD517AU"):
            if extension not in cpu_parts:
                cpu_parts.append(extension)
        cpu.text=" ".join(cpu_parts)
        required_dlls={
            "SimDllName":"S8051.DLL",
            "SimDlgDll":"D500.DLL",
            "SimDlgDllArguments":"-p509",
            "TargetDllName":"S8051.DLL",
            "TargetDlgDll":"T500.DLL",
            "TargetDlgDllArguments":"-p509",
        }
        for tag,value in required_dlls.items():
            node=dlls.find(tag)
            if node is None:
                raise ValueError(f"target C509-L не содержит Keil-поле {tag}")
            node.text=value
    init=target.find("./TargetOption/DebugOption/SimDlls/InitializationFile")
    if init is None:
        raise ValueError("В target Simulator нет SimDlls/InitializationFile")
    init.text=str(ini_path)
    staged.parent.mkdir(parents=True,exist_ok=True)
    tree.write(staged,encoding="UTF-8",xml_declaration=True)

    options=project.with_suffix(".uvopt")
    if not options.is_file():
        options=project.with_suffix(".uvoptx")
    staged_options=staged.with_suffix(".uvopt")
    if options.is_file():
        opt_tree=ET.parse(options)
        opt_root=opt_tree.getroot()
        opt_target=None
        for candidate in opt_root.findall(".//Target"):
            if candidate.findtext("TargetName",default="")=="Simulator":
                opt_target=candidate
                break
        if opt_target is not None:
            sfile=opt_target.find(".//sIfile")
            if sfile is not None:sfile.text=str(ini_path)
        opt_tree.write(staged_options,encoding="UTF-8",xml_declaration=True)
    return staged


def execute(bin_path:Path,scenario:dict[str,Any],project:Path,uv4:Path,work_dir:Path,header:Path|None,timeout:int)->dict[str,Any]:
    bin_path=bin_path.resolve()
    project=project.resolve()
    uv4=uv4.resolve()
    work_dir=work_dir.resolve()
    header=header.resolve() if header is not None else None
    if not project.is_file() or project.stat().st_size==0:raise ValueError(f"Keil project отсутствует или пуст: {project}")
    if (
        not scenario.get("breakpoints")
        and not scenario.get("checkpoint_sequence")
        and not parse_int(scenario.get("single_step", 0))
        and "run_cycles" not in scenario
    ):
        raise ValueError(
            "для run нужен breakpoint, checkpoint_sequence, single_step или run_cycles"
        )
    exe=uv4 if uv4.is_file() else Path(shutil.which("UV4.exe") or "")
    if not exe.is_file():raise FileNotFoundError("UV4.exe не найден")
    ini_path,log_path=create_ini(scenario,bin_path,work_dir,header)
    staged_project=_stage_project(project,ini_path,work_dir,str(scenario.get("id","scenario")))
    # -j0 запрещает открытие µVision GUI; -d использует заданный debug session.
    cli_log=work_dir/(staged_project.stem+".cli.log")
    command=[str(exe),"-j0","-d",str(staged_project),"-tSimulator","-o",str(cli_log)]
    completed=subprocess.run(command,cwd=str(work_dir),capture_output=True,text=True,timeout=timeout,check=False)
    result={"command":command,"exit_code":completed.returncode,"stdout":completed.stdout,"stderr":completed.stderr,"project_source":str(project),"staged_project":str(staged_project),"ini":str(ini_path),"log":str(log_path),"cli_log":str(cli_log),"snapshot":snapshot_from_log(log_path)}
    if completed.returncode!=0:raise RuntimeError(f"Keil CLI завершился с кодом {completed.returncode}; подробности: {result}")
    return result


def execute_batch(bin_path:Path,scenarios:list[dict[str,Any]],project:Path,uv4:Path,work_dir:Path,header:Path|None,timeout:int=900)->list[dict[str,Any]]:
    """Выполняет короткие branch probes одним headless-процессом µVision."""
    bin_path=bin_path.resolve()
    project=project.resolve()
    uv4=uv4.resolve()
    work_dir=work_dir.resolve()
    header=header.resolve() if header is not None else None
    if not project.is_file() or project.stat().st_size==0:raise ValueError(f"Keil project отсутствует или пуст: {project}")
    exe=uv4 if uv4.is_file() else Path(shutil.which("UV4.exe") or "")
    if not exe.is_file():raise FileNotFoundError("UV4.exe не найден")
    ini_path,log_path,checkpoint_ids=create_batch_ini(scenarios,bin_path,work_dir,header)
    run_id=ini_path.stem.removeprefix(f"{bin_path.stem}_branch_batch_")
    staged_project=_stage_project(project,ini_path,work_dir,f"batch-{run_id}")
    cli_log=work_dir/(staged_project.stem+".cli.log")
    command=[str(exe),"-j0","-d",str(staged_project),"-tSimulator","-o",str(cli_log)]
    completed=subprocess.run(command,cwd=str(work_dir),capture_output=True,text=True,timeout=timeout,check=False)
    if completed.returncode!=0:
        raise RuntimeError(f"Keil batch CLI завершился с кодом {completed.returncode}; stdout={completed.stdout}; stderr={completed.stderr}; log={cli_log}")
    parsed=snapshot_from_log(log_path)
    snapshots={item["id"]:item.get("values",{}) for item in parsed.get("checkpoints",[])}
    results=[]
    for scenario in scenarios:
        marker=checkpoint_ids[str(scenario.get("id","unnamed"))]
        values=snapshots.get(marker,{})
        results.append({
            "exit_code":completed.returncode,
            "ini":str(ini_path),
            "log":str(log_path),
            "cli_log":str(cli_log),
            "staged_project":str(staged_project),
            "batch_id":run_id,
            "snapshot":{"values":values,"checkpoints":[],"snapshot_complete":bool(values)},
        })
    return results


def main()->int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=("check","plan","run"),nargs="?",default="check")
    parser.add_argument("--bin",type=Path,default=DEFAULT_BIN)
    parser.add_argument("--scenario",type=Path)
    parser.add_argument("--project",type=Path)
    parser.add_argument("--uv4",type=Path,default=DEFAULT_UV4)
    parser.add_argument("--header",type=Path,default=DEFAULT_HEADER)
    parser.add_argument("--work-dir",type=Path,default=DEFAULT_WORK_DIR)
    parser.add_argument("--out",type=Path,default=GENERATED/"emu-adapter.json")
    parser.add_argument("--timeout",type=int,default=120)
    args=parser.parse_args()
    if args.action=="check":
        result=check(args.bin,args.uv4,args.project)
    else:
        if not args.scenario:parser.error("для plan/run нужен --scenario JSON")
        scenario=json.loads(args.scenario.read_text(encoding="utf-8-sig"))
        if args.action=="plan":
            ini,log=create_ini(scenario,args.bin,args.work_dir,args.header)
            result={"schema":"openj7-emu-plan/v1","status":"planned-not-executed","ini":str(ini),"log":str(log),"binary_sha256":sha256(args.bin),"reason":"Генерация INI не является измерением; запуск требует --project."}
        else:
            if not args.project:parser.error("для run нужен непустой --project Keil")
            result=execute(args.bin,scenario,args.project,args.uv4,args.work_dir,args.header,args.timeout)
    write_json(args.out,result)
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return 0


if __name__=="__main__":
    try:raise SystemExit(main())
    except (OSError,ValueError,RuntimeError,json.JSONDecodeError,subprocess.TimeoutExpired) as exc:
        print(f"ERROR: {exc}",file=sys.stderr);raise SystemExit(2)
