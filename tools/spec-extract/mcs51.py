"""Декодер базового набора команд Intel MCS-51 для статического анализа."""

from __future__ import annotations

from typing import Any


# Таблица включает только подтверждённые C509-L interrupt vectors;
# промежутки между ними не являются неявными 8051-векторами.
C509_VECTOR_SLOTS = (
    (0x0000, "reset"),
    (0x0003, "external-0"),
    (0x000B, "timer-0"),
    (0x0013, "external-1"),
    (0x001B, "timer-1"),
    (0x0023, "serial-0"),
    (0x002B, "timer-2"),
    (0x0043, "adc"),
    (0x004B, "external-2"),
    (0x0053, "external-3"),
    (0x005B, "external-4"),
    (0x0063, "external-5"),
    (0x006B, "external-6"),
    (0x0083, "serial-1"),
    (0x0093, "compare-0-7"),
    (0x009B, "compare-timer-0"),
    (0x00A3, "compare-set"),
    (0x00AB, "compare-clear"),
    (0x00D3, "capture-10-17"),
    (0x00DB, "compare-timer-1"),
)


def _rel_target(next_pc: int, rel: int) -> int:
    signed = rel if rel < 0x80 else rel - 0x100
    return (next_pc + signed) & 0xFFFF


def _direct(address: int, mode: str, kind: str = "byte") -> dict[str, Any]:
    return {"address": address, "mode": mode, "kind": kind}


