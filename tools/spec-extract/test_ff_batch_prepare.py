from __future__ import annotations

import unittest

from ff_batch_prepare import BATCH, function_branch_pcs, function_id_to_item


class FfBatchPrepareTests(unittest.TestCase):
    def test_item_id_is_stable_from_full_cfg_id(self) -> None:
        self.assertEqual(function_id_to_item("MOD00_FN49DC"), "SPEC-ff-49DC")

    def test_branch_sites_select_only_blocks_with_taken_edges(self) -> None:
        function = {
            "blocks": [
                {
                    "instructions": ["0x1000", "0x1002"],
                    "successors": [
                        {"kind": "branch", "to": "0x1010"},
                        {"kind": "fallthrough", "to": "0x1003"},
                    ],
                },
                {
                    "instructions": ["0x1010"],
                    "successors": [{"kind": "return", "to": None}],
                },
            ]
        }
        self.assertEqual(function_branch_pcs(function), ["0x1002"])

    def test_batch_functions_and_spec_ids_are_unique(self) -> None:
        function_ids = [row[0] for row in BATCH]
        item_ids = [function_id_to_item(function_id) for function_id in function_ids]
        self.assertEqual(len(function_ids), 17)
        self.assertEqual(len(set(function_ids)), len(function_ids))
        self.assertEqual(len(set(item_ids)), len(item_ids))
        self.assertIn("MOD00_FN49DC", function_ids)


if __name__ == "__main__":
    unittest.main()
