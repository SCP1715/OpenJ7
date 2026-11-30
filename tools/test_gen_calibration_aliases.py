import importlib.util
import unittest
from pathlib import Path


MODULE_PATH = Path(__file__).with_name("gen_calibration.py")
SPEC = importlib.util.spec_from_file_location("gen_calibration", MODULE_PATH)
GEN_CALIBRATION = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(GEN_CALIBRATION)


def record(symbol, values, compile_flag=None):
    return {
        "symbol": symbol,
        "c_type": "uint8_t",
        "compile_flag": compile_flag,
        "values": values,
        "source_ranges": [{
            "address": "0x7ac7",
            "size_bytes": len(values),
            "role": "contiguous",
        }],
    }


class CalibrationAliasTests(unittest.TestCase):
    def test_aliases_prefix_to_longest_shared_source(self):
        short = record("Map_short", [0x20, 0x20])
        long = record("Map_long", [0x20, 0x20, 0x30])

        result = GEN_CALIBRATION.alias_shared_source_ranges([short, long])

        self.assertNotIn("alias_of", long)
        self.assertEqual(short["alias_of"], "Map_long")
        self.assertIs(result[0], short)

    def test_rejects_conflicting_bytes_at_same_source(self):
        first = record("Map_first", [0x20, 0x20])
        second = record("Map_second", [0x20, 0x30])

        with self.assertRaises(ValueError):
            GEN_CALIBRATION.alias_shared_source_ranges([first, second])

    def test_does_not_alias_different_compile_profiles(self):
        regular = record("Map_regular", [0x20, 0x20])
        optional = record("Map_optional", [0x20, 0x20], "OPENJ7_LARGE_PCN_MAPS")

        GEN_CALIBRATION.alias_shared_source_ranges([regular, optional])

        self.assertNotIn("alias_of", regular)
        self.assertNotIn("alias_of", optional)


if __name__ == "__main__":
    unittest.main()
