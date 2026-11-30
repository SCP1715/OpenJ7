"""Регрессионные проверки точной привязки ресурсов к CFG/SPEC."""

import tempfile
import unittest
from pathlib import Path

from resources import _resolve_resource_owner, _spec_item_index, _variable_id


class ResourceOwnerTests(unittest.TestCase):
    def test_direct_ram_ids_are_address_stable(self) -> None:
        self.assertEqual(_variable_id(0x64), "MOD00_VAR64")
        self.assertEqual(_variable_id(0xBF), "MOD00_VARBF")

    def setUp(self) -> None:
        self.cfg = {
            "F1": {"blocks": [{"instructions": ["0x0010", "0x0011", "0x0012"]}]},
            "F2": {"blocks": [{"instructions": ["0x0020"]}]},
        }
        self.spec_items = {
            "F1": [
                {"item": "SPEC-A", "module": "module-a", "scopes": [(0x10, 0x12)], "resource_access_pcs": set()},
                {"item": "SPEC-B", "module": "module-a", "scopes": [(0x12, 0x14)], "resource_access_pcs": set()},
            ],
            "F2": [
                {"item": "SPEC-C", "module": "module-b", "scopes": [], "resource_access_pcs": set()},
            ],
        }

    def test_address_selects_its_declared_scope(self) -> None:
        result = _resolve_resource_owner(["F1"], [0x10, 0x12], self.cfg, self.spec_items)
        self.assertEqual(result["status"], "resolved")
        self.assertEqual([item["item"] for item in result["owners"]], ["SPEC-A", "SPEC-B"])

    def test_unique_unscoped_item_owns_its_function_site(self) -> None:
        result = _resolve_resource_owner(["F2"], [0x20], self.cfg, self.spec_items)
        self.assertEqual(result["status"], "resolved")
        self.assertEqual(result["owners"][0]["item"], "SPEC-C")

    def test_uncovered_site_is_not_guessed(self) -> None:
        result = _resolve_resource_owner(["F1"], [0x10, 0x30], self.cfg, self.spec_items)
        self.assertEqual(result["status"], "partial")
        self.assertEqual(result["unresolved_sites"], [0x30])

    def test_missing_site_evidence_stays_unassigned(self) -> None:
        result = _resolve_resource_owner(["F1"], [], self.cfg, self.spec_items)
        self.assertEqual(result["status"], "unassigned")

    def test_explicit_resource_access_pc_owns_non_branch_instruction(self) -> None:
        cfg = {"F1": {"blocks": [{"instructions": ["0x0010", "0x0011", "0x0020"]}]}}
        spec_items = {
            "F1": [
                {
                    "item": "SPEC-A",
                    "module": "module-a",
                    "scopes": [(0x10, 0x12)],
                    "resource_access_pcs": {0x20},
                },
            ],
        }

        result = _resolve_resource_owner(["F1"], [0x20], cfg, spec_items)

        self.assertEqual(result["status"], "resolved")
        self.assertEqual(result["owners"][0]["item"], "SPEC-A")

    def test_explicit_resource_access_pc_does_not_claim_other_sites(self) -> None:
        cfg = {"F1": {"blocks": [{"instructions": ["0x0010", "0x0020"]}]}}
        spec_items = {
            "F1": [
                {
                    "item": "SPEC-A",
                    "module": "module-a",
                    "scopes": [],
                    "resource_access_pcs": {0x10},
                },
            ],
        }

        result = _resolve_resource_owner(["F1"], [0x20], cfg, spec_items)

        self.assertEqual(result["status"], "unassigned")
        self.assertEqual(result["unresolved_sites"], [0x20])

    def test_ambiguous_explicit_resource_access_pc_stays_unassigned(self) -> None:
        cfg = {"F1": {"blocks": [{"instructions": ["0x0020"]}]}}
        spec_items = {
            "F1": [
                {"item": "SPEC-A", "module": "module-a", "scopes": [], "resource_access_pcs": {0x20}},
                {"item": "SPEC-B", "module": "module-a", "scopes": [], "resource_access_pcs": {0x20}},
            ],
        }

        result = _resolve_resource_owner(["F1"], [0x20], cfg, spec_items)

        self.assertEqual(result["status"], "unassigned")

    def test_spec_index_reads_explicit_resource_access_pc(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            module_dir = Path(temporary) / "reset-and-startup"
            module_dir.mkdir()
            (module_dir / "SPEC.md").write_text(
                "### `SPEC-reset-test` — Example\n\n"
                "- Function ID: `MOD00_FNDF24`\n"
                "- CFG branch scope: 0x0020\n"
                "- CFG resource access PCs: 0x0034\n",
                encoding="utf-8",
            )

            result = _spec_item_index(Path(temporary))

            self.assertEqual(result["MOD00_FNDF24"][0]["scopes"], [(0x20, 0x21)])
            self.assertEqual(
                result["MOD00_FNDF24"][0]["resource_access_pcs"], {0x34}
            )

    def test_duplicate_spec_id_merges_scopes_without_duplicating_owner(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            module_dir = Path(temporary) / "reset-and-startup"
            module_dir.mkdir()
            (module_dir / "SPEC.md").write_text(
                "### `SPEC-reset-test` — Original contract\n\n"
                "- Function ID: `MOD00_FNDF24`\n"
                "- CFG branch scope: 0x0020..0x0022\n\n"
                "### `SPEC-reset-test` — Generated view\n\n"
                "- Function ID: `MOD00_FNDF24`\n"
                "- CFG branch scope: 0x0030..0x0032\n"
                "- CFG resource access PCs: 0x0040\n",
                encoding="utf-8",
            )

            result = _spec_item_index(Path(temporary))

            self.assertEqual(len(result["MOD00_FNDF24"]), 1)
            item = result["MOD00_FNDF24"][0]
            self.assertEqual(
                item["scopes"], [(0x20, 0x22), (0x30, 0x32)]
            )
            self.assertEqual(item["resource_access_pcs"], {0x40})

    def test_spec_index_reads_level_two_items_without_leaking_into_next_item(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            module_dir = Path(temporary) / "protections"
            module_dir.mkdir()
            (module_dir / "SPEC.md").write_text(
                "## `SPEC-cut-001` — Source cutoff\n\n"
                "- Function ID: `MOD00_FN08F1`\n"
                "- CFG resource access PCs: `0x1376`\n\n"
                "## `SPEC-lc-001` — Separate OpenJ7 contract\n\n"
                "- Function ID: `MOD00_FNDF24`\n"
                "- CFG resource access PCs: `0x2114`\n",
                encoding="utf-8",
            )

            result = _spec_item_index(Path(temporary))

            self.assertEqual(
                result["MOD00_FN08F1"][0]["item"], "SPEC-cut-001"
            )
            self.assertEqual(
                result["MOD00_FN08F1"][0]["resource_access_pcs"], {0x1376}
            )
            self.assertEqual(
                result["MOD00_FNDF24"][0]["item"], "SPEC-lc-001"
            )
            self.assertEqual(
                result["MOD00_FNDF24"][0]["resource_access_pcs"], {0x2114}
            )

    def test_shared_resource_keeps_each_resolved_item(self) -> None:
        result = _resolve_resource_owner(["F1", "F2"], [0x10, 0x20], self.cfg, self.spec_items)
        self.assertEqual(result["status"], "resolved")
        self.assertEqual(
            {(item["module"], item["item"]) for item in result["owners"]},
            {("module-a", "SPEC-A"), ("module-b", "SPEC-C")},
        )


if __name__ == "__main__":
    unittest.main()
