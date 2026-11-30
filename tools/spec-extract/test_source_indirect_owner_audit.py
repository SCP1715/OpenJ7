"""Проверки консервативного сопоставления косвенных операндов с CFG."""

from __future__ import annotations

import unittest

from source_indirect_owner_audit import _root_handoff_candidates, build


class SourceIndirectOwnerAuditTests(unittest.TestCase):
    def setUp(self) -> None:
        self.site = {
            "file": "fixture.asm",
            "line": 7,
            "label": "ROUTINE",
            "mnemonic": "mov",
            "operands": ["A", "@R0"],
            "access": "read",
            "address_space": "IDATA",
            "macro_definition": False,
            "target_ranges": [[0x80, 0x80]],
        }
        self.cfg = {
            "functions": [
                {"id": "RESET_FN", "entry": 0x100, "calls": [], "vector_roots": [0]}
            ],
            "instruction_owner": {"0x0100": ["RESET_FN"]},
        }
        self.rows = [{
            "address": 0x100,
            "source_statement": "MOV A, @R0",
            "bytes": bytes([0xE6]),
        }]
        self.symbols = [{"assembled_address": 0x100, "label": "ROUTINE"}]
        self.candidate = {0x100: 0xE6}
        self.disasm = [{"address": 0x100, "bytes": [0xE6]}]
        self.reference_bin = bytes([0] * 0x100 + [0xE6])
        self.indirect = {
            "schema": "openj7-source-indirect-audit/v1",
            "reference_bin_sha256": "fixture-bin-hash",
            "source_files": [{"file": "fixture.asm", "sha256": "fixture-source-hash"}],
            "sites": [self.site],
        }

    def analyze(
        self, *, cfg=None, sites=None, rows=None, candidate=None,
        reference_bin=None, macro_sequences=None,
    ):
        indirect = {**self.indirect, "sites": sites or [self.site]}
        return build(
            indirect,
            cfg or self.cfg,
            rows or self.rows,
            self.symbols,
            candidate or self.candidate,
            self.disasm,
            reference_bin or self.reference_bin,
            macro_sequences,
        )

    def test_requires_label_statement_and_exact_bytes_for_unique_owner(self) -> None:
        result = self.analyze()
        [site] = result["sites"]
        self.assertEqual(site["owner_status"], "unique-cfg-owner")
        self.assertEqual(site["cfg_function_ids"], ["RESET_FN"])
        self.assertEqual(site["root_contexts"], ["reset"])
        self.assertEqual(site["target_ranges"], [[0x80, 0x80]])

    def test_keeps_all_overlapping_cfg_function_candidates(self) -> None:
        cfg = {
            **self.cfg,
            "functions": self.cfg["functions"] + [
                {"id": "ISR_FN", "entry": 0x200, "calls": [], "vector_roots": [3]}
            ],
            "instruction_owner": {"0x0100": ["RESET_FN", "ISR_FN"]},
        }
        [site] = self.analyze(cfg=cfg)["sites"]
        self.assertEqual(site["owner_status"], "ambiguous-cfg-owner")
        self.assertEqual(site["cfg_function_ids"], ["ISR_FN", "RESET_FN"])
        self.assertEqual(site["root_contexts"], ["reset", "vector:0x0003"])

    def test_byte_verified_instruction_without_function_owner_stays_unowned(self) -> None:
        cfg = {**self.cfg, "instruction_owner": {}}
        [site] = self.analyze(cfg=cfg)["sites"]
        self.assertEqual(site["owner_status"], "byte-verified-without-cfg-owner")
        self.assertEqual(site["byte_verified_pcs"], ["0x0100"])
        self.assertEqual(site["cfg_function_ids"], [])

    def test_byte_mismatch_is_not_assigned_to_cfg(self) -> None:
        [site] = self.analyze(candidate={0x100: 0xE7})["sites"]
        self.assertEqual(site["owner_status"], "source-bin-byte-mismatch")
        self.assertEqual(site["cfg_function_ids"], [])

    def test_macro_template_is_not_counted_as_an_executed_site(self) -> None:
        macro = {**self.site, "macro_definition": True}
        [site] = self.analyze(sites=[macro])["sites"]
        self.assertEqual(site["owner_status"], "macro-template-needs-expansion-context")
        self.assertEqual(site["cfg_function_ids"], [])

    def test_macro_site_maps_only_through_exact_ordered_body(self) -> None:
        macro = {
            **self.site,
            "macro_definition": True,
            "macro_name": "SEND",
            "macro_instruction_index": 1,
        }
        rows = [
            {"address": 0x100, "source_statement": "INC R0", "bytes": bytes([0x08])},
            {"address": 0x101, "source_statement": "MOV A, @R0", "bytes": bytes([0xE6])},
        ]
        cfg = {**self.cfg, "instruction_owner": {"0x0101": ["RESET_FN"]}}
        candidate = {0x100: 0x08, 0x101: 0xE6}
        reference_bin = bytes([0] * 0x100 + [0x08, 0xE6])
        sequence = [("inc", ("R0",)), ("mov", ("A", "@R0"))]

        [site] = self.analyze(
            cfg=cfg,
            sites=[macro],
            rows=rows,
            candidate=candidate,
            reference_bin=reference_bin,
            macro_sequences={("fixture.asm", "SEND"): sequence},
        )["sites"]

        self.assertEqual(site["owner_status"], "unique-cfg-owner")
        self.assertEqual(site["listing_candidate_pcs"], ["0x0101"])
        self.assertEqual(site["mapping_basis"], "exact-full-macro-body-expansion")

    def test_handoff_summary_requires_different_reader_and_writer_roots(self) -> None:
        sites = [
            {
                "file": "fixture.asm", "line": 1, "address_space": "IDATA",
                "owner_status": "unique-cfg-owner", "access": "write",
                "target_ranges": [[0x80, 0x80]], "root_contexts": ["reset"],
            },
            {
                "file": "fixture.asm", "line": 2, "address_space": "IDATA",
                "owner_status": "unique-cfg-owner", "access": "read",
                "target_ranges": [[0x80, 0x80]], "root_contexts": ["vector:0x0003"],
            },
            {
                "file": "fixture.asm", "line": 3, "address_space": "IDATA",
                "owner_status": "unique-cfg-owner", "access": "read",
                "target_ranges": [[0x81, 0x81]], "root_contexts": ["reset"],
            },
        ]

        [candidate] = _root_handoff_candidates(sites)

        self.assertEqual(candidate["address"], "0x80")
        self.assertEqual(candidate["potential_flows"], [{
            "writer_root": "reset", "reader_root": "vector:0x0003"
        }])

    def test_xdata_and_sites_without_cfg_owners_are_excluded_from_handoff(self) -> None:
        sites = [
            {
                "file": "fixture.asm", "line": 1, "address_space": "XDATA",
                "owner_status": "unique-cfg-owner", "access": "write",
                "target_ranges": [[0x80, 0x80]], "root_contexts": ["reset"],
            },
            {
                "file": "fixture.asm", "line": 2, "address_space": "IDATA",
                "owner_status": "byte-verified-without-cfg-owner", "access": "read",
                "target_ranges": [[0x80, 0x80]], "root_contexts": ["vector:0x0003"],
            },
        ]

        self.assertEqual(_root_handoff_candidates(sites), [])

    def test_startup_clear_is_not_treated_as_runtime_data_producer(self) -> None:
        clear = {
            **self.site,
            "file": "j7es.asm",
            "line": 4665,
            "label": "code_25F8",
            "mnemonic": "mov",
            "operands": ["@R0", "#0"],
            "access": "write",
            "target_ranges": [[0x80, 0xFF]],
        }
        consumer = {
            **self.site,
            "file": "j7es.asm",
            "line": 9000,
            "access": "read",
            "root_contexts": ["vector:0x0003"],
        }
        clear["indirect_access_role"] = "startup-clear"

        self.assertEqual(_root_handoff_candidates([clear, consumer]), [])

    def test_dynamic_response_serializer_is_not_runtime_consumer(self) -> None:
        producer = {
            **self.site,
            "file": "j7es.asm",
            "line": 9000,
            "access": "write",
            "root_contexts": ["vector:0x0003"],
        }
        serializer = {
            **self.site,
            "file": "j7es.asm",
            "line": 15338,
            "label": "code_C2AD",
            "mnemonic": "mov",
            "operands": ["A", "@R0"],
            "root_contexts": ["reset"],
            "indirect_access_role": "response-serialization",
        }

        self.assertEqual(_root_handoff_candidates([producer, serializer]), [])

    def test_known_startup_and_serializer_sites_receive_reviewed_roles(self) -> None:
        self.assertEqual(
            self.analyze(sites=[{
                **self.site,
                "file": "j7es.asm",
                "label": "code_25F8",
                "mnemonic": "mov",
                "operands": ["@R0", "#0"],
            }])["sites"][0]["indirect_access_role"],
            "startup-clear",
        )
        self.assertEqual(
            self.analyze(sites=[{
                **self.site,
                "file": "j7es.asm",
                "label": "code_C2AD",
            }])["sites"][0]["indirect_access_role"],
            "response-serialization",
        )


if __name__ == "__main__":
    unittest.main()
