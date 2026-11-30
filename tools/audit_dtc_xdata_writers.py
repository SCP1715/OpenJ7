#!/usr/bin/env python3
"""Обратный срез записей MOVX для байтов диагностики J7ESA."""

import argparse
from collections import defaultdict, deque
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / 'spec-extract'))
from mcs51 import reachable_disassembly


J7ESA_SHA256 = '64f8e9430e3b0063a4924a96699f10c58a6428f81c8f0ce8f2a009a46b606c7b'
# Проверенные по байтам начала/границы циклов. Применимы к одному образу.
REVIEWED_RANGES = [
    ([0x031F, 0x032B], 0xF8D7, 0xF8D8, '030A sets DPTR7; two INC DPL'),
    ([0x09D6, 0x09DA], 0xF966, 0xF96D, '09C2 + 2 * RAM43; RAM43 is 0..3'),
    ([0x0A6F, 0x0A73], 0xF96E, 0xF975, '0A64 + 2 * RAM43; RAM43 is 0..3'),
    ([0x1ACA], 0xF900, 0xF933, '1AC3 count 0x34'),
    ([0x1AD3], 0xF800, 0xF8FF, '1AD5 tests DPL after increment'),
    ([0x1EBE, 0xB511, 0xD0FA], 0xF4D2, 0xF511, 'three loops of 0x40 bytes'),
    ([0x24F9], 0xF932, 0xF932, '24F1 loads F933; 24F7 DEC DPL'),
    ([0x449E, 0xD0EE], 0xF4CA, 0xF4D1, 'eight mask bytes, cleared by byte or in loop'),
    ([0x44BC, 0x44C1, 0x4542], 0xF4D2, 0xF511, '64 steps, DPTR0'),
    ([0x44CC, 0x44DC, 0x453E, 0xC178, 0xD10D],
     0xF512, 0xF551, '64 steps, persistent status array'),
    ([0x4528, 0xC171, 0xD112], 0xF552, 0xF591, '64 steps, diagnostic timer array'),
    ([0xAE9B], 0xFD00, 0xFDFF, 'R0 starts at zero; DJNZ yields 256 writes'),
    ([0xB523, 0xB647], 0xF86B, 0xF86E, 'B starts at four'),
    ([0xB5FD, 0xB603], 0xF955, 0xF958, 'B5F3 + R1, loop ends when R1=4'),
    ([0xB62B], 0xF900, 0xF939,
     '12 * R1 + F932, R1 in 0..3. F932 is cleared or masked to 15; '
     'a write aliasing F932 at B62B is capped by the ROM table at 71E8 (max 21).'),
    ([0xC140, 0xC144, 0xC147, 0xC14A],
     0xF400, 0xF4FF, 'C113 initializes DPTR4; 64 entries of at most four bytes'),
    ([0xD208], 0xF601, 0xF700, 'D1FF plus 1..256 iterations of DJNZ R3'),
    ([0xD876], 0xF609, 0xF609, 'D840 initializes DPTR7 at F600; nine INC DPTR'),
    ([0xDA28], 0x0000, 0xF6FF,
     'D938 selects the TX buffer at F605. D9AD uses a received address below F400 '
     'and a length below 70h. These are the two callers of D9FE.'),
    ([0xDDE9, 0xDF97, 0xDFB5],
     0xF6F8, 0xF6FF, 'eight ROM-ID bytes, sole DDC2 caller DFA5'),
    ([0xDF59], 0x0000, 0xF3FF, 'DF65 terminates when DPH reaches F4'),
]

DIRECT_EFFECTS = {
    0x1950: 'zero', 0x1967: 'set bit 1', 0x1C67: 'zero',
    0x2A0D: 'set bit 2 or 3 from P1.3', 0x41C3: 'AND diagnostic mask',
    0x465C: 'replace bit 0', 0xB2BB: 'set bit 4', 0xB2C9: 'clear bit 4',
    0xB2DA: 'clear low nibble', 0xB3F5: 'set bit 2',
    0xB420: 'set bit 3', 0xB43B: 'set bit 1', 0xB467: 'set bit 0',
    0xD0D4: 'zero', 0xD0E0: 'zero',
}

