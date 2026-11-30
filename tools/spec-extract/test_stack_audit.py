"""Регрессионные проверки ограниченной оценки MCS-51 stack depth."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from stack_audit import _C509_PRIORITY_LEVEL_ROOTS, _disasm_metadata, analyze


def _instruction(
    address: int,
    mnemonic: str,
    flow: str = "normal",
    targets: list[int] | None = None,
    direct_access: list[dict] | None = None,
) -> dict:
    return {
        "address": address,
        "mnemonic": mnemonic,
        "flow": flow,
        "targets": targets or [],
        "direct_access": direct_access or [],
    }


class StackAuditTests(unittest.TestCase):
    def test_composes_software_push_call_frame_and_callee(self) -> None:
        cfg = {
            "functions": [
                {
                    "id": "RESET", "entry": "0x0010", "computed_control_flow": False,
                    "blocks": [{
                        "id": "A", "instructions": ["0x0010", "0x0011", "0x0014", "0x0015"],
                        "successors": [
                            {"kind": "call", "to": "0x0020"},
                            {"kind": "fallthrough", "to": "0x0014"},
                        ],
                    }],
                    "calls": ["0x0020"], "tail_calls": [],
                },
                {
                    "id": "HELPER", "entry": "0x0020", "computed_control_flow": False,
                    "blocks": [{"id": "B", "instructions": ["0x0020", "0x0021", "0x0022"], "successors": []}],
                    "calls": [], "tail_calls": [],
                },
            ],
            "vector_roots": [{"name": "reset", "entry": "0x0010"}],
        }
        rows = [
            _instruction(0x10, "PUSH"),
            _instruction(0x11, "LCALL", "call", [0x20]),
            _instruction(0x14, "POP"),
            _instruction(0x15, "RET", "return"),
            _instruction(0x20, "PUSH"),
            _instruction(0x21, "POP"),
            _instruction(0x22, "RET", "return"),
        ]

        result = analyze(cfg, rows)

        root = result["roots"][0]
        self.assertEqual(root["direct_cfg_peak_candidate_bytes"], 4)
        self.assertEqual(root["call_chain"], ["RESET", "HELPER"])
        self.assertEqual(root["peak_at"], "0x0020")
        self.assertEqual(root["call_edges"][0]["call_site"], "0x0011")
        self.assertEqual(root["call_edges"][0]["return_frame_bytes"], 2)

    def test_marks_positive_stack_growth_cycle(self) -> None:
        cfg = {
            "functions": [{
                "id": "RESET", "entry": "0x0010", "computed_control_flow": False,
                "blocks": [{
                    "id": "LOOP", "instructions": ["0x0010"],
                    "successors": [{"kind": "branch", "to": "0x0010"}],
                }],
                "calls": [], "tail_calls": [],
            }],
            "vector_roots": [{"name": "reset", "entry": "0x0010"}],
        }

        result = analyze(cfg, [_instruction(0x10, "PUSH", "conditional", [0x10])])

        self.assertTrue(result["functions"][0]["unbounded_stack_cycle"])

    def test_interrupt_root_includes_hardware_return_frame(self) -> None:
        cfg = {
            "functions": [{
                "id": "ISR", "entry": "0x0020", "computed_control_flow": False,
                "blocks": [{"id": "ISR", "instructions": ["0x0020", "0x0021"], "successors": []}],
                "calls": [], "tail_calls": [],
            }],
            "vector_roots": [{"name": "timer-1", "entry": "0x0020"}],
        }

        result = analyze(cfg, [_instruction(0x20, "PUSH"), _instruction(0x21, "RETI", "return")])

        self.assertEqual(result["roots"][0]["vector_frame_bytes"], 2)
        self.assertEqual(result["roots"][0]["direct_cfg_peak_candidate_bytes"], 3)

    def test_priority_candidate_sums_one_worst_root_per_level(self) -> None:
        root_names = [
            "reset",
            *(
                name
                for names in _C509_PRIORITY_LEVEL_ROOTS.values()
                for name in names
            ),
        ]
        push_counts = {
            "reset": 1,
            "external-0": 1,
            "timer-0": 4,
            "serial-0": 2,
            "timer-1": 0,
            "external-6": 3,
        }
        functions = []
        roots = []
        instructions = []
        for index, name in enumerate(root_names):
            entry = 0x0100 + index * 0x10
            initial_sp_pc = [entry] if name == "reset" else []
            stack_entry = entry + len(initial_sp_pc)
            pcs = [stack_entry + offset for offset in range(push_counts.get(name, 0))]
            return_pc = stack_entry + len(pcs)
            function_pcs = [*initial_sp_pc, *pcs, return_pc]
            function_id = f"FN_{name}"
            functions.append({
                "id": function_id,
                "entry": f"0x{entry:04X}",
                "computed_control_flow": False,
                "blocks": [{
                    "id": f"BB_{entry:04X}",
                    "instructions": [f"0x{pc:04X}" for pc in function_pcs],
                    "successors": [],
                }],
                "calls": [],
                "tail_calls": [],
            })
            roots.append({"name": name, "entry": f"0x{entry:04X}"})
            if name == "reset":
                sp_init = _instruction(
                    entry,
                    "MOV",
                    direct_access=[{"address": 0x81, "mode": "W", "kind": "byte"}],
                )
                sp_init["operands"] = "0x81,#0xC3"
                instructions.append(sp_init)
            instructions.extend(
                _instruction(pc, "PUSH") for pc in pcs
            )
            instructions.append(_instruction(return_pc, "RET", "return"))

        cfg = {"functions": functions, "vector_roots": roots}
        result = analyze(cfg, instructions)

        candidate = result["priority_nesting_candidate"]
        self.assertTrue(candidate["complete"])
        self.assertEqual(candidate["reset_root_max_bytes"], 1)
        self.assertEqual(
            [level["max_root"] for level in candidate["levels"]],
            ["timer-0", "serial-0", "timer-1", "external-6"],
        )
        self.assertEqual(candidate["conservative_sum_candidate_bytes"], 18)
        self.assertEqual(candidate["candidate_headroom_bytes"], 42)
        self.assertTrue(result["stack_pointer_profile_complete"])
        self.assertTrue(result["reset_root_has_literal_sp_write"])

        bad_sp_rows = list(instructions)
        bad_sp_rows[0] = _instruction(
            0x0100,
            "MOV",
            direct_access=[{"address": 0x81, "mode": "W", "kind": "byte"}],
        )
        bad_sp_rows[0]["operands"] = "0x81,A"
        bad_sp_result = analyze(cfg, bad_sp_rows)
        self.assertFalse(bad_sp_result["stack_pointer_profile_complete"])
        self.assertFalse(bad_sp_result["priority_nesting_candidate"]["complete"])

        misplaced_sp_rows = [dict(row) for row in instructions]
        misplaced_sp_rows[0] = _instruction(0x0100, "MOV")
        other_isr_init = _instruction(
            0x0110,
            "MOV",
            direct_access=[{"address": 0x81, "mode": "W", "kind": "byte"}],
        )
        other_isr_init["operands"] = "0x81,#0xC3"
        isr_entry_row = next(
            index for index, row in enumerate(instructions)
            if row["address"] == 0x0110
        )
        misplaced_sp_rows[isr_entry_row] = other_isr_init
        misplaced_sp_result = analyze(cfg, misplaced_sp_rows)
        self.assertTrue(misplaced_sp_result["stack_pointer_writes_are_literal_c3"])
        self.assertFalse(misplaced_sp_result["reset_root_has_literal_sp_write"])
        self.assertFalse(misplaced_sp_result["priority_nesting_candidate"]["complete"])

    def test_missing_instruction_address_marks_root_incomplete(self) -> None:
        cfg = {
            "functions": [{
                "id": "RESET", "entry": "0x0010", "computed_control_flow": False,
                "blocks": [{
                    "id": "RESET", "instructions": ["0x0010", "0x0011"],
                    "successors": [],
                }],
                "calls": [], "tail_calls": [],
            }],
            "vector_roots": [{"name": "reset", "entry": "0x0010"}],
        }

        result = analyze(cfg, [_instruction(0x10, "RET", "return")])

        self.assertTrue(result["roots"][0]["incomplete"])
        self.assertIn("unresolved_instructions", result["functions"][0])

    def test_unknown_tail_call_target_marks_root_incomplete(self) -> None:
        cfg = {
            "functions": [{
                "id": "RESET", "entry": "0x0010", "computed_control_flow": False,
                "blocks": [{
                    "id": "RESET", "instructions": ["0x0010"],
                    "successors": [{"kind": "tail-call", "to": "0x0020"}],
                }],
                "calls": [], "tail_calls": ["0x0020"],
            }],
            "vector_roots": [{"name": "reset", "entry": "0x0010"}],
        }

        result = analyze(cfg, [_instruction(0x10, "LJMP", "jump", [0x20])])

        self.assertTrue(result["roots"][0]["incomplete"])
        self.assertIn("unresolved_tail_calls", result["functions"][0])

    def test_priority_candidate_is_incomplete_when_vector_roots_are_missing(self) -> None:
        cfg = {
            "functions": [
                {
                    "id": "RESET", "entry": "0x0010", "computed_control_flow": False,
                    "blocks": [{"id": "RESET", "instructions": ["0x0010"], "successors": []}],
                    "calls": [], "tail_calls": [],
                },
                {
                    "id": "UNKNOWN", "entry": "0x0020", "computed_control_flow": False,
                    "blocks": [{"id": "UNKNOWN", "instructions": ["0x0020"], "successors": []}],
                    "calls": [], "tail_calls": [],
                },
            ],
            "vector_roots": [
                {"name": "reset", "entry": "0x0010"},
                {"name": "future-vector", "entry": "0x0020"},
            ],
        }

        result = analyze(cfg, [
            _instruction(0x10, "RET", "return"),
            _instruction(0x20, "RETI", "return"),
        ])

        candidate = result["priority_nesting_candidate"]
        self.assertFalse(candidate["complete"])
        self.assertIsNone(candidate["conservative_sum_candidate_bytes"])
        self.assertIn("external-0", candidate["missing_roots"])
        self.assertEqual(candidate["unmapped_roots"], ["future-vector"])

    def test_tail_call_does_not_add_a_return_frame(self) -> None:
        cfg = {
            "functions": [
                {
                    "id": "RESET", "entry": "0x0010", "computed_control_flow": False,
                    "blocks": [{
                        "id": "A", "instructions": ["0x0010"],
                        "successors": [{"kind": "tail-call", "to": "0x0020"}],
                    }],
                    "calls": [], "tail_calls": ["0x0020"],
                },
                {
                    "id": "HELPER", "entry": "0x0020", "computed_control_flow": False,
                    "blocks": [{"id": "B", "instructions": ["0x0020"], "successors": []}],
                    "calls": [], "tail_calls": [],
                },
            ],
            "vector_roots": [{"name": "reset", "entry": "0x0010"}],
        }
        rows = [
            _instruction(0x10, "LJMP", "jump", [0x20]),
            _instruction(0x20, "PUSH"),
        ]

        result = analyze(cfg, rows)

        self.assertEqual(result["roots"][0]["direct_cfg_peak_candidate_bytes"], 1)
        self.assertEqual(result["roots"][0]["call_chain"], ["RESET", "HELPER"])
        self.assertEqual(result["roots"][0]["call_edges"][0]["return_frame_bytes"], 0)

    def test_recursive_call_chain_is_not_reported_as_bounded(self) -> None:
        cfg = {
            "functions": [{
                "id": "RESET", "entry": "0x0010", "computed_control_flow": False,
                "blocks": [{
                    "id": "A", "instructions": ["0x0010"],
                    "successors": [{"kind": "call", "to": "0x0010"}],
                }],
                "calls": ["0x0010"], "tail_calls": [],
            }],
            "vector_roots": [{"name": "reset", "entry": "0x0010"}],
        }

        result = analyze(cfg, [_instruction(0x10, "LCALL", "call", [0x10])])

        self.assertTrue(result["functions"][0]["recursive"])
        self.assertTrue(result["functions"][0]["unbounded_stack_cycle"])

    def test_inventories_literal_stack_pointer_initialization(self) -> None:
        cfg = {
            "functions": [{
                "id": "RESET", "entry": "0x0010", "computed_control_flow": False,
                "blocks": [{"id": "A", "instructions": ["0x0010"], "successors": []}],
                "calls": [], "tail_calls": [],
            }],
            "vector_roots": [{"name": "reset", "entry": "0x0010"}],
        }
        row = _instruction(
            0x10, "MOV", direct_access=[{"address": 0x81, "mode": "W", "kind": "byte"}]
        )
        row["operands"] = "0x81,#0xC3"

        result = analyze(cfg, [row])

        self.assertEqual(
            result["stack_pointer_write_sites"],
            [{"pc": "0x0010", "operands": "0x81,#0xC3"}],
        )
        self.assertTrue(result["stack_pointer_writes_are_literal_c3"])

    def test_reads_binary_provenance_from_disassembly_header(self) -> None:
        with TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "disasm.lst"
            path.write_text(
                '# {"binary_sha256":"ABCD","binary_size":65536}\n',
                encoding="utf-8",
            )

            metadata = _disasm_metadata(path)

        self.assertEqual(metadata["binary_sha256"], "ABCD")
        self.assertEqual(metadata["binary_size"], 65536)


if __name__ == "__main__":
    unittest.main()
