import unittest

from error_list_probe_gen import build_scenarios


class ErrorListProbeGeneratorTests(unittest.TestCase):
    def test_generates_empty_sparse_and_full_expected_lists(self) -> None:
        image = bytearray(0x10000)
        for index in range(64):
            image[0xCA07 + 2 * index] = index
            image[0xCA08 + 2 * index] = 0x80 + index

        empty, sparse, full = build_scenarios(bytes(image))

        self.assertEqual(
            [scenario["id"] for scenario in (empty, sparse, full)],
            ["ERROR-LIST-EMPTY", "ERROR-LIST-SPARSE-HIGH-NIBBLE", "ERROR-LIST-FULL-64"],
        )
        for scenario in (empty, sparse, full):
            self.assertEqual(scenario["function_id"], "MOD00_FNC100")
            self.assertEqual(scenario["spec_item"], "SPEC-reset-033")
            self.assertEqual(len(scenario["checkpoint_sequence"]), 2)

        empty_expected = empty["checkpoint_sequence"][1]["expected_snapshot"]
        self.assertEqual(empty_expected["I:0x0093"], 0)
        self.assertEqual(empty_expected["X:0xF400"], 0)

        sparse_expected = sparse["checkpoint_sequence"][1]["expected_snapshot"]
        self.assertEqual(sparse_expected["I:0x0093"], 3)
        self.assertEqual(
            sparse_expected["X:0xF400..0xF409"],
            [0, 0x80, 0xA0, 17, 0x91, 0x20, 63, 0xBF, 0xA0, 0],
        )

        full_expected = full["checkpoint_sequence"][1]["expected_snapshot"]
        self.assertEqual(full_expected["I:0x0093"], 64)
        self.assertEqual(full_expected["X:0xF400..0xF4C0"][-1], 0)
        self.assertEqual(len(full_expected["X:0xF400..0xF4C0"]), 193)

    def test_rejects_non_64_kib_images(self) -> None:
        with self.assertRaisesRegex(ValueError, "64-KiB"):
            build_scenarios(bytes(0xFFFF))


if __name__ == "__main__":
    unittest.main()
