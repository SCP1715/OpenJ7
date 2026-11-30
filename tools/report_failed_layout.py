#!/usr/bin/env python3
"""Показывает бюджет скомпилированных сегментов, не создавая невалидный BIN."""

import argparse
import json
from pathlib import Path
import re

from gen_calibration import write_atomic
from gen_calibration_fixed import csv_text


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build-dir', type=Path, required=True)
    parser.add_argument('--baseline-dir', type=Path, required=True)
    args = parser.parse_args()
    failure = json.loads((args.build_dir / 'packing-failure.json').read_text(encoding='utf-8'))
    old = json.loads((args.baseline_dir / 'placement.json').read_text(encoding='utf-8'))
    verified = json.loads((args.baseline_dir / 'verification.json').read_text(encoding='utf-8'))
    details = json.loads(failure['error'][failure['error'].index('{'):])
    # Сравнение допустимо только при том же объёме зарезервированного startup.
    if failure['free_windows'][0][0] != old['startup_end']:
        raise ValueError('Startup изменён: нельзя переносить occupied-byte baseline')

    def sizes_by_name(layout):
        return {layout['functions'].get(area, area): size
                for area, size in layout['sizes'].items()}

    before, after = sizes_by_name(old), sizes_by_name(failure)
    if sum(before.values()) != sum(old['sizes'].values()) or sum(after.values()) != sum(failure['sizes'].values()):
        raise ValueError('Повторные имена функций требуют сравнения по модулям')
    rows = [{'function': name, 'before': before.get(name, 0),
             'after': after.get(name, 0),
             'delta': after.get(name, 0) - before.get(name, 0)}
            for name in sorted(before.keys() | after.keys())]
    delta = sum(row['delta'] for row in rows)
    occupied_required = verified['occupied_ihx_bytes'] + delta
    reserved = 65536 - sum(hi - lo for lo, hi in failure['free_windows'])
    allocator_required = reserved + sum(failure['sizes'].values())
    missing = [{'segment': area, 'function': failure['functions'].get(area, ''),
                'bytes': size} for area, size in details['not_placed']]
    # Это сумма секций объектов, не подмена финального .mem при failed link.
    xdata = 0
    for path in args.build_dir.glob('*.rel'):
        for _, size in re.findall(r'^A (XSEG|XISEG) size ([0-9A-F]+) ',
                                  path.read_text(encoding='ascii'), re.M):
            xdata += int(size, 16)
    result = {'link_success': False, 'bin_emitted': False,
              'baseline_occupied_bytes': verified['occupied_ihx_bytes'],
              'compiled_segment_delta': delta,
              'required_occupied_bytes_unlinked': occupied_required,
              'physical_shortfall': max(0, occupied_required - 65536),
              'required_allocator_bytes': allocator_required,
              'allocator_shortfall': max(0, allocator_required - 65536),
              'reserved_vector_holes': allocator_required - occupied_required,
              'unplaced_segments': len(missing),
              'unplaced_bytes': sum(row['bytes'] for row in missing),
              'fragmented_free_bytes': details['free_bytes'],
              'largest_fragment': max(hi - lo for lo, hi in details['free_windows']),
              'xdata_object_sections_bytes': xdata}
    write_atomic(args.build_dir / 'failed-memory-budget.json',
                 json.dumps(result, indent=2) + '\n')
    write_atomic(args.build_dir / 'segment-size-changes.csv', csv_text(rows))
    write_atomic(args.build_dir / 'unplaced-segments.csv', csv_text(missing))
    write_atomic(args.build_dir / 'reserved-free-windows.csv', csv_text([
        {'start': f'0x{lo:04X}', 'end_exclusive': f'0x{hi:05X}', 'bytes': hi - lo}
        for lo, hi in failure['free_windows']]))
    print(json.dumps(result))


if __name__ == '__main__':
    main()
