"""Проверки первого прохода назначений CFG-функций модулям."""

import json
import tempfile
import unittest
from pathlib import Path

from module_assignment_gen import assign_modules


class ModuleAssignmentTests(unittest.TestCase):
    def test_uses_spec_mentions_as_provisional_and_keeps_unknown_open(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "spec"
            (root / "load-fuel").mkdir(parents=True)
            (root / "timer").mkdir()
            (root / "unassigned").mkdir()
            (root / "load-fuel" / "SPEC.md").write_text(
                "### `SPEC-load-001` — load item\n\n"
                "- Function ID: `MOD00_FNE164`\n\n"
                "Contract; call path references `MOD00_FN0300` and shared "
                "helper `MOD00_FN0400`.\n",
                encoding="utf-8",
            )
            (root / "timer" / "SPEC.md").write_text(
                "### `SPEC-timer-001` — timer item\n\n"
                "- Function ID: `MOD00_FNE164`\n\n"
                "The shared helper `MOD00_FN0400` is used here.\n",
                encoding="utf-8",
            )
            (root / "unassigned" / "SPEC.md").write_text(
                "### `SPEC-auto-001` — scaffold\n\n"
                "- Function ID: `MOD00_FN0100`\n",
                encoding="utf-8",
            )
            (root / "reset-and-startup").mkdir()
            (root / "reset-and-startup" / "reset-roster.json").write_text(
                json.dumps({"MOD00_FN0100": {"status": "pending"}}),
                encoding="utf-8",
            )
            tiers = {
                "function_count": 3,
                "assignments": [
                    {"function_id": "MOD00_FNE164", "tier": "A-core"},
                    {"function_id": "MOD00_FN0100", "tier": "A-core"},
                    {"function_id": "MOD00_FN0200", "tier": "A-helper"},
                    {"function_id": "MOD00_FN0300", "tier": "A-helper"},
                    {"function_id": "MOD00_FN0400", "tier": "A-helper"},
                    {"function_id": "MOD00_FN0500", "tier": "A-helper"},
                    {"function_id": "MOD00_FN0600", "tier": "A-helper"},
                    {"function_id": "MOD00_FN0700", "tier": "A-helper"},
                    {"function_id": "MOD00_FN0800", "tier": "A-helper"},
                    {"function_id": "MOD00_FN0900", "tier": "A-helper"},
                ],
            }

            cfg = {
                "call_graph": {
                    "edges": [
                        {"from": "MOD00_FN0100", "to": "MOD00_FN0500", "kind": "call"},
                        {"from": "MOD00_FNE164", "to": "MOD00_FN0500", "kind": "call"},
                        {"from": "MOD00_FN0100", "to": "MOD00_FN0600", "kind": "call"},
                        {"from": "MOD00_FN0600", "to": "MOD00_FN0700", "kind": "call"},
                    ]
                }
            }
            source_linkage = {
                "functions": [
                    {
                        "function_id": "MOD00_FN0800",
                        "records": [{"nearest_source_symbol": "DIAG_DEVICE"}],
                    },
                    {
                        "function_id": "MOD00_FN0900",
                        "records": [{"nearest_source_symbol": "COPY_XRAM"}],
                    },
                ]
            }
            result = assign_modules(tiers, root, cfg, source_linkage)

        by_id = {row["function_id"]: row for row in result["assignments"]}
        self.assertEqual(by_id["MOD00_FNE164"]["module"], "shared")
        self.assertEqual(by_id["MOD00_FNE164"]["modules"], ["load-fuel", "timer"])
        self.assertEqual(by_id["MOD00_FN0100"]["module"], "reset-and-startup")
        self.assertEqual(by_id["MOD00_FN0300"]["module"], "load-fuel")
        self.assertTrue(
            any(x.startswith("mention:") for x in by_id["MOD00_FN0300"]["module_assignment_evidence"])
        )
        self.assertEqual(by_id["MOD00_FN0400"]["module"], "shared")
        self.assertEqual(by_id["MOD00_FN0200"]["module"], "UNASSIGNED")
        self.assertEqual(by_id["MOD00_FN0500"]["module"], "UNASSIGNED")
        self.assertEqual(by_id["MOD00_FN0600"]["module"], "reset-and-startup")
        self.assertEqual(by_id["MOD00_FN0700"]["module"], "reset-and-startup")
        self.assertEqual(by_id["MOD00_FN0800"]["module"], "diagnostics")
        self.assertEqual(by_id["MOD00_FN0900"]["module"], "shared")
        self.assertEqual(
            by_id["MOD00_FN0900"]["modules"], ["diagnostics", "ram-calibration"]
        )
        self.assertEqual(result["module_assignment"]["assigned_function_count"], 8)
        self.assertEqual(result["module_assignment"]["unassigned_function_count"], 2)
        self.assertEqual(result["module_assignment"]["callgraph_propagated_function_count"], 2)
        self.assertEqual(result["module_assignment"]["source_symbol_classified_function_count"], 2)

    def test_applies_audited_module_resolution_and_rejects_unknown_ids(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "spec"
            root.mkdir()
            tiers = {
                "function_count": 2,
                "assignments": [
                    {"function_id": "MOD00_FN0100", "tier": "A-core"},
                    {"function_id": "MOD00_FN0200", "tier": "A-helper"},
                ],
            }
            audit = {
                "resolved_function_count": 2,
                "resolved_ids": {
                    "diagnostics": ["MOD00_FN0100"],
                    "shared": ["MOD00_FN0200"],
                },
                "evidence_by_id": {
                    "MOD00_FN0100": {
                        "module": "diagnostics",
                        "modules": ["diagnostics"],
                        "assignment_evidence": ["callgraph:diagnostic-root"],
                    },
                    "MOD00_FN0200": {
                        "module": "shared",
                        "modules": ["diagnostics", "ram-calibration"],
                        "assignment_evidence": ["callgraph:shared-callers"],
                    },
                },
            }

            result = assign_modules(tiers, root, resolution_audit=audit)
            by_id = {row["function_id"]: row for row in result["assignments"]}
            self.assertEqual(by_id["MOD00_FN0100"]["module"], "diagnostics")
            self.assertEqual(by_id["MOD00_FN0200"]["module"], "shared")
            self.assertIn(
                "resolution:callgraph:shared-callers",
                by_id["MOD00_FN0200"]["module_assignment_evidence"],
            )
            self.assertEqual(
                result["module_assignment"]["resolution_audit_function_count"], 2
            )

            audit["resolved_ids"]["diagnostics"].append("MOD00_FN9999")
            audit["evidence_by_id"]["MOD00_FN9999"] = {
                "module": "diagnostics",
                "modules": ["diagnostics"],
                "assignment_evidence": [],
            }
            audit["resolved_function_count"] = 3
            with self.assertRaisesRegex(ValueError, "unknown CFG IDs"):
                assign_modules(tiers, root, resolution_audit=audit)


if __name__ == "__main__":
    unittest.main()
