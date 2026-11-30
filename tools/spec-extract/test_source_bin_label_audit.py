"""Регрессионные проверки адресной сверки ASM-меток с BIN CFG."""

import unittest

from source_bin_label_audit import audit, sequence_alignment_audit, source_label_rows


def _instruction(address: int, mnemonic: str, raw: bytes = b"\x00") -> dict:
    return {"address": address, "mnemonic": mnemonic, "bytes": raw}


class SourceBinLabelAuditTests(unittest.TestCase):
    def test_parses_numeric_code_labels_and_skips_comments(self) -> None:
        rows = source_label_rows(
            "; lead\ncode_1234:\n; comment\n\tMOV A, #1\ncode_1235:\n\tDB 0\n\tSJMP code_1234\n"
        )

        self.assertEqual(len(rows), 2)
        self.assertEqual((rows[0]["address"], rows[0]["source_mnemonic"]), (0x1234, "MOV"))
        self.assertEqual((rows[1]["address"], rows[1]["source_mnemonic"]), (0x1235, "SJMP"))

    def test_distinguishes_matching_mismatch_and_unreached_address(self) -> None:
        result = audit(
            "code_1000:\n MOV A, #1\ncode_1001:\n LJMP 2000h\ncode_1002:\n RET\n",
            [_instruction(0x1000, "MOV", b"\x74\x01"), _instruction(0x1001, "SJMP", b"\x80\x00")],
        )

        self.assertEqual(result["counts"]["SAME_MNEMONIC"], 1)
        self.assertEqual(result["counts"]["DIFFERENT_MNEMONIC"], 1)
        self.assertEqual(result["counts"]["NO_REACHABLE_BIN_INSTRUCTION"], 1)
        self.assertEqual(
            [row["status"] for row in result["comparisons"]],
            ["SAME_MNEMONIC", "DIFFERENT_MNEMONIC", "NO_REACHABLE_BIN_INSTRUCTION"],
        )

    def test_sequence_audit_counts_exact_address_without_assuming_relocation(self) -> None:
        source = (
            "code_1000:\n MOV A, #1\n INC A\n CLR C\n NOP\n"
            "code_2000:\n MOV A, #1\n INC A\n CLR C\n NOP\n"
        )
        rows = [
            _instruction(0x1000, "MOV", b"\x74\x01"),
            _instruction(0x1002, "INC", b"\x04"),
            _instruction(0x1003, "CLR", b"\xC3"),
            _instruction(0x1004, "NOP", b"\x00"),
        ]

        result = sequence_alignment_audit(source, rows, widths=(4,))[0]
        self.assertEqual(result["eligible_source_labels"], 2)
        self.assertEqual(result["same_numeric_address"], 1)
        self.assertEqual(result["unique_match_elsewhere"], 1)
        self.assertEqual(result["no_match"], 0)


if __name__ == "__main__":
    unittest.main()
