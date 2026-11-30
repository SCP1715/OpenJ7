#!/usr/bin/env python3
"""Сохраняет точку достижения выбранного адреса IRAM после входа в main."""

import argparse
from pathlib import Path
import re
import subprocess

from gen_calibration import write_atomic


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build-dir', type=Path, required=True)
    parser.add_argument('--image', type=Path)
    parser.add_argument('--listing', type=Path)
    parser.add_argument('--watch-iram', type=lambda value: int(value, 0), default=0x65)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    listing = (args.listing or args.build_dir / 'main.rst').read_text(encoding='utf-8')
    entry = int(re.search(r'(?m)^\s*([0-9A-F]{6})\s+\d+\s+_main:', listing)[1], 16)
    finish = int(re.search(r'(?m)^\s*([0-9A-F]{6})\s+\d+\s+__sdcc_program_exit:', listing)[1], 16)
    # CRT предварительно пишет в IRAM; до main наблюдение включать нельзя.
    commands = ['pc 0x42', f'break 0x{entry:X}', 'run', f'clear 0x{entry:X}',
                f'break iram w 0x{args.watch_iram:X}', f'break 0x{finish:X}',
                'run', 'state', f'dump iram 0x3f 0x{args.watch_iram:X}', 'quit']
    result = subprocess.run(
        ['C:/Program Files/SDCC/bin/s51.exe', '-t', '52', '-q', '-c', '-',
         str(args.image or args.build_dir / 'openj7-stage3-calibration.ihx')],
        input='\n'.join(commands) + '\n', text=True, capture_output=True, timeout=10)
    if result.returncode:
        raise RuntimeError(result.stderr)
    write_atomic(args.output, result.stdout)
    print(result.stdout[result.stdout.rfind('Simulation started'):])


if __name__ == '__main__':
    main()
