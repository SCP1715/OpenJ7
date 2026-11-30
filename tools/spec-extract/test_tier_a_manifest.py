"""Проверки manifest-списка Tier A, связанного с точными байтами CFG."""

import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from cfg import build_tier_a_manifest, write_tier_a_manifest


class TierAManifestTests(unittest.TestCase):
    def test_manifest_sorts_only_tier_a_ids_and_counts_them(self) -> None:
        model = {
            "functions": [
                {"id": "MOD00_FN0020", "tier": "A"},
                {"id": "MOD00_FN0010", "tier": "B"},
                {"id": "MOD00_FN0001", "tier": "A"},
            ]
        }

        result = build_tier_a_manifest(model, "ab" * 32)

        self.assertEqual(result["function_count"], 2)
        self.assertEqual(result["function_ids"], ["MOD00_FN0001", "MOD00_FN0020"])
        self.assertEqual(result["cfg_sha256"], "AB" * 32)

    def test_writer_hashes_exact_cfg_bytes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            cfg_path = Path(temporary) / "cfg.json"
            manifest_path = Path(temporary) / "tier-a.json"
            cfg_bytes = b'{"functions":[{"id":"F1","tier":"A"}]}\n'
            cfg_path.write_bytes(cfg_bytes)

            result = write_tier_a_manifest(cfg_path, manifest_path)

            self.assertEqual(result["cfg_sha256"], hashlib.sha256(cfg_bytes).hexdigest().upper())
            self.assertEqual(json.loads(manifest_path.read_text(encoding="utf-8")), result)

    def test_duplicate_tier_a_ids_are_rejected(self) -> None:
        model = {"functions": [{"id": "F1", "tier": "A"}, {"id": "F1", "tier": "A"}]}
        with self.assertRaisesRegex(ValueError, "повторяется"):
            build_tier_a_manifest(model, "00" * 32)

    def test_tier_a_entry_without_id_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "без непустого id"):
            build_tier_a_manifest({"functions": [{"tier": "A"}]}, "00" * 32)


if __name__ == "__main__":
    unittest.main()
