"""Проверки полноты HEX и воспроизводимого хеша source closure."""

import tempfile
import unittest
from pathlib import Path

from source_stack_audit import (
    compare_stack_audits,
    image_from_memory,
    source_tree_digest,
)


class SourceStackAuditTests(unittest.TestCase):
    def test_requires_complete_64k_image(self) -> None:
        with self.assertRaisesRegex(ValueError, "missing=65535"):
            image_from_memory({0: 0x02})

    def test_builds_full_image_without_implicit_fill(self) -> None:
        memory = {address: address & 0xFF for address in range(0x10000)}
        image = image_from_memory(memory)
        self.assertEqual(len(image), 0x10000)
        self.assertEqual(image[0], 0)
        self.assertEqual(image[0x1234], 0x34)

    def test_source_tree_hash_is_stable_and_tracks_names_and_contents(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "one.asm").write_text("MOV A,#1\n", encoding="utf-8")
            (root / "nested").mkdir()
            (root / "nested" / "two.inc").write_text("RET\n", encoding="utf-8")
            first = source_tree_digest(root)
            self.assertEqual(first, source_tree_digest(root))
            (root / "nested" / "two.inc").write_text("RETI\n", encoding="utf-8")
            self.assertNotEqual(first[0], source_tree_digest(root)[0])
            self.assertEqual(first[1], 2)

    def test_compares_stack_roots_and_common_function_peaks(self) -> None:
        source = {
            "stack_audit": {
                "functions": [{"id": "MOD00_FN0001", "direct_cfg_peak_candidate_bytes": 5}],
                "roots": [{
                    "name": "reset", "entry": "0x0000",
                    "direct_cfg_peak_candidate_bytes": 5,
                }],
                "priority_nesting_candidate": {
                    "complete": True,
                    "conservative_sum_candidate_bytes": 5,
                    "candidate_headroom_bytes": 55,
                },
            },
        }
        reference = {
            "functions": [{"id": "MOD00_FN0001", "direct_cfg_peak_candidate_bytes": 5}],
            "roots": [{
                "name": "reset", "entry": "0x0000",
                "direct_cfg_peak_candidate_bytes": 5,
            }],
            "priority_nesting_candidate": {
                "complete": True,
                "conservative_sum_candidate_bytes": 5,
                "candidate_headroom_bytes": 55,
            },
            "binary_sha256": "reference-hash",
        }

        result = compare_stack_audits(source, reference, "audit-hash")

        self.assertTrue(result["common_function_peaks_equal"])
        self.assertTrue(result["root_names_equal"])
        self.assertTrue(result["common_root_peaks_equal"])
        self.assertTrue(result["priority_candidates_equal"])
        self.assertTrue(result["comparison_passed"])
        self.assertEqual(result["function_id_overlap_count"], 1)


if __name__ == "__main__":
    unittest.main()
