"""Проверки адресной принадлежности CFG-ветвей в каркасах спецификации."""

import tempfile
import unittest
from pathlib import Path

from skeleton_gen import generate


class SkeletonScopeTests(unittest.TestCase):
    def test_targeted_generation_preserves_semantics_in_sibling_scopes(self) -> None:
        function_id = "MOD00_FN1000"
        cfg = {
            "instruction_owner": {},
            "functions": [{
                "id": function_id,
                "entry": "0x1000",
                "tier": "A",
                "blocks": [
                    {
                        "id": "BB_1000", "start": "0x1000",
                        "instructions": ["0x1000"],
                        "successors": [
                            {"kind": "branch", "to": "0x1010"},
                            {"kind": "fallthrough", "to": "0x1001"},
                        ],
                    },
                    {
                        "id": "BB_1010", "start": "0x1010",
                        "instructions": ["0x1010"],
                        "successors": [
                            {"kind": "branch", "to": "0x1020"},
                            {"kind": "fallthrough", "to": "0x1011"},
                        ],
                    },
                ],
            }],
        }
        split_config = {"functions": {function_id: [
            {
                "item_id": "SPEC-test-first", "title": "Первая область",
                "start": "0x1000", "end_exclusive": "0x1001", "tier": "A",
            },
            {
                "item_id": "SPEC-test-second", "title": "Вторая область",
                "start": "0x1010", "end_exclusive": "0x1011", "tier": "A",
            },
        ]}}

        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "SPEC.md"
            resources = {"sfr": [], "sfr_bits": [], "internal_direct_ram": []}
            tables = {"table_candidates": []}
            generate(cfg, resources, tables, [], output, split_config, {function_id})
            text = output.read_text(encoding="utf-8")
            first_start = text.index("### `SPEC-test-first`")
            second_start = text.index("### `SPEC-test-second`")
            first = text[first_start:second_start].replace(
                "- Status: draft", "- Status: locked", 1,
            ).replace(
                "Требуется заполнить семантически в пакете соответствующего модуля.",
                "Смысл первого контракта сохранён.", 1,
            ).replace(
                "- Function ID: `MOD00_FN1000`",
                "- Function ID: `MOD00_FN1000`\n"
                "- Linkage: `MOD00_FN1000` | source=sample.asm:1@"
                "8d9a1a6e71368e6c3dc0a478d62a273d9e0d984f | "
                "listing=0x1000 | bin=0x1000 | bytes=22",
                1,
            )
            text = text[:first_start] + first + text[second_start:]
            output.write_text(text, encoding="utf-8")

            generate(cfg, resources, tables, [], output, split_config, {function_id})
            result = output.read_text(encoding="utf-8")

        self.assertIn("SPEC-test-first", result)
        self.assertIn("SPEC-test-second", result)
        self.assertIn("Status: locked", result)
        self.assertIn("Смысл первого контракта сохранён.", result)
        self.assertIn("Linkage: `MOD00_FN1000`", result)

    def test_targeted_generation_preserves_other_function_contracts(self) -> None:
        function_a = "MOD00_FN1000"
        function_b = "MOD00_FN2000"
        cfg_a = {
            "instruction_owner": {},
            "functions": [{
                "id": function_a,
                "entry": "0x1000",
                "tier": "A",
                "blocks": [{
                    "id": "BB_1000", "start": "0x1000",
                    "instructions": ["0x1000"],
                    "successors": [
                        {"kind": "branch", "to": "0x1010"},
                        {"kind": "fallthrough", "to": "0x1001"},
                    ],
                }],
            }],
        }
        cfg_b = {
            "instruction_owner": {},
            "functions": [{
                "id": function_b,
                "entry": "0x2000",
                "tier": "A",
                "blocks": [{
                    "id": "BB_2000", "start": "0x2000",
                    "instructions": ["0x2000"],
                    "successors": [
                        {"kind": "branch", "to": "0x2010"},
                        {"kind": "fallthrough", "to": "0x2001"},
                    ],
                }],
            }],
        }
        split_a = {"functions": {function_a: [{
            "item_id": "SPEC-test-a", "title": "Контракт A",
            "start": "0x1000", "end_exclusive": "0x1001", "tier": "A",
        }]}}
        split_b = {"functions": {function_b: [{
            "item_id": "SPEC-test-b", "title": "Контракт B",
            "start": "0x2000", "end_exclusive": "0x2001", "tier": "A",
        }]}}

        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "SPEC.md"
            resources = {"sfr": [], "sfr_bits": [], "internal_direct_ram": []}
            tables = {"table_candidates": []}
            generate(cfg_a, resources, tables, [], output, split_a, {function_a})
            text = output.read_text(encoding="utf-8").replace(
                "Требуется заполнить семантически в пакете соответствующего модуля.",
                "Контракт A сохранён при следующем targeted run.",
                1,
            )
            output.write_text(text, encoding="utf-8")
            generate(cfg_b, resources, tables, [], output, split_b, {function_b})
            result = output.read_text(encoding="utf-8")

        self.assertIn("SPEC-test-a", result)
        self.assertIn("Контракт A сохранён при следующем targeted run.", result)
        self.assertIn("SPEC-test-b", result)

    def test_scope_matches_branch_instruction_not_basic_block_start(self) -> None:
        function_id = "MOD00_FN1000"
        cfg = {
            "instruction_owner": {"0x1002": [function_id]},
            "functions": [{
                "id": function_id,
                "entry": "0x1000",
                "tier": "A",
                "blocks": [{
                    "id": "BB_1000",
                    "start": "0x1000",
                    "instructions": ["0x1000", "0x1002"],
                    "successors": [
                        {"kind": "branch", "to": "0x1010"},
                        {"kind": "fallthrough", "to": "0x1004"},
                    ],
                }],
            }],
        }
        split_config = {"functions": {function_id: [{
            "item_id": "SPEC-test-001",
            "title": "Проверка границы basic block",
            "start": "0x1002",
            "end_exclusive": "0x1003",
            "tier": "A",
        }]}}

        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "SPEC.md"
            generate(
                cfg,
                {"sfr": [], "sfr_bits": [], "internal_direct_ram": []},
                {"table_candidates": []},
                [],
                output,
                split_config,
                {function_id},
            )

            text = output.read_text(encoding="utf-8")

        self.assertIn("BB_1000 -> 0x1010", text)

    def test_disjoint_ranges_are_rendered_as_one_contract_scope(self) -> None:
        function_id = "MOD00_FN2000"
        cfg = {
            "instruction_owner": {},
            "functions": [{
                "id": function_id,
                "entry": "0x2000",
                "tier": "A",
                "blocks": [
                    {"id": "BB_2000", "start": "0x2000", "instructions": ["0x2000", "0x2002"], "successors": [{"kind": "branch", "to": "0x2010"}, {"kind": "fallthrough", "to": "0x2004"}]},
                    {"id": "BB_2004", "start": "0x2004", "instructions": ["0x2004", "0x2006"], "successors": [{"kind": "branch", "to": "0x2020"}, {"kind": "fallthrough", "to": "0x2008"}]},
                ],
            }],
        }
        split_config = {"functions": {function_id: [{
            "item_id": "SPEC-test-ranges",
            "title": "Проверка разнесённых областей",
            "ranges": [
                {"start": "0x2000", "end_exclusive": "0x2003"},
                {"start": "0x2004", "end_exclusive": "0x2007"},
            ],
            "tier": "A",
        }]}}

        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "SPEC.md"
            generate(
                cfg,
                {"sfr": [], "sfr_bits": [], "internal_direct_ram": []},
                {"table_candidates": []},
                [],
                output,
                split_config,
                {function_id},
            )
            text = output.read_text(encoding="utf-8")

        self.assertIn("CFG branch scope: 0x2000..0x2003; 0x2004..0x2007", text)
        self.assertIn("BB_2000 -> 0x2010", text)
        self.assertIn("BB_2004 -> 0x2020", text)

    def test_source_flow_region_uses_exact_branch_points(self) -> None:
        function_id = "MOD00_FN3000"
        cfg = {
            "instruction_owner": {},
            "functions": [{
                "id": function_id,
                "entry": "0x3000",
                "tier": "A",
                "blocks": [
                    {"id": "BB_3000", "start": "0x3000", "instructions": ["0x3000"], "successors": [{"kind": "branch", "to": "0x3010"}, {"kind": "fallthrough", "to": "0x3001"}]},
                    {"id": "BB_3001", "start": "0x3001", "instructions": ["0x3001"], "successors": [{"kind": "branch", "to": "0x3020"}, {"kind": "fallthrough", "to": "0x3002"}]},
                ],
            }],
        }
        split_config = {"functions": {function_id: [{
            "item_id": "SPEC-test-flow",
            "title": "Проверка выборочной области source-flow",
            "source_flow_region": "left-only",
            "tier": "A",
        }]}}
        flow = {"regions": [{"id": "left-only", "pcs": ["0x3001"]}]}

        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "SPEC.md"
            generate(
                cfg,
                {"sfr": [], "sfr_bits": [], "internal_direct_ram": []},
                {"table_candidates": []},
                [],
                output,
                split_config,
                {function_id},
                flow,
            )
            text = output.read_text(encoding="utf-8")

        self.assertIn("CFG branch scope: 0x3001", text)
        self.assertIn("BB_3001 -> 0x3020", text)
        self.assertNotIn("BB_3000 -> 0x3010", text)

    def test_source_flow_region_includes_non_branch_resource_instruction(self) -> None:
        function_id = "MOD00_FN4000"
        cfg = {
            "instruction_owner": {"0x4000": [function_id], "0x4002": [function_id]},
            "functions": [{
                "id": function_id,
                "entry": "0x4000",
                "tier": "A",
                "blocks": [{
                    "id": "BB_4000",
                    "start": "0x4000",
                    "instructions": ["0x4000", "0x4002"],
                    "successors": [
                        {"kind": "branch", "to": "0x4010"},
                        {"kind": "fallthrough", "to": "0x4004"},
                    ],
                }],
            }],
        }
        split_config = {"functions": {function_id: [{
            "item_id": "SPEC-test-flow-resource",
            "title": "Инструкция ресурса внутри source-flow",
            "source_flow_region": "left-only",
            "tier": "A",
        }]}}
        flow = {"regions": [{
            "id": "left-only",
            "pcs": ["0x4002"],
            "instruction_pcs": ["0x4000", "0x4002"],
        }]}
        resources = {
            "sfr": [],
            "sfr_bits": [],
            "internal_direct_ram": [{
                "address": 0x53,
                "reads": [function_id],
                "writes": [],
                "bits": {},
                "instructions": [0x4000],
            }],
        }

        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "SPEC.md"
            generate(
                cfg, resources, {"table_candidates": []}, [], output,
                split_config, {function_id}, flow,
            )
            text = output.read_text(encoding="utf-8")

        self.assertIn("CFG branch scope: 0x4002", text)
        self.assertIn("MOD00_VAR53@IDATA:0x53", text)
        self.assertIn("0x4000", text.split("CFG resource access PCs:", 1)[1])


if __name__ == "__main__":
    unittest.main()
