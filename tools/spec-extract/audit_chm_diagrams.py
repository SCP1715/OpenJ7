#!/usr/bin/env python3
"""Проверяет размеры каждого опубликованного PNG когорты CHM."""

from __future__ import annotations

import argparse
import json
import re
import struct
from pathlib import Path

from sync_clean_diagram_assets import expected_files


def audit(manifest: Path, baseline: Path, limit: float) -> dict:
    data = json.loads(manifest.read_text(encoding='utf-8'))
    cohort = set(json.loads(baseline.read_text(encoding='utf-8'))['cohort_item_ids'])
    files = expected_files(manifest, data)
    images = []
    ids = set()
    for name, path in sorted(files.items()):
        item_id = re.sub(r'-part\d+$', '', Path(name).stem)
        ids.add(item_id)
        with path.open('rb') as stream:
            header = stream.read(24)
        width, height = struct.unpack('>II', header[16:24])
        if not width or not height:
            raise ValueError(f'Empty image dimensions: {path}')
        images.append({'id': item_id, 'file': name, 'width': width, 'height': height,
                       'ratio': round(width / height, 4), 'wide': width / height > limit})
    return {'cohort_count': len(cohort), 'represented_count': len(cohort & ids),
            'missing_ids': sorted(cohort - ids), 'unexpected_ids': sorted(ids - cohort),
            'image_count': len(images), 'wide_image_count': sum(x['wide'] for x in images),
            'wide_item_count': len({x['id'] for x in images if x['wide']}),
            'threshold': limit, 'images': images}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest', type=Path, required=True)
    parser.add_argument('--baseline', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--limit', type=float, default=3.0)
    args = parser.parse_args()
    result = audit(args.manifest.resolve(), args.baseline.resolve(), args.limit)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f"Items {result['represented_count']}/{result['cohort_count']}; "
          f"wide items {result['wide_item_count']}; wide images {result['wide_image_count']}/{result['image_count']}.")
    return 1 if result['missing_ids'] or result['unexpected_ids'] else 0


if __name__ == '__main__':
    raise SystemExit(main())
