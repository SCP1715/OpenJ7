from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


def block_after(text: str, marker: str) -> str:
    start = text.index(marker)
    brace = text.index("{", start)
    depth = 1
    for pos in range(brace + 1, len(text)):
        if text[pos] == "{":
            depth += 1
        elif text[pos] == "}":
            depth -= 1
            if depth == 0:
                return text[brace + 1:pos]
    raise AssertionError(f"Unclosed C block after {marker}")


class StartCoolantCorrectionTest(unittest.TestCase):
    def test_j7esa_q8_reference_vector(self):
        # Эталон J7ESA MUL_R0R1_B: P := floor(P * B / 256).
        value = 100
        value = (value * 0x80) >> 8
        value = (value * 0x80) >> 8
        value = (value * 0x42) >> 8
        self.assertEqual(value, 6)

    def test_id13_is_applied_to_small_fuel_route_only(self):
        source = (ROOT / "src" / "start.c").read_text(encoding="utf-8")
        body = block_after(source, "void Start_Calculate(void)")
        throttle_pos = body.index("Map_J7_012_korrektsiya_po_drosselyu")
        time_pos = body.index("Map_J7_014_korrektsiya_po_vremeni_prokrutki")
        correction_pos = body.index(
            "Map_J7_013_korrektsiya_po_temperature_ozh")
        small_route = block_after(
            body[throttle_pos:], "if (use_large_fuel == 0u)")

        self.assertLess(throttle_pos, correction_pos)
        self.assertLess(correction_pos, time_pos)
        self.assertIn("Calibration_Read_Curve", small_route)
        self.assertIn("Map_J7_013_korrektsiya_po_temperature_ozh", small_route)
        self.assertIn("apply_start_q8(base_fuel, correction)", small_route)
        self.assertIn("start_coolant_index", small_route)
        self.assertNotIn("g_start_coolant_correction", source)


if __name__ == "__main__":
    unittest.main()
