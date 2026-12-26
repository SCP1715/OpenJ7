import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from gen_calibration import (  # noqa: E402
    generate_source,
    load_arrays,
    read_manifest,
)
from injection_phase_calibration import (  # noqa: E402
    _base_fuel_request,
    _injector_time_factor,
    _sample_map16_q4,
    _steady_injector_pulse_units,
    convert_start_soi_to_eoi,
    convert_soi_map_to_eoi,
    read_byte_include,
)


class InjectionPhaseCalibrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = read_manifest(
            ROOT / "calibration_data/all_maps/manifest_all.json")
        cls.arrays = load_arrays(
            cls.manifest, ROOT / "calibration_data/all_maps")
        cls.calibrations = {
            item["symbol"]: item["values"] for item in cls.arrays
        }

    def test_injector_request_keeps_the_16_bit_f82e_fill(self):
        self.assertEqual(_base_fuel_request(500, 1000), 500)
        self.assertEqual(_base_fuel_request(628, 2415), 628)

    def test_ff48_normalization_does_not_scale_the_injector_pulse(self):
        fill = 628
        crank_interval = 2415
        derived = fill * 1000 // crank_interval
        ff48 = derived >> 1
        request = _base_fuel_request(fill, crank_interval)

        correct_pulse = _steady_injector_pulse_units(
            request, 0x50, self.calibrations, gbc_q4=0x80)
        old_byte_pulse = _steady_injector_pulse_units(
            ff48, 0x50, self.calibrations, gbc_q4=0x80)

        self.assertEqual((derived, ff48), (260, 130))
        self.assertEqual(request, 628)
        self.assertEqual(correct_pulse + correct_pulse // 3, 673)
        self.assertEqual(old_byte_pulse + old_byte_pulse // 3, 212)

        correct_paired_pulse = _steady_injector_pulse_units(
            request, 0x50, self.calibrations, gbc_q4=0x80,
            paired_mode=True)
        old_byte_paired_pulse = _steady_injector_pulse_units(
            ff48, 0x50, self.calibrations, gbc_q4=0x80,
            paired_mode=True)
        self.assertEqual((correct_paired_pulse,
                          correct_paired_pulse + correct_paired_pulse // 3),
                         (312, 416))
        self.assertEqual((old_byte_paired_pulse,
                          old_byte_paired_pulse + old_byte_paired_pulse // 3),
                         (150, 200))

    def test_production_path_forwards_full_width_fill_to_injector_stage(self):
        source = (ROOT / "src/fuel.c").read_text(encoding="utf-8")

        self.assertIn("injector_request = g_fuel_filtered_fill;", source)
        self.assertIn(
            "injector_inputs.request_before_static_scale = injector_request;",
            source,
        )
        self.assertNotIn(
            "injector_request = g_fuel_output_byte;",
            source,
        )

    def test_start_request_reaches_the_common_injector_stage_unscaled(self):
        source = (ROOT / "src/fuel.c").read_text(encoding="utf-8")
        main_source = (ROOT / "src/main.c").read_text(encoding="utf-8")
        fuel_start = source.index("void Fuel_Calculate(void)")
        fuel_end = source.index("void Fuel_Publish_Combined_Fill", fuel_start)
        fuel_body = source[fuel_start:fuel_end]

        start_override = fuel_body.index(
            "if (start_request_active != 0u) {")
        override_value = fuel_body.index(
            "injector_request = start_request;", start_override)
        injector_input = fuel_body.index(
            "injector_inputs.request_before_static_scale = injector_request;",
            override_value,
        )
        injector_call = fuel_body.index("calculate_injector_pulse()", injector_input)
        self.assertLess(start_override, override_value)
        self.assertLess(override_value, injector_input)
        self.assertLess(injector_input, injector_call)

        production_start = main_source.index("Start_Calculate();", main_source.index("Start_Set_Inputs"))
        production_request = main_source.index(
            "Fuel_Set_Start_Request(g_start_fuel_request);", production_start)
        production_fuel = main_source.index("Fuel_Calculate();", production_request)
        self.assertLess(production_start, production_request)
        self.assertLess(production_request, production_fuel)

    def test_gbc_film_table_does_not_scale_steady_injector_pulse(self):
        baseline = dict(self.calibrations)
        changed = dict(self.calibrations)
        symbol = "Map_J7_116_dinamicheskaya_korrektsiya_gtc_po_gbc"
        changed[symbol] = [0xFFFF] * 128

        baseline_phase, _ = convert_soi_map_to_eoi(
            [0x40] * 256, 7650,
            read_byte_include(ROOT / "calibration_data/rpm_quantizer_7650.inc"),
            baseline)
        changed_phase, _ = convert_soi_map_to_eoi(
            [0x40] * 256, 7650,
            read_byte_include(ROOT / "calibration_data/rpm_quantizer_7650.inc"),
            changed)

        self.assertEqual(changed_phase, baseline_phase)

    def test_phased_and_paired_pulses_use_distinct_source_paths(self):
        calibrations = {
            "Calibration_Injector_Static_Coefficient_Bytes": [0x01, 0xB9],
            "Map_Injector_Pressure_Surface_16x16": [0x80] * 256,
            "Map_Injector_Time_Correction_32": [0xFF] * 32,
            "Map_Injector_Voltage_Correction_16": [0] * 14 + [0x20, 0],
            "Calibration_Injector_Minimum_Time_Bytes": [0x96, 0],
            "Calibration_Injector_Paired_Addition": [25],
            "Calibration_Scalar_J7_107_nachalnoe_znachenie_korrektsii_vremeni_vpryska": [0x80],
        }

        phased = _steady_injector_pulse_units(
            500, 0, calibrations, voltage_q4=0xE0)
        paired = _steady_injector_pulse_units(
            500, 0, calibrations, paired_mode=True, voltage_q4=0xE0)

        self.assertEqual(phased, 391)
        self.assertEqual(phased + phased // 3, 521)
        self.assertEqual(paired, 236)
        self.assertEqual(paired + paired // 3, 314)
        self.assertGreater(phased, paired)

    def test_duration_matches_the_j7esa_ram_reference(self):
        # Это BIN, из которого экспортированы карты репозитория.
        self.assertEqual(
            self.manifest["reference_bin"]["sha256"],
            "B0CEA0265AED7471374BAE38C04D4A3067C2592463F823006CAB22FD94E85390",
        )
        self.assertEqual(
            self.calibrations[
                "Calibration_Injector_Static_Coefficient_Bytes"],
            [0x01, 0xB9],
        )
        self.assertEqual(
            self.calibrations["Map_Injector_Time_Correction_32"][:2],
            [0xFF, 0xFF],
        )
        self.assertEqual(
            self.calibrations["Map_Injector_Voltage_Correction_16"][8],
            0x46,
        )
        self.assertEqual(
            self.calibrations["Calibration_Injector_Minimum_Time_Bytes"],
            [0x96, 0x00],
        )

        vectors = (
            (67, 0x50, 0x80, False, 150, 200, 1200),
            (628, 0x50, 0x80, False, 505, 673, 4038),
            (628, 0x50, 0x80, True, 312, 416, 2496),
            (5000, 0x90, 0x80, False, 3541, 4721, 28326),
            (0x4000, 0x50, 0x80, False, 11447, 15262, 91572),
            (0x4000, 0x50, 0x80, True, 5783, 7710, 46260),
            (0x4000, 0x57, 0x86, False, 11493, 15324, 91944),
        )
        for request, rpm_q4, gbc_q4, paired, pulse, ticks, duration_us in vectors:
            with self.subTest(request=request, rpm_q4=rpm_q4,
                              gbc_q4=gbc_q4,
                              paired=paired):
                actual_pulse = _steady_injector_pulse_units(
                    request, rpm_q4, self.calibrations, gbc_q4=gbc_q4,
                    paired_mode=paired, voltage_q4=0x80)
                actual_ticks = actual_pulse + actual_pulse // 3
                self.assertEqual(actual_pulse, pulse)
                self.assertEqual(actual_ticks, ticks)
                # J7ESA converts P to Compare as floor(P * 16 / 12).
                self.assertEqual(actual_ticks, actual_pulse * 16 // 12)
                self.assertEqual(actual_ticks * 6, duration_us)

    def test_full_injector_lookup_domain_matches_wide_reference(self):
        pressure = self.calibrations[
            "Map_Injector_Pressure_Surface_16x16"]
        correction = self.calibrations["Map_Injector_Time_Correction_32"]
        voltage = self.calibrations["Map_Injector_Voltage_Correction_16"]
        static_bytes = self.calibrations[
            "Calibration_Injector_Static_Coefficient_Bytes"]
        initial_factor = self.calibrations[
            "Calibration_Scalar_J7_107_nachalnoe_znachenie_korrektsii_vremeni_vpryska"][0]
        minimum_bytes = self.calibrations[
            "Calibration_Injector_Minimum_Time_Bytes"]
        paired_addition = self.calibrations[
            "Calibration_Injector_Paired_Addition"][0]
        static_coefficient = static_bytes[0] | (static_bytes[1] << 8)
        minimum = minimum_bytes[0] | (minimum_bytes[1] << 8)
        representatives = {}

        for y_q4 in range(0xF1):
            y_index, y_fraction = divmod(y_q4, 16)
            for x_q4 in range(0xF1):
                x_index, x_fraction = divmod(x_q4, 16)
                base = y_index * 16 + x_index
                weighted = (
                    pressure[base] * (16 - x_fraction)
                    * (16 - y_fraction))
                if x_fraction:
                    weighted += (
                        pressure[base + 1] * x_fraction
                        * (16 - y_fraction))
                if y_fraction:
                    weighted += (
                        pressure[base + 16] * (16 - x_fraction)
                        * y_fraction)
                    if x_fraction:
                        weighted += (
                            pressure[base + 17] * x_fraction * y_fraction)

                a071 = weighted >> 8
                if _sample_map16_q4(pressure, x_q4, y_q4) != a071:
                    self.fail(
                        f"A071 Map16 mismatch at x={x_q4:#04x}, "
                        f"y={y_q4:#04x}")
                representatives.setdefault(a071, (x_q4, y_q4))

        self.assertEqual((min(representatives), max(representatives)),
                         (0, 234))
        self.assertEqual(len(representatives), 235)
        requests = (0, 1, 127, 628, 5000, 0x4000, 0xFFFF)

        for a071, (rpm_q4, gbc_q4) in representatives.items():
            index, fraction = divmod(a071, 8)
            weight = fraction << 5
            next_factor = (pressure[0] if index == 31
                           else correction[index + 1])
            time_factor = (
                (256 - weight) * correction[index]
                + weight * next_factor) >> 8

            for voltage_q4 in range(0xF1):
                voltage_index, voltage_fraction = divmod(voltage_q4, 16)
                voltage_fraction <<= 4
                voltage_addition = voltage[voltage_index]
                if voltage_fraction:
                    voltage_next = voltage[voltage_index + 1]
                    if voltage_next >= voltage_addition:
                        voltage_addition += (
                            (voltage_next - voltage_addition)
                            * voltage_fraction + 128) >> 8
                    else:
                        voltage_addition -= (
                            (voltage_addition - voltage_next)
                            * voltage_fraction) >> 8

                for paired in (False, True):
                    for request in requests:
                        scaled_request = request >> int(paired)
                        correction_part = (
                            scaled_request * (initial_factor ^ 0x80)) >> 8
                        if initial_factor & 0x80:
                            scaled_request = min(
                                scaled_request + correction_part, 0xFFFF)
                        else:
                            scaled_request = correction_part
                        static_value = (
                            scaled_request * static_coefficient) >> 16
                        expected = (static_value * time_factor) >> 8
                        expected += voltage_addition
                        if paired:
                            expected += paired_addition
                        expected = min(max(expected, minimum), 0xBFFF)

                        actual = _steady_injector_pulse_units(
                            request, rpm_q4, self.calibrations,
                            gbc_q4=gbc_q4, paired_mode=paired,
                            voltage_q4=voltage_q4)
                        if actual != expected:
                            self.fail(
                                "Injector pulse mismatch for "
                                f"A071={a071}, voltage={voltage_q4}, "
                                f"paired={paired}, request={request}: "
                                f"expected {expected}, got {actual}")

    def test_a071_output_drives_the_full_a051_coordinate(self):
        a071_raw, factor = _injector_time_factor(
            0x57, 0x86, self.calibrations)
        pulse = _steady_injector_pulse_units(
            0x4000, 0x57, self.calibrations, gbc_q4=0x86)

        self.assertEqual(a071_raw, 0x43)
        self.assertEqual(a071_raw >> 3, 8)
        self.assertEqual((a071_raw & 7) << 5, 96)
        self.assertEqual(factor, 0xF7)
        self.assertEqual(pulse, 0x2CE5)
        self.assertEqual(pulse + pulse // 3, 15324)

    def test_j7esa_seeded_paired_vector_matches_final_pulse_and_compare(self):
        # Keil C509-L: B0CE reference BIN, PSW=0x08, SP=0xC3,
        # P=0x2000 after paired division, D:0x2A.0=1, D:0x50=0x46.
        pulse = _steady_injector_pulse_units(
            0x4000, 0x57, self.calibrations, gbc_q4=0x86,
            paired_mode=True, voltage_q4=0x80)

        self.assertEqual(pulse, 0x16AE)
        self.assertEqual(pulse + pulse // 3, 7741)

    def test_a051_last_fraction_uses_adjacent_a071_byte(self):
        calibrations = dict(self.calibrations)
        correction = list(calibrations["Map_Injector_Time_Correction_32"])
        correction[-1] = 0x80
        pressure = [0xFF] * 256
        pressure[0] = 0x40
        calibrations["Map_Injector_Time_Correction_32"] = correction
        calibrations["Map_Injector_Pressure_Surface_16x16"] = pressure

        a071_raw, factor = _injector_time_factor(
            0x50, 0x80, calibrations)

        self.assertEqual(a071_raw, 0xFF)
        self.assertEqual(factor, (32 * 0x80 + 224 * 0x40) >> 8)

    def test_full_width_request_is_not_clamped_to_the_diagnostic_byte(self):
        calibrations = {
            "Calibration_Injector_Static_Coefficient_Bytes": [0x01, 0xB9],
            "Map_Injector_Pressure_Surface_16x16": [0x80] * 256,
            "Map_Injector_Time_Correction_32": [0xFF] * 32,
            "Map_Injector_Voltage_Correction_16": [0] * 16,
            "Calibration_Injector_Minimum_Time_Bytes": [0x96, 0],
            "Calibration_Injector_Paired_Addition": [25],
            "Calibration_Scalar_J7_107_nachalnoe_znachenie_korrektsii_vremeni_vpryska": [0x80],
        }

        pulse = _steady_injector_pulse_units(5000, 0, calibrations)

        self.assertGreater(pulse, 0xFF)
        self.assertEqual(pulse, 3598)

    def test_start_phase_uses_actual_cold_start_pulse_for_each_profile(self):
        quantizers = (
            (7650, read_byte_include(
                ROOT / "calibration_data/rpm_quantizer_7650.inc")),
            (7470, read_byte_include(
                ROOT / "calibration_data/rpm_quantizer_7470.inc")),
            (10200, self.calibrations["Map_Rpm_Quantizer_256"]),
        )

        for rpm_max, quantizer in quantizers:
            with self.subTest(rpm_max=rpm_max):
                phase, details = convert_start_soi_to_eoi(
                    3, rpm_max, quantizer, self.calibrations)

                self.assertEqual(details["start_request"], 127)
                self.assertEqual(details["rpm"], 200)
                self.assertFalse(details["paired_mode"])
                self.assertEqual(details["injector_pulse_units"], 160)
                self.assertEqual(details["injector_ticks"], 213)
                self.assertEqual(details["injector_duration_us"], 1278)
                self.assertEqual(details["phase_shift_steps"], 0)
                self.assertEqual(phase, 3)

    def test_eoi_generator_has_profile_specific_start_phase_conversion(self):
        source = generate_source(self.arrays, self.manifest, [])
        symbol = "Calibration_Scalar_J7_020_faza_vpryska_na_puske"
        position = source.index(symbol)
        declaration = source[position:position + 1000]

        self.assertIn("OPENJ7_INJECTION_CONVENTION_EOI", declaration)
        self.assertIn("OPENJ7_MAP_7650_RPM", declaration)
        self.assertIn("OPENJ7_MAP_7470_RPM", declaration)


if __name__ == "__main__":
    unittest.main()
