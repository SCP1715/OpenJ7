from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from render_chm_pdf import pages_for_locale


class RenderChmPdfTests(unittest.TestCase):
    def test_russian_locale_selects_only_russian_pages(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            site = Path(temporary)
            (site / "index.html").write_text("<p>RU</p>", encoding="utf-8")
            english = site / "en"
            english.mkdir()
            (english / "index.html").write_text("<p>EN</p>", encoding="utf-8")

            ru_pages, en_pages = pages_for_locale(site, "ru", ["index.html"])

            self.assertEqual([page.read_text(encoding="utf-8") for page in ru_pages], ["<p>RU</p>"])
            self.assertEqual(en_pages, [])

    def test_bilingual_locale_selects_both_page_sets(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            site = Path(temporary)
            (site / "index.html").write_text("<p>RU</p>", encoding="utf-8")
            english = site / "en"
            english.mkdir()
            (english / "index.html").write_text("<p>EN</p>", encoding="utf-8")

            ru_pages, en_pages = pages_for_locale(site, "both", ["index.html"])

            self.assertEqual(len(ru_pages), 1)
            self.assertEqual(len(en_pages), 1)


if __name__ == "__main__":
    unittest.main()