def decode(code: bytes, pc: int) -> dict[str, Any] | None:
    """Декодирует одну инструкцию; None означает обрезанный хвост образа."""
    if not 0 <= pc < len(code):
        return None
    op = code[pc]
    n = 1
    operands = ""
    flow = "normal"
    targets: list[int] = []
    accesses: list[dict[str, Any]] = []
    flags: list[str] = []
    mnemonic = "DB"
    b1 = code[pc + 1] if pc + 1 < len(code) else None
    b2 = code[pc + 2] if pc + 2 < len(code) else None

    def require(count: int) -> bool:
        return pc + count <= len(code)

    def imm(value: int) -> str:
        return f"#0x{value:02X}"

    def direct(value: int) -> str:
        return f"0x{value:02X}"

    # Страничные 11-битные переходы и вызовы.
    if op & 0x1F == 0x01 or op & 0x1F == 0x11:
        if not require(2):
            return None
        n = 2
        target = (((pc + 2) & 0xF800) | ((op & 0xE0) << 3) | b1) & 0xFFFF
        targets = [target]
        flow = "call" if op & 0x1F == 0x11 else "jump"
        mnemonic = "ACALL" if flow == "call" else "AJMP"
        operands = f"0x{target:04X}"
    elif op == 0x00:
        mnemonic = "NOP"
    elif op in (0x02, 0x12):
        if not require(3):
            return None
        n = 3
        target = (b1 << 8) | b2
        targets = [target]
        flow = "call" if op == 0x12 else "jump"
        mnemonic = "LCALL" if flow == "call" else "LJMP"
        operands = f"0x{target:04X}"
    elif op in (0x10, 0x20, 0x30):
        if not require(3):
            return None
        n = 3
        bit = b1
        target = _rel_target(pc + 3, b2)
        targets = [target]
        flow = "conditional"
        mnemonic = {0x10: "JBC", 0x20: "JB", 0x30: "JNB"}[op]
        operands = f"bit 0x{bit:02X},0x{target:04X}"
        mode = "RW" if op == 0x10 else "R"
        accesses.append(_direct(bit, mode, "bit"))
    elif op in (0x40, 0x50, 0x60, 0x70, 0x80):
        if not require(2):
            return None
        n = 2
        target = _rel_target(pc + 2, b1)
        targets = [target]
        flow = "jump" if op == 0x80 else "conditional"
        mnemonic = {0x40: "JC", 0x50: "JNC", 0x60: "JZ", 0x70: "JNZ", 0x80: "SJMP"}[op]
        operands = f"0x{target:04X}"
    elif op in (0x72, 0x82, 0x92, 0xA0, 0xA2, 0xB0, 0xB2):
        if not require(2):
            return None
        n = 2
        bit = b1
        mnemonic = {
            0x72: "ORL", 0x82: "ANL", 0x92: "MOV", 0xA0: "ORL",
            0xA2: "MOV", 0xB0: "ANL", 0xB2: "CPL",
        }[op]
        if op in (0x72, 0x82):
            operands = f"C,bit 0x{bit:02X}"
            accesses.append(_direct(bit, "R", "bit"))
        elif op in (0xA0, 0xB0):
            operands = f"C,/bit 0x{bit:02X}"
            accesses.append(_direct(bit, "R", "bit"))
        elif op == 0x92:
            operands = f"bit 0x{bit:02X},C"
            accesses.append(_direct(bit, "W", "bit"))
        elif op == 0xA2:
            operands = f"C,bit 0x{bit:02X}"
            accesses.append(_direct(bit, "R", "bit"))
        else:
            operands = f"bit 0x{bit:02X}"
            accesses.append(_direct(bit, "RW", "bit"))
    elif op == 0x73:
        mnemonic, operands, flow = "JMP", "@A+DPTR", "indirect"
    elif op == 0x74:
        if not require(2): return None
        n, mnemonic, operands = 2, "MOV", f"A,{imm(b1)}"
    elif op == 0x75:
        if not require(3): return None
        n, mnemonic, operands = 3, "MOV", f"{direct(b1)},{imm(b2)}"
        accesses.append(_direct(b1, "W"))
    elif 0x76 <= op <= 0x77:
        if not require(2): return None
        n, mnemonic, operands = 2, "MOV", f"@R{op & 1},{imm(b1)}"
    elif 0x78 <= op <= 0x7F:
        if not require(2): return None
        n, mnemonic, operands = 2, "MOV", f"R{op & 7},{imm(b1)}"
    elif op == 0x80:
        pass
    elif op in (0x83, 0x93):
        mnemonic, operands = "MOVC", "A,@A+PC" if op == 0x83 else "A,@A+DPTR"
        flags.append("computed-code-read")
    elif op == 0x84:
        mnemonic, operands = "DIV", "AB"
    elif op == 0x85:
        if not require(3): return None
        n, mnemonic, operands = 3, "MOV", f"{direct(b2)},{direct(b1)}"
        accesses.extend((_direct(b1, "R"), _direct(b2, "W")))
    elif 0x86 <= op <= 0x87:
        if not require(2): return None
        n, mnemonic, operands = 2, "MOV", f"{direct(b1)},@R{op & 1}"
        accesses.append(_direct(b1, "W"))
    elif 0x88 <= op <= 0x8F:
        if not require(2): return None
        n, mnemonic, operands = 2, "MOV", f"{direct(b1)},R{op & 7}"
        accesses.append(_direct(b1, "W"))
    elif op == 0x90:
        if not require(3): return None
        n, mnemonic, operands = 3, "MOV", f"DPTR,#0x{((b1 << 8) | b2):04X}"
    elif op == 0xA3:
        mnemonic, operands = "INC", "DPTR"
    elif op == 0xA4:
        mnemonic, operands = "MUL", "AB"
    elif op in (0xA6, 0xA7):
        if not require(2): return None
        n, mnemonic, operands = 2, "MOV", f"@R{op & 1},{direct(b1)}"
        accesses.append(_direct(b1, "R"))
    elif 0xA8 <= op <= 0xAF:
        if not require(2): return None
        n, mnemonic, operands = 2, "MOV", f"R{op & 7},{direct(b1)}"
        accesses.append(_direct(b1, "R"))
    elif op == 0xB3:
        mnemonic, operands = "CPL", "C"
    elif 0xB4 <= op <= 0xBF:
        n = 3 if op <= 0xB5 else 3
        if not require(n): return None
        target = _rel_target(pc + n, b2 if op <= 0xB5 or op >= 0xB8 else b2)
        targets, flow = [target], "conditional"
        if op == 0xB4:
            mnemonic, operands = "CJNE", f"A,{imm(b1)},0x{target:04X}"
        elif op == 0xB5:
            mnemonic, operands = "CJNE", f"A,{direct(b1)},0x{target:04X}"
            accesses.append(_direct(b1, "R"))
        elif op <= 0xB7:
            mnemonic, operands = "CJNE", f"@R{op & 1},{imm(b1)},0x{target:04X}"
        else:
            mnemonic, operands = "CJNE", f"R{op & 7},{imm(b1)},0x{target:04X}"
    elif op in (0xC0, 0xD0):
        if not require(2): return None
        n, mnemonic, operands = 2, ("PUSH" if op == 0xC0 else "POP"), direct(b1)
        accesses.append(_direct(b1, "R" if op == 0xC0 else "W"))
    elif op in (0xC2, 0xD2):
        if not require(2): return None
        n, mnemonic, operands = 2, ("CLR" if op == 0xC2 else "SETB"), f"bit 0x{b1:02X}"
        accesses.append(_direct(b1, "W", "bit"))
    elif op == 0xC3:
        mnemonic, operands = "CLR", "C"
    elif op == 0xD3:
        mnemonic, operands = "SETB", "C"
    elif op == 0xD5:
        if not require(3): return None
        n, mnemonic = 3, "DJNZ"
        target = _rel_target(pc + 3, b2)
        targets, flow = [target], "conditional"
        operands = f"{direct(b1)},0x{target:04X}"
        accesses.append(_direct(b1, "RW"))
    elif 0xD8 <= op <= 0xDF:
        if not require(2): return None
        n, mnemonic = 2, "DJNZ"
        target = _rel_target(pc + 2, b1)
        targets, flow = [target], "conditional"
        operands = f"R{op & 7},0x{target:04X}"
    elif op in (0xE0, 0xE2, 0xE3, 0xF0, 0xF2, 0xF3):
        mnemonic = "MOVX"
        dest = "A" if op in (0xE0, 0xE2, 0xE3) else "@DPTR" if op == 0xF0 else "@R0" if op == 0xF2 else "@R1"
        src = "@DPTR" if op == 0xE0 else "@R0" if op == 0xE2 else "@R1" if op == 0xE3 else "A"
        operands = f"{dest},{src}"
        flags.append("computed-xdata-read" if op in (0xE0, 0xE2, 0xE3) else "computed-xdata-write")
    else:
        # Алгоритмические группы с прямой/регистровой адресацией.
        if op in (0x22, 0x32):
            mnemonic, flow = ("RET" if op == 0x22 else "RETI"), "return"
        elif op in (0x03, 0x13, 0x23, 0x33, 0x04, 0x14, 0x24, 0x34,
                    0x44, 0x54, 0x64, 0x74, 0x84, 0x94, 0xA4, 0xB4,
                    0xC4, 0xD4, 0xE4, 0xF4):
            mnemonic = {
                0x03:"RR",0x13:"RRC",0x23:"RL",0x33:"RLC",0x04:"INC",0x14:"DEC",
                0x24:"ADD",0x34:"ADDC",0x44:"ORL",0x54:"ANL",0x64:"XRL",
                0x84:"DIV",0x94:"SUBB",0xA4:"MUL",0xC4:"SWAP",0xD4:"DA",
                0xE4:"CLR",0xF4:"CPL",
            }.get(op, "DB")
            operands = "A" if mnemonic not in ("DIV", "MUL") else "AB"
        elif 0x05 <= op <= 0x0F or 0x15 <= op <= 0x1F or 0x25 <= op <= 0x2F or 0x35 <= op <= 0x3F or 0x45 <= op <= 0x4F or 0x55 <= op <= 0x5F or 0x65 <= op <= 0x6F or 0x75 <= op <= 0x7F or 0x95 <= op <= 0x9F:
            group, low = op & 0xF0, op & 0x0F
            # Direct, @Ri, Rn variants share the low nibble encoding.
            group_names = {0x00:"INC",0x10:"DEC",0x20:"ADD",0x30:"ADDC",0x40:"ORL",0x50:"ANL",0x60:"XRL",0x90:"SUBB"}
            if group in group_names:
                mnemonic = group_names[group]
                if low == 5:
                    if not require(2): return None
                    n, operands = 2, f"A,{direct(b1)}" if group not in (0x00,0x10) else direct(b1)
                    accesses.append(_direct(b1, "RW" if group in (0x00,0x10) else "R"))
                elif low in (6,7):
                    operands = f"@R{low & 1}" if group in (0x00,0x10) else f"A,@R{low & 1}"
                elif low >= 8:
                    operands = f"R{low & 7}" if group in (0x00,0x10) else f"A,R{low & 7}"
        elif op in (0x42,0x52,0x62,0x43,0x53,0x63):
            if op in (0x43,0x53,0x63):
                if not require(3): return None
                n=3; d,val=b1,b2; mode="RW"
                mnemonic={0x43:"ORL",0x53:"ANL",0x63:"XRL"}[op]
                operands=f"{direct(d)},{imm(val)}"
            else:
                if not require(2): return None
                n=2; d=b1; mode="RW"
                mnemonic={0x42:"ORL",0x52:"ANL",0x62:"XRL"}[op]
                operands=f"{direct(d)},A"
            accesses.append(_direct(d,mode))
        elif 0x40 <= op <= 0x7F and op & 0x0F in (0x04,0x05,0x06,0x07):
            pass
        elif op in (0xA5,):
            mnemonic, operands = "DB", "0xA5"
            flags.append("reserved-or-device-specific")
        elif op in (0x00, 0x03, 0x04, 0x13, 0x14, 0x23, 0x33, 0x34,
                    0x43, 0x53, 0x63, 0x73, 0x83, 0x93, 0xA3, 0xB3,
                    0xC3, 0xC4, 0xD3, 0xD4, 0xE4, 0xF4):
            pass

    # Арифметические операции с непосредственным операндом в A.
    immediate_groups = {
        0x24:"ADD",0x34:"ADDC",0x44:"ORL",0x54:"ANL",0x64:"XRL",0x94:"SUBB",
    }
    if op in immediate_groups:
        if not require(2): return None
        n, mnemonic, operands = 2, immediate_groups[op], f"A,{imm(b1)}"

    # Специальные прямые перемещения и обмены.
    if op == 0xE5:
        if not require(2): return None
        n, mnemonic, operands = 2, "MOV", f"A,{direct(b1)}"
        accesses.append(_direct(b1, "R"))
    elif op == 0xF5:
        if not require(2): return None
        n, mnemonic, operands = 2, "MOV", f"{direct(b1)},A"
        accesses.append(_direct(b1, "W"))
    elif op in (0xE6,0xE7,0xF6,0xF7):
        mnemonic = "MOV"
        operands = ("A,@R0" if op==0xE6 else "A,@R1" if op==0xE7 else "@R0,A" if op==0xF6 else "@R1,A")
    elif 0xE8 <= op <= 0xEF:
        mnemonic, operands = "MOV", f"A,R{op & 7}"
    elif 0xF8 <= op <= 0xFF:
        mnemonic, operands = "MOV", f"R{op & 7},A"
    elif op == 0xC5:
        if not require(2): return None
        n, mnemonic, operands = 2, "XCH", f"A,{direct(b1)}"
        accesses.append(_direct(b1, "RW"))
    elif op in (0xC6,0xC7):
        mnemonic, operands = "XCH", f"A,@R{op & 1}"
    elif 0xC8 <= op <= 0xCF:
        mnemonic, operands = "XCH", f"A,R{op & 7}"
    elif op in (0xD6,0xD7):
        mnemonic, operands = "XCHD", f"A,@R{op & 1}"
    elif 0x08 <= op <= 0x0F:
        mnemonic, operands = "INC", f"R{op & 7}"
    elif 0x18 <= op <= 0x1F:
        mnemonic, operands = "DEC", f"R{op & 7}"
    elif op == 0xA5:
        mnemonic, operands = "DB", "0xA5"

    # Точные варианты битовой логики с операндом-инверсией не разделяют байт.
    if op in (0x22,0x32,0x00,0x90,0xA3,0xA4,0xB3,0xC3,0xD3,0xE4,0xF4):
        pass

    raw = code[pc:pc+n]
    if len(raw) != n:
        return None
    if mnemonic == "DB" and op not in (0xA5,):
        flags.append("unclassified-opcode")
        operands = f"0x{op:02X}"
    if flow == "conditional":
        flags.append("has-fallthrough")
    return {
        "address": pc,
        "bytes": raw,
        "mnemonic": mnemonic,
        "operands": operands,
        "flow": flow,
        "targets": targets,
        "direct_access": accesses,
        "decode_flags": flags,
    }