UART_TX_ENTRIES = {0xC045, 0xC049, 0xC069, 0xC07E, 0xC097, 0xC0C2}
UART_TX_WRITES = (0xC052, 0xC075, 0xC08E, 0xC0B4, 0xC0DD)


def word_operand(row):
    return int(row['operands'].split('#', 1)[1], 16)


def writes(row, address):
    return any(item['kind'] == 'byte' and item['address'] == address
               and 'W' in item['mode'] for item in row['direct_access'])


def fallthrough(row):
    return (row['address'] + len(row['bytes'])) & 0xFFFF


def successors(row, follow_call):
    flow = row['flow']
    if flow in ('return', 'indirect'):
        return ()
    if flow == 'jump':
        return tuple(row['targets'])
    tail = (fallthrough(row),)
    if flow == 'conditional' or (flow == 'call' and follow_call):
        return (*row['targets'], *tail)
    return tail


def preserves_pointer(entry, rows):
    """Достаточный критерий. Функции с сохранением DPTR тоже могут дать False."""
    pending = [entry]
    seen = set()
    while pending:
        pc = pending.pop()
        if pc in seen:
            continue
        seen.add(pc)
        row = rows.get(pc)
        if row is None or row['flow'] == 'indirect':
            return False
        if (row['bytes'][0] in (0x90, 0xA3)
                or any(writes(row, a) for a in (0x82, 0x83, 0x92))):
            return False
        pending.extend(successors(row, follow_call=True))
    return True


def inverse_increment(high, low):
    if low is None:
        # При неизвестном младшем байте перенос возможен.
        return [(high, None)] if high is None else [(high, None), ((high - 1) & 255, None)]
    if high is not None and low == 0:
        high = (high - 1) & 255
    return [(high, (low - 1) & 255)]


def slice_writer(pc, target, rows, predecessors, call_returns, preserved, roots):
    """Ищет определения DPTR с учётом обеих ветвей и неизвестных входов."""
    pending = deque([(pc, target >> 8, target & 255)])
    seen = set()
    evidence, unresolved = set(), set()
    while pending:
        at, high, low = pending.popleft()
        if (at, high, low) in seen:
            continue
        seen.add((at, high, low))
        if len(seen) > 4000:
            unresolved.add((at, 'slice_limit'))
            break
        if at in roots or not predecessors[at]:
            unresolved.add((at, 'entry_pointer'))
        for prev in predecessors[at]:
            row = rows[prev]
            op = row['bytes'][0]
            if (prev, at) in call_returns:
                if not preserved[row['targets'][0]]:
                    unresolved.add((prev, 'call_may_change_pointer'))
                    continue
            if op == 0x90:
                value = word_operand(row)
                if ((high is None or value >> 8 == high)
                        and (low is None or value & 255 == low)):
                    evidence.add(prev)
                continue
            if op == 0xA3:
                pending.extend((prev, hi, lo) for hi, lo in inverse_increment(high, low))
                continue
            if writes(row, 0x92):
                unresolved.add((prev, 'pointer_bank_change'))
                continue
            if writes(row, 0x82):
                if op == 0x75 and low is not None and row['bytes'][2] != low:
                    continue
                if op in (0x05, 0x15) and low is not None:
                    pending.append((prev, high, (low + (1 if op == 0x15 else -1)) & 255))
                    continue
                low_before = None
            else:
                low_before = low
            if writes(row, 0x83):
                if op == 0x75 and high is not None and row['bytes'][2] != high:
                    continue
                high_before = None
            else:
                high_before = high
            pending.append((prev, high_before, low_before))
    return {'matching_definitions': sorted(f'0x{x:04X}' for x in evidence),
            'unresolved': [{'pc': f'0x{x:04X}', 'reason': why}
                           for x, why in sorted(unresolved)]}


