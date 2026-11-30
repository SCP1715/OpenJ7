"""Проверяет прямые записи watchdog на фикстуре и закреплённом источнике."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from _common import WORK_ROOT
from watchdog_audit import inventory


class WatchdogInventoryTests(unittest.TestCase):
    def test_pairs_and_reload_values_are_parsed_without_comment_noise(self) -> None:
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "sample.asm").write_text(
                "ENTRY:\n"
                "    MOV WDTREL, #80h ; reload\n"
                "    SETB WDT\n"
                "    SETB SWDT ; paired refresh\n"
                "    CLR WDT ; not a refresh\n",
                encoding="utf-8",
            )

            result = inventory(root)

        self.assertEqual(result["file_count"], 1)
        self.assertEqual(result["reloads"], [{"file": "sample.asm", "line": 2, "value": 0x80}])
        self.assertEqual(result["refresh_pairs"], [{"file": "sample.asm", "line": 3, "next_line": 4}])
        self.assertEqual(result["clears"], [{"file": "sample.asm", "line": 5, "register": "WDT"}])
        self.assertEqual(result["unpaired_wdt_sets"], [])
        self.assertEqual(result["unpaired_swdt_sets"], [])

    def test_instruction_between_wdt_and_swdt_is_not_counted_as_pair(self) -> None:
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "sample.a51").write_text(
                "    SETB WDT\n"
                "    NOP\n"
                "    SETB SWDT\n",
                encoding="utf-8",
            )

            result = inventory(root)

        self.assertEqual(result["refresh_pairs"], [])
        self.assertEqual(result["unpaired_wdt_sets"], [{"file": "sample.a51", "line": 1}])
        self.assertEqual(result["unpaired_swdt_sets"], [{"file": "sample.a51", "line": 3}])

    def test_swdt_without_preceding_wdt_is_reported(self) -> None:
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "sample.asm").write_text("    SETB SWDT\n", encoding="utf-8")

            result = inventory(root)

        self.assertEqual(result["unpaired_swdt_sets"], [{"file": "sample.asm", "line": 1}])

    def test_pinned_j7esa_snapshot_matches_documented_watchdog_census(self) -> None:
        source_root = WORK_ROOT.parent / "j7esa-v0.4.9-git" / "source"
        self.assertTrue(source_root.is_dir(), f"missing pinned source: {source_root}")

        result = inventory(source_root)

        self.assertEqual(result["file_count"], 22)
        self.assertEqual(len(result["refresh_pairs"]), 16)
        self.assertEqual(
            sorted(item["value"] for item in result["reloads"]),
            [0x7F, 0x80, 0x80, 0x80, 0xE2],
        )
        self.assertEqual(result["clears"], [])
        self.assertEqual(result["unpaired_wdt_sets"], [])
        self.assertEqual(result["unpaired_swdt_sets"], [])


if __name__ == "__main__":
    unittest.main()
