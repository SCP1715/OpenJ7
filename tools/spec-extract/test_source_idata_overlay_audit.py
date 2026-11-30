from __future__ import annotations

import unittest

from source_idata_overlay_audit import build_audit


BIN_HASH = "A" * 64
SOURCE_HASH = "B" * 64


def _direct_fixture() -> dict[str, object]:
    return {
        "schema": "openj7-source-ram-owner-audit/v5",
        "reference_bin_sha256": BIN_HASH,
        "source_file_fingerprints": [{"path": "j7es.asm", "sha256": SOURCE_HASH}],
        "memory_cells": [
            {
                "storage_address": "0x10",
                "symbol_aliases": ["RAM_10"],
                "references": [
                    {"access": "write", "root_contexts": ["reset"]},
                    {"access": "read", "root_contexts": ["vector:0x000B"]},
                ],
            },
            {
                "storage_address": "0x11",
                "symbol_aliases": ["RAM_11"],
                "references": [
                    {
                        "symbol": "RAM_11", "access": "write",
                        "provenance": "direct-source-reference",
                        "source": {
                            "file": "j7es.asm", "line": 50,
                            "mnemonic": "mov", "operand": "RAM_11",
                        },
                        "root_contexts": ["reset"],
                    },
                ],
            },
            {
                "storage_address": "0x12",
                "symbol_aliases": ["RAM_12"],
                "references": [
                    {
                        "symbol": "RAM_12", "access": "read",
                        "provenance": "direct-source-reference",
                        "source": {
                            "file": "j7es.asm", "line": 60,
                            "mnemonic": "mov", "operand": "RAM_12",
                        },
                        "root_contexts": ["reset"],
                    },
                ],
            },
            {
                "storage_address": "0x90",
                "symbol_aliases": ["SFR_90"],
                "references": [
                    {"access": "write", "root_contexts": ["reset"]},
                ],
            },
        ],
    }


def _indirect_fixture() -> dict[str, object]:
    return {
        "schema": "openj7-source-indirect-owner-audit/v1",
        "reference_bin_sha256": BIN_HASH,
        "source_files": [{"file": "j7es.asm", "sha256": SOURCE_HASH}],
        "sites": [
            {
                "file": "j7es.asm", "line": 10, "address_space": "IDATA",
                "access": "read", "target_ranges": [[0x10, 0x11]],
                "indirect_access_role": "runtime-data-access",
                "root_contexts": ["vector:0x000B"],
            },
            {
                "file": "j7es.asm", "line": 20, "address_space": "IDATA",
                "access": "write", "target_ranges": [[1, 0x2C]],
                "indirect_access_role": "startup-clear",
                "root_contexts": ["reset"],
            },
            {
                "file": "j7es.asm", "line": 30, "address_space": "IDATA",
                "access": "read", "target_ranges": [[0x20, 0xAF]],
                "indirect_access_role": "response-serialization",
                "root_contexts": ["reset"],
            },
            {
                "file": "j7es.asm", "line": 40, "address_space": "XDATA",
                "access": "write", "target_ranges": [[0x10, 0x10]],
                "indirect_access_role": "runtime-data-access",
                "root_contexts": ["reset"],
            },
            {
                "file": "j7es.asm", "line": 50, "address_space": "IDATA",
                "mnemonic": "mov", "operands": ["RAM_11", "@R0"],
                "operand_index": 1, "access": "read",
                "target_ranges": [[0x80, 0x83]],
                "indirect_access_role": "runtime-data-access",
                "root_contexts": ["vector:0x006B"],
                "byte_verified_pcs": ["0x0100"],
            },
            {
                "file": "j7es.asm", "line": 60, "address_space": "IDATA",
                "mnemonic": "mov", "operands": ["@R1", "RAM_12"],
                "operand_index": 0, "access": "write",
                "target_ranges": [[0x88, 0x8B]],
                "indirect_access_role": "runtime-data-access",
                "root_contexts": ["reset"],
                "byte_verified_pcs": ["0x0200"],
            },
        ],
    }


class SourceIdataOverlayAuditTests(unittest.TestCase):
    def test_joins_exact_lower_idata_and_marks_root_candidate_only(self) -> None:
        report = build_audit(_direct_fixture(), _indirect_fixture())

        self.assertEqual(report["joined_cell_count"], 2)
        cell = next(cell for cell in report["cells"] if cell["address"] == 0x10)
        self.assertEqual(cell["address_hex"], "0x10")
        self.assertEqual(cell["source_symbols"], ["RAM_10"])
        self.assertTrue(cell["cross_root_rw_candidate"])
        self.assertFalse(cell["lifetime_proven"])

    def test_keeps_initialization_and_dynamic_response_out_of_runtime_join(self) -> None:
        report = build_audit(_direct_fixture(), _indirect_fixture())
        cell = next(cell for cell in report["cells"] if cell["address"] == 0x10)

        self.assertEqual(len(cell["initialization_sites"]), 1)
        self.assertEqual(len(cell["indirect_sites"]), 1)
        self.assertEqual(len(report["dynamic_pointer_sites_not_joined"]), 1)

    def test_extracts_explicit_same_instruction_value_transfers(self) -> None:
        report = build_audit(_direct_fixture(), _indirect_fixture())

        edges = report["direct_indirect_instruction_flows"]
        self.assertEqual(report["direct_indirect_instruction_flow_count"], 2)
        self.assertEqual(
            {edge["direction"] for edge in edges},
            {"indirect-to-direct", "direct-to-indirect"},
        )
        self.assertEqual(
            {edge["direct_storage_address"] for edge in edges}, {0x11, 0x12}
        )

    def test_does_not_alias_direct_sfr_space_to_upper_idata(self) -> None:
        report = build_audit(_direct_fixture(), _indirect_fixture())

        self.assertEqual(len(report["upper_direct_cells_not_joined"]), 1)
        self.assertEqual(report["upper_direct_cells_not_joined"][0]["address"], 0x90)
        self.assertEqual(report["joined_cell_count"], 2)

    def test_rejects_mismatched_reference_images(self) -> None:
        indirect = _indirect_fixture()
        indirect["reference_bin_sha256"] = "C" * 64

        with self.assertRaisesRegex(ValueError, "разным reference BIN"):
            build_audit(_direct_fixture(), indirect)

    def test_rejects_mismatched_source_closures(self) -> None:
        indirect = _indirect_fixture()
        indirect["source_files"] = [{"file": "j7es.asm", "sha256": "C" * 64}]

        with self.assertRaisesRegex(ValueError, "разные ASM closure"):
            build_audit(_direct_fixture(), indirect)


if __name__ == "__main__":
    unittest.main()
