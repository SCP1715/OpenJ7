import re
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from gen_calibration import generate_source  # noqa: E402
from injection_phase_calibration import (  # noqa: E402
    _phase_map_column,
    _representative_rpm_samples_by_column,
    read_byte_include,
)


class RpmQuantizer7650Tests(unittest.TestCase):
    def test_7650_quantizer_has_the_do_profile_range_and_shape(self):
        quantizer = read_byte_include(
            ROOT / "calibration_data/rpm_quantizer_7650.inc")

        self.assertEqual(len(quantizer), 256)
        self.assertEqual(quantizer[0], 0)
        self.assertEqual(quantizer[-1], 240)
        self.assertEqual(quantizer, sorted(quantizer))
        self.assertEqual(
            [quantizer[index] for index in (64, 128, 192)],
            [110, 176, 215],
        )

    def test_7470_quantizer_remains_separate_from_the_7650_do_profile(self):
        quantizer_7470 = read_byte_include(
            ROOT / "calibration_data/rpm_quantizer_7470.inc")
        quantizer_7650 = read_byte_include(
            ROOT / "calibration_data/rpm_quantizer_7650.inc")

        self.assertEqual(len(quantizer_7470), 256)
        self.assertEqual(quantizer_7470[0], 0)
        self.assertEqual(quantizer_7470[-1], 240)
        self.assertEqual(quantizer_7470, sorted(quantizer_7470))
        self.assertNotEqual(quantizer_7470, quantizer_7650)

    def test_7650_quantizer_reaches_each_phase_map_column(self):
        quantizer = read_byte_include(
            ROOT / "calibration_data/rpm_quantizer_7650.inc")
        samples = _representative_rpm_samples_by_column(7650, quantizer)
        rpm_by_column = [rpm for rpm, _ in samples]

        self.assertEqual(rpm_by_column, [
            337, 719, 854, 1002, 1175, 1398, 1652, 1949,
            2309, 2724, 3215, 3816, 4504, 5319, 6329, 7299,
        ])
        self.assertEqual(
            [_phase_map_column(rpm, 7650, quantizer)
             for rpm in rpm_by_column],
            list(range(16)),
        )
        self.assertTrue(all(interval >= 16 for _, interval in samples))

    def test_generated_c_selects_7650_quantizer_for_short_profiles(self):
        rpm_quantizer = {
            "symbol": "Map_Rpm_Quantizer_256",
            "name": "RPM quantizer fixture",
            "address": "0x613C",
            "width": 256,
            "height": 1,
            "c_type": "uint8_t",
            "values": list(range(256)),
        }
        manifest = {
            "reference_bin": {"sha256": "00" * 32},
            "j7": {"sha256": "11" * 32},
        }

        source = generate_source([rpm_quantizer], manifest, [])

        self.assertIn(
            "#if defined(OPENJ7_MAP_7650_RPM)",
            source,
        )
        self.assertIn(
            '#include "../calibration_data/rpm_quantizer_7650.inc"',
            source,
        )
        self.assertIn("#elif defined(OPENJ7_MAP_7470_RPM)", source)
        self.assertIn(
            '#include "../calibration_data/rpm_quantizer_7470.inc"',
            source,
        )

    def test_runtime_scale_keeps_7470_and_7650_limits_distinct(self):
        header = (ROOT / "inc/calibration.h").read_text(encoding="utf-8")

        self.assertIn(
            "#if defined(OPENJ7_MAP_7650_RPM)\n"
            "#define OPENJ7_RPM_SCALE_MAX 7650UL\n"
            "#elif defined(OPENJ7_MAP_7470_RPM)\n"
            "#define OPENJ7_RPM_SCALE_MAX 7470UL",
            header,
        )

    def test_generated_fixed_calibration_has_balanced_preprocessor_blocks(self):
        source = (ROOT / "src/calibration_fixed.c").read_text(encoding="utf-8")
        depth = 0
        for line_number, line in enumerate(source.splitlines(), start=1):
            directive = re.match(r"\s*#\s*(if|ifdef|ifndef|elif|else|endif)\b", line)
            if not directive:
                continue
            if directive.group(1) in ("if", "ifdef", "ifndef"):
                depth += 1
            elif directive.group(1) == "endif":
                depth -= 1
                self.assertGreaterEqual(depth, 0, f"лишний #endif в строке {line_number}")
            else:
                self.assertGreater(depth, 0, f"#else без #if в строке {line_number}")
        self.assertEqual(depth, 0, "не закрыты условные блоки препроцессора")


if __name__ == "__main__":
    unittest.main()
