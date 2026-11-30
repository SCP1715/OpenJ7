#!/usr/bin/env python3
"""Проверка скомпонованного OpenJ7-RPD на uCsim 8052."""

import argparse
from pathlib import Path
import re
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", type=Path)
    parser.add_argument("--sim", default="C:/Program Files/SDCC/bin/s51.exe")
    args = parser.parse_args()
    files = ("ignition", "sensors", "hal", "fuel", "gtc", "calibration_fixed")
    symbols = {}
    for name in files:
        listing = (args.build / f"{name}.rst").read_text(encoding="utf-8")
        for address, symbol in re.findall(
            r"(?m)^\s*([0-9A-F]{6})\s+\d+\s+_(\w+):", listing
        ):
            symbols[symbol] = int(address, 16)

    commands = ["fill iram 0 0x7f 0", "fill xram 0xf400 0xfa0f 0",
                "set mem sfr 0xa8 0", "set mem sfr 0xd0 0", "set mem sfr 0xc8 0"]
    expected = []

    def write(space, address, *values):
        commands.append(f"set mem {space} {address:#x} " + " ".join(
            f"{value:#x}" for value in values))

    def byte_pair(value):
        return value & 255, value >> 8

    def call(name, first=0, stack_args=()):
        # ABI small-stack-auto. Остальные параметры лежат справа налево,
        # 16-битные слова и адрес возврата записываются младшим байтом вперёд.
        write("sfr", 0x82, *byte_pair(first))
        write("iram", 0x40, *stack_args, 0x00, 0x01)
        write("sfr", 0x81, 0x41 + len(stack_args))
        commands.append(f"run {symbols[name]:#x} 0x100")

    def check(expression, value, label):
        commands.append(f"expression /$ 0x45670000+({expression}&0xff)")
        expected.append((value, label))

    def check_bytes(space, addr, values, label):
        for offset, value in enumerate(values):
            check(f"{space}[{addr + offset:#x}]", value, f"{label} +{offset}")

    def timer(value):
        write("sfr", 0xCC, *byte_pair(value))

    call("HAL_Compare_Init")
    call("Ignition_Rotary_Reset")
    interval = 1000
    dwell = 1200
    advance = 40
    write("iram", symbols["dpkv_last_interval"], *byte_pair(interval))
    write("xram", symbols["g_ignition_dwell_ticks"], *byte_pair(dwell))
    write("xram", symbols["ignition_rpm_q4"], 0)
    write("xram", symbols["g_gtc_gbc_coordinate"], 0)
    write("xram", symbols["g_injector_compare_deadlines"], *range(10, 18))
    call("prepare_rotary_ignition", advance)
    check_bytes("xram", symbols["g_rotary_anchor"], [13, 43], "Опоры с шагом 180°")
    lead_q8 = 7 * 256 - (advance * 256) // 12
    image = (args.build / "OpenJ7-RPD.bin").read_bytes()
    split = image[0x9194]
    delay = lead_q8 * interval >> 8
    delayed = (lead_q8 + (split * 256) // 12) * interval >> 8
    assert delayed > delay
    coils = symbols["coil_events"]
    for rotor in range(2):
        edges = []
        capture = (0xFF00 + rotor * 30 * interval) & 0xFFFF
        timer(capture)
        call("Ignition_Rotary_Capture", capture, (rotor, *byte_pair(interval)))
        for channel, offset in ((rotor, delay), (rotor + 2, delayed)):
            end = (capture + offset) & 0xFFFF
            start = (end - dwell) & 0xFFFF
            check_bytes("xram", coils + 7 * channel,
                        (*byte_pair(start), *byte_pair(end), 1),
                        f"Ротор {rotor + 1}, катушка {channel + 1}")
            edges.extend(((offset - dwell, channel, 2), (offset, channel, 0)))
        for offset, channel, state in sorted(edges):
            timer((capture + offset) & 0xFFFF)
            call("HAL_Compare_Service")
            check(f"xram[{coils + 7 * channel + 4:#x}]", state, "Фронт катушки")

    write("rom", symbols["Map_Firing_Order"], 3, 2, 1, 4)
    call("prepare_rotary_ignition", advance)
    capture = 30000
    timer(capture)
    call("Ignition_Rotary_Capture", capture, (0, *byte_pair(interval)))
    check_bytes("xram", coils + 7 * 2 + 2,
                byte_pair(capture + delay), "После перестановки ведущая на канале 3")
    check_bytes("xram", coils + 2,
                byte_pair(capture + delayed), "После перестановки ведомая на канале 1")
    check_bytes("xram", symbols["g_injector_compare_deadlines"], range(10, 18),
                "Дедлайны форсунок")
    for slot, channel in enumerate((0, 2, 3, 1)):
        call("Sensors_Get_Firing_Order_Cylinder", slot)
        check("sfr[0x82]", channel, f"Канал форсунки для слота {slot}")

    # Воспроизводим квалифицированный фронт на опоре первого ротора.
    # Основной ISR берёт захват из CC3 со штатным сохранением регистров.
    call("Ignition_Rotary_Reset")
    call("prepare_rotary_ignition", advance)
    for channel in range(4):
        write("xram", coils + 7 * channel + 4, 0)
    for name in ("crank_diag_capture", "dpkv_previous_capture"):
        write("xram" if name.startswith("crank_diag") else "iram",
              symbols[name], *byte_pair(capture - interval))
    for name in ("crank_diag_interval", "dpkv_previous_interval"):
        write("xram" if name.startswith("crank_diag") else "iram",
              symbols[name], *byte_pair(interval))
    write("xram", symbols["crank_diag_phase"], 4)
    write("xram", symbols["crank_diag_tooth"], 11)
    write("iram", symbols["crank_tooth_in_revolution"], 12)
    for name in ("dpkv_capture_initialized", "dpkv_gap_seen"):
        commands.append(f"set mem bits {symbols[name]:#x} 1")
    write("sfr", 0xC6, *byte_pair(capture))
    timer(capture)
    call("Sensors_INT6_ISR")
    check(f"xram[{coils + 7 * 2 + 4:#x}]", 1, "Реальный путь INT6, ведущая")
    check(f"xram[{coils + 4:#x}]", 1, "Реальный путь INT6, ведомая")

    write("xram", symbols["ignition_rpm_q4"], 0xE0)
    write("xram", symbols["g_gtc_gbc_coordinate"], 0xF0)
    call("prepare_rotary_ignition", advance)
    high_split = image[0x9194 + 16 * 15 + 14]
    assert high_split != split
    check_bytes("xram", symbols["rotary_offset_q8"] + 2,
                byte_pair(lead_q8 + (high_split * 256) // 12), "Ячейка RPM × GBC")

    timer(45000)
    for channel in range(4):
        start = 47000 + 1000 * channel
        write("xram", symbols["g_injector_compare_deadlines"] + 2 * channel,
              *byte_pair(start))
    write("xram", symbols["g_injector_pulse_ticks"], *byte_pair(1200))
    call("HAL_Schedule_Events")
    for channel in range(4):
        start = 47000 + 1000 * channel
        check_bytes("xram", symbols["injector_events"] + 7 * channel,
                    (*byte_pair(start), *byte_pair(start + 1200), 1),
                    f"Импульс форсунки {channel + 1}")

    commands.extend(("state", "quit"))
    result = subprocess.run(
        [args.sim, "-t", "52", "-q", "-c", "-", str(args.build / "openj7-fixed.ihx")],
        input="\n".join(commands) + "\n",
        capture_output=True, text=True, timeout=30, check=True)
    observed = [int(value, 16) for value in re.findall(
        r"\$456700([a-f0-9]{2})(?![a-f0-9])", result.stdout)]
    if len(observed) != len(expected):
        raise AssertionError(f"Ответы uCsim {len(observed)}/{len(expected)}\n{result.stdout[-3000:]}")
    for value, (planned, label) in zip(observed, expected):
        if value != planned:
            raise AssertionError(f"{label}. Получено {value:#x}, ожидалось {planned:#x}")
    peak = int(re.search(r"Most value of stack pointer= (0x[0-9a-fA-F]+)",
                         result.stdout)[1], 16)
    assert 255 - peak >= 150, f"Запас стека {255 - peak} Б, SP {peak:#04x}"
    print(f"RPD production uCsim: PASS, {len(expected)} checks, SP {peak:#04x}, "
          f"stack headroom {255 - peak} bytes on tested paths")


if __name__ == "__main__":
    main()
