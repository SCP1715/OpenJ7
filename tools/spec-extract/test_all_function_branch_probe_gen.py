import unittest

from all_function_branch_probe_gen import build


class AllFunctionBranchProbeGenTests(unittest.TestCase):
    def test_emits_both_outcomes_and_lists_branchless_functions(self) -> None:
        branch_block = {
            "id": "BB_0001",
            "start": "0x0001",
            "instructions": ["0x0001"],
            "successors": [
                {"kind": "branch", "to": "0x0003"},
                {"kind": "fallthrough", "to": "0x0002"},
            ],
        }
        cfg = {"functions": [
            {
                "id": "MOD00_FN0001",
                "entry": "0x0001",
                "tier": "A",
                "blocks": [branch_block],
            },
            {
                "id": "MOD00_FN0002",
                "entry": "0x0002",
                "tier": "A",
                "blocks": [{
                    "id": "BB_0002",
                    "start": "0x0002",
                    "instructions": ["0x0002"],
                    "successors": [],
                }],
            },
        ]}
        disasm = [{"address": 1, "mnemonic": "JNZ", "operands": "0x0003"}]

        result = build(cfg, disasm, {"A"})

        self.assertEqual(result["function_count"], 1)
        self.assertEqual(result["branch_site_count"], 1)
        self.assertEqual(result["scenario_count"], 2)
        self.assertEqual(result["unsupported"], [])
        self.assertEqual(len(result["branchless_functions"]), 1)

    def test_same_branch_pc_in_two_functions_is_counted_per_function(self) -> None:
        block = {
            "id": "BB_0001",
            "start": "0x0001",
            "instructions": ["0x0001"],
            "successors": [
                {"kind": "branch", "to": "0x0003"},
                {"kind": "fallthrough", "to": "0x0002"},
            ],
        }
        cfg = {"functions": [
            {"id": "MOD00_FN0001", "entry": "0x0001", "tier": "A", "blocks": [block]},
            {"id": "MOD00_FN0004", "entry": "0x0004", "tier": "A", "blocks": [block]},
        ]}
        disasm = [{"address": 1, "mnemonic": "JNZ", "operands": "0x0003"}]

        result = build(cfg, disasm, {"A"})

        self.assertEqual(result["scenario_count"], 4)
        self.assertEqual(result["unsupported"], [])


if __name__ == "__main__":
    unittest.main()
