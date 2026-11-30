#!/usr/bin/env python3
"""Проверка входов для поведенческих схем без обращения к исходному BIN."""

import argparse
import json
import re
from pathlib import Path

from build_chm_pages import read_items


ALGORITHM = re.compile(r'<!-- SEMANTIC:algorithm:BEGIN -->(.*?)<!-- SEMANTIC:algorithm:END -->', re.S)
MNEMONICS = re.compile(r'\b(?:MOV|MOVX|MOVC|LCALL|LJMP|SJMP|JNB|JB|JBC|JZ|JNZ|JC|JNC|CJNE|DJNZ|CLR|SETB|SUBB|XRL|ANL|ORL|RET|RETI)\b', re.I)
BLOCK = re.compile(r'\bBB_[0-9A-F]+\b', re.I)
STEP = re.compile(r'^\s*\d+\.\s+', re.M)


def classify(item):
    match = ALGORITHM.search(item.body)
    algorithm = match.group(1) if match else ''
    return {
        'id': item.item_id,
        'module': item.module,
        'source': str(item.source),
        'algorithm_present': bool(match),
        'numbered_steps': len(STEP.findall(algorithm)),
        'contains_asm': bool(MNEMONICS.search(algorithm)),
        'contains_basic_blocks': bool(BLOCK.search(algorithm)),
        'requires_semantic_review': True,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    spec = args.root / 'docs/spec'
    ids = set(json.loads((spec / 'chm-prep-baseline.json').read_text(encoding='utf-8'))['cohort_item_ids'])
    rows = [classify(item) for item in read_items(spec, ids)]
    result = {
        'total': len(rows),
        'algorithm_missing': sum(not row['algorithm_present'] for row in rows),
        'asm_mnemonic': sum(row['contains_asm'] for row in rows),
        'basic_block': sum(row['contains_basic_blocks'] for row in rows),
        'note': 'Отсутствие мнемоник не доказывает полноту или верность поведенческой спецификации.',
        'items': rows,
    }
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f"items={result['total']} asm={result['asm_mnemonic']} basic-blocks={result['basic_block']} missing={result['algorithm_missing']}")


if __name__ == '__main__':
    main()
