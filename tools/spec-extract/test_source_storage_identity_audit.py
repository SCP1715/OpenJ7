from __future__ import annotations

import unittest

from source_storage_identity_audit import build_audit, render_markdown


BIN_HASH = "A" * 64
SOURCE_HASH = "B" * 64


def _direct() -> dict[str, object]:
    return {
        "schema": "openj7-source-ram-owner-audit/v5",
        "reference_bin_sha256": BIN_HASH,
        "source_file_fingerprints": [{"path": "j7es.asm", "sha256": SOURCE_HASH}],
        "memory_cells": [
            {
                "storage_address": "0x22",
                "symbol_aliases": ["RAM_22"],
                "references": [
                    {
                        "access": "read", "bit_index": None,
                        "provenance": "direct-source-reference",
                        "root_contexts": ["reset"],
                    },
                    {
                        "access": "write", "bit_index": 4,
                        "provenance": "direct-source-reference",
                        "root_contexts": ["vector:0x000B"],
                    },
                    {
                        "access": "read", "bit_index": None,
                        "provenance": "macro-expanded-reference",
                        "root_contexts": ["reset"],
                    },
                ],
            },
            {
                "storage_address": "0x23",
                "symbol_aliases": ["RAM_23"],
                "references": [
                    {
                        "access": "write", "bit_index": 1,
                        "provenance": "direct-source-reference",
                        "root_contexts": ["reset"],
                    },
                ],
            },
            {
                "storage_address": "0x90",
                "symbol_aliases": ["SFR_90"],
                "references": [
                    {"access": "write", "bit_index": None, "root_contexts": ["reset"]},
                ],
            },
        ],
    }


def _indirect() -> dict[str, object]:
    return {
        "schema": "openj7-source-indirect-owner-audit/v1",
        "reference_bin_sha256": BIN_HASH,
        "source_files": [{"file": "j7es.asm", "sha256": SOURCE_HASH}],
        "sites": [
            {
                "file": "j7es.asm", "line": 100, "address_space": "IDATA",
                "access": "read", "target_ranges": [[0x22, 0x22]],
                "indirect_access_role": "runtime-data-access",
                "root_contexts": ["vector:0x001B"],
            },
            {
                "file": "j7es.asm", "line": 101, "address_space": "IDATA",
                "access": "write", "target_ranges": [[0x22, 0x23]],
                "indirect_access_role": "startup-clear",
                "root_contexts": ["reset"],
            },
            {
                "file": "j7es.asm", "line": 102, "address_space": "IDATA",
                "access": "read", "target_ranges": [[0x20, 0xAF]],
                "indirect_access_role": "response-serialization",
                "root_contexts": ["reset"],
            },
            {
                "file": "j7es.asm", "line": 103, "address_space": "XDATA",
                "access": "write", "target_ranges": [[0x22, 0x22]],
                "indirect_access_role": "runtime-data-access",
                "root_contexts": ["reset"],
            },
        ],
    }


def _pointers() -> dict[str, object]:
    return {
        "schema": "openj7-ram-pointer-table-audit/v1",
        "reference_bin_sha256": BIN_HASH,
        "source_file": "j7es.asm",
        "source_sha256": SOURCE_HASH,
        "all_source_bin_bytes_match": True,
        "unresolved_call_sites": [],
        "call_site_count": 2,
        "tables": [
            {
                "start": 0x1234,
                "targets": [0x22, 0x80],
                "source_bin_match": True,
                "call_sites": [
                    {"source_file": "j7es.asm", "source_line": 200},
                    {"source_file": "j7es.asm", "source_line": 201},
                ],
            },
        ],
    }


