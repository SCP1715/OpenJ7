from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sync_clean_diagram_assets import synchronize


PNG = b"\x89PNG\r\n\x1a\n" + b"test"


class SyncCleanDiagramAssetsTests(unittest.TestCase):
    def test_sync_replaces_assets_and_removes_split_parent(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            manifest = root / "generated" / "manifest.json"
            manifest.parent.mkdir()
            canonical = root / "source"
            split = root / "split"
            reference = root / "site-src"
            (reference / "ru/spec/modules").mkdir(parents=True)
            (reference / "en/spec/modules").mkdir(parents=True)
            dest = root / "site-src" / "assets" / "diagrams"
            canonical.mkdir()
            split.mkdir()
            (canonical / "SPEC-one.png").write_bytes(PNG)
            (split / "SPEC-two-part01.png").write_bytes(PNG + b"1")
            (split / "SPEC-two-part02.png").write_bytes(PNG + b"2")
            dest.mkdir(parents=True)
            (dest / "SPEC-one.png").write_bytes(b"stale")
            (dest / "SPEC-two.png").write_bytes(b"old split parent")
            (reference / "ru/spec/modules/page.md").write_text(
                "![one](../../assets/diagrams/SPEC-one.png)\n"
                "![two](../../assets/diagrams/SPEC-two-part01.png)\n",
                encoding="utf-8",
            )
            (reference / "en/spec/modules/page.md").write_text(
                "![one](../../../assets/diagrams/SPEC-one.png)\n"
                "![two](../../../assets/diagrams/SPEC-two-part01.png)\n",
                encoding="utf-8",
            )
            data = {
                "canonical_dir": "../source",
                "canonical_count": 1,
                "destinations": ["../site-src/assets/diagrams"],
                "reference_root": "../site-src",
                "split_sources": {"SPEC-two": "../split"},
            }
            manifest.write_text(json.dumps(data), encoding="utf-8")

            files, references = synchronize(manifest)

            self.assertEqual(files, 3)
            self.assertEqual(references, 2)
            self.assertEqual((dest / "SPEC-one.png").read_bytes(), PNG)
            self.assertFalse((dest / "SPEC-two.png").exists())

    def test_check_rejects_a_stale_asset(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            manifest = root / "generated" / "manifest.json"
            manifest.parent.mkdir()
            canonical = root / "source"
            reference = root / "site-src"
            (reference / "ru/spec/modules").mkdir(parents=True)
            (reference / "en/spec/modules").mkdir(parents=True)
            dest = root / "site-src" / "assets" / "diagrams"
            canonical.mkdir()
            dest.mkdir(parents=True)
            (canonical / "SPEC-one.png").write_bytes(PNG)
            (dest / "SPEC-one.png").write_bytes(b"stale")
            (reference / "ru/spec/modules/page.md").write_text(
                "![one](../../assets/diagrams/SPEC-one.png)\n", encoding="utf-8"
            )
            (reference / "en/spec/modules/page.md").write_text(
                "![one](../../../assets/diagrams/SPEC-one.png)\n", encoding="utf-8"
            )
            data = {
                "canonical_dir": "../source",
                "canonical_count": 1,
                "destinations": ["../site-src/assets/diagrams"],
                "reference_root": "../site-src",
                "split_sources": {},
            }
            manifest.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Stale or missing"):
                synchronize(manifest, check_only=True)


if __name__ == "__main__":
    unittest.main()
