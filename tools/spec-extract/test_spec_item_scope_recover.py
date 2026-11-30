"""Проверки восстановления sub-spec scope из существующих векторов."""

import unittest

from spec_item_scope_recover import merge_split_configs, recover_scope_config


class SpecItemScopeRecoveryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.spec = """# Test

| ID | Contract | Identifiers | Status | Tier |
|---|---|---|---|---|
| `SPEC-reset-016` | Launch calculation | — | `index only` | A |
| `SPEC-reset-024` | RAM capture | — | `index only` | A |

### `SPEC-reset-002` — Early route
- Function ID: `MOD00_FNDF24`
- CFG branch scope: 0x0002
"""
        self.cfg = {"functions": [{
            "id": "MOD00_FNDF24",
            "blocks": [
                {
                    "id": "BB_0000",
                    "start": "0x0000",
                    "instructions": ["0x0000", "0x0002"],
                    "successors": [
                        {"kind": "branch", "to": "0x0010"},
                        {"kind": "fallthrough", "to": "0x0004"},
                    ],
                },
                {
                    "id": "BB_0004",
                    "start": "0x0004",
                    "instructions": ["0x0004", "0x0005"],
                    "successors": [
                        {"kind": "branch", "to": "0x0014"},
                        {"kind": "fallthrough", "to": "0x0006"},
                    ],
                },
            ],
        }]}
        self.vectors = [
            {
                "id": "CFG-MOD00_FNDF24-BB_0000-TAKEN",
                "function_id": "MOD00_FNDF24",
                "spec_item": "SPEC-reset-016",
                "stimulus": {"instruction_pc": "0x0002", "selected_outcome": "taken"},
            },
            {
                "id": "CFG-MOD00_FNDF24-BB_0004-TAKEN",
                "function_id": "MOD00_FNDF24",
                "spec_item": "SPEC-reset-016",
                "stimulus": {"instruction_pc": "0x0005", "selected_outcome": "taken"},
            },
            {
                "id": "CFG-MOD00_FNDF24-BB_0004-FALLTHROUGH",
                "function_id": "MOD00_FNDF24",
                "spec_item": "SPEC-reset-024",
                "stimulus": {"instruction_pc": "0x0005", "selected_outcome": "fallthrough"},
                "oracle_status": "measured",
                "branch_validation": {"matches": True},
            },
        ]

    def test_prefers_source_reviewed_owner_and_subtracts_existing_scope(self) -> None:
        config, report = recover_scope_config(
            self.spec,
            self.vectors,
            self.cfg,
            {"MOD00_FNDF24"},
            {("MOD00_FNDF24", 0x0005): "SPEC-reset-024"},
        )

        self.assertEqual(report["unscoped_branch_pc_count"], 1)
        self.assertEqual(report["recovered_branch_pc_count"], 1)
        self.assertEqual(config["functions"]["MOD00_FNDF24"], [{
            "item_id": "SPEC-reset-024",
            "title": "RAM capture",
            "tier": "A",
            "branch_pcs": ["0x0005"],
        }])
        self.assertEqual(report["assignments"][0]["matching_vector_count"], 1)

    def test_reports_ambiguous_vector_owner_without_guessing(self) -> None:
        config, report = recover_scope_config(
            self.spec, self.vectors, self.cfg, {"MOD00_FNDF24"}
        )

        self.assertEqual(config["functions"], {})
        self.assertEqual(report["recovered_branch_pc_count"], 0)
        self.assertEqual(report["unresolved_branch_pcs"], [{
            "function_id": "MOD00_FNDF24",
            "branch_pc": "0x0005",
            "candidate_spec_items": ["SPEC-reset-016", "SPEC-reset-024"],
        }])

    def test_merge_preserves_existing_regions_and_rejects_duplicate_items(self) -> None:
        recovered = {"functions": {"MOD00_FNDF24": [{"item_id": "SPEC-reset-016"}]}}
        base = {
            "source_flow_partition": "partition.json",
            "functions": {"MOD00_FNDF24": [{"item_id": "SPEC-reset-025"}]},
        }

        merged = merge_split_configs(recovered, base)

        self.assertEqual(merged["source_flow_partition"], "partition.json")
        self.assertEqual(
            [scope["item_id"] for scope in merged["functions"]["MOD00_FNDF24"]],
            ["SPEC-reset-016", "SPEC-reset-025"],
        )
        with self.assertRaisesRegex(ValueError, "duplicate item IDs"):
            merge_split_configs(recovered, recovered)


if __name__ == "__main__":
    unittest.main()
