#!/usr/bin/env python3
"""Читает структуру CTM/.j7 по сериализатору CtpMaps и примерам."""

from __future__ import annotations

import argparse
import struct
import sys
from pathlib import Path
from typing import Any

from _common import GENERATED, write_json


XOR_KEY = 0x28A6FBB8
HEADER_SIZE = 22
TYPE_NAMES = {0:"folder",1:"1d-map",2:"2d-map",3:"scalar",4:"flags",5:"identification"}
ELEMENT_SIZES = {0:1,1:1,2:2,3:2,4:2,5:2,6:2}


def _fixed_string(buf: bytes, pos: int, width: int) -> tuple[str,int]:
    if pos >= len(buf): raise ValueError("строка начинается за концом файла")
    size=buf[pos]
    if size>width: raise ValueError(f"длина строки {size} превышает поле {width}")
    raw=buf[pos+1:pos+1+width]
    if len(raw)<width: raise ValueError("усечённое строковое поле")
    return raw[:size].decode("cp1251",errors="replace"),pos+1+width


def _u16(buf:bytes,pos:int)->int:return struct.unpack_from("<H",buf,pos)[0]
def _u32(buf:bytes,pos:int)->int:return struct.unpack_from("<I",buf,pos)[0]
def _f64(buf:bytes,pos:int)->float:return struct.unpack_from("<d",buf,pos)[0]


def parse_file(path: Path) -> dict[str, Any]:
    data=path.read_bytes()
    result:dict[str,Any]={"path":str(path.resolve()),"size_bytes":len(data),"magic":data[:3].decode("ascii","replace"),"sha256":__import__("hashlib").sha256(data).hexdigest().upper(),"records":[],"warnings":[]}
    if len(data)<HEADER_SIZE or data[:3]!=b"CTM":
        result["supported_container"]=False
        result["warnings"].append("Не распознан заголовок CTM; содержимое сохранено как непрозрачный пример.")
        return result
    vhi,vlo=data[3],data[4]
    olt=(vhi==1)
    pos=HEADER_SIZE+(35 if vhi==7 else 0)
    result.update({"supported_container":True,"version":{"major":vhi,"minor":vlo},"header":{"bytes":HEADER_SIZE,"opaque_byte_5":data[5],"opaque_u32_le_at_6":_u32(data,6),"opaque_bytes_10_21":data[10:22].hex(" ").upper()},"payload_profile":"openolt" if olt else "ctp"})
    index=0
    while pos<len(data):
        start=pos
        try:
            name,pos=_fixed_string(data,pos,64)
            if pos+4>len(data):raise ValueError("неполный общий заголовок записи")
            level,kind=data[pos],data[pos+1]
            length=_u16(data,pos+2)
            payload_start=pos+4
            end=payload_start+length
            if end>len(data):raise ValueError(f"payload length {length} выходит за EOF")
            payload=data[payload_start:end]
            record={"index":index,"file_offset":f"0x{start:08X}","name":name,"level":level,"type":kind,"type_name":TYPE_NAMES.get(kind,"unknown"),"record_length":length,"payload_offset":f"0x{payload_start:08X}","payload_sha256":__import__("hashlib").sha256(payload).hexdigest().upper()}
            if kind==0:
                record["payload_bytes_uninterpreted"]=length
            elif kind in (1,2,3,4,5):
                if len(payload)<4:raise ValueError("короткий payload: нет compare id")
                record["compare_id"]=f"0x{_u32(payload,0):08X}"
                if kind in (1,2,3):
                    if len(payload)<8:raise ValueError("короткий payload: нет адреса")
                    encoded=_u32(payload,4)
                    addr=encoded if olt else encoded^XOR_KEY
                    record["address_stored"] = f"0x{encoded:08X}"
                    record["address_decoded"] = f"0x{addr:08X}"
                    shift=4 if olt else 8
                    record["opaque_prefix_bytes"]=payload[8:8+shift].hex(" ").upper()
                    value_offset=8+shift
                    if kind==3:
                        record["dimensions"]="scalar"
                        record["shape"]="0D"
                        if len(payload)>value_offset+16+17:
                            record["units"]=_fixed_string(payload,value_offset,16)[0]
                            record["lower_limit"]=_f64(payload,value_offset+17)
                            record["upper_limit"]=_f64(payload,value_offset+25)
                            record["const_type"]=payload[value_offset+33]
                            record["precision"]=payload[value_offset+34]
                            element_size=ELEMENT_SIZES.get(record["const_type"])
                            record["element_size_bytes_candidate"]=element_size
                            record["table_size_bytes_candidate"]=element_size
                    elif kind==1:
                        xunits,pos2=_fixed_string(payload,value_offset,32)
                        units,pos3=_fixed_string(payload,pos2,32)
                        x_table,pos4=_fixed_string(payload,pos3,255)
                        x_points=_u16(payload,pos4)
                        shift_mask=_u16(payload,pos4+2)
                        x_start=_f64(payload,pos4+4)
                        x_end=_f64(payload,pos4+12)
                        y_start=_f64(payload,pos4+21)
                        y_end=_f64(payload,pos4+29)
                        const_type=payload[pos4+4+16+1+16+1]
                        element_size=ELEMENT_SIZES.get(const_type)
                        record.update({"shape":"1D","dimensions":"x","x_units":xunits,"y_units":units,"x_axis_table":x_table,"x_points":x_points,"shift_mask":shift_mask,"x_start":x_start,"x_end":x_end,"y_start":y_start,"y_end":y_end,"const_type":const_type,"element_size_bytes_candidate":element_size,"table_size_bytes_candidate":x_points*element_size if element_size else None})
                    else:
                        xunits,p1=_fixed_string(payload,value_offset,32)
                        units,p2=_fixed_string(payload,p1,32)
                        zunits,p3=_fixed_string(payload,p2,32)
                        xtable,p4=_fixed_string(payload,p3,255)
                        ztable,p5=_fixed_string(payload,p4,255)
                        x_points=_u16(payload,p5)
                        shift_mask=_u16(payload,p5+2)
                        z_points=payload[p5+4]
                        # Offset of const_type after x bounds, flags, limits and z bounds.
                        const_pos=p5+5+16+1+16+1+16+1
                        const_type=payload[const_pos]
                        element_size=ELEMENT_SIZES.get(const_type)
                        record.update({"shape":"2D","dimensions":"x,z","x_units":xunits,"y_units":units,"z_units":zunits,"x_axis_table":xtable,"z_axis_table":ztable,"x_points":x_points,"z_points":z_points,"shift_mask":shift_mask,"const_type":const_type,"element_size_bytes_candidate":element_size,"table_size_bytes_candidate":x_points*z_points*element_size if element_size else None})
                elif kind in (4,5):
                    addrs=[_u32(payload,4+i*4) for i in range(8)]
                    if not olt and addrs: addrs[0]^=XOR_KEY
                    record["address_entries_decoded"]=[f"0x{x:08X}" for x in addrs]
                    record["address_entries_nonempty"]=[x for x in record["address_entries_decoded"] if x not in ("0x00000000","0xFFFFFFFF")]
                    record["shape"]="flags/bitfields" if kind==4 else "identification-fields"
            else:
                record["payload_bytes_uninterpreted"]=length
            result["records"].append(record)
            index+=1
            pos=end
        except (ValueError,IndexError,struct.error) as exc:
            result["warnings"].append(f"Запись {index} по 0x{start:X} не разобрана: {exc}")
            break
    result["record_count"]=len(result["records"])
    result["trailing_bytes"]=len(data)-pos
    if result.get("supported_container"):
        counts:dict[str,int]={}
        for record in result["records"]:
            key=record["type_name"]
            counts[key]=counts.get(key,0)+1
        ordinary=(vhi,vlo)==(3,1)
        result["format_analysis"]={
            "profile":"ordinary-ctp-3.1" if ordinary else ("openolt-1.0" if (vhi,vlo)==(1,0) else "unverified"),
            "header_bytes":HEADER_SIZE,
            "records_start_offset":HEADER_SIZE+(35 if vhi==7 else 0),
            "record_count_by_type":counts,
            "record_framing":"byte-counted Windows-1251 name + level/type + uint16-le payload length + payload",
            "record_values_embedded":False,
            "cell_values_source":"separately bound firmware image; .j7 is metadata",
            "ordinary_address_encoding":"stored_u32_le = decoded_address XOR 0x28A6FBB8" if ordinary else "profile-dependent",
            "ordinary_record_tail":{"size_bytes":2,"semantics":"opaque Cs field; checksum algorithm and coverage unverified"} if ordinary else None,
            "global_checksum":{"present_in_observed_profile":False,"verified":False,"note":"No global checksum field was identified in the inspected CTM 3.1 header/container."},
            "warnings":["Opaque header/prefix/reserved fields remain uninterpreted.","A copied record tail is not evidence that a modified record passes CTP checksum validation."]
        }
    return result


