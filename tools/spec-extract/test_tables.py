"""Проверки извлечения баз таблиц и банков DPTR."""

import unittest

from tables import apply_confirmations, build, markdown


def _row(address, size, mnemonic, operands="", direct_access=None, flow="normal", targets=None):
    return {
        "address": address,
        "bytes": [0] * size,
        "mnemonic": mnemonic,
        "operands": operands,
        "flow": flow,
        "targets": targets or [],
        "direct_access": direct_access or [],
        "decode_flags": [],
    }


def _sfr(address, mode):
    return {"address": address, "mode": mode, "kind": "byte"}


class MultiDptrTableTests(unittest.TestCase):
    def test_table_confirmations_overlay_only_matching_auto_candidates(self):
        model = {
            "table_candidates": [
                {
                    "id": "AUTO_CODE_2000",
                    "address": "0x2000",
                    "space": "CODE",
                    "size_bytes_candidate": None,
                    "size_confidence": "low",
                    "shape_hypothesis": "unknown",
                    "access_type": "code-lookup",
                    "references": ["0x1000"],
                },
                {
                    "id": "AUTO_CODE_3000",
                    "address": "0x3000",
                    "space": "CODE",
                    "size_bytes_candidate": None,
                    "size_confidence": "low",
                    "shape_hypothesis": "unknown",
                    "access_type": "code-lookup",
                    "references": ["0x1001"],
                },
            ],
            "candidate_count": 2,
            "code_lookup_sites": [],
            "scalar_code_reads": [],
            "limitations": [],
        }
        manifest = {
            "schema": "openj7-table-confirmations/v1",
            "tables": [
                {
                    "id": "TBL_CONFIRMED",
                    "address": "0x2000",
                    "size_bytes": 16,
                    "shape": "4x4 bytes",
                    "owner": "SPEC-test",
                    "evidence": "bounded reader",
                },
                {
                    "id": "TBL_NOT_AUTO",
                    "address": "0x4000",
                    "size_bytes": 8,
                    "shape": "8 bytes",
                    "owner": "SPEC-test",
                    "evidence": "explicit record",
                },
            ],
        }

        result = apply_confirmations(model, manifest)

        self.assertEqual(result["confirmed_table_count"], 2)
        self.assertEqual(result["confirmed_auto_candidate_count"], 1)
        self.assertEqual(result["heuristic_candidate_count"], 1)
        self.assertEqual(result["table_candidates"][0]["size_bytes_candidate"], 16)
        self.assertEqual(result["table_candidates"][0]["size_confidence"], "confirmed")
        report = markdown(result)
        self.assertIn("TBL_NOT_AUTO", report)
        self.assertIn("TBL_CONFIRMED", report)
        self.assertIn("AUTO_CODE_3000", report)

    def test_constant_accumulator_lookup_is_scalar_not_table(self):
        rows = [
            _row(0x1000, 3, "MOV", "DPTR,#0x5EF0"),
            _row(0x1003, 1, "CLR", "A"),
            _row(0x1004, 1, "MOVC", "A,@A+DPTR"),
        ]
        cfg = {
            "functions": [{
                "id": "FN_SCALAR",
                "entry": "0x1000",
                "blocks": [{
                    "id": "BB_1000",
                    "start": "0x1000",
                    "instructions": ["0x1000", "0x1003", "0x1004"],
                    "successors": [],
                }],
            }],
            "instruction_owner": {
                f"0x{address:04X}": ["FN_SCALAR"]
                for address in range(0x1000, 0x1005)
            },
        }

        result = build(rows, cfg)

        self.assertEqual(result["table_candidates"], [])
        self.assertEqual(result["scalar_code_reads"][0]["address"], "0x5EF0")
        self.assertEqual(result["scalar_code_reads"][0]["references"], ["0x1004"])
        self.assertEqual(result["code_lookup_sites"][0]["accumulator_index_candidate"], 0)
        self.assertIn("AUTO_SCALAR_CODE_5EF0", markdown(result))

    def test_immediate_nonzero_accumulator_records_effective_scalar_address(self):
        rows = [
            _row(0x1000, 3, "MOV", "DPTR,#0x5EF0"),
            _row(0x1003, 2, "MOV", "A,#0x02"),
            _row(0x1005, 1, "MOVC", "A,@A+DPTR"),
        ]
        cfg = {
            "functions": [{
                "id": "FN_SCALAR",
                "entry": "0x1000",
                "blocks": [{
                    "id": "BB_1000",
                    "start": "0x1000",
                    "instructions": ["0x1000", "0x1003", "0x1005"],
                    "successors": [],
                }],
            }],
            "instruction_owner": {
                f"0x{address:04X}": ["FN_SCALAR"]
                for address in range(0x1000, 0x1006)
            },
        }

        result = build(rows, cfg)

        self.assertEqual(result["table_candidates"], [])
        self.assertEqual(result["scalar_code_reads"][0]["address"], "0x5EF2")

    def test_constant_accumulator_survives_known_non_mutating_instruction(self):
        rows = [
            _row(0x1000, 3, "MOV", "DPTR,#0x5EF0"),
            _row(0x1003, 2, "MOV", "A,#0x02"),
            _row(0x1005, 1, "NOP"),
            _row(0x1006, 1, "MOVC", "A,@A+DPTR"),
        ]
        cfg = {
            "functions": [{
                "id": "FN_SCALAR",
                "entry": "0x1000",
                "blocks": [{
                    "id": "BB_1000",
                    "start": "0x1000",
                    "instructions": ["0x1000", "0x1003", "0x1005", "0x1006"],
                    "successors": [],
                }],
            }],
            "instruction_owner": {
                f"0x{address:04X}": ["FN_SCALAR"]
                for address in range(0x1000, 0x1007)
            },
        }

        result = build(rows, cfg)

        self.assertEqual(result["scalar_code_reads"][0]["address"], "0x5EF2")
        self.assertEqual(result["code_lookup_sites"][0]["accumulator_index_candidate"], 2)

    def test_accumulator_arithmetic_invalidates_known_scalar_index(self):
        rows = [
            _row(0x1000, 3, "MOV", "DPTR,#0x5EF0"),
            _row(0x1003, 2, "MOV", "A,#0x02"),
            _row(0x1005, 2, "ADD", "A,#0x01"),
            _row(0x1007, 1, "MOVC", "A,@A+DPTR"),
        ]
        cfg = {
            "functions": [{
                "id": "FN_TABLE",
                "entry": "0x1000",
                "blocks": [{
                    "id": "BB_1000",
                    "start": "0x1000",
                    "instructions": ["0x1000", "0x1003", "0x1005", "0x1007"],
                    "successors": [],
                }],
            }],
            "instruction_owner": {
                f"0x{address:04X}": ["FN_TABLE"]
                for address in range(0x1000, 0x1008)
            },
        }

        result = build(rows, cfg)

        self.assertEqual(result["scalar_code_reads"], [])
        self.assertIsNone(result["code_lookup_sites"][0]["accumulator_index_candidate"])

    def test_accumulator_constant_is_not_propagated_across_basic_block_entry(self):
        rows = [
            _row(0x1000, 3, "MOV", "DPTR,#0x5EF0"),
            _row(0x1003, 2, "MOV", "A,#0x02"),
            _row(0x1005, 1, "NOP"),
            _row(0x1006, 1, "MOVC", "A,@A+DPTR"),
        ]
        cfg = {
            "functions": [{
                "id": "FN_TABLE",
                "entry": "0x1000",
                "blocks": [
                    {
                        "id": "BB_1000",
                        "start": "0x1000",
                        "instructions": ["0x1000", "0x1003"],
                        "successors": [{"kind": "fallthrough", "to": "0x1005"}],
                    },
                    {
                        "id": "BB_1005",
                        "start": "0x1005",
                        "instructions": ["0x1005", "0x1006"],
                        "successors": [],
                    },
                ],
            }],
            "instruction_owner": {
                f"0x{address:04X}": ["FN_TABLE"]
                for address in range(0x1000, 0x1007)
            },
        }

        result = build(rows, cfg)

        self.assertEqual(result["scalar_code_reads"], [])
        self.assertIsNone(result["code_lookup_sites"][0]["accumulator_index_candidate"])

    def test_standard_dptr_zero_lookup_remains_supported(self):
        rows = [
            _row(0x1000, 3, "MOV", "DPTR,#0x2000"),
            _row(0x1003, 1, "MOVC", "A,@A+DPTR"),
        ]

        result = build(rows)

        self.assertEqual(len(result["table_candidates"]), 1)
        self.assertEqual(result["table_candidates"][0]["address"], "0x2000")
        self.assertEqual(result["table_candidates"][0]["references"], ["0x1003"])

    def test_dpsel_keeps_independent_code_and_xdata_pointer_bases(self):
        rows = [
            _row(0x1000, 3, "MOV", "0x92,#0x03", [_sfr(0x92, "W")]),
            _row(0x1003, 3, "MOV", "DPTR,#0xCA07"),
            _row(0x1006, 3, "MOV", "0x92,#0x04", [_sfr(0x92, "W")]),
            _row(0x1009, 3, "MOV", "DPTR,#0xF400"),
            _row(0x100C, 3, "MOV", "0x92,#0x03", [_sfr(0x92, "W")]),
            _row(0x100F, 1, "MOVC", "A,@A+DPTR"),
        ]
        cfg = {"instruction_owner": {f"0x{address:04X}": ["FN_TABLE"] for address in range(0x1000, 0x1011)}}

        result = build(rows, cfg)

        self.assertEqual(len(result["table_candidates"]), 1)
        table = result["table_candidates"][0]
        self.assertEqual(table["address"], "0xCA07")
        self.assertEqual(table["references"], ["0x100F"])
        self.assertEqual(table["function_ids"], ["FN_TABLE"])
        self.assertEqual(result["xdata_access_candidates"], [])

    def test_indexed_dpl_dph_updates_keep_the_table_origin(self):
        rows = [
            _row(0x1000, 3, "MOV", "0x92,#0x03", [_sfr(0x92, "W")]),
            _row(0x1003, 3, "MOV", "DPTR,#0xCA07"),
            _row(0x1006, 1, "MOV", "A,R1"),
            _row(0x1007, 2, "ADD", "A,0x82", [_sfr(0x82, "R")]),
            _row(0x1009, 2, "MOV", "0x82,A", [_sfr(0x82, "W")]),
            _row(0x100B, 1, "CLR", "A"),
            _row(0x100C, 2, "ADDC", "A,0x83", [_sfr(0x83, "R")]),
            _row(0x100E, 2, "MOV", "0x83,A", [_sfr(0x83, "W")]),
            _row(0x1010, 1, "MOVC", "A,@A+DPTR"),
        ]

        result = build(rows)

        self.assertEqual(len(result["table_candidates"]), 1)
        table = result["table_candidates"][0]
        self.assertEqual(table["address"], "0xCA07")
        self.assertEqual(table["references"], ["0x1010"])
        site = result["code_lookup_sites"][0]
        self.assertEqual(site["base_candidate"], "0xCA07")
        self.assertEqual(site["address_relation"], "indexed-from-base")

    def test_dynamic_dpsel_tracks_loaded_base_without_guessing_bank(self):
        rows = [
            _row(0x1000, 1, "MOV", "0x92,A", [_sfr(0x92, "W")]),
            _row(0x1001, 3, "MOV", "DPTR,#0xCA07"),
            _row(0x1004, 1, "MOVC", "A,@A+DPTR"),
        ]

        result = build(rows)

        self.assertEqual(result["table_candidates"][0]["address"], "0xCA07")
        site = result["code_lookup_sites"][0]
        self.assertEqual(site["base_candidate"], "0xCA07")
        self.assertEqual(site["base_resolution"], "unresolved-dpsel-bank")

    def test_unknown_bank_tracks_loaded_base_after_dpsel_mutating_call(self):
        rows = [
            _row(0x1000, 3, "LCALL", "0x2000", flow="call", targets=[0x2000]),
            _row(0x1003, 3, "MOV", "DPTR,#0x5ED0"),
            _row(0x1006, 1, "MOVC", "A,@A+DPTR"),
            _row(0x2000, 3, "MOV", "0x92,#0x04", [_sfr(0x92, "W")]),
        ]
        cfg = {
            "functions": [
                {"id": "FN_CALLER", "entry": "0x1000"},
                {"id": "FN_CALLEE", "entry": "0x2000"},
            ],
            "instruction_owner": {
                "0x1000": ["FN_CALLER"],
                "0x1003": ["FN_CALLER"],
                "0x1006": ["FN_CALLER"],
                "0x2000": ["FN_CALLEE"],
            },
        }

        result = build(rows, cfg)

        self.assertEqual(result["table_candidates"][0]["address"], "0x5ED0")
        site = result["code_lookup_sites"][0]
        self.assertEqual(site["base_resolution"], "unresolved-dpsel-bank")
        self.assertEqual(site["function_ids"], ["FN_CALLER"])

    def test_cfg_join_recovers_alternate_dptr_base(self):
        rows = [
            _row(0x1000, 3, "MOV", "DPTR,#0xA5AB"),
            _row(0x1003, 3, "JNB", "bit 0xE7,0x100B", flow="conditional", targets=[0x100B]),
            _row(0x1006, 3, "MOV", "DPTR,#0xA5A0"),
            _row(0x1009, 2, "SJMP", "0x100C", flow="jump", targets=[0x100C]),
            _row(0x100B, 1, "NOP"),
            _row(0x100C, 1, "MOVC", "A,@A+DPTR"),
        ]
        cfg = {
            "functions": [{
                "id": "FN_TABLE",
                "entry": "0x1000",
                "blocks": [
                    {
                        "id": "BB_1000",
                        "start": "0x1000",
                        "instructions": ["0x1000", "0x1003"],
                        "successors": [
                            {"kind": "branch", "to": "0x100B"},
                            {"kind": "fallthrough", "to": "0x1006"},
                        ],
                    },
                    {
                        "id": "BB_1006",
                        "start": "0x1006",
                        "instructions": ["0x1006", "0x1009"],
                        "successors": [{"kind": "jump", "to": "0x100C"}],
                    },
                    {
                        "id": "BB_100B",
                        "start": "0x100B",
                        "instructions": ["0x100B"],
                        "successors": [{"kind": "fallthrough", "to": "0x100C"}],
                    },
                    {
                        "id": "BB_100C",
                        "start": "0x100C",
                        "instructions": ["0x100C"],
                        "successors": [],
                    },
                ],
            }],
            "instruction_owner": {f"0x{address:04X}": ["FN_TABLE"] for address in range(0x1000, 0x100D)},
        }

        result = build(rows, cfg)

        self.assertEqual(
            {table["address"] for table in result["table_candidates"]},
            {"0xA5A0", "0xA5AB"},
        )
        self.assertTrue(
            all(
                table["size_bytes_candidate"] is None
                for table in result["table_candidates"]
            )
        )
        alternate = next(
            site for site in result["code_lookup_sites"]
            if site["base_candidate"] == "0xA5AB"
        )
        self.assertEqual(alternate["address"], "0x100C")
        self.assertEqual(alternate["base_resolution"], "cfg-predecessor-path")
        self.assertEqual(alternate["base_definition_pc"], "0x1000")
        self.assertIn("0x1000→0x100C", markdown(result))


if __name__ == "__main__":
    unittest.main()
