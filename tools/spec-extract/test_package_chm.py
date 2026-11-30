import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "package_chm", ROOT / "tools" / "spec-extract" / "package_chm.py"
)
package_chm = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = package_chm
SPEC.loader.exec_module(package_chm)


class PackageChmTests(unittest.TestCase):
    def test_chm_payload_uses_legacy_renderer_assets(self):
        self.assertIn(".png", package_chm.CHM_EXTENSIONS)
        self.assertNotIn(".svg", package_chm.CHM_EXTENSIONS)
        self.assertNotIn(".js", package_chm.CHM_EXTENSIONS)

    def test_keeps_single_id_anchor_for_html_help(self):
        source = '<a id="contract-1"></a><h2 id="section">Section</h2>'

        result = package_chm.chm_compatible_html(source)

        self.assertEqual(result, source)
        self.assertNotIn('name="contract-1"', result)
        self.assertNotIn('name="section"', result)

    def test_removes_duplicate_empty_anchor_immediately_before_heading(self):
        source = '<p><a id="spec-item"></a></p>\n<h2 id="spec-item">Item</h2>'

        result = package_chm.chm_compatible_html(source)

        self.assertEqual(result, '<h2 id="spec-item">Item</h2>')

    def test_rewrites_directory_routes_and_preserves_fragments(self):
        source = '<a href="/en/spec/?mode=full#top">English</a>'

        result = package_chm.chm_compatible_html(source)

        self.assertIn('href="/en/spec/index.html?mode=full#top"', result)

    def test_makes_fragment_only_links_explicit_for_chm(self):
        source = '<a href="#section">Section</a>'

        result = package_chm.chm_compatible_html(source, "index.html")

        self.assertIn('href="index.html#section"', result)

    def test_leaves_external_routes_and_explicit_files_unchanged(self):
        source = (
            '<a href="https://example.test/docs/">external</a>'
            '<a href="topic.html#part">local</a>'
        )

        result = package_chm.chm_compatible_html(source)

        self.assertEqual(result, source)

    def test_chm_pages_use_cp1251_and_default_layout(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "site"
            source.mkdir()
            (source / "topic.html").write_text(
                '<html><head><title>Датчики</title></head><body>'
                '<nav>theme navigation</nav><main><article><h1>Датчики</h1>'
                '<p style="display:flex">Текст без наложения</p>'
                '<pre class="mermaid-source">flowchart TD</pre>'
                '<img class="chm-fallback" src="diagram.png"></article></main>'
                '</body></html>',
                encoding="utf-8",
            )
            (source / "spec-item-template.html").write_text("<title>Template</title>", encoding="utf-8")
            destination = root / "chm-site"

            package_chm.make_chm_site(source, destination)

            self.assertFalse((destination / "spec-item-template.html").exists())

            raw = (destination / "topic.html").read_bytes()
            rendered = raw.decode("cp1251")
            self.assertIn('charset="windows-1251"', rendered)
            self.assertIn("Датчики", rendered)
            self.assertNotIn("theme navigation", rendered)
            self.assertNotIn('style="display:flex"', rendered)
            self.assertIn(".mermaid-source{display:none!important}", rendered)
            self.assertIn('src="diagram.png"', rendered)

    def test_sitemap_files_are_written_in_cp1251(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            chm = root / "chm"
            ru = chm / "site"
            en = ru / "en"
            (ru / "spec" / "modules").mkdir(parents=True)
            en.mkdir(parents=True)
            (ru / "index.html").write_text(
                "<title>Обзор</title>", encoding="utf-8"
            )
            (ru / "spec" / "modules" / "diagnostics.html").write_text(
                "<title>Диагностика</title>", encoding="utf-8"
            )
            (ru / "spec-item-template.html").write_text("<title>Шаблон пункта</title>", encoding="utf-8")
            (en / "index.html").write_text(
                "<title>Overview</title>", encoding="utf-8"
            )
            html_root = root / "html"
            html_root.mkdir()

            package_chm.write_projects(chm, html_root)

            toc = (chm / "index.hhc").read_bytes().decode("cp1251")
            self.assertIn("Диагностика", toc)
            self.assertIn('value="Русский (RU)"', toc)
            self.assertIn('value="English (EN)"', toc)
            self.assertIn('value="Диагностика"', toc)
            self.assertNotIn('Шаблон пункта', toc)
            self.assertIn('charset=windows-1251', toc)
            self.assertEqual(
                2, sum(line.startswith("<LI><OBJECT") for line in toc.splitlines())
            )
            self.assertLess(toc.index('value="Русский (RU)"'), toc.index('value="English (EN)"'))

    def test_sitemap_reads_titles_from_cp1251_chm_pages(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            chm = root / "chm"
            site = chm / "site"
            (site / "spec" / "modules").mkdir(parents=True)
            (site / "en").mkdir()
            (site / "spec" / "modules" / "topic.html").write_bytes(
                '<meta charset="windows-1251"><title>Датчики</title>'.encode("cp1251")
            )
            (site / "en" / "index.html").write_text("<title>Overview</title>", encoding="utf-8")
            (site / "index.html").write_text("<title>Обзор</title>", encoding="utf-8")
            html_root = root / "html"
            html_root.mkdir()

            package_chm.write_projects(chm, html_root)

            toc = (chm / "index.hhc").read_bytes().decode("cp1251")
            self.assertIn('value="Датчики"', toc)
            self.assertNotIn("&#65533;", toc)


if __name__ == "__main__":
    unittest.main()
