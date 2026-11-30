"""Проверки таблицы reset/interrupt vectors C509-L."""

import unittest

from cfg import _vector_names
from mcs51 import C509_VECTOR_SLOTS, vector_entries


class C509VectorTests(unittest.TestCase):
    def test_slot_table_matches_c509_l_sources(self) -> None:
        slots = [address for address, _name in C509_VECTOR_SLOTS]

        self.assertEqual(
            slots,
            [
                0x0000, 0x0003, 0x000B, 0x0013, 0x001B, 0x0023, 0x002B,
                0x0043, 0x004B, 0x0053, 0x005B, 0x0063, 0x006B, 0x0083,
                0x0093, 0x009B, 0x00A3, 0x00AB, 0x00D3, 0x00DB,
            ],
        )
        self.assertNotIn(0x0033, slots)
        self.assertNotIn(0x003B, slots)
        self.assertEqual(dict(C509_VECTOR_SLOTS)[0x0043], "adc")
        self.assertEqual(dict(C509_VECTOR_SLOTS)[0x004B], "external-2")

    def test_vector_entries_does_not_decode_gap_bytes_as_interrupts(self) -> None:
        code = bytearray(0x10000)
        for address, _name in C509_VECTOR_SLOTS:
            code[address] = 0x32  # RETI makes each slot self-contained.
        code[0:3] = bytes((0x02, 0x01, 0x00))  # Reset LJMP 0x0100.
        code[0x33:0x3C] = b"j7esa_v0"

        vectors = vector_entries(bytes(code))
        addresses = [item["address"] for item in vectors]
        by_name = {item["name"]: item for item in vectors}

        self.assertEqual(len(vectors), 20)  # Reset plus 19 interrupt sources.
        self.assertNotIn(0x33, addresses)
        self.assertNotIn(0x3B, addresses)
        self.assertEqual(by_name["reset"]["target"], 0x0100)
        self.assertEqual(by_name["adc"]["address"], 0x0043)
        self.assertEqual(by_name["external-2"]["address"], 0x004B)

    def test_cfg_labels_use_c509_slots_not_8051_gaps(self) -> None:
        rows = [
            {
                "address": address,
                "flow": "return",
                "targets": [],
            }
            for address, _name in C509_VECTOR_SLOTS
        ]
        labels = _vector_names(rows)
        by_name = {name: (slot, target) for slot, name, target in labels}

        self.assertEqual(by_name["external-2"], (0x004B, 0x004B))
        self.assertEqual(by_name["adc"], (0x0043, 0x0043))
        self.assertNotIn(0x0033, {slot for slot, _name, _target in labels})
        self.assertNotIn(0x003B, {slot for slot, _name, _target in labels})


if __name__ == "__main__":
    unittest.main()
