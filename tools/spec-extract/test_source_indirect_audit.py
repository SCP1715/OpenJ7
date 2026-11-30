"""Проверки консервативного анализа косвенных адресов IDATA."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from source_indirect_audit import (
    _scan_source_file,
    extract_macro_instruction_sequences,
)


class SourceIndirectAuditTests(unittest.TestCase):
    def scan(self, source: str) -> list[dict[str, object]]:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "fixture.asm"
            path.write_text(source, encoding="utf-8")
            return _scan_source_file(path)

    def test_literal_increment_wraps_at_eight_bits(self) -> None:
        [site] = self.scan("MOV R0,#0FFh\nINC R0\nMOV A,@R0\n")
        self.assertEqual(site["address_space"], "IDATA")
        self.assertEqual(site["access"], "read")
        self.assertEqual(site["local_literal_target"], 0)

    def test_label_clears_local_pointer_provenance(self) -> None:
        [site] = self.scan("MOV R1,#20h\nNEXT: MOV A,@R1\n")
        self.assertIsNone(site["local_literal_target"])
        self.assertEqual(site["resolution"], "unresolved")

    def test_movx_is_xdata_write_not_idata(self) -> None:
        [site] = self.scan("MOV R0,#20h\nMOVX @R0,A\n")
        self.assertEqual(site["address_space"], "XDATA")
        self.assertEqual(site["access"], "write")

    def test_macro_site_retains_instruction_position_for_expansion_mapping(self) -> None:
        source = "SEND MACRO\nMOV A,#1\nMOV A,@R0\nENDM\n"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "fixture.asm"
            path.write_text(source, encoding="utf-8")
            [site] = _scan_source_file(path)
            sequences = extract_macro_instruction_sequences(Path(directory))

        self.assertEqual(site["macro_name"], "SEND")
        self.assertEqual(site["macro_instruction_index"], 1)
        self.assertEqual(
            sequences[("fixture.asm", "SEND")],
            [("mov", ("A", "#1")), ("mov", ("A", "@R0"))],
        )


if __name__ == "__main__":
    unittest.main()
