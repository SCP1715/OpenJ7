from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from render_chm_diagrams import render


class RenderChmDiagramsTests(unittest.TestCase):
    def test_legacy_renderer_cannot_overwrite_release_assets(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            target = root / "docs/chm/site-src/assets/diagrams"
            with self.assertRaisesRegex(ValueError, "cannot overwrite approved CHM PNGs"):
                render(root, output_dir=target)
            self.assertFalse(target.exists())


if __name__ == "__main__":
    unittest.main()
