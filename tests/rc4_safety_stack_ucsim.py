#!/usr/bin/env python3
"""Measures high-water stack use of production paths in uCsim."""

import argparse
from pathlib import Path
import re
import subprocess


RESET_SP: int
RETURN_LOW = 0x00
RETURN_HIGH = 0x01


def symbols_from_map(path: Path, kind: str) -> dict[str, int]:
    pattern = re.compile(
        rf"(?m)^{kind}:\s+([0-9A-F]{{8}})\s+_?(\w+)\b"
    )
    return {name: int(address, 16)
            for address, name in pattern.findall(path.read_text(encoding="utf-8"))}


def symbols_from_listing(path: Path) -> dict[str, int]:
    pattern = re.compile(r"(?m)^\s*([0-9A-F]{6})\s+\d+\s+_(\w+):")
    return {name: int(address, 16)
            for address, name in pattern.findall(path.read_text(encoding="utf-8"))}


def run_case(simulator: str, image: Path, commands: list[str]) -> tuple[int, str]:
    preamble = [
        "fill iram 0 0x7f 0",
        "fill xram 0xf400 0xffff 0",
        # Возврат тестируемой функции попадает в двухбайтный стоп-цикл,
        # Return into the two-byte stop loop so post-RET execution is excluded.
        "set mem rom 0x0100 0x80 0xfe",
        "set mem sfr 0xd0 0",
        "set mem sfr 0xa8 0",
    ]
    result = subprocess.run(
        [simulator, "-t", "517", "-q", "-c", "-", str(image)],
        input="\n".join(preamble + commands + ["state", "quit"]) + "\n",
        capture_output=True,
        text=True,
        timeout=8,
        check=True,
    )
    match = re.search(
        r"Most value of stack pointer=\s*0x([0-9a-fA-F]+)", result.stdout
    )
    if not match:
        raise RuntimeError(f"uCsim did not report SP high-water:\n{result.stdout[-3000:]}")
    if not re.search(r"CPU state= OK PC=\s*0x000100\b", result.stdout):
        raise RuntimeError(f"Test function did not return to stop loop:\n{result.stdout[-3000:]}")
    return int(match.group(1), 16), result.stdout


def direct_call(address: int, data_writes: list[tuple[int, list[int]]] | None = None,
                bit_writes: list[tuple[int, int]] | None = None,
                sfr_writes: list[tuple[int, list[int]]] | None = None) -> list[str]:
    commands = []
    for space, writes in (("iram", data_writes or []),
                          ("sfr", sfr_writes or [])):
        commands.extend(
            f"set mem {space} 0x{start:02x} "
            + " ".join(f"0x{value:02x}" for value in values)
            for start, values in writes
        )
    commands.extend(f"set mem bits 0x{address:02x} {value}"
                    for address, value in (bit_writes or []))
    commands.extend([
        f"set mem sfr 0x81 0x{RESET_SP + 2:02x}",
        f"set mem iram 0x{RESET_SP + 1:02x} 0x{RETURN_LOW:02x} 0x{RETURN_HIGH:02x}",
        f"pc 0x{address:04x}",
        "step 100000",
    ])
    return commands


def direct_interrupt(address: int, foreground_sp: int,
                     data_writes: list[tuple[int, list[int]]] | None = None,
                     bit_writes: list[tuple[int, int]] | None = None,
                     sfr_writes: list[tuple[int, list[int]]] | None = None) -> list[str]:
    commands = []
    for space, writes in (("iram", data_writes or []),
                          ("sfr", sfr_writes or [])):
        commands.extend(
            f"set mem {space} 0x{start:02x} "
            + " ".join(f"0x{value:02x}" for value in values)
            for start, values in writes
        )
    commands.extend(f"set mem bits 0x{bit:02x} {value}"
                    for bit, value in (bit_writes or []))
    # Hardware entry stores the interrupted PC on top of the live foreground stack.
    commands.extend([
        f"set mem sfr 0x81 0x{foreground_sp + 2:02x}",
        f"set mem iram 0x{foreground_sp + 1:02x} 0x00 0x01",
        f"pc 0x{address:04x}",
        "step 100000",
    ])
    return commands


