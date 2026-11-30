#!/usr/bin/env python3
"""Сохраняет проверяемые XREF всех include исходной J7ESA для остаточных DTC."""

import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import sys

from gen_calibration import write_atomic

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, required=True)
    parser.add_argument('--audit-csv', type=Path,
                        default=Path('tests/fixtures/dtc/asm-audit.csv'))
    parser.add_argument('--asm-dir', type=Path,
                        default=ROOT.parent / 'j7esa-v0.4.9-git/source')
    parser.add_argument('--reference-bin', type=Path,
                        help='Дополнительно сохранить bounded writer inventory эталонного BIN')
    args = parser.parse_args()
    with args.audit_csv.open(encoding='utf-8', newline='') as handle:
        entries = list(csv.DictReader(handle))
    sources = {}
    hashes = {}
    encodings = {}
    for path in sorted(args.asm_dir.glob('*.asm')):
        raw = path.read_bytes()
        try:
            decoded = raw.decode('utf-8')
            encodings[path.name] = 'utf-8'
        except UnicodeDecodeError:
            # В исходном архиве есть неописанный CP1251 байт 98h в комментарии.
            # Его экранируем только в отчёте; оригинальные байты не изменяем.
            decoded = raw.decode('cp1251', errors='backslashreplace')
            encodings[path.name] = 'cp1251/backslashreplace'
        sources[path.name] = decoded.splitlines()
        hashes[path.name] = hashlib.sha256(raw).hexdigest()
    if not sources:
        raise ValueError('Нет исходников ASM: аудит без доказательств запрещён')
    for entry in entries:
        symbols = entry['asm_symbols'].split(';')
        references = []
        for name, lines in sources.items():
            for number, line in enumerate(lines, 1):
                if any(symbol.lower() in line.lower() for symbol in symbols):
                    references.append({'file': name, 'line': number, 'text': line})
        if not references:
            raise ValueError(f"Нет XREF для {entry['dtc']}")
        entry['xrefs'] = references
    result = {'asm_directory': str(args.asm_dir.resolve()), 'source_sha256': hashes,
              'source_encodings': encodings,
              'scope': 'Selected CTP DTC; no explicit writer is not proof of no indirect writer',
              'entries': entries}
    write_atomic(args.output_dir / 'remaining-dtc-xrefs.json',
                 json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    if args.reference_bin is not None:
        sys.path.insert(0, str(ROOT / 'tools/spec-extract'))
        from mcs51 import reachable_disassembly
        binary = args.reference_bin.read_bytes()
        if len(binary) != 65536:
            raise ValueError('Нужен полный эталонный 64-КиБ BIN')
        instructions, _ = reachable_disassembly(binary)

        def writer_rows(address, kind):
            return [{'pc': f"0x{item['address']:04X}",
                     'bytes': item['bytes'].hex().upper(),
                     'instruction': item['mnemonic'] + ' ' + item['operands']}
                    for item in instructions
                    if any(access['address'] == address and access['kind'] == kind
                           and 'W' in access['mode'] for access in item['direct_access'])]

        indirect_source = []
        for name, lines in sources.items():
            for index, line in enumerate(lines):
                if re.search(r'\b(mov|inc|dec)\s+@R[01]\b|\b(xch|xchd)\b.*@R[01]\b',
                             line.split(';')[0], re.I):
                    indirect_source.append({'file': name, 'line': index + 1,
                                            'context': lines[max(0, index - 12):index + 3]})
        bounded = {
            'binary_sha256': hashlib.sha256(binary).hexdigest(),
            'reachable_instructions': len(instructions),
            'direct_bit_writers': {f'0x{address:02X}': writer_rows(address, 'bit')
                                   for address in (0x17, 0x19, 0x21, 0x29)},
            'whole_byte_writers': {f'0x{address:02X}': writer_rows(address, 'byte')
                                   for address in (0x22, 0x23, 0x24, 0x25)},
            'unresolved_indirect_control_flow': [f"0x{item['address']:04X}"
                                                 for item in instructions
                                                 if item['flow'] == 'indirect'],
            'indirect_idata_source_writes': indirect_source,
            'limitation': 'Direct writer inventory is not an absence proof: computed control flow '
                          'and indirect IDATA destination dataflow remain unresolved.'
        }
        write_atomic(args.output_dir / 'reference-bin-dtc-writers.json',
                     json.dumps(bounded, ensure_ascii=False, indent=2) + '\n')
        # Замыкаем IDATA-aliases по ранее побайтно проверенному source/BIN census.
        # Четыре XCH отсутствовали в старом census, поэтому сверяем их отдельно.
        owner = json.loads((ROOT / 'docs/spec/_generated/source-indirect-owner-audit.json')
                           .read_text(encoding='utf-8'))
        if owner['reference_bin_sha256'].upper() != bounded['binary_sha256'].upper():
            raise ValueError('Косвенный census относится к другому BIN')
        for source in owner['source_files']:
            if hashes[source['file']].upper() != source['sha256'].upper():
                raise ValueError('Исходник изменился после косвенного census')
        if any(bounded['direct_bit_writers'].values()):
            raise ValueError('Появилась прямая запись зарезервированного бита DTC')
        # Две MOV копируют ноль при запуске и очистке DTC. ANL может
        # только оставить прежние биты или сбросить их.
        reviewed_direct = {
            '0x22': ['0x193E', '0x41C9', '0xD054'],
            '0x23': ['0x1940', '0x41A6', '0xD056'],
            '0x24': ['0x1942', '0x41AD', '0xD058'],
            '0x25': ['0x1944', '0x41B4', '0xD05C'],
        }
        for address, pcs in reviewed_direct.items():
            if [row['pc'] for row in bounded['whole_byte_writers'][address]] != pcs:
                raise ValueError(f'Изменилась цепочка целобайтных записей {address}')
        sites = {(site['file'], site['line']): site for site in owner['sites']
                 if site['access'] in ('write', 'read-write')}
        extra = {('j7es.asm', 11615): (0xC0, 0xC0),
                 ('j7es.asm', 11623): (0xC1, 0xC1),
                 ('j7es.asm', 11634): (0xC2, 0xC2),
                 ('j7es_hsp_m.asm', 54): (0xB2, 0xB4)}
        reviewed = []
        for row in indirect_source:
            key = row['file'], row['line']
            if key in extra:
                if not re.search(r'\bxch\s+A,\s*@R0',
                                 sources[key[0]][key[1] - 1], re.I):
                    raise ValueError('Изменился отдельно проверенный XCH')
                ranges = [extra[key]]
                basis = 'XCH C0/C1/C2; HSP loop B2..B4, three zero swaps'
            elif key in sites and sites[key]['target_ranges']:
                site = sites[key]
                if not site['byte_verified_pcs']:
                    raise ValueError('Косвенная запись без source/BIN byte match')
                ranges = site['target_ranges']
                basis = site.get('resolution_basis', site['resolution'])
            else:
                raise ValueError(f'Новая неразрешённая косвенная запись: {key}')
            overlaps = any(low <= 0x25 and high >= 0x22 for low, high in ranges)
            if overlaps and key != ('j7es.asm', 4658):
                raise ValueError(f'Не доказано отсутствие runtime IDATA writer: {key}')
            reviewed.append({'file': key[0], 'line': key[1], 'ranges': ranges,
                             'basis': basis, 'overlaps_dtc_bytes': overlaps})
        write_atomic(args.output_dir / 'idata-producer-proof.json', json.dumps({
            'binary_sha256': bounded['binary_sha256'],
            'source_sha256': hashes, 'indirect_writes_reviewed': reviewed,
            'bit_writers': bounded['direct_bit_writers'],
            'whole_byte_writers': bounded['whole_byte_writers'],
            'conclusion': '0601/1171/1172/1600: no natural setter in selected J7ESA '
                          'source closure; sole overlapping indirect write clears startup RAM. '
                          'Direct whole-byte writes clear or AND masks; response lists read only.',
            'scope': 'Normal source-defined execution; excludes stack corruption, '
                     'external arbitrary memory modification and different firmware versions.'
        }, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'reviewed': len(entries),
                      'source_nonzero': sum(e['sensor_id'] != '0' for e in entries),
                      'pending_rom': sum(e['status'] == 'ported_pending_rom' for e in entries),
                      'inactive_source_zero': sum(e['sensor_id'] == '0' for e in entries),
                      'asm_files_searched': len(sources)}))


if __name__ == '__main__':
    main()
