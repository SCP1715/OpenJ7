import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from build_fixed_layout import RUNTIME, pack


class FixedPlacementTest(unittest.TestCase):
    def test_runtime_modulo_helper_is_included_in_rom_estimate(self):
        self.assertIn(('libint', '_moduint'), RUNTIME)

    def test_small_segments_use_explicit_holes(self):
        used = set(range(65536)) - set(range(0x100, 0x10A)) - set(range(0x200, 0x205))
        original = set(used)
        placement, windows = pack({'delay': 9, 'reset': 5}, used,
                                  {'delay': 0x100, 'reset': 0x200})
        self.assertEqual(placement, {'delay': 0x100, 'reset': 0x200})
        self.assertEqual(sum(hi - lo for lo, hi in windows), 1)
        self.assertEqual(used, original)

    def test_insufficient_total_space_is_rejected_before_search(self):
        used = set(range(65536)) - set(range(0x100, 0x108))
        with self.assertRaisesRegex(ValueError, 'deficit 1'):
            pack({'function': 9}, used)

    def test_calibration_overlap_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'перекрывает'):
            pack({'delay': 9}, {0x105}, {'delay': 0x100})

    def test_code_overlap_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'перекрывает'):
            pack({'delay': 9, 'reset': 5}, set(),
                 {'delay': 0x100, 'reset': 0x108})

    def test_unknown_area_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Неизвестный'):
            pack({'delay': 9}, set(), {'missing': 0x100})

    def test_rom_boundary_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'вне ROM'):
            pack({'delay': 9}, set(), {'delay': 0xFFF8})


if __name__ == '__main__':
    unittest.main()
