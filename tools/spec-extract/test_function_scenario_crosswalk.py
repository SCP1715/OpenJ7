"""Проверки индекса function → scenario."""

import json
import tempfile
import unittest
from pathlib import Path

from function_scenario_crosswalk import generate


class FunctionScenarioCrosswalkTests(unittest.TestCase):
    def test_all_eligible_functions_are_placed_and_overlap_is_explicit(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            completeness = root / "spec-completeness.json"
            completeness.write_text(
                json.dumps(
                    {
                        "f_numerator_function_ids": ["MOD00_FN0001", "MOD00_FN0002"],
                        "module_linked_functions": {
                            "MOD00_FN0001": ["SPEC-reset-001"],
                            "MOD00_FN0002": ["SPEC-diagnostics-001"],
                        },
                    }
                ),
                encoding="utf-8",
            )
            (root / "reset-and-startup").mkdir()
            (root / "reset-and-startup" / "SPEC.md").write_text(
                "### `SPEC-reset-001` — Reset vector contract\n",
                encoding="utf-8",
            )
            (root / "diagnostics").mkdir()
            (root / "diagnostics" / "SPEC.md").write_text(
                "### `SPEC-diagnostics-001` — Diagnostic dispatch contract\n",
                encoding="utf-8",
            )
            coverage = root / "COVERAGE.md"
            coverage.write_text(
                "| Module | Item ID | Tier | Status |\n"
                "|---|---|---|---|\n"
                "| `MOD02` reset-and-startup | `SPEC-reset-001` | A | locked |\n"
                "| `MOD07` diagnostics | `SPEC-diagnostics-001` | A | locked |\n",
                encoding="utf-8",
            )
            output = root / "FUNCTION-SCENARIO-CROSSWALK.md"

            count = generate(completeness, coverage, output)
            result = output.read_text(encoding="utf-8")

        self.assertEqual(count, 2)
        self.assertIn("Eligible functions: 2", result)
        self.assertIn("MOD00_FN0001", result)
        self.assertIn("`START-AUX-MOD00_FN0001` | Пуск", result)
        self.assertIn("Пуск, Холостой ход, Разгон, Отсечка, Диагностика", result)
        self.assertIn("MOD00_FN0002", result)
        self.assertIn("SPEC-diagnostics-001` — Diagnostic dispatch contract", result)
        self.assertIn("This index joins", result)
        self.assertIn("Static role classifications: 2 / 2 eligible functions.", result)
        self.assertIn("startup initialization / shared mainline", result)

    def test_missing_module_mapping_fails_closed(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            completeness = root / "spec-completeness.json"
            completeness.write_text(
                json.dumps(
                    {
                        "f_numerator_function_ids": ["MOD00_FN0001"],
                        "module_linked_functions": {"MOD00_FN0001": ["SPEC-unknown-001"]},
                    }
                ),
                encoding="utf-8",
            )
            (root / "reset-and-startup").mkdir()
            (root / "reset-and-startup" / "SPEC.md").write_text(
                "### `SPEC-reset-001` — Reset vector contract\n",
                encoding="utf-8",
            )
            coverage = root / "COVERAGE.md"
            coverage.write_text("", encoding="utf-8")

            with self.assertRaisesRegex(ValueError, "SPEC item is absent from coverage"):
                generate(completeness, coverage, root / "out.md")

    def test_missing_spec_title_fails_closed(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            completeness = root / "spec-completeness.json"
            completeness.write_text(
                json.dumps(
                    {
                        "f_numerator_function_ids": ["MOD00_FN0001"],
                        "module_linked_functions": {
                            "MOD00_FN0001": ["SPEC-reset-001"]
                        },
                    }
                ),
                encoding="utf-8",
            )
            coverage = root / "COVERAGE.md"
            coverage.write_text(
                "| Module | Item ID | Tier | Status |\n"
                "|---|---|---|---|\n"
                "| `MOD02` reset-and-startup | `SPEC-reset-001` | A | locked |\n",
                encoding="utf-8",
            )

            with self.assertRaisesRegex(ValueError, "SPEC item has no title heading"):
                generate(completeness, coverage, root / "out.md")

    def test_cfg_vector_roots_are_transitive_and_separate_from_scenario_labels(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            completeness = root / "spec-completeness.json"
            completeness.write_text(
                json.dumps(
                    {
                        "f_numerator_function_ids": ["MOD00_FN0001", "MOD00_FN0002"],
                        "module_linked_functions": {
                            "MOD00_FN0001": ["SPEC-reset-001"],
                            "MOD00_FN0002": ["SPEC-reset-001"],
                        },
                    }
                ),
                encoding="utf-8",
            )
            (root / "reset-and-startup").mkdir()
            (root / "reset-and-startup" / "SPEC.md").write_text(
                "### `SPEC-reset-001` — Reset vector contract\n",
                encoding="utf-8",
            )
            coverage = root / "COVERAGE.md"
            coverage.write_text(
                "| Module | Item ID | Tier | Status |\n"
                "|---|---|---|---|\n"
                "| `MOD02` reset-and-startup | `SPEC-reset-001` | A | locked |\n",
                encoding="utf-8",
            )
            cfg = root / "cfg.json"
            cfg.write_text(
                json.dumps(
                    {
                        "vector_roots": [{"name": "reset", "entry": "0x0000"}],
                        "functions": [
                            {"id": "MOD00_FN0001", "entry": "0x0000"},
                            {"id": "MOD00_FN0002", "entry": "0x0001"},
                        ],
                        "call_graph": {
                            "edges": [{"from": "MOD00_FN0001", "to": "MOD00_FN0002", "kind": "call"}]
                        },
                    }
                ),
                encoding="utf-8",
            )
            output = root / "FUNCTION-SCENARIO-CROSSWALK.md"

            generate(completeness, coverage, output, cfg)
            result = output.read_text(encoding="utf-8")

        self.assertIn("CFG vector-root reachability", result)
        self.assertIn("`START-AUX-MOD00_FN0002`", result)
        self.assertIn(
            "`MOD00_FN0002` | `START-AUX-MOD00_FN0002` | Пуск | "
            "`SPEC-reset-001` — Reset vector contract | "
            "reset-and-startup | startup initialization / shared mainline | "
            "Пуск, Холостой ход, Разгон, Отсечка, "
            "Диагностика | reset",
            result,
        )
        self.assertIn("`MOD00_FN0001` → `MOD00_FN0002`", result)
        self.assertIn("not a claim that the conditional call was dynamically executed", result)


if __name__ == "__main__":
    unittest.main()
