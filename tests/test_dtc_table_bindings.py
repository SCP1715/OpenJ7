import re
import csv
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CTP_CODES = (
    '0335 1610 1603 0135 0340 1612 0603 0601 '
    '0562 1171 0112 0117 0131 0122 0102 0327 '
    '0563 1172 0113 0118 0132 0123 0103 0328 '
    '0325 1600 3999 0134 0172 0171 0501 0505 '
    '1611 1602 0337 0338 1514 1513 1509 0300 '
    '0201 0202 0203 0204 0261 0264 0267 0270 '
    '0262 0265 0268 0271 0443 1426 1425 1410 '
    '0480 1541 1501 1502 0301 0302 0303 0304'
).split()


def current_bindings():
    source = (ROOT / 'src/diagnostics.c').read_text(encoding='utf-8')
    header = (ROOT / 'inc/diagnostics.h').read_text(encoding='utf-8')
    macros = dict(re.findall(r'#define\s+(\w+)\s+0x([0-9A-Fa-f]+)u', source + header))
    tokens = re.search(r'dtc_eeprom_codes\[.*?\]\s*=\s*\{(.*?)\};', source, re.S)[1]
    codes = [int(macros[token.strip()], 16) for token in tokens.split(',')]
    values = re.search(r'dtc_mask_positions\[.*?\]\s*=\s*\{(.*?)\};', source, re.S)[1]
    positions = [int(value.strip().rstrip('u')) for value in values.split(',')]
    return codes, positions


class DTCBindingsTest(unittest.TestCase):
    def test_all_64_ctp_codes_have_registry_positions(self):
        codes, positions = current_bindings()
        self.assertEqual(set(positions), set(range(64)))
        self.assertEqual(set(codes[5:]), {int(code, 16) for code in CTP_CODES})

    def test_source_zero_entries_are_not_runtime_monitors(self):
        source = (ROOT / 'src/diagnostics.c').read_text(encoding='utf-8')
        count = int(re.search(r'#define DTC_MONITOR_CODE_COUNT (\d+)u', source)[1])
        codes, _ = current_bindings()
        with (ROOT / 'tests/fixtures/dtc/monitor-bindings.csv').open(encoding='utf-8', newline='') as handle:
            entries = list(csv.DictReader(handle))
        self.assertEqual(len(entries), 17)
        inactive = {int(entry['dtc'], 16) for entry in entries if entry['sensor_id'] == '0'}
        self.assertEqual(count, 52)
        # Индексы EEPROM сохраняются у обоих позднее перенесённых мониторов.
        runtime = set(range(count)) | {56, 59}
        self.assertEqual({code for slot, code in enumerate(codes)
                          if slot not in runtime}, inactive)
        self.assertEqual(len(runtime) - 5, 49)
        self.assertEqual(len(inactive), 15)
        self.assertIn('(slot) < DTC_MONITOR_CODE_COUNT', source)
        self.assertIn('DTC_SENSOR_ID(index) == OPENJ7_DTC_SENSOR_NONE', source)
        self.assertIn('DTC_SENSOR_ID(slot) == OPENJ7_DTC_SENSOR_NONE', source)
    def test_every_producer_uses_its_original_ctp_bit(self):
        codes, positions = current_bindings()
        self.assertEqual(len(codes) - 5, len(positions))
        self.assertEqual(len(set(positions)), len(positions))
        self.assertEqual(len(set(codes)), len(codes))
        for code, position in zip(codes[5:], positions):
            with self.subTest(code=f'{code:04X}', position=position):
                self.assertEqual(code, int(CTP_CODES[position], 16))

    def test_remaining_list_matches_unimplemented_monitors(self):
        codes, _ = current_bindings()
        runtime = set(range(52)) | {56, 59}
        with (ROOT / 'tests/fixtures/dtc/remaining-codes.csv').open(
                encoding='utf-8', newline='') as handle:
            entries = list(csv.DictReader(handle))
        self.assertEqual(len(entries), 15)
        remaining = {int(entry['dtc'], 16) for entry in entries}
        self.assertEqual(remaining,
                         {code for slot, code in enumerate(codes) if slot not in runtime})
        with (ROOT / 'tests/fixtures/dtc/monitor-bindings.csv').open(
                encoding='utf-8', newline='') as handle:
            current = list(csv.DictReader(handle))
        inactive = {int(entry['dtc'], 16) for entry in current
                    if entry['sensor_id'] == '0'}
        self.assertEqual(remaining, inactive)
        self.assertEqual({entry['dtc'] for entry in current
                          if entry['status'] == 'unconfirmed_asm_producer'},
                         {'0601', '1171', '1172', '1600'})
        self.assertEqual({entry['dtc'] for entry in current
                          if entry['status'] == 'connected'}, {'3999', '0505'})

    def test_fixed_mask_bytes_keep_original_addresses(self):
        source = (ROOT / 'src/diagnostics.c').read_text(encoding='utf-8')
        values = re.search(r'dtc_ctp_mask_addresses\[8\]\s*=\s*\{(.*?)\};', source, re.S)[1]
        self.assertEqual([int(value, 16) for value in re.findall(r'0x([0-9A-Fa-f]+)u', values)],
                         [0x60DA, 0x60DB, 0x60DC, 0x60DD, 0x5FAD, 0x5FB0, 0x5FB1, 0x5FB2])

    def test_new_producers_have_independent_mask_bits(self):
        codes, positions = current_bindings()
        actual = dict(zip(codes[5:], positions))
        self.assertEqual({code: actual[code] for code in
                         (0x0443, 0x1426, 0x1425, 0x1410, 0x1610)},
                         {0x0443: 52, 0x1426: 53, 0x1425: 54, 0x1410: 55, 0x1610: 1})

    def test_extensions_do_not_occupy_ctp_positions(self):
        codes, _ = current_bindings()
        self.assertEqual(set(codes[:5]), {0x0105, 0x0120, 0x0100, 0x0115, 0x0110})
        self.assertFalse(set(codes[:5]).intersection(int(code, 16) for code in CTP_CODES))

    def test_capacity_includes_all_ctp_codes_and_extensions(self):
        header = (ROOT / 'inc/diagnostics.h').read_text(encoding='utf-8')
        capacity = int(re.search(r'#define OPENJ7_DTC_CAPACITY (\d+)u', header)[1])
        self.assertGreaterEqual(capacity, len(CTP_CODES) + 5)
        self.assertLessEqual((capacity + 7) // 8, 0x20)
        storage = (ROOT / 'src/eeprom_store.c').read_text(encoding='utf-8')
        # Формат v2 хранит ACTIVE и STORED в двух отдельных битовых страницах.
        page_header = (ROOT / 'inc/eeprom_24lc04.h').read_text(encoding='utf-8')
        page_size = int(re.search(r'#define EEPROM24_PAGE_SIZE (\d+)u', page_header)[1])
        self.assertLessEqual(capacity, page_size * 8)
        self.assertIn('OPENJ7_DTC_CAPACITY > 128u', storage)
        self.assertIn('store_dtc[2u * EEPROM24_PAGE_SIZE]', storage)
        self.assertEqual(storage.count('slot < OPENJ7_DTC_CAPACITY'), 2)
        self.assertIn('store_dtc[EEPROM24_PAGE_SIZE + byte] |= mask', storage)


if __name__ == '__main__':
    unittest.main()
