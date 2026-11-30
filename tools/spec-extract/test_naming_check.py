"""Проверки шума адресных совпадений в naming-аудите."""

import tempfile
import unittest
from pathlib import Path

from naming_check import analyze


class NamingCheckTests(unittest.TestCase):
    def test_suppresses_three_token_hex_address_coincidence(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            spec = root / "spec"
            source = root / "source"
            (spec / "crank-sync").mkdir(parents=True)
            source.mkdir()
            (spec / "crank-sync" / "SPEC.md").write_text(
                "### `SPEC-test-001`\n\nBB_D4E3\n", encoding="utf-8"
            )
            (source / "reference.asm").write_text(
                "code_1D4E:\n", encoding="cp1251"
            )

            result = analyze(spec, source, None, {"table_candidates": []})

        self.assertEqual(result["collisions"], [])
        self.assertEqual(result["collision_count"], 0)
        self.assertEqual(result["collision_categories"]["m86a_reference_scan"], "not-provided")

    def test_keeps_exact_name_and_non_address_token_overlap(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            spec = root / "spec"
            source = root / "source"
            (spec / "sensors").mkdir(parents=True)
            source.mkdir()
            (spec / "sensors" / "SPEC.md").write_text(
                "### `SPEC-test-001`\n\n"
                "TEMP_SENSOR_SIGNAL_FILTER\n"
                "EXACT_REFERENCE_NAME\n",
                encoding="utf-8",
            )
            (source / "reference.asm").write_text(
                "TEMP_SENSOR_SIGNAL_CALC:\nEXACT_REFERENCE_NAME:\n",
                encoding="cp1251",
            )

            result = analyze(spec, source, None, {"table_candidates": []})

        kinds = {item["kind"] for item in result["collisions"]}
        self.assertIn("exact-identifier", kinds)
        self.assertIn("three-token-run", kinds)
        self.assertEqual(result["collision_categories"]["exact_reference_identifier"], 1)

    def test_suppresses_shared_numeric_table_dimensions(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            spec = root / "spec"
            source = root / "source"
            (spec / "load-fuel").mkdir(parents=True)
            source.mkdir()
            (spec / "load-fuel" / "SPEC.md").write_text(
                "### `SPEC-test-001`\n\nSURFACE_READER_32X16_ADD4\n",
                encoding="utf-8",
            )
            (source / "reference.asm").write_text(
                "GET_3D_VALUE_32x16:\n", encoding="cp1251"
            )

            result = analyze(spec, source, None, {"table_candidates": []})

        self.assertEqual(result["collisions"], [])
        self.assertEqual(
            result["suppressed_overlap_counts"]["shared_numeric_dimensions"], 1
        )

    def test_compares_only_code_shaped_names_from_m86a_chm(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            spec = root / "spec"
            source = root / "source"
            (spec / "diagnostics").mkdir(parents=True)
            source.mkdir()
            (spec / "diagnostics" / "SPEC.md").write_text(
                "M86_MODE_TABLE\nPORT\n", encoding="utf-8"
            )
            chm_text = root / "m86a.txt"
            chm_text.write_text(
                "M86_MODE_TABLE is selected through PORT.\n",
                encoding="utf-8",
            )

            result = analyze(spec, source, chm_text, {"table_candidates": []})

        self.assertEqual(result["collision_categories"]["exact_m86a_reference_identifier"], 1)
        self.assertEqual(result["collision_categories"]["m86a_reference_scan"], "complete-code-shaped-identifiers")
        self.assertEqual(result["collisions"][0]["reference_source"], "m86a-chm")


if __name__ == "__main__":
    unittest.main()
