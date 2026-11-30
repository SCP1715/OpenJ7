from pathlib import Path
import tempfile
import unittest

from validate_chm_links import audit


class ValidateChmLinksTests(unittest.TestCase):
    def test_resolves_local_page_and_fragment_links(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "index.html").write_bytes(
                '<a href="modules/topic.html#target">Topic</a>'.encode("cp1251")
            )
            modules = root / "modules"
            modules.mkdir()
            (modules / "topic.html").write_bytes(
                '<h2 id="target">Цель</h2>'.encode("cp1251")
            )

            checked, errors = audit(root)

        self.assertEqual(checked, 1)
        self.assertEqual(errors, [])

    def test_reports_missing_fragment_in_existing_page(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "index.html").write_bytes(
                '<a href="topic.html#absent">Topic</a>'.encode("cp1251")
            )
            (root / "topic.html").write_bytes(b"<h1 id=\"present\">Topic</h1>")

            checked, errors = audit(root)

        self.assertEqual(checked, 1)
        self.assertEqual(len(errors), 1)
        self.assertIn("anchor missing", errors[0])


if __name__ == "__main__":
    unittest.main()