def run_dpkv_recovery_test(simulator: str, image: Path,
                          code: dict[str, int], data: dict[str, int],
                          sensors: dict[str, int], fuel: dict[str, int],
                          hal: dict[str, int]) -> None:
    counter = sensors["dpkv_timeout"]
    bits = [sensors[name] for name in ("dpkv_capture_initialized", "dpkv_gap_seen")]
    runtime_state = fuel.get("fuel_runtime_state")
    lost_state = hal.get("hal_crank_signal_lost")
    rpm_address = data.get("g_sensor_rpm_raw")
    capture = sensors.get("sensor_process_capture")
    timeout = code.get("Sensors_DPKV_Process_Timeout")
    if None in (runtime_state, lost_state, rpm_address, capture, timeout):
        raise SystemExit("Missing symbols for DPKV recovery test")

    commands = [
        f"set mem xram 0x{rpm_address:04x} 0xff 0x1f",
        f"set mem xram 0x{runtime_state:04x} 0x34 0x12 0x56 0 0 0 0",
        f"set mem iram 0x{counter:02x} 1",
        "set mem sfr 0xb8 0x20",
        "set mem bits 0xc5 0",
        "set mem sfr 0x9a 0x04",
        "set mem sfr 0xd1 0",
    ]
    commands += direct_call(timeout)
    commands += [
        f"dump iram 0x{lost_state:02x} 0x{lost_state:02x}",
        f"dump xram 0x{rpm_address:04x} 0x{rpm_address + 1:04x}",
        f"dump xram 0x{runtime_state:04x} 0x{runtime_state + 1:04x}",
    ]
    for captured in (1000, 2000, 4000):
        commands += direct_call(
            capture,
            sfr_writes=[(0x82, [captured & 0xFF]),
                        (0x83, [captured >> 8])],
        )
    commands += [
        f"dump iram 0x{lost_state:02x} 0x{lost_state:02x}",
        *[f"dump bits 0x{bit:02x} 0x{bit:02x}" for bit in bits],
        f"dump iram 0x{counter:02x} 0x{counter:02x}",
        f"dump xram 0x{runtime_state:04x} 0x{runtime_state + 1:04x}",
    ]
    _, output = run_case(simulator, image, commands)

    lost_values = re.findall(
        rf"(?m)^0x{lost_state:02x}\s+([0-9a-fA-F]{{2}})\b", output
    )
    rpm_values = re.findall(
        rf"(?m)^0x{rpm_address:04x}\s+([0-9a-fA-F]{{2}})\s+"
        rf"([0-9a-fA-F]{{2}})\b", output
    )
    film_values = re.findall(
        rf"(?m)^0x{runtime_state:04x}\s+([0-9a-fA-F]{{2}})\s+"
        rf"([0-9a-fA-F]{{2}})\b", output
    )
    bit_values = [re.findall(rf"(?m)^0x{bit:02x}\s+([01])\b", output) for bit in bits]
    timeout_values = re.findall(rf"(?m)^0x{counter:02x}\s+([0-9a-fA-F]{{2}})\b", output)
    if (lost_values != ["01", "00"] or rpm_values[-1:] != [("00", "00")]
            or film_values != [("34", "12")] * 3
            or any(values[-1:] != ["1"] for values in bit_values) or timeout_values[-1:] != ["65"]):
        raise SystemExit(
            "DPKV timeout/recovery check failed: "
            f"lost={lost_values}, rpm={rpm_values}, film={film_values}, "
            f"bits={bit_values}, timeout={timeout_values}"
        )
    print("DPKV recovery: PASS (lost -> restored; RPM cleared; capture/gap rearmed; "
          "fuel-film sentinel unchanged)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, default=Path("build-rc4-safety-160"))
    parser.add_argument("--sim", default="C:/Program Files/SDCC/bin/s51.exe")
    args = parser.parse_args()
    image = args.build / "openj7-fixed.ihx"
    map_path = args.build / "openj7-fixed.map"
    if not image.is_file() or not map_path.is_file():
        raise SystemExit(f"Build artifacts not found under {args.build}")

    global RESET_SP
    mem = (args.build / "openj7-fixed.mem").read_text(encoding="ascii")
    RESET_SP = int(re.search(r"sp set to 0x([0-9a-fA-F]+)", mem)[1], 16)
    if 0xFF - RESET_SP <= 150:
        raise SystemExit("Required static stack capacity > 150 bytes")
    code = symbols_from_map(map_path, "C")
    data = symbols_from_map(map_path, "D")
    sensors = symbols_from_listing(args.build / "sensors.rst")
    hal = symbols_from_listing(args.build / "hal.rst")
    lambda_symbols = symbols_from_listing(args.build / "lambda.rst")
    fuel_symbols = symbols_from_listing(args.build / "fuel.rst")

    required_code = (
        "Fuel_Calculate", "Lambda_Calculate", "Sensors_INT6_ISR",
        "HAL_Timer1_ISR", "HAL_CCU_Compare_ISR",
        "Sensors_DPKV_Process_Timeout", "Knock_Process",
    )
    missing = [name for name in required_code if name not in code]
    if missing:
        raise SystemExit(f"Missing code symbols in map: {', '.join(missing)}")

    cases: list[tuple[str, list[str]]] = []
    for name in ("Fuel_Calculate", "Lambda_Calculate"):
        setup = []
        if "g_sensor_rpm_raw" in data:
            address = data["g_sensor_rpm_raw"]
            setup.append(f"set mem xram 0x{address:04x} 0x20 0x03")
        if "g_fuel_combined_fill" in data:
            address = data["g_fuel_combined_fill"]
            setup.append(f"set mem xram 0x{address:04x} 0x80 0x00")
        bit_setup = []
        if name == "Lambda_Calculate":
            measured = data.get("g_lambda_measured_raw")
            if measured is not None:
                setup.append(f"set mem xram 0x{measured:04x} 0x80")
            if "lambda_enabled" in lambda_symbols:
                bit_setup.append((lambda_symbols["lambda_enabled"], 1))
        cases.append((name, setup + direct_call(
            code[name], bit_writes=bit_setup)))
    cases.append(("Knock_Process", direct_call(code["Knock_Process"])))

    # The Timer1 path includes PWM, the 20-ms divider, and sensor ISR calls.
    timer_setup = [
        (0x8B, [0xCB]),
        (0x8D, [0xFA]),
        (0x88, [0x40]),
        (0xB0, [0x20]),
        (0xF8, [0x00]),
    ]
    timer_data = []
    for name, value in (("hal_boost_pwm_phase", 31),
                        ("hal_boost_pwm_threshold", 32),
                        ("hal_timer1_divider", 19)):
        if name in hal:
            timer_data.append((hal[name], [value]))
    cases.append(("HAL_Timer1_ISR+PWM", direct_call(
        code["HAL_Timer1_ISR"], data_writes=timer_data, sfr_writes=timer_setup)))

    ccu_setup = [(0xD1, [0x10]), (0xE8, [0x00]), (0xF6, [0x10]),
                 (0xE4, [0x00, 0x20])]
    if "g_ignition_active_dwell_ticks" in data:
        dwell = data["g_ignition_active_dwell_ticks"]
        ccu_setup.append((dwell, [0xA0, 0x00]))
    cases.append(("HAL_CCU_Compare_ISR", direct_call(
        code["HAL_CCU_Compare_ISR"], sfr_writes=ccu_setup)))

    # Use a qualified edge on an already synchronized 60-2 crank wheel.
    int6_data = []
    for name, values in (("dpkv_previous_capture", [0x00, 0x03]),
                         ("dpkv_previous_interval", [0xE8, 0x03]),
                         ("dpkv_last_interval", [0xE8, 0x03])):
        symbol = sensors.get(name)
        if symbol is not None:
            int6_data.append((symbol, values))
    int6_bits = [(sensors[name], 1) for name in
                 ("dpkv_capture_initialized", "dpkv_gap_seen") if name in sensors]
    int6_sfr = [(0xC6, [0xD0, 0x07]), (0xCC, [0xD0, 0x07]), (0xE8, [0x00])]
    cases.append(("Sensors_INT6_ISR", direct_call(
        code["Sensors_INT6_ISR"], data_writes=int6_data,
        bit_writes=int6_bits, sfr_writes=int6_sfr)))

    timeout_symbol = sensors.get("dpkv_timeout")
    timeout_case = direct_call(
        code["Sensors_DPKV_Process_Timeout"],
        data_writes=[(timeout_symbol, [1])] if timeout_symbol is not None else [],
        bit_writes=[(0xBD, 1), (0xC5, 0)],
        sfr_writes=[(0x9A, [0x04]), (0xD1, [0x00])],
    )
    cases.append(("DPKV timeout cleanup", timeout_case))

    print(f"Production fixed-layout IHX: {image}")
    # Сначала измеряем максимальный foreground-уровень, затем входим в ISR
    # с этим SP и моделируем два байта адреса, добавленные аппаратурой.
    fuel_foreground_peak, _ = run_case(
        args.sim, image, direct_call(code["Fuel_Calculate"])
    )
    # main() reserves one byte for production_map_surface before its loop.
    fuel_foreground_peak += 1
    nested_cases = [
        ("Timer1 ISR over main->Fuel_Calculate",
         direct_interrupt(code["HAL_Timer1_ISR"], fuel_foreground_peak,
                          data_writes=timer_data, sfr_writes=timer_setup)),
        ("CCU ISR over main->Fuel_Calculate",
         direct_interrupt(code["HAL_CCU_Compare_ISR"], fuel_foreground_peak,
                          sfr_writes=ccu_setup)),
        ("INT6 ISR over main->Fuel_Calculate",
         direct_interrupt(code["Sensors_INT6_ISR"], fuel_foreground_peak,
                          data_writes=int6_data, bit_writes=int6_bits,
                          sfr_writes=int6_sfr)),
    ]
    cases.extend(nested_cases)

    peaks = []
    for label, commands in cases:
        print(f"Measuring {label}...", flush=True)
        peak, _ = run_case(args.sim, image, commands)
        peaks.append((label, peak))

    int6_peak = next(peak for label, peak in peaks
                     if label == "INT6 ISR over main->Fuel_Calculate")
    timer1_peak = next(peak for label, peak in peaks
                       if label == "Timer1 ISR over main->Fuel_Calculate")
    ccu_over_timer1_peak, _ = run_case(
        args.sim, image,
        direct_interrupt(code["HAL_CCU_Compare_ISR"], timer1_peak,
                         sfr_writes=ccu_setup),
    )
    peaks.append(("high-priority CCU ISR over Timer1+PWM", ccu_over_timer1_peak))
    ccu_over_int6_peak, _ = run_case(
        args.sim, image,
        direct_interrupt(code["HAL_CCU_Compare_ISR"], int6_peak,
                         sfr_writes=ccu_setup),
    )
    peaks.append(("high-priority CCU ISR over INT6", ccu_over_int6_peak))

    worst_label, worst_sp = max(peaks, key=lambda item: item[1])
    used = worst_sp - RESET_SP
    capacity = 0xFF - RESET_SP
    remaining = capacity - used
    print("Production-image direct-path stack high-water (uCsim C517):")
    for label, peak in peaks:
        print(f"  {label}: SP=0x{peak:02X}, free-to-0xFF={0xFF - peak} bytes")
    print(f"Highest measured path: {worst_label}, SP=0x{worst_sp:02X}, "
          f"used={used}/{capacity} bytes, free={remaining} bytes")
    print("Note: C509 CCU/INT6 sources are entered directly; the C517 model "
          "does not schedule those peripherals as hardware interrupts.")
    run_dpkv_recovery_test(args.sim, image, code, data, sensors,
                           fuel_symbols, hal)
    if worst_sp >= 0x100:
        raise SystemExit("Stack wrapped past 0xFF")


if __name__ == "__main__":
    main()
