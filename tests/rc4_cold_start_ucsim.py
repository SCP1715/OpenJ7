"""Exercise the production reset vector without patching ROM or calling test stubs."""

import argparse
import shutil
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from rc4_safety_stack_ucsim import symbols_from_listing, symbols_from_map

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from ihx_to_bin import convert


def check(ok, message):
    if not ok:
        raise SystemExit(message)


def snapshot(output):
    memory = {}
    for address, row in re.findall(r"(?m)^0x([0-9a-f]+) +((?:[0-9a-f]{2} +)+)", output):
        for offset, value in enumerate(bytes.fromhex(row)):
            memory[int(address, 16) + offset] = value
    return memory


def exercise(sim, image, stages, data, marker_addr, stack, fill, cause, marker):
    commands = [
        f"fill iram 0 255 {fill}",
        f"fill xram 0xf3ff 0xffff {fill}",
        f"set mem xram {marker_addr} {marker}",
        f"set mem sfr 0xa9 {cause}",
        "pc 0",
    ]
    for address in stages.values():
        commands.append(f"break 0x{address:x}")
    for _ in stages:
        commands.extend(["step 1000000", "dump /h sfr 0xa8 0xa8",
                         f"dump /h iram 0x20 {stack - 1} 16", "dump /h iram 0xfe 0xff",
                         "dump /h xram 0xf3ff 0xf3ff", "dump /h xram 0xf400 0xffff 16"])
    commands.extend(["step 1", "dump /h sfr 0xa8 0xa8", "quit"])
    output = subprocess.run([sim, "-t", "517", "-q", "-c", "-", image.name], cwd=image.parent,
                            input="\n".join(commands) + "\n", capture_output=True,
                            text=True, timeout=20, check=True).stdout
    stops = re.split(r"Stop at 0x([0-9a-f]+):", output)[1:]
    context = f"fill={fill:#04x} IP0={cause:#04x} marker={marker:#04x}"
    check([int(pc, 16) for pc in stops[::2][:-1]] == list(stages.values()),
          f"{context}: wrong startup path {stops[::2]}")
    states = {}
    for name, section in zip(stages, stops[1::2]):
        mem = snapshot(section)
        label = f"{context} {name}"
        check(not mem[0xa8] & 0x80, f"{label}: EA enabled early")
        check((mem[0xfe], mem[0xff]) == (0xde, 0xad), f"{label}: stack guard")
        check(mem[0xf3ff] == fill, f"{label}: XRAM underrun")
        for addr in range(0xfa00, 0x10000):
            check(mem[addr] == fill, f"{label}: write outside workspace at {addr:#06x}")
        if name == "HAL_Init":
            check(mem[marker_addr] == marker, f"{label}: marker lost before HAL")
            continue
        if name == "cleared":
            for addr in range(0xf400, 0xfa00):
                check(mem[addr] == 0, f"{label}: not cleared at {addr:#06x}")
        else:
            expected = 60 if cause & 0x40 and marker != 0x55 else 0
            check(mem[data["g_hal_processor_reset"]] == expected, f"{label}: reset reason")
            check(mem[marker_addr] == 0, f"{label}: marker retained")
            check(all(mem[data["g_da10_diagnostic_status"] + i] == 255 for i in range(4)),
                  f"{label}: DA10 status")
        states[name] = {a: mem[a] for a in (*range(0x20, stack), *range(0xf400, 0xfa00))}
    check(snapshot(stops[-1])[0xa8] & 0x80, f"{context}: EA not enabled")
    for symbol, values in {"g_sensor_rpm_raw": [0, 0], "g_sensor_maf_airflow": [0, 0],
                           "g_lambda_measured_raw": [255], "g_lambda_correction": [0],
                           "g_wgdc_duty": [0], "g_olt_capture_mode": [0],
                           "g_stack_overflow": [0], "g_gtc_throttle_enrichment": [0]}.items():
        check([mem[data[symbol] + i] for i in range(len(values))] == values,
              f"{context}: invalid default {symbol}")
    return states


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bin", type=Path)
    parser.add_argument("--sim", default="C:/Program Files/SDCC/bin/s51.exe")
    args = parser.parse_args()
    sim = shutil.which(args.sim) or str(Path(args.sim).resolve())
    build = args.bin.parent
    image = args.bin.with_suffix(".ihx")
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / "check.bin"
        convert(image, copy)
        check(copy.read_bytes() == args.bin.read_bytes(), "BIN and IHX differ")
    link = build / "openj7-fixed.map"
    code = symbols_from_map(link, "C")
    data = symbols_from_map(link, "D")
    hal = build / "hal.rst"
    marker = symbols_from_listing(hal)["hal_reset_marker"]
    # Stop after the clear loop, before reset diagnostics repopulate XSEG.
    body = hal.read_text(encoding="utf-8").split("_HAL_Init:", 1)[1]
    read = re.search(r"(?m)^\s*([0-9A-F]{6}) .*mov\s+a,_HAL_IP0\b", body)
    check(read, "No reset cause read in HAL_Init")
    stages = {"HAL_Init": code["HAL_Init"], "cleared": int(read[1], 16),
              **{name: code[name] for name in ("Diagnostics_Init", "EEPROMStore_Load_All",
                                               "HAL_Interrupts_Enable")}}
    for cause, value in [(0, 0xa5), (0x40, 0x55), (0x40, 0xa5)]:
        reference = None
        for fill in (0, 0xa5, 0x5a):
            states = exercise(sim, image, stages, data, marker, code["s_SSEG"],
                              fill, cause, value)
            if reference is not None:
                for name, state in states.items():
                    diff = [hex(a) for a in state if state[a] != reference[name][a]]
                    check(not diff, f"{name}: retained RAM, addresses {diff[:20]}")
            reference = states
        print(f"{image.name} IP0={cause:#04x} marker={value:#04x}: PASS (3 RAM patterns)")


if __name__ == "__main__":
    main()