def vector_entries(code: bytes) -> list[dict[str, int | str]]:
    """Извлекает reset и interrupt slots C509-L с прямыми переходами."""
    result = []
    for address, name in C509_VECTOR_SLOTS:
        ins = decode(code, address)
        target = address
        if ins and ins["flow"] in ("jump", "call") and ins["targets"]:
            target = int(ins["targets"][0])
        result.append({"address": address, "name": name, "target": target})
    return result


def reachable_disassembly(code: bytes) -> tuple[list[dict[str, Any]], list[dict[str, int | str]]]:
    """Декодирует граф команд из reset и документированных C509-L vectors."""
    from collections import deque

    vectors = vector_entries(code)
    pending = deque(item["address"] for item in vectors)
    decoded: dict[int, dict[str, Any]] = {}
    while pending:
        pc = pending.popleft() & 0xFFFF
        while pc not in decoded:
            ins = decode(code, pc)
            if ins is None:
                break
            decoded[pc] = ins
            flow = ins["flow"]
            next_pc = (pc + len(ins["bytes"])) & 0xFFFF
            if flow in ("call", "conditional", "jump"):
                for target in ins["targets"]:
                    if target not in decoded:
                        pending.append(target)
                if flow == "call" or flow == "conditional":
                    if next_pc not in decoded:
                        pending.append(next_pc)
                break
            if flow in ("return", "indirect"):
                break
            pc = next_pc
    xrefs: dict[int, list[int]] = {}
    for ins in decoded.values():
        for target in ins["targets"]:
            xrefs.setdefault(target, []).append(ins["address"])
    rows = []
    for address in sorted(decoded):
        ins = decoded[address]
        ins["decode_flags"] = list(ins["decode_flags"])
        for target in ins["targets"]:
            ins["decode_flags"].append(f"target-L{target:04X}")
        if address in xrefs:
            ins["decode_flags"].append("xrefs:" + ",".join(f"{src:04X}" for src in sorted(xrefs[address])))
        rows.append(ins)
    return rows, vectors
