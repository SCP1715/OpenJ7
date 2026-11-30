#!/usr/bin/env python3
"""Проверяет оптимизированную арифметику на реальном ABI SDCC в uCsim."""

import argparse
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--production-dir', type=Path, required=True)
    parser.add_argument('--output-dir', type=Path, default=Path('build-test-rom-math'))
    parser.add_argument('--sdcc', default='C:/Program Files/SDCC/bin/sdcc.exe')
    args = parser.parse_args()
    flags = json.loads((args.production_dir / 'compiler-flags.json').read_text(encoding='utf-8'))
    if '--stack-auto' not in flags or '-DOPENJ7_FIXED_LAYOUT' not in flags:
        raise ValueError('Нужны флаги адресной production-сборки со stack-auto')
    args.output_dir.mkdir(parents=True, exist_ok=True)
    objects = []
    for source in ('tests/rom_math_ucsim_test.c', 'src/calibration.c', 'src/calibration_fixed.c'):
        obj = args.output_dir / (Path(source).stem + '.rel')
        subprocess.run([args.sdcc, *flags, '-c', '-o', str(obj), source], cwd=ROOT, check=True)
        objects.append(str(obj))
    image = args.output_dir / 'rom-math.ihx'
    subprocess.run([args.sdcc, *flags, '-o', str(image), *objects], cwd=ROOT, check=True)
    subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
                    'tools/run_olt_ucsim.ps1', '-Image', str(image), '-Listing',
                    str(args.output_dir / 'rom_math_ucsim_test.rst'),
                    '-CheckName', 'ROM_Math_Equivalent', '-CpuType', '52'], cwd=ROOT, check=True)


if __name__ == '__main__':
    main()
