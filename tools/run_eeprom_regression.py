#!/usr/bin/env python3
"""Проверяет EEPROM на production ABI SDCC без физической микросхемы."""

import argparse
import json
from pathlib import Path
import shlex
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--production-dir', type=Path)
    parser.add_argument('--output-dir', type=Path, default=Path('build-eeprom-regression'))
    parser.add_argument('--timeout-ms', type=int, default=60000)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--driver', action='store_true')
    mode.add_argument('--delay-abi', action='store_true')
    args = parser.parse_args()
    if args.production_dir is not None:
        flags = json.loads((args.production_dir / 'compiler-flags.json').read_text(
            encoding='utf-8'))
    else:
        output = subprocess.check_output(
            ['make', '-s', 'print-sdcc-flags'], cwd=ROOT, text=True)
        flag_line = next(line for line in output.splitlines()
                         if line.startswith('SDCC_FLAGS='))
        flags = shlex.split(flag_line.split('=', 1)[1])
    args.output_dir.mkdir(parents=True, exist_ok=True)
    name = 'delay' if args.delay_abi else 'driver' if args.driver else 'store'
    source = f'tests/eeprom_{name}_ucsim_test.c'
    obj = args.output_dir / f'eeprom_{name}_test.rel'
    compiler = 'C:/Program Files/SDCC/bin/sdcc.exe'
    subprocess.run([compiler, *flags, '-c', '-o', str(obj), source], cwd=ROOT, check=True)
    image = args.output_dir / f'eeprom-{name}.ihx'
    subprocess.run([compiler, *flags, '-o', str(image), str(obj)], cwd=ROOT, check=True)
    subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
                    'tools/run_olt_ucsim.ps1', '-Image', str(image), '-Listing',
                    str(obj.with_suffix('.rst')), '-CheckName', f'EEPROM_{name}',
                    '-CpuType', '52', '-TimeoutMilliseconds', str(args.timeout_ms)],
                   cwd=ROOT, check=True)


if __name__ == '__main__':
    main()
