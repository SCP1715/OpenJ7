"""Проверки объединения instruction-level векторов по нескольким SPEC scopes."""

import unittest

from branch_probe_gen import generate_many, generate_many_functions


class BranchProbeGeneratorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.cfg = {
            "functions": [
                {
                    "id": "MOD00_FN0001",
                    "blocks": [
                        {
                            "id": "BB_0001",
                            "start": "0x0001",
                            "instructions": ["0x0001"],
                            "successors": [
                                {"kind": "branch", "to": "0x0003"},
                                {"kind": "fallthrough", "to": "0x0002"},
                            ],
                        },
                        {
                            "id": "BB_0010",
                            "start": "0x0010",
                            "instructions": ["0x0010"],
                            "successors": [
                                {"kind": "branch", "to": "0x0012"},
                                {"kind": "fallthrough", "to": "0x0011"},
                            ],
                        },
                    ],
                }
            ]
        }
        self.disasm = [
            {"address": 0x0001, "mnemonic": "JZ", "operands": "0x0003"},
            {"address": 0x0010, "mnemonic": "JNZ", "operands": "0x0012"},
        ]
        self.scopes = {
            "functions": {
                "MOD00_FN0001": [
                    {"item_id": "SPEC-one", "start": "0x0001", "end_exclusive": "0x0002"},
                    {"item_id": "SPEC-two", "start": "0x0010", "end_exclusive": "0x0011"},
                ]
            }
        }

    def test_combines_distinct_scopes_and_preserves_item_ids(self) -> None:
        result, unsupported = generate_many(
            self.cfg, self.disasm, self.scopes, "MOD00_FN0001",
            ["SPEC-one", "SPEC-two"], True,
        )
        self.assertEqual(unsupported, [])
        self.assertEqual(len(result["scenarios"]), 4)
        self.assertEqual(
            {row["spec_item"] for row in result["scenarios"]},
            {"SPEC-one", "SPEC-two"},
        )

    def test_disjoint_ranges_select_branch_instruction_addresses(self) -> None:
        cfg = {"functions": [{
            "id": "MOD00_FN0001",
            "blocks": [
                {"id": "BB_0001", "start": "0x0001", "instructions": ["0x0001", "0x0002"], "successors": [{"kind": "branch", "to": "0x0007"}, {"kind": "fallthrough", "to": "0x0003"}]},
                {"id": "BB_0003", "start": "0x0003", "instructions": ["0x0003", "0x0004"], "successors": [{"kind": "branch", "to": "0x0008"}, {"kind": "fallthrough", "to": "0x0005"}]},
            ],
        }]}
        disasm = [
            {"address": 0x0002, "mnemonic": "JZ", "operands": "0x0007"},
            {"address": 0x0004, "mnemonic": "JNZ", "operands": "0x0008"},
        ]
        scopes = {"functions": {"MOD00_FN0001": [{
            "item_id": "SPEC-disjoint",
            "ranges": [
                {"start": "0x0002", "end_exclusive": "0x0003"},
                {"start": "0x0004", "end_exclusive": "0x0005"},
            ],
        }]}}

        result, unsupported = generate_many(
            cfg, disasm, scopes, "MOD00_FN0001", ["SPEC-disjoint"], True
        )

        self.assertEqual(unsupported, [])
        self.assertEqual(len(result["scenarios"]), 4)
        self.assertEqual({row["start_pc"] for row in result["scenarios"]}, {"0x0002", "0x0004"})

    def test_source_flow_region_selects_exact_branch_points(self) -> None:
        scopes = {"functions": {"MOD00_FN0001": [{
            "item_id": "SPEC-flow",
            "source_flow_region": "selected",
        }]}}
        flow = {"regions": [{"id": "selected", "pcs": ["0x0010"]}]}

        result, unsupported = generate_many(
            self.cfg, self.disasm, scopes, "MOD00_FN0001", ["SPEC-flow"],
            True, flow,
        )

        self.assertEqual(unsupported, [])
        self.assertEqual(len(result["scenarios"]), 2)
        self.assertEqual({row["start_pc"] for row in result["scenarios"]}, {"0x0010"})

    def test_source_flow_scope_rejects_mixed_range(self) -> None:
        scopes = {"functions": {"MOD00_FN0001": [{
            "item_id": "SPEC-flow",
            "source_flow_region": "selected",
            "start": "0x0001",
            "end_exclusive": "0x0002",
        }]}}
        flow = {"regions": [{"id": "selected", "pcs": ["0x0001"]}]}

        with self.assertRaisesRegex(ValueError, "нельзя смешивать"):
            generate_many(
                self.cfg, self.disasm, scopes, "MOD00_FN0001", ["SPEC-flow"],
                True, flow,
            )

    def test_duplicate_scope_ids_fail_closed(self) -> None:
        with self.assertRaisesRegex(ValueError, "duplicate scenario IDs"):
            generate_many(
                self.cfg, self.disasm, self.scopes, "MOD00_FN0001",
                ["SPEC-one", "SPEC-one"], True,
            )

    def test_combines_one_contract_across_helper_functions(self) -> None:
        cfg = {"functions": [
            {
                "id": "MOD00_FN0001",
                "blocks": [{
                    "id": "BB_0001", "start": "0x0001",
                    "instructions": ["0x0001"],
                    "successors": [
                        {"kind": "branch", "to": "0x0003"},
                        {"kind": "fallthrough", "to": "0x0002"},
                    ],
                }],
            },
            {
                "id": "MOD00_FN0010",
                "blocks": [{
                    "id": "BB_0010", "start": "0x0010",
                    "instructions": ["0x0010"],
                    "successors": [
                        {"kind": "branch", "to": "0x0012"},
                        {"kind": "fallthrough", "to": "0x0011"},
                    ],
                }],
            },
        ]}
        scopes = {"functions": {
            "MOD00_FN0001": [{
                "item_id": "SPEC-shared", "start": "0x0001",
                "end_exclusive": "0x0002",
            }],
            "MOD00_FN0010": [{
                "item_id": "SPEC-shared", "start": "0x0010",
                "end_exclusive": "0x0011",
            }],
        }}

        result, unsupported = generate_many_functions(
            cfg, self.disasm, scopes,
            ["MOD00_FN0001", "MOD00_FN0010"], ["SPEC-shared"], True,
        )

        self.assertEqual(unsupported, [])
        self.assertEqual(len(result["scenarios"]), 4)
        self.assertEqual(
            {row["function_id"] for row in result["scenarios"]},
            {"MOD00_FN0001", "MOD00_FN0010"},
        )
        self.assertEqual(
            {row["spec_item"] for row in result["scenarios"]},
            {"SPEC-shared"},
        )

    def test_taken_self_loop_uses_single_step_instead_of_initial_pc_breakpoint(self) -> None:
        cfg = {
            "functions": [{
                "id": "MOD00_FN0001",
                "blocks": [{
                    "id": "BB_0001",
                    "start": "0x0001",
                    "instructions": ["0x0001"],
                    "successors": [
                        {"kind": "branch", "to": "0x0001"},
                        {"kind": "fallthrough", "to": "0x0003"},
                    ],
                }],
            }]
        }
        disasm = [{"address": 0x0001, "mnemonic": "JB", "operands": "bit 0xDC,0x0001"}]
        scopes = {"functions": {"MOD00_FN0001": [{
            "item_id": "SPEC-loop", "start": "0x0001", "end_exclusive": "0x0002",
            "single_step_preconditions": {"0x0001": {
                "set_ram": [],
                "set_sfr": [{"name": "ADC_CTRL", "value": "0x53"}],
                "snapshot_sfr": ["ADC_STATUS"],
            }},
        }]}}

        result, unsupported = generate_many(
            cfg, disasm, scopes, "MOD00_FN0001", ["SPEC-loop"], True
        )

        taken = next(row for row in result["scenarios"] if row["id"].endswith("TAKEN"))
        self.assertEqual(unsupported, [])
        self.assertEqual(taken["single_step"], 1)
        self.assertEqual(taken["breakpoints"], [])
        self.assertEqual(taken["set_ram"], [])
        self.assertEqual(taken["set_sfr"], [{"name": "ADC_CTRL", "value": "0x53"}])
        self.assertIn("ADC_STATUS", taken["snapshot"]["sfr"])

    def test_scope_can_single_step_every_conditional_edge(self) -> None:
        scopes = {"functions": {"MOD00_FN0001": [{
            "item_id": "SPEC-single-step",
            "start": "0x0001",
            "end_exclusive": "0x0002",
            "single_step_branches": True,
        }]}}

        result, unsupported = generate_many(
            self.cfg, self.disasm, scopes, "MOD00_FN0001", ["SPEC-single-step"], True
        )

        self.assertEqual(unsupported, [])
        self.assertEqual(len(result["scenarios"]), 2)
        self.assertTrue(all(row["single_step"] == 1 for row in result["scenarios"]))
        self.assertTrue(all(row["breakpoints"] == [] for row in result["scenarios"]))
        self.assertTrue(all(
            "exactly one conditional instruction" in row["stimulus"]["interpretation"]
            for row in result["scenarios"]
        ))

    def test_scope_can_leave_hardware_owned_branch_to_a_dedicated_probe(self) -> None:
        scopes = {"functions": {"MOD00_FN0001": [{
            "item_id": "SPEC-hardware-branch",
            "start": "0x0001",
            "end_exclusive": "0x0011",
            "excluded_branch_pcs": ["0x0010"],
        }]}}

        result, unsupported = generate_many(
            self.cfg, self.disasm, scopes,
            "MOD00_FN0001", ["SPEC-hardware-branch"], True,
        )

        self.assertEqual(unsupported, [])
        self.assertEqual(len(result["scenarios"]), 2)
        self.assertTrue(all(row["start_pc"] == "0x0001" for row in result["scenarios"]))

    def test_cjne_register_immediate_seeds_active_register_bank(self) -> None:
        scopes = {"functions": {"MOD00_FN0001": [{
            "item_id": "SPEC-cjne-register",
            "start": "0x0001",
            "end_exclusive": "0x0002",
        }]}}
        cfg = {"functions": [{
            "id": "MOD00_FN0001",
            "blocks": [{
                "id": "BB_0001",
                "start": "0x0001",
                "instructions": ["0x0001"],
                "successors": [
                    {"kind": "branch", "to": "0x0003"},
                    {"kind": "fallthrough", "to": "0x0002"},
                ],
            }],
        }]}
        disasm = [{"address": 0x0001, "mnemonic": "CJNE", "operands": "R1,#0xFF,0x0003"}]

        result, unsupported = generate_many(
            cfg, disasm, scopes, "MOD00_FN0001", ["SPEC-cjne-register"], True
        )

        self.assertEqual(unsupported, [])
        taken = next(row for row in result["scenarios"] if row["branch"].endswith("0x0003"))
        fallthrough = next(row for row in result["scenarios"] if row["branch"].endswith("0x0002"))
        self.assertEqual(taken["set_ram"], [{"space": "D", "address": "0x01", "bytes": [0]}])
        self.assertEqual(fallthrough["set_ram"], [{"space": "D", "address": "0x01", "bytes": [255]}])

    def test_cjne_register_uses_configured_interrupt_bank(self) -> None:
        cfg = {"functions": [{
            "id": "MOD00_FN0001",
            "blocks": [{
                "id": "BB_0001",
                "start": "0x0001",
                "instructions": ["0x0001"],
                "successors": [
                    {"kind": "branch", "to": "0x0003"},
                    {"kind": "fallthrough", "to": "0x0002"},
                ],
            }],
        }]}
        scopes = {"functions": {"MOD00_FN0001": [{
            "item_id": "SPEC-bank3",
            "start": "0x0001",
            "end_exclusive": "0x0002",
            "register_bank": 3,
        }]}}
        disasm = [{
            "address": 0x0001,
            "mnemonic": "CJNE",
            "operands": "R6,#0x39,0x0003",
        }]

        result, unsupported = generate_many(
            cfg, disasm, scopes, "MOD00_FN0001", ["SPEC-bank3"], True
        )

        self.assertEqual(unsupported, [])
        taken = next(row for row in result["scenarios"] if row["branch"].endswith("0x0003"))
        fallthrough = next(row for row in result["scenarios"] if row["branch"].endswith("0x0002"))
        self.assertEqual(taken["set_ram"], [{"space": "D", "address": "0x1E", "bytes": [0x3A]}])
        self.assertEqual(fallthrough["set_ram"], [{"space": "D", "address": "0x1E", "bytes": [0x39]}])
        self.assertIn({"name": "PSW", "value": "0x18"}, taken["set_sfr"])
        self.assertIn({"name": "PSW", "value": "0x18"}, fallthrough["set_sfr"])

    def test_carry_seed_preserves_configured_register_bank(self) -> None:
        cfg = {"functions": [{
            "id": "MOD00_FN0001",
            "blocks": [{
                "id": "BB_0001",
                "start": "0x0001",
                "instructions": ["0x0001"],
                "successors": [
                    {"kind": "branch", "to": "0x0003"},
                    {"kind": "fallthrough", "to": "0x0002"},
                ],
            }],
        }]}
        scopes = {"functions": {"MOD00_FN0001": [{
            "item_id": "SPEC-bank3-carry",
            "start": "0x0001",
            "end_exclusive": "0x0002",
            "register_bank": 3,
        }]}}
        disasm = [{
            "address": 0x0001,
            "mnemonic": "JC",
            "operands": "0x0003",
        }]

        result, unsupported = generate_many(
            cfg, disasm, scopes, "MOD00_FN0001", ["SPEC-bank3-carry"], True
        )

        self.assertEqual(unsupported, [])
        taken = next(row for row in result["scenarios"] if row["branch"].endswith("0x0003"))
        fallthrough = next(row for row in result["scenarios"] if row["branch"].endswith("0x0002"))
        self.assertEqual(taken["set_ram"], [])
        self.assertEqual(fallthrough["set_ram"], [])
        self.assertIn({"name": "PSW", "value": "0x98"}, taken["set_sfr"])
        self.assertIn({"name": "PSW", "value": "0x18"}, fallthrough["set_sfr"])

    def test_psw_bit_seed_preserves_bank_and_selects_other_flag(self) -> None:
        cfg = {"functions": [{
            "id": "MOD00_FN0001",
            "blocks": [{
                "id": "BB_0001",
                "start": "0x0001",
                "instructions": ["0x0001"],
                "successors": [
                    {"kind": "branch", "to": "0x0003"},
                    {"kind": "fallthrough", "to": "0x0002"},
                ],
            }],
        }]}
        scopes = {"functions": {"MOD00_FN0001": [{
            "item_id": "SPEC-bank3-psw-flag",
            "start": "0x0001",
            "end_exclusive": "0x0002",
            "register_bank": 3,
        }]}}
        disasm = [{
            "address": 0x0001,
            "mnemonic": "JB",
            "operands": "bit 0xD5,0x0003",
        }]

        result, unsupported = generate_many(
            cfg, disasm, scopes, "MOD00_FN0001", ["SPEC-bank3-psw-flag"], True
        )

        self.assertEqual(unsupported, [])
        taken = next(row for row in result["scenarios"] if row["branch"].endswith("0x0003"))
        fallthrough = next(row for row in result["scenarios"] if row["branch"].endswith("0x0002"))
        self.assertEqual(taken["set_ram"], [])
        self.assertEqual(fallthrough["set_ram"], [])
        self.assertIn({"name": "PSW", "value": "0x38"}, taken["set_sfr"])
        self.assertIn({"name": "PSW", "value": "0x18"}, fallthrough["set_sfr"])

    def test_cjne_indirect_register_immediate_seeds_pointer_and_value(self) -> None:
        cfg = {"functions": [{
            "id": "MOD00_FN0001",
            "blocks": [{
                "id": "BB_0001",
                "start": "0x0001",
                "instructions": ["0x0001"],
                "successors": [
                    {"kind": "branch", "to": "0x0003"},
                    {"kind": "fallthrough", "to": "0x0002"},
                ],
            }],
        }]}
        disasm = [{"address": 0x0001, "mnemonic": "CJNE", "operands": "@R1,#0x03,0x0003"}]
        scopes = {"functions": {"MOD00_FN0001": [{
            "item_id": "SPEC-cjne-indirect",
            "start": "0x0001",
            "end_exclusive": "0x0002",
        }]}}

        result, unsupported = generate_many(
            cfg, disasm, scopes, "MOD00_FN0001", ["SPEC-cjne-indirect"], True
        )

        self.assertEqual(unsupported, [])
        taken = next(row for row in result["scenarios"] if row["branch"].endswith("0x0003"))
        fallthrough = next(row for row in result["scenarios"] if row["branch"].endswith("0x0002"))
        self.assertEqual(
            taken["set_ram"],
            [
                {"space": "D", "address": "0x01", "bytes": [0x60]},
                {"space": "D", "address": "0x60", "bytes": [4]},
            ],
        )
        self.assertEqual(
            fallthrough["set_ram"],
            [
                {"space": "D", "address": "0x01", "bytes": [0x60]},
                {"space": "D", "address": "0x60", "bytes": [3]},
            ],
        )

    def test_cjne_indirect_register_uses_configured_interrupt_bank(self) -> None:
        cfg = {"functions": [{
            "id": "MOD00_FN0001",
            "blocks": [{
                "id": "BB_0001",
                "start": "0x0001",
                "instructions": ["0x0001"],
                "successors": [
                    {"kind": "branch", "to": "0x0003"},
                    {"kind": "fallthrough", "to": "0x0002"},
                ],
            }],
        }]}
        scopes = {"functions": {"MOD00_FN0001": [{
            "item_id": "SPEC-indirect-bank3",
            "start": "0x0001",
            "end_exclusive": "0x0002",
            "register_bank": 3,
        }]}}
        disasm = [{
            "address": 0x0001,
            "mnemonic": "CJNE",
            "operands": "@R1,#0x03,0x0003",
        }]

        result, unsupported = generate_many(
            cfg, disasm, scopes, "MOD00_FN0001", ["SPEC-indirect-bank3"], True
        )

        self.assertEqual(unsupported, [])
        taken = next(row for row in result["scenarios"] if row["branch"].endswith("0x0003"))
        fallthrough = next(row for row in result["scenarios"] if row["branch"].endswith("0x0002"))
        self.assertEqual(
            taken["set_ram"],
            [
                {"space": "D", "address": "0x19", "bytes": [0x60]},
                {"space": "D", "address": "0x60", "bytes": [4]},
            ],
        )
        self.assertEqual(
            fallthrough["set_ram"],
            [
                {"space": "D", "address": "0x19", "bytes": [0x60]},
                {"space": "D", "address": "0x60", "bytes": [3]},
            ],
        )
        self.assertIn({"name": "PSW", "value": "0x18"}, taken["set_sfr"])

    def test_djnz_register_seeds_the_reset_register_bank(self) -> None:
        for register in ("R0", "R2"):
            with self.subTest(register=register):
                cfg = {
                    "functions": [{
                        "id": "MOD00_FN0001",
                        "blocks": [{
                            "id": "BB_0001",
                            "start": "0x0001",
                            "instructions": ["0x0001"],
                            "successors": [
                                {"kind": "branch", "to": "0x0003"},
                                {"kind": "fallthrough", "to": "0x0002"},
                            ],
                        }],
                    }]
                }
                disasm = [{
                    "address": 0x0001,
                    "mnemonic": "DJNZ",
                    "operands": f"{register},0x0003",
                }]
                scopes = {"functions": {"MOD00_FN0001": [{
                    "item_id": "SPEC-loop",
                    "start": "0x0001",
                    "end_exclusive": "0x0002",
                }]}}

                result, unsupported = generate_many(
                    cfg, disasm, scopes, "MOD00_FN0001", ["SPEC-loop"], True
                )

                direct = f"0x{int(register[1]):02X}"
                self.assertEqual(unsupported, [])
                self.assertEqual(len(result["scenarios"]), 2)
                taken = next(row for row in result["scenarios"] if row["branch"].endswith("0x0003"))
                fallthrough = next(row for row in result["scenarios"] if row["branch"].endswith("0x0002"))
                self.assertEqual(taken["set_ram"], [{"space": "D", "address": direct, "bytes": [2]}])
                self.assertEqual(fallthrough["set_ram"], [{"space": "D", "address": direct, "bytes": [1]}])

    def test_djnz_register_uses_configured_interrupt_bank(self) -> None:
        cfg = {"functions": [{
            "id": "MOD00_FN0001",
            "blocks": [{
                "id": "BB_0001",
                "start": "0x0001",
                "instructions": ["0x0001"],
                "successors": [
                    {"kind": "branch", "to": "0x0003"},
                    {"kind": "fallthrough", "to": "0x0002"},
                ],
            }],
        }]}
        scopes = {"functions": {"MOD00_FN0001": [{
            "item_id": "SPEC-djnz-bank3",
            "start": "0x0001",
            "end_exclusive": "0x0002",
            "register_bank": 3,
        }]}}
        disasm = [{
            "address": 0x0001,
            "mnemonic": "DJNZ",
            "operands": "R2,0x0003",
        }]

        result, unsupported = generate_many(
            cfg, disasm, scopes, "MOD00_FN0001", ["SPEC-djnz-bank3"], True
        )

        self.assertEqual(unsupported, [])
        taken = next(row for row in result["scenarios"] if row["branch"].endswith("0x0003"))
        fallthrough = next(row for row in result["scenarios"] if row["branch"].endswith("0x0002"))
        self.assertEqual(taken["set_ram"], [{"space": "D", "address": "0x1A", "bytes": [2]}])
        self.assertEqual(fallthrough["set_ram"], [{"space": "D", "address": "0x1A", "bytes": [1]}])
        self.assertIn({"name": "PSW", "value": "0x18"}, taken["set_sfr"])
        self.assertIn({"name": "PSW", "value": "0x18"}, fallthrough["set_sfr"])

    def test_acc_bit_branch_seeds_the_selected_accumulator_bit(self) -> None:
        cfg = {"functions": [{
            "id": "MOD00_FN0001",
            "blocks": [{
                "id": "BB_0001", "start": "0x0001", "instructions": ["0x0001"],
                "successors": [
                    {"kind": "branch", "to": "0x0003"},
                    {"kind": "fallthrough", "to": "0x0002"},
                ],
            }],
        }]}
        disasm = [{"address": 0x0001, "mnemonic": "JNB", "operands": "ACC.6,0x0003"}]
        scopes = {"functions": {"MOD00_FN0001": [{
            "item_id": "SPEC-acc-bit", "start": "0x0001", "end_exclusive": "0x0002",
        }]}}

        result, unsupported = generate_many(
            cfg, disasm, scopes, "MOD00_FN0001", ["SPEC-acc-bit"], True
        )

        taken = next(row for row in result["scenarios"] if row["branch"].endswith("0x0003"))
        fallthrough = next(row for row in result["scenarios"] if row["branch"].endswith("0x0002"))
        self.assertEqual(unsupported, [])
        self.assertEqual(taken["set_sfr"], [{"name": "ACC", "value": "0x00"}])
        self.assertEqual(fallthrough["set_sfr"], [{"name": "ACC", "value": "0x40"}])

    def test_djnz_b_seeds_and_snapshots_the_b_sfr(self) -> None:
        cfg = {"functions": [{
            "id": "MOD00_FN0001",
            "blocks": [{
                "id": "BB_0001", "start": "0x0001", "instructions": ["0x0001"],
                "successors": [
                    {"kind": "branch", "to": "0x0003"},
                    {"kind": "fallthrough", "to": "0x0002"},
                ],
            }],
        }]}
        disasm = [{"address": 0x0001, "mnemonic": "DJNZ", "operands": "B,0x0003"}]
        scopes = {"functions": {"MOD00_FN0001": [{
            "item_id": "SPEC-b-loop", "start": "0x0001", "end_exclusive": "0x0002",
        }]}}

        result, unsupported = generate_many(
            cfg, disasm, scopes, "MOD00_FN0001", ["SPEC-b-loop"], True
        )

        taken = next(row for row in result["scenarios"] if row["branch"].endswith("0x0003"))
        fallthrough = next(row for row in result["scenarios"] if row["branch"].endswith("0x0002"))
        self.assertEqual(unsupported, [])
        self.assertEqual(taken["set_sfr"], [{"name": "B", "value": "0x02"}])
        self.assertEqual(fallthrough["set_sfr"], [{"name": "B", "value": "0x01"}])
        self.assertIn("B", taken["snapshot"]["sfr"])
        self.assertIn("B", fallthrough["snapshot"]["sfr"])


if __name__ == "__main__":
    unittest.main()
