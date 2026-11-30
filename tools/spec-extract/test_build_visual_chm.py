import tempfile
import unittest
from pathlib import Path

from build_visual_chm import build, cp1251, resolve_links


class VisualChmTests(unittest.TestCase):
    def test_openj7_build_is_blocked_until_behavioral_schemes_ready(self):
        with self.assertRaisesRegex(RuntimeError, "поведенческих схем"):
            build(Path("unused"), Path("unused"), Path("unused"), False, None)

    def test_reference_build_fails_until_j7esa_content_is_separated(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec_root = root / "docs" / "spec"
            spec_root.mkdir(parents=True)
            (spec_root / "chm-prep-baseline.json").write_text(
                '{"cohort_item_ids": []}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "J7ESA CHM"):
                build(root, root / "output", root / "compiler", True, None)

    def test_cp1251_preserves_russian_and_unencodable_symbols(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "topic.html"
            cp1251(path, "Русский ℃")
            self.assertEqual(path.read_bytes().decode("cp1251"), "Русский &#8451;")

    def test_excluded_system_name_is_not_written_to_chm_topics(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "topic.html"
            cp1251(path, "M86A / m86")
            self.assertNotIn("m86", path.read_bytes().decode("cp1251").lower())

    def test_only_packaged_links_are_local_hyperlinks(self):
        source = ('<a href="other.md#spec-test-001">topic</a> '
                  '<a href="missing.md">source</a>')
        result = resolve_links(source, {"SPEC-test-001"})
        self.assertIn('href="SPEC-test-001.html"', result)
        self.assertIn('<span title="missing.md">source</span>', result)


if __name__ == "__main__":
    unittest.main()
