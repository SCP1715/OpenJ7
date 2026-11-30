"""Проверяет связывание CFG-ветвей с физическими строками ASM."""

import tempfile
import unittest
from pathlib import Path

from source_branch_crosswalk import (
    build_crosswalk,
    build_instruction_source_records,
    source_statement_index,
)


class SourceBranchCrosswalkTests(unittest.TestCase):
    def test_maps_jnz_and_listing_pc_to_source_line(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            source_root = Path(temporary)
            (source_root / "sample.asm").write_text(
                "loop_label:\n\tSOME_MACRO\n\tjnz loop_label\n", encoding="utf-8"
            )
            source_index = source_statement_index(source_root)

        cfg = {
            "functions": [
                {
                    "id": "MOD00_FN1000",
                    "blocks": [
                        {
                            "id": "BB_1000",
                            "start": "0x1000",
                            "instructions": ["0x1000"],
                            "successors": [
                                {"kind": "branch", "to": "0x1000"},
                                {"kind": "fallthrough", "to": "0x1002"},
                            ],
                        }
                    ],
                }
            ]
        }
        disasm = [
            {"address": 0x1000, "mnemonic": "JNZ", "operands": "0x1000", "bytes": b"\x70\xFE"}
        ]
        listing = [
            {
                "address": 0x1000,
                "bytes": b"\x70\xFE",
                "source_statement": "jnz loop_label",
                "asem_source_line": 12,
                "expansion_index": None,
                "listing_line": 20,
            }
        ]
        symbols = [{"label": "loop_label", "assembled_address": 0x1000, "listing_line": 19}]

        result = build_crosswalk(cfg, disasm, listing, symbols, source_index, "MOD00_FN1000")

        self.assertEqual(result["branch_site_count"], 1)
        self.assertEqual(result["exact_instruction_byte_matches"], 1)
        self.assertEqual(result["unique_physical_source_lines"], 1)
        self.assertEqual(result["records"][0]["source_file_matches"][0]["file"], "sample.asm")
        self.assertEqual(result["records"][0]["source_file_matches"][0]["line"], 3)

    def test_maps_non_branch_cfg_instruction_to_source_line(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            source_root = Path(temporary)
            (source_root / "sample.asm").write_text(
                "work_label:\n\tmov A, #1\n\tjnz work_label\n", encoding="utf-8"
            )
            source_index = source_statement_index(source_root)

        cfg = {"functions": [{"id": "MOD00_FN1000", "blocks": [{
            "instructions": ["0x1000", "0x1002"],
        }]}]}
        disasm = [
            {"address": 0x1000, "bytes": b"\x74\x01"},
            {"address": 0x1002, "bytes": b"\x70\xFC"},
        ]
        listing = [
            {"address": 0x1000, "bytes": b"\x74\x01", "source_statement": "mov A, #1"},
            {"address": 0x1002, "bytes": b"\x70\xFC", "source_statement": "jnz work_label"},
        ]
        symbols = [{"label": "work_label", "assembled_address": 0x1000, "listing_line": 1}]

        result = build_instruction_source_records(
            cfg, disasm, listing, symbols, source_index, "MOD00_FN1000"
        )

        self.assertEqual(result[0]["source_file_match_status"], "UNIQUE")
        self.assertEqual(result[0]["source_file_matches"][0]["line"], 2)
        self.assertEqual(result[0]["pc"], "0x1000")


if __name__ == "__main__":
    unittest.main()
