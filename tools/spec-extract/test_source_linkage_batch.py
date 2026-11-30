"""Проверки пакетного обогащения source/listing/BIN crosswalk."""

import unittest

from source_linkage_batch import enrich_instruction_records


class SourceLinkageBatchTests(unittest.TestCase):
    def test_records_include_listing_and_reference_bytes(self) -> None:
        records = [
            {"pc": "0x1000", "source_statement": "mov A,#1"},
            {"pc": "0x1003", "source_statement": "reti"},
        ]
        listing = {
            0x1000: {"listing_line": 18, "bytes": bytes.fromhex("74 01")},
            0x1003: {"listing_line": 20, "bytes": bytes.fromhex("02 10 08")},
        }
        reference = {
            0x1000: {"bytes": bytes.fromhex("74 01")},
            0x1003: {"bytes": bytes.fromhex("32")},
        }

        result = enrich_instruction_records(records, listing, reference)

        self.assertEqual(result[0]["asem_listing_line"], 18)
        self.assertEqual(result[0]["asem_bytes"], "74 01")
        self.assertEqual(result[0]["reference_bin_bytes"], "74 01")
        self.assertIs(result[0]["byte_match"], True)
        self.assertEqual(result[1]["asem_bytes"], "02 10 08")
        self.assertEqual(result[1]["reference_bin_bytes"], "32")
        self.assertIs(result[1]["byte_match"], False)

    def test_missing_pc_bytes_are_not_called_a_match(self) -> None:
        result = enrich_instruction_records(
            [{"pc": "0x2000", "source_statement": "nop"}], {}, {}
        )

        self.assertIsNone(result[0]["asem_bytes"])
        self.assertIsNone(result[0]["reference_bin_bytes"])
        self.assertIsNone(result[0]["byte_match"])


if __name__ == "__main__":
    unittest.main()
