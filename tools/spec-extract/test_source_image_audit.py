"""Регрессионные проверки Intel HEX, ASEM listing и source/BIN crosswalk."""

import unittest

from source_image_audit import (
    compare_candidate,
    parse_intel_hex,
    parse_listing_emissions,
    parse_listing_instructions,
    parse_listing_labels,
    parse_listing_symbols,
)


def _hex_record(address: int, record_type: int, data: bytes = b"") -> str:
    payload = bytes((len(data), address >> 8, address & 0xFF, record_type)) + data
    checksum = (-sum(payload)) & 0xFF
    return ":" + (payload + bytes((checksum,))).hex().upper()


class SourceImageAuditTests(unittest.TestCase):
    def test_parses_and_checks_intel_hex_data_and_eof(self) -> None:
        text = "\n".join(
            (
                _hex_record(0, 0x04, b"\x00\x01"),
                _hex_record(0x0020, 0x00, b"\x11\x22"),
                _hex_record(0, 0x01),
            )
        )

        self.assertEqual(parse_intel_hex(text), {0x10020: 0x11, 0x10021: 0x22})

    def test_rejects_bad_checksum_and_missing_eof(self) -> None:
        with self.assertRaisesRegex(ValueError, "checksum"):
            parse_intel_hex(":0100000000FE\n:00000001FF")
        with self.assertRaisesRegex(ValueError, "EOF"):
            parse_intel_hex(_hex_record(0, 0x00, b"\x00"))

    def test_extracts_actual_pc_not_numeric_label_suffix(self) -> None:
        labels = parse_listing_labels(
            "    11:  35F5\t\tcode_4A10:\t; cross ref\n"
            "    12:  DF24\t\tRESET_0:\n"
            "    13:  3608\t\tcode_4A23:\t; cross ref\n"
        )

        self.assertEqual(len(labels), 2)
        self.assertEqual(
            [(row["label"], row["assembled_address"]) for row in labels],
            [("code_4A10", 0x35F5), ("code_4A23", 0x3608)],
        )

    def test_extracts_labels_with_asem_include_file_column(self) -> None:
        labels = parse_listing_labels(
            " 26851: 1  AD71\t\tcode_AC76:\n"
            " 14776: 1  4959 50 EB\t\tcode_4A10:\tjnc code_4A20\n"
        )

        self.assertEqual(
            [(row["label"], row["assembled_address"]) for row in labels],
            [("code_AC76", 0xAD71), ("code_4A10", 0x4959)],
        )

    def test_extracts_named_routine_symbols_for_navigation(self) -> None:
        symbols = parse_listing_symbols(
            " 1271:  0000\t\tRESET_0:\t; reset entry\n"
            "11101:  35F5\t\tcode_4A10:\t; local label\n"
            " 6566+ 1  1C16\t\tHIP_I_1:\t; macro label\n"
        )

        self.assertEqual(
            [(row["label"], row["assembled_address"]) for row in symbols],
            [("RESET_0", 0x0000), ("code_4A10", 0x35F5), ("HIP_I_1", 0x1C16)],
        )

        included_symbols = parse_listing_symbols(
            " 26851: 1  AD71\t\tcode_AC76:\n"
            " 26852: 1  AD72\t\tOUT_PIN_PROCESS:\n"
            " 14776: 1  4959 50 EB\t\tWBL_90:\tjnc WBL_170\n"
        )
        self.assertEqual(
            [(row["label"], row["assembled_address"]) for row in included_symbols],
            [("code_AC76", 0xAD71), ("OUT_PIN_PROCESS", 0xAD72), ("WBL_90", 0x4959)],
        )

    def test_extracts_instruction_bytes_and_source_line_from_listing(self) -> None:
        rows = parse_listing_instructions(
            " 11102:  35F5  20 62 0D\t\tjb\tRAM_2C.2, code_4A20\n"
            "  6567+ 1  1C16\t20 DC FD\t\t\tjb\tADCON0.4, HIP_I_1\n"
            " 11103:  35F8  90 F8 48\t\tmov\tDPTR, #0F848h ; comment\n"
        )

        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0]["address"], 0x35F5)
        self.assertEqual(rows[0]["bytes"], b"\x20\x62\x0D")
        self.assertEqual(rows[0]["asem_source_line"], 11102)
        self.assertEqual(rows[0]["source_statement"], "jb\tRAM_2C.2, code_4A20")
        self.assertEqual(rows[1]["asem_source_line"], 6567)
        self.assertEqual(rows[1]["expansion_index"], 1)
        self.assertEqual(rows[1]["address"], 0x1C16)
        self.assertEqual(rows[1]["source_statement"], "jb\tADCON0.4, HIP_I_1")
        self.assertEqual(rows[2]["source_statement"], "mov\tDPTR, #0F848h")

        included_rows = parse_listing_instructions(
            " 26863: 1  AD88\tB5 00 00\t\tcjne\tA, RAM_0, code_AC90\n"
            " 14776: 1  4959 50 EB\t\tWBL_90:\tjnc WBL_170\n"
        )
        self.assertEqual(len(included_rows), 2)
        self.assertEqual(included_rows[0]["address"], 0xAD88)
        self.assertEqual(included_rows[0]["bytes"], b"\xB5\x00\x00")
        self.assertEqual(
            included_rows[0]["source_statement"], "cjne\tA, RAM_0, code_AC90"
        )
        self.assertEqual(included_rows[1]["address"], 0x4959)
        self.assertEqual(included_rows[1]["source_statement"], "jnc WBL_170")

    def test_maps_db_continuations_and_executable_bytes_to_source_rows(self) -> None:
        emissions, stats = parse_listing_emissions(
            " 100: 1  8000\t32 31\t\tmodel_id: db '21', 0\n"
            "       1  8002\t00 2A\tcontinued bytes\n"
            " 101+ 2  BE52\t80 F1 10 61\t\tdb 80h, 0F1h, 10h, 61h\n"
            "         BE56\t5A 80\tcontinued bytes\n"
            " 102:  0013\t02 BA 42\t\tljmp IE1_0\n"
        )

        self.assertEqual(len(emissions), 13)
        self.assertEqual(stats["unique_address_count"], 13)
        self.assertEqual(emissions[0x8000]["directive"], "DB")
        self.assertEqual(emissions[0x8000]["source_label"], "model_id")
        self.assertEqual(emissions[0x8003]["source_line"], 100)
        self.assertEqual(emissions[0xBE56]["source_line"], 101)
        self.assertEqual(emissions[0x0013]["directive"], "LJMP")

    def test_compares_label_pc_bytes_and_reachable_instructions(self) -> None:
        candidate = {
            0x0000: 0x20,
            0x0001: 0x62,
            0x0002: 0x0D,
            0x0003: 0x75,
            0x0004: 0x01,
        }
        labels = [
            {"label": "code_4A10", "assembled_address": 0x0000, "label_suffix": 0x4A10},
            {"label": "code_4A11", "assembled_address": 0x0001, "label_suffix": 0x4A11},
        ]
        reachable = [
            {"address": 0x0000, "bytes": b"\x20\x62\x0D", "mnemonic": "JB"},
            {"address": 0x0003, "bytes": b"\x74\x01", "mnemonic": "MOV"},
        ]

        result = compare_candidate(
            candidate, labels, b"\x20\x62\x0D\x74\x01", reachable
        )

        self.assertEqual(result["active_code_label_three_byte_matches"], 1)
        self.assertEqual(result["active_code_label_three_byte_mismatches"], 1)
        self.assertEqual(
            [
                (row["label"], row["assembled_address"], row["three_byte_match"])
                for row in result["active_code_label_map"]
            ],
            [("code_4A10", 0x0000, True), ("code_4A11", 0x0001, False)],
        )
        self.assertEqual(result["reachable_instruction_comparison"]["exact_instruction_count"], 1)
        self.assertEqual(result["reachable_instruction_comparison"]["differing_instruction_count"], 1)

    def test_classifies_each_difference_from_assembler_listing(self) -> None:
        candidate = {0x0000: 0x32, 0x0001: 0x31, 0x0002: 0x00}
        reference = bytes([0x31, 0x30, 0x00])
        listing = " 100: 1  0000\t32 31 00\t\tID_TEXT: db '21', 0\n"

        result = compare_candidate(
            candidate, [], reference, listing_text=listing
        )

        classification = result["source_emission_classification"]
        self.assertTrue(classification["classification_complete"])
        self.assertEqual(classification["unattributed_difference_byte_count"], 0)
        self.assertEqual(
            classification["difference_bytes_by_source_directive"], {"DB": 2}
        )
        self.assertEqual(len(classification["difference_source_map"]), 2)
        self.assertEqual(classification["difference_source_map"][0]["source_label"], "ID_TEXT")


if __name__ == "__main__":
    unittest.main()
