#!/usr/bin/env python3
"""Проверяет DTC на том же ABI и объектах SDCC в отдельных uCsim-образах."""

import argparse
from pathlib import Path
import shlex
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--smoke-dir', type=Path, required=True)
    parser.add_argument('--output-dir', type=Path, default=Path('build-test-dtc-registry'))
    parser.add_argument('--test-source', type=Path,
                        default=Path('tests/dtc_registry_ucsim_test.c'))
    parser.add_argument('--check-name', default='DTC_Registry')
    parser.add_argument('--stack-reserve-bytes', type=int, default=0)
    parser.add_argument('--minimum-stack-bytes', type=int, default=150)
    parser.add_argument('--define', action='append', default=[],
                        help='Дополнительный макрос только для тестового entrypoint')
    parser.add_argument('--exclude-object', action='append', default=[],
                        help='Модуль, включённый непосредственно в тестовый entrypoint')
    parser.add_argument('--callee-save-alias', action='append', default=[],
                        help='Сохранить production ABI переименованного транспортного mock')
    parser.add_argument('--suite', action='store_true',
                        help='Выполнить все вынесенные DTC-тесты без потери покрытия smoke')
    args = parser.parse_args()
    if args.suite:
        excluded_modules = (
            'xram_bootloader', 'boost', 'heater', 'pump', 'purge',
            'maf_fallback_fill', 'openj7_metadata',
        )
        for name in ('registry', 'reset', 'idle', 'knock', 'knock_mapping',
                     'vss', 'crank_interval', 'injectors'):
            objects = [argument for module in excluded_modules
                       for argument in ('--exclude-object', module)]
            if name == 'crank_interval':
                objects += ['--exclude-object', 'sensors', '--exclude-object',
                            'diagnostics']
            subprocess.run([sys.executable, str(Path(__file__).resolve()),
                            '--smoke-dir', str(args.smoke_dir), '--output-dir',
                            str(args.output_dir / name), '--test-source',
                            f'tests/dtc_{name}_ucsim_test.c',
                            '--check-name', f'DTC_{name}', '--stack-reserve-bytes',
                            str(args.stack_reserve_bytes), '--minimum-stack-bytes',
                            str(args.minimum_stack_bytes), *objects], cwd=ROOT, check=True)
        return
    raw = subprocess.check_output(
        ['make', '-s', 'print-sdcc-flags', 'OPENJ7_TEST_STACK_GUARD=1',
         'EXTRA_SDCC_FLAGS=-DOPENJ7_TEST_DTC_MASK'], cwd=ROOT, text=True)
    flags = shlex.split(next(line.split('=', 1)[1] for line in raw.splitlines()
                             if line.startswith('SDCC_FLAGS=')))
    flags.extend('-D' + value for value in args.define)
    if args.callee_save_alias:
        index = flags.index('--callee-saves') + 1
        flags[index] += ',' + ','.join(args.callee_save_alias)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    compiler = 'C:/Program Files/SDCC/bin/sdcc.exe'
    obj = args.output_dir / 'dtc_registry_ucsim_test.rel'
    subprocess.run([compiler, *flags, '-c', '-o', str(obj),
                    str(args.test_source)], cwd=ROOT, check=True)
    # Берём только объекты фактической линковки.
    link = args.smoke_dir / 'openj7-stage3-calibration.lk'
    objects = [line for line in sorted(link.read_text().splitlines())
               if line.endswith('.rel') and Path(line).stem not in ['main', *args.exclude_object]]
    if not any(Path(path).stem == 'calibration_data' for path in objects):
        raise ValueError('DTC-тест должен использовать реальные калибровки')
    image = args.output_dir / 'dtc-registry.ihx'
    subprocess.run([compiler, *flags, '-o', str(image), str(obj), *objects],
                   cwd=ROOT, check=True)
    subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
                    'tools/run_olt_ucsim.ps1', '-Image', str(image), '-Listing',
                    str(obj.with_suffix('.rst')), '-CheckName', args.check_name,
                    '-CpuType', '52', '-StackReserveBytes',
                    str(args.stack_reserve_bytes), '-MinimumStackBytes',
                    str(args.minimum_stack_bytes),
                    *(['-XramResetScenario'] if args.test_source.name == 'xram_layout_ucsim_test.c' else [])], cwd=ROOT, check=True)


if __name__ == '__main__':
    main()