class SourceStorageIdentityAuditTests(unittest.TestCase):
    def test_joins_byte_bit_indirect_and_list_identity_without_claiming_lifetime(self) -> None:
        report = build_audit(_direct(), _indirect(), _pointers())

        cell = next(row for row in report["storage_cells"] if row["address"] == 0x22)
        self.assertEqual(
            cell["identity_classes"],
            ["direct-byte", "direct-bit", "fixed-indirect-runtime", "response-list-target"],
        )
        self.assertEqual(cell["direct_byte_reference_count"], 2)
        self.assertEqual(cell["direct_bit_reference_count"], 1)
        self.assertEqual(cell["direct_bit_masks"], {"4": {"write": 1}})
        self.assertEqual(cell["macro_reference_count"], 1)
        self.assertEqual(len(cell["indirect_runtime_sites"]), 1)
        self.assertEqual(len(cell["startup_clear_sites"]), 1)
        self.assertEqual(cell["response_list_memberships"][0]["table_start_hex"], "0x1234")
        self.assertEqual(report["shared_address_count"], 1)

    def test_keeps_startup_clear_separate_from_runtime_classes(self) -> None:
        report = build_audit(_direct(), _indirect(), _pointers())
        cell = next(row for row in report["storage_cells"] if row["address"] == 0x23)

        self.assertEqual(cell["identity_classes"], ["direct-bit"])
        self.assertEqual(len(cell["startup_clear_sites"]), 1)
        self.assertEqual(report["startup_clear_site_count"], 1)

    def test_does_not_merge_direct_sfr_with_upper_idata(self) -> None:
        report = build_audit(_direct(), _indirect(), _pointers())

        upper = next(row for row in report["storage_cells"] if row["address"] == 0x80)
        self.assertEqual(upper["identity_classes"], ["response-list-target"])
        self.assertEqual(upper["physical_space_note"], "upper IDATA; direct address of same number is SFR")
        self.assertEqual(len(report["direct_sfr_cells_not_joined"]), 1)

    def test_keeps_caller_selected_serializer_site_dynamic(self) -> None:
        report = build_audit(_direct(), _indirect(), _pointers())

        self.assertEqual(len(report["dynamic_response_sites_not_joined"]), 1)
        self.assertEqual(report["response_list_count"], 1)
        self.assertEqual(report["response_call_site_count"], 2)
        self.assertEqual(report["response_target_membership_count"], 2)

    def test_labels_cfg_roots_without_implying_response_call_roots(self) -> None:
        report = build_audit(_direct(), _indirect(), _pointers())
        markdown = render_markdown(report)

        self.assertIn("Direct/indirect CFG roots", markdown)
        self.assertNotIn("| Response lists | Roots |", markdown)

    def test_rejects_mismatched_reference_bin(self) -> None:
        pointers = _pointers()
        pointers["reference_bin_sha256"] = "C" * 64

        with self.assertRaisesRegex(ValueError, "другому reference BIN"):
            build_audit(_direct(), _indirect(), pointers)

    def test_rejects_pointer_source_mismatch(self) -> None:
        pointers = _pointers()
        pointers["source_sha256"] = "C" * 64

        with self.assertRaisesRegex(ValueError, "другой исходник"):
            build_audit(_direct(), _indirect(), pointers)

    def test_rejects_unverified_pointer_table(self) -> None:
        pointers = _pointers()
        pointers["all_source_bin_bytes_match"] = False

        with self.assertRaisesRegex(ValueError, "pointer lists"):
            build_audit(_direct(), _indirect(), pointers)

    def test_rejects_single_table_that_did_not_match_bin(self) -> None:
        pointers = _pointers()
        pointers["tables"][0]["source_bin_match"] = False

        with self.assertRaisesRegex(ValueError, "source/BIN byte match"):
            build_audit(_direct(), _indirect(), pointers)

    def test_rejects_inconsistent_pointer_call_count(self) -> None:
        pointers = _pointers()
        pointers["call_site_count"] = 3

        with self.assertRaisesRegex(ValueError, "call-sites"):
            build_audit(_direct(), _indirect(), pointers)

    def test_rejects_invalid_bit_index(self) -> None:
        direct = _direct()
        direct["memory_cells"][0]["references"][1]["bit_index"] = 8

        with self.assertRaisesRegex(ValueError, "Bit index вне диапазона"):
            build_audit(direct, _indirect(), _pointers())


if __name__ == "__main__":
    unittest.main()
