#!/usr/bin/env python3
"""Выгружает проверенную раскладку и измеренные изменения размеров сегментов."""

import argparse
import json
from pathlib import Path
import re

from gen_calibration_fixed import csv_text
from gen_calibration import write_atomic


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build-dir', type=Path, required=True)
    parser.add_argument('--baseline-dir', type=Path, required=True)
    args = parser.parse_args()
    current = json.loads((args.build_dir / 'placement.json').read_text(encoding='utf-8'))
    old_path = args.baseline_dir / 'placement.json'
    if not old_path.exists():
        old_path = args.baseline_dir / 'packing-failure.json'
    old = json.loads(old_path.read_text(encoding='utf-8'))
    rows = []
    for name, size in current['sizes'].items():
        address = current['placement'][name]
        rows.append({'segment': name, 'function': current['functions'].get(name, ''),
                     'start': f'0x{address:04X}', 'end_exclusive': f'0x{address + size:05X}',
                     'bytes': size, 'manual': name in current['manual_placement']})
    rows.sort(key=lambda row: int(row['start'], 16))
    write_atomic(args.build_dir / 'code-segments.csv', csv_text(rows))
    windows = [{'start': f'0x{lo:04X}', 'end_exclusive': f'0x{hi:05X}', 'bytes': hi - lo}
               for lo, hi in current['free_windows'] if hi > lo]
    write_atomic(args.build_dir / 'free-windows.csv', csv_text(windows))
    # Номера сегментов сдвигаются после исключения тестовой функции.
    # Сравниваем имена функций вместе с модулем, а не порядковые номера.
    def by_function(layout):
        result = {}
        for area, size in layout['sizes'].items():
            function = layout['functions'].get(area, '')
            module = re.sub(r'_\d+$', '', area) if function else area
            result[(module, function)] = (area, size)
        return result

    previous, following = by_function(old), by_function(current)
    sizes = []
    for key in sorted(previous.keys() | following.keys()):
        old_area, before = previous.get(key, ('', 0))
        new_area, after = following.get(key, ('', 0))
        sizes.append({'segment': new_area or old_area, 'function': key[1],
                      'before': before, 'after': after, 'delta': after - before})
    write_atomic(args.build_dir / 'segment-size-changes.csv', csv_text(sizes))
    print(json.dumps({'allocatable_free': sum(row['bytes'] for row in windows),
                      'largest_free_window': max(row['bytes'] for row in windows),
                      'net_segment_delta': sum(row['delta'] for row in sizes)}))


if __name__ == '__main__':
    main()