def audit(binary, addresses=(0xF9C2, 0xF9C6)):
    instructions, vectors = reachable_disassembly(binary)
    rows = {row['address']: row for row in instructions}
    roots = {vector['address'] for vector in vectors}
    predecessors = defaultdict(set)
    call_returns = set()
    preserved = {}
    for row in instructions:
        for next_pc in successors(row, follow_call=True):
            predecessors[next_pc].add(row['address'])
        if row['flow'] == 'call':
            entry = row['targets'][0]
            if entry not in preserved:
                preserved[entry] = preserves_pointer(entry, rows)
            call_returns.add((row['address'], fallthrough(row)))
    writes_found = [row for row in instructions if row['bytes'][0] in (0xF0, 0xF2, 0xF3)]
    targets = {}
    for target in addresses:
        result = []
        for row in writes_found:
            pc = row['address']
            if row['bytes'][0] != 0xF0:
                report = {'matching_definitions': [], 'unresolved': [
                    {'pc': f'0x{pc:04X}', 'reason': 'paged_indirect_register'}]}
            else:
                report = slice_writer(pc, target, rows, predecessors, call_returns,
                                      preserved, roots)
            if report['matching_definitions'] or report['unresolved']:
                result.append({'pc': f'0x{pc:04X}', **report})
        targets[f'0x{target:04X}'] = result
    sha256 = hashlib.sha256(binary).hexdigest()
    reviewed = {}
    if sha256 == J7ESA_SHA256:
        if max(binary[0x71E8:0x7208]) != 21:
            raise ValueError('Изменился предел индекса таблицы детонации')
        for pcs, first, last, basis in REVIEWED_RANGES:
            for pc in pcs:
                if pc not in rows or rows[pc]['bytes'][0] != 0xF0:
                    raise ValueError(f'Проверенная MOVX не декодируется: {pc:04X}')
                reviewed[f'0x{pc:04X}'] = {
                    'range': [f'0x{first:04X}', f'0x{last:04X}'], 'basis': basis,
                }
        uart_tx_calls = [row['address'] for row in instructions
                         if row['flow'] in ('call', 'jump')
                         and not 0xC045 <= row['address'] < 0xC0E6
                         and UART_TX_ENTRIES.intersection(row['targets'])]
        if not uart_tx_calls or any(not 0xCD00 <= pc < 0xDC00 for pc in uart_tx_calls):
            raise ValueError('Найдена ссылка на запись ответа вне обработчиков протокола')
        for pc in UART_TX_WRITES:
            reviewed[f'0x{pc:04X}'] = {
                'kind': 'uart_reply_only',
                'basis': 'Writes via DPTR7. All externally referenced entry points '
                         'are called only by command handlers at CD00-DBFF.',
            }
        reviewed['0xCB2D'] = {
            'range': ['0xF700', '0xF90E'],
            'basis': 'UART0 RX, DPTR6. At most 128 received bytes from F700; '
                     'the highest alternate base established by HSP is F88F.',
        }
        for pc, effect in DIRECT_EFFECTS.items():
            reviewed[f'0x{pc:04X}'] = {'effect': effect}
        reviewed['0xC064'] = {
            'kind': 'host_supplied_address_only',
            'basis': 'D248/D93E use TX buffer. D9B3 passes address from received request.',
        }
        for target, candidates in targets.items():
            for row in candidates:
                if row['pc'] in reviewed:
                    row['review'] = reviewed[row['pc']]
    return {'sha256': sha256,
            'decoded_movx_writes': len(writes_found), 'targets': targets,
            'indirect_jumps': [f"0x{row['address']:04X}" for row in instructions
                               if row['flow'] == 'indirect'],
            'limits': ['C509 DPSEL changes and calls which may modify DPTR remain open.',
                       'Conditions are not used to eliminate paths.',
                       'A matching definition is a candidate destination, not a bit setter.',
                       'Reviewed address bounds apply to this ROM with stock calibrations.',
                       'Scope is normal autonomous execution; externally requested RAM writes '
                       'are not diagnostic producers.']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('image', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    binary = args.image.read_bytes()
    if len(binary) != 65536:
        raise ValueError('Нужен полный BIN J7ESA')
    result = audit(binary)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    for addr, rows in result['targets'].items():
        print(addr, 'candidates', len(rows), 'unresolved',
              sum(bool(row['unresolved']) for row in rows),
              'pending review', sum('review' not in row for row in rows))


if __name__ == '__main__':
    main()
