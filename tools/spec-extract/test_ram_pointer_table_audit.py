"""Тесты извлечения литеральных IDATA-списков ответа."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from ram_pointer_table_audit import build_audit


class RamPointerTableAuditTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.source_root = self.root / "source"
        self.source_root.mkdir()
        self.source_file = self.source_root / "j7es.asm"
        self.source_file.write_text(
            "; OLT_DIAG_REQUEST\n"
            "        INIT_DB_ZERO %0B000h - $\n"
            "        db RAM_X, 2Bh, 0\n"
            "        INIT_DB_ZERO 16\n"
            "probe:\n"
            "        mov R3, #0B0h\n"
            "        mov R4, #00h\n"
            "        lcall SET_RPL_RAM_PTR\n",
            encoding="cp1251",
        )
        self.ram_audit = self.root / "ram-audit.json"
        self.ram_audit.write_text(
            json.dumps({
                "reference_bin_sha256": "",
                "memory_cells": [{
                    "storage_address": "0x20",
                    "symbol_aliases": ["RAM_X"],
                }],
            }),
            encoding="utf-8",
        )
        self.bin_path = self.root / "ref.bin"
        image = bytearray(0x10000)
        image[0xB000:0xB003] = b"\x20\x2b\x00"
        self.bin_path.write_bytes(image)

    def tearDown(self) -> None:
        self.temp.cleanup()

    def test_resolves_pointer_and_matches_source_bytes(self) -> None:
        result = build_audit(self.source_root, self.bin_path, self.ram_audit)
        self.assertEqual("PASS", result["status"])
        self.assertEqual(1, result["call_site_count"])
        self.assertEqual(1, result["table_count"])
        self.assertEqual([0x20, 0x2B], result["tables"][0]["targets"])
        self.assertEqual(0x2B, result["tables"][0]["max_idata_target"])
        self.assertEqual([], result["stack_window_targets"])
        self.assertTrue(result["all_list_targets_below_stack"])
        self.assertTrue(result["tables"][0]["source_bin_match"])

    def test_reports_targets_inside_the_live_stack_window(self) -> None:
        self.source_file.write_text(
            "; OLT_DIAG_REQUEST\n"
            "        INIT_DB_ZERO %0B000h - $\n"
            "        db RAM_X, 0C4h, 2Bh, 0\n"
            "        INIT_DB_ZERO 16\n"
            "probe:\n"
            "        mov R3, #0B0h\n"
            "        mov R4, #00h\n"
            "        lcall SET_RPL_RAM_PTR\n",
            encoding="cp1251",
        )
        image = bytearray(self.bin_path.read_bytes())
        image[0xB000:0xB004] = b"\x20\xC4\x2B\x00"
        self.bin_path.write_bytes(image)

        result = build_audit(self.source_root, self.bin_path, self.ram_audit)

        self.assertEqual("PASS", result["status"])
        self.assertEqual(0xC3, result["initial_stack_pointer"])
        self.assertEqual(0xC4, result["stack_window_start"])
        self.assertEqual([0xC4], result["stack_window_targets"])
        self.assertFalse(result["all_list_targets_below_stack"])
        self.assertEqual([0xC4], result["tables"][0]["stack_window_targets"])

    def test_reports_source_bin_mismatch(self) -> None:
        image = bytearray(self.bin_path.read_bytes())
        image[0xB001] = 0x2C
        self.bin_path.write_bytes(image)
        result = build_audit(self.source_root, self.bin_path, self.ram_audit)
        self.assertEqual("FAIL", result["status"])
        self.assertFalse(result["tables"][0]["source_bin_match"])

    def test_does_not_carry_literal_registers_across_branch(self) -> None:
        self.source_file.write_text(
            "; OLT_DIAG_REQUEST\n"
            "        INIT_DB_ZERO %0B000h - $\n"
            "        db RAM_X, 2Bh, 0\n"
            "        INIT_DB_ZERO 16\n"
            "probe:\n"
            "        mov R3, #0B0h\n"
            "        jnz somewhere\n"
            "        mov R4, #00h\n"
            "        lcall SET_RPL_RAM_PTR\n",
            encoding="cp1251",
        )
        result = build_audit(self.source_root, self.bin_path, self.ram_audit)
        self.assertEqual("FAIL", result["status"])
        self.assertEqual(0, result["resolved_call_site_count"])
        self.assertEqual(1, len(result["unresolved_call_sites"]))


if __name__ == "__main__":
    unittest.main()
