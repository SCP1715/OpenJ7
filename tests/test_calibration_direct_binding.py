import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from calibration_export_common import (  # noqa: E402
    DMRV_CELL_COUNT,
    FLAG_STORAGE_BASE,
    validate_image_extents,
)


class CalibrationDirectBindingTest(unittest.TestCase):
    def test_dmrv_extent_must_be_present_in_linked_code(self):
        base = 0xF68D
        item = {"symbol": "Map_J7_452_tarirovka_dmrv", "size_bytes": 512}
        addresses = {item["symbol"]: base}
        image = {address: 0 for address in range(base, base + DMRV_CELL_COUNT * 2)}
        validate_image_extents([item], addresses, image)

        del image[base + 255]
        with self.assertRaises(ValueError):
            validate_image_extents([item], addresses, image)

    def test_flag_reservation_follows_eoi_linked_image(self):
        self.assertGreater(FLAG_STORAGE_BASE, 0xFFC7)
        self.assertLessEqual(FLAG_STORAGE_BASE + 21, 0x10000)


if __name__ == "__main__":
    unittest.main()
