from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from build_chm_pages import (
    Item,
    diagram_part_notes,
    diagram_part_names,
    apply_english_item_overrides,
    english_page_override,
    page_for_module,
)


class BuildChmPagesTests(unittest.TestCase):
    def test_partial_english_item_override_replaces_only_matching_item(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            chm_root = Path(temporary) / "docs" / "chm"
            override = (
                chm_root
                / "translations"
                / "en"
                / "spec"
                / "items"
                / "SPEC-one.md"
            )
            override.parent.mkdir(parents=True)
            override.write_text(
                "## `SPEC-one` — Reviewed item\n\nEnglish contract.\n",
                encoding="utf-8",
            )
            page = (
                "# Module\n\n<a id=\"spec-one\"></a>\n"
                "## `SPEC-one` — Generated title\n\nRussian body.\n\n"
                "<a id=\"spec-two\"></a>\n"
                "## `SPEC-two` — Generated title\n\nОставить без изменений.\n"
            )

            result = apply_english_item_overrides(
                chm_root, page, {"SPEC-one", "SPEC-two"}
            )

            self.assertIn("English contract.", result)
            self.assertNotIn("Russian body.", result)
            self.assertIn("Оставить без изменений.", result)
            self.assertIn('<a id="spec-two"></a>', result)

    def test_partial_english_item_override_rejects_cyrillic(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            chm_root = Path(temporary) / "docs" / "chm"
            override = (
                chm_root
                / "translations"
                / "en"
                / "spec"
                / "items"
                / "SPEC-one.md"
            )
            override.parent.mkdir(parents=True)
            override.write_text(
                "## `SPEC-one` — Reviewed item\n\nТекст.\n",
                encoding="utf-8",
            )

            with self.assertRaisesRegex(ValueError, "contains Cyrillic"):
                apply_english_item_overrides(
                    chm_root, "## `SPEC-one` — Generated\n\nBody.\n", {"SPEC-one"}
                )

    def test_diagram_parts_are_discovered_from_static_images_without_manifest(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            chm_root = Path(temporary) / "docs" / "chm"
            image_root = chm_root / "assets" / "diagrams"
            image_root.mkdir(parents=True)
            (image_root / "SPEC-wide-part02.png").write_bytes(b"part 2")
            (image_root / "SPEC-wide-part01.png").write_bytes(b"part 1")

            self.assertEqual(
                diagram_part_names(chm_root, "SPEC-wide"),
                ["SPEC-wide-part01.mmd", "SPEC-wide-part02.mmd"],
            )

    def test_english_override_requires_all_items_and_no_cyrillic(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            chm_root = Path(temporary) / "docs" / "chm"
            override = (
                chm_root
                / "translations"
                / "en"
                / "spec"
                / "modules"
                / "sample.md"
            )
            override.parent.mkdir(parents=True)
            override.write_text(
                "# Sample\n\n## `SPEC-one` — First\n\n## `SPEC-two` — Second\n",
                encoding="utf-8",
            )

            self.assertEqual(
                english_page_override(chm_root, "sample.md", {"SPEC-one", "SPEC-two"}),
                override.read_text(encoding="utf-8"),
            )

            override.write_text(
                "# Sample\n\n## `SPEC-one` — Первый\n\n## `SPEC-two` — Second\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "contains Cyrillic"):
                english_page_override(chm_root, "sample.md", {"SPEC-one", "SPEC-two"})

            override.write_text("# Sample\n\n## `SPEC-one` — First\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "item mismatch"):
                english_page_override(chm_root, "sample.md", {"SPEC-one", "SPEC-two"})

    def test_parts_are_embedded_sequentially_before_full_algorithm(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "docs" / "spec" / "sample" / "SPEC.md"
            source.parent.mkdir(parents=True)
            source.write_text("", encoding="utf-8")
            chm_root = root / "docs" / "chm"
            generated = chm_root / "generated"
            generated.mkdir(parents=True)
            names = ["SPEC-sample-part01.mmd", "SPEC-sample-part02.mmd"]
            (generated / "diagram-parts.json").write_text(
                json.dumps({"version": 1, "items": {"SPEC-sample": names}}),
                encoding="utf-8",
            )
            for name in names:
                (generated / name).write_text("flowchart LR\nA --> B\n", encoding="utf-8")
            (generated / names[1]).write_text(
                "flowchart LR\n%% OPENJ7_NOTE: Вход — из части 1 по ветви Да.\nA --> B\n",
                encoding="utf-8",
            )
            item = Item(
                item_id="SPEC-sample",
                title="Пример",
                module="sample",
                metadata={"status": "locked"},
                body=(
                    "#### Контракт\nКонтракт.\n\n"
                    "#### Алгоритм\n<!-- SEMANTIC:algorithm:BEGIN -->\n"
                    "1. Полное действие и подробное условие.\n"
                    "<!-- SEMANTIC:algorithm:END -->\n"
                ),
                source=source,
            )
            output_root = chm_root / "ru" / "spec"
            page = page_for_module(
                "sample", [item], [], output_root, root / "docs" / "spec", root / "docs" / "spec", False
            )
            self.assertIn("SPEC-sample-part01.png", page)
            self.assertIn("SPEC-sample-part02.png", page)
            self.assertIn("### Схема — часть 1/2", page)
            self.assertIn("### Схема — часть 2/2", page)
            self.assertIn("### Подробный алгоритм", page)
            self.assertIn("> Вход — из [части 1](#spec-sample-part01) по ветви Да.", page)
            self.assertLess(page.index("SPEC-sample-part02.png"), page.index("Полное действие"))
            english_notes = diagram_part_notes(chm_root, names[1], "SPEC-sample", True)
            self.assertEqual(
                english_notes,
                ["Input — from [Part 1](#spec-sample-part01) via Yes branch."],
            )


if __name__ == "__main__":
    unittest.main()