def main()->int:
    work=Path(__file__).resolve().parents[2]
    default_sample=work.parent/"j7esa-v0.4.9-git"/"source"/"map"/"j7esa_v0.4.9.j7"
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files",nargs="*",type=Path,help=".j7/.j5/.b54 файлы; по умолчанию pinned .j7")
    parser.add_argument("--out",type=Path,default=GENERATED/"j7_structure.json")
    args=parser.parse_args()
    paths=args.files or [default_sample]
    reports=[parse_file(path) for path in paths]
    model={"schema":"openj7-ctp-container-analysis/v1","sources":["cmgt/ecusystems CtpMaps: CTM header/record layout and CTP-to-OpenOLT field adjustments","pinned .j7 sample files"],"xor_key":f"0x{XOR_KEY:08X}","files":reports,"limitations":["Some opaque header and record fields are retained but not assigned semantics.","Record cell counts describe metadata dimensions; they do not prove BIN address validity or calibration consumers.","Unsupported .j5/.b54 signatures are listed as opaque rather than coerced into CTM."]}
    write_json(args.out,model)
    count=sum(x["record_count"] for x in reports)
    print(f"OK: {len(reports)} files, {count} CTM records -> {args.out}")
    return 0


if __name__=="__main__":
    try: raise SystemExit(main())
    except (OSError,ValueError) as exc:
        print(f"ERROR: {exc}",file=sys.stderr); raise SystemExit(2)
