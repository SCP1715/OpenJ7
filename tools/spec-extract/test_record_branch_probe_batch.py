from __future__ import annotations

import unittest

from record_branch_probe_batch import cjne_seed_value


class CjneSeedValueTests(unittest.TestCase):
    def test_reads_accumulator_and_immediate(self) -> None:
        scenario = {"set_sfr": [{"name": "ACC", "value": "0xF4"}]}
        self.assertEqual(cjne_seed_value("A", scenario), 0xF4)
        self.assertEqual(cjne_seed_value("#0xF3", scenario), 0xF3)

    def test_reads_register_bank_seed(self) -> None:
        scenario = {"set_ram": [{"space": "D", "address": "0x03", "bytes": [0xF4]}]}
        self.assertEqual(cjne_seed_value("R3", scenario), 0xF4)

    def test_reads_indirect_data_seed(self) -> None:
        scenario = {
            "set_ram": [
                {"space": "D", "address": "0x00", "bytes": [0x60]},
                {"space": "I", "address": "0x60", "bytes": [0xF4]},
            ]
        }
        self.assertEqual(cjne_seed_value("@R0", scenario), 0xF4)


if __name__ == "__main__":
    unittest.main()
