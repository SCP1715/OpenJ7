"""Проверки строгого reset-started OQ batch runner."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from run_reset_oq_batch import SCHEMA, run_batch, validate_batch


def _entry(identifier: str = "OQ-BATCH-01") -> dict:
    return {
        "id": identifier,
        "oq_ids": ["OQ-DIAG-002"],
        "scenario": {
            "start": "reset",
            "run_cycles": 1000,
            "inject_interrupt": [{"name": "edge", "at_cycle": 20, "signal_expr": "P1 = 0xFE;"}],
            "tracepoints": [{"id": "reached", "address": "0x1234", "snapshot": {"ram": []}}],
            "snapshot": {"pc": True, "cycle": True, "sfr": [], "ram": []},
        },
        "expect_tracepoints": [{"id": "reached", "values": {"PC": "0x1234", "I_002A": 1}}],
        "expect_absent": [],
        "expect_final": {"PC": "0x2345"},
    }


def _batch(*entries: dict) -> dict:
    return {"schema": SCHEMA, "batch_id": "test", "scenarios": list(entries or (_entry(),))}


class ResetOqBatchTests(unittest.TestCase):
    def test_rejects_debugger_start_pc(self) -> None:
        entry = _entry()
        entry["scenario"]["start_pc"] = "0x1234"
        with self.assertRaisesRegex(ValueError, "start_pc запрещён"):
            validate_batch(_batch(entry))

    def test_requires_reset_cycles_stimulus_and_tracepoint_oracle(self) -> None:
        cases = []
        no_stimulus = _entry("no-stimulus")
        no_stimulus["scenario"].pop("inject_interrupt")
        cases.append(no_stimulus)
        no_expected = _entry("no-expected")
        no_expected["expect_tracepoints"] = []
        no_expected["expect_absent"] = []
        cases.append(no_expected)
        for entry in cases:
            with self.subTest(entry=entry["id"]), self.assertRaises(ValueError):
                validate_batch(_batch(entry))

    def test_accepts_absence_only_with_final_state_oracle(self) -> None:
        entry = _entry("negative-only")
        entry["expect_tracepoints"] = []
        entry["expect_absent"] = ["reached"]
        validate_batch(_batch(entry))

        entry["expect_final"] = {}
        with self.assertRaisesRegex(ValueError, "expect_absent-only требует"):
            validate_batch(_batch(entry))

    def test_absent_only_requires_absence_and_matching_final_state(self) -> None:
        entry = _entry("negative-only")
        entry["expect_tracepoints"] = []
        entry["expect_absent"] = ["reached"]
        entry["expect_final"] = {"PC": "0x2345"}

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            image = root / "reference.bin"
            image.write_bytes(bytes(0x10000))
            observed = {"snapshot": {"values": {"PC": 0x2345}, "tracepoints": []}}
            with patch("run_reset_oq_batch.execute", return_value=observed):
                result = run_batch(_batch(entry), image, root / "project.uvproj", root / "UV4.exe", root / "work", None)
        self.assertEqual(result["passed"], 1)

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            image = root / "reference.bin"
            image.write_bytes(bytes(0x10000))
            observed = {
                "snapshot": {
                    "values": {"PC": 0x2345},
                    "tracepoints": [{"id": "reached", "values": {"PC": 0x1234}}],
                }
            }
            with patch("run_reset_oq_batch.execute", return_value=observed):
                result = run_batch(_batch(entry), image, root / "project.uvproj", root / "UV4.exe", root / "work", None)
        self.assertEqual(result["failed"], 1)

    def test_caps_batch_at_fifteen(self) -> None:
        with self.assertRaisesRegex(ValueError, "от 1 до 15"):
            validate_batch(_batch(*(_entry(f"s-{index}") for index in range(16))))

    def test_passes_only_when_tracepoint_and_final_state_match(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            image = root / "reference.bin"
            image.write_bytes(bytes(0x10000))
            observed = {
                "exit_code": 0,
                "log": "run.log",
                "cli_log": "run.cli.log",
                "snapshot": {
                    "values": {"PC": 0x2345},
                    "tracepoints": [{"id": "reached", "values": {"PC": 0x1234, "I_002A": 1}}],
                },
            }
            with patch("run_reset_oq_batch.execute", return_value=observed) as execute:
                result = run_batch(_batch(), image, root / "project.uvproj", root / "UV4.exe", root / "work", None)

        self.assertEqual(result["passed"], 1)
        self.assertEqual(result["oq_closures"], 0)
        execute.assert_called_once()
        self.assertEqual(execute.call_args.args[1]["start"], "reset")
        self.assertNotIn("start_pc", execute.call_args.args[1])

    def test_mismatch_is_reported_without_closing_oq(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            image = root / "reference.bin"
            image.write_bytes(bytes(0x10000))
            observed = {"snapshot": {"values": {}, "tracepoints": []}}
            with patch("run_reset_oq_batch.execute", return_value=observed):
                result = run_batch(_batch(), image, root / "project.uvproj", root / "UV4.exe", root / "work", None)

        self.assertEqual(result["failed"], 1)
        self.assertEqual(result["oq_closures"], 0)
        self.assertIn("tracepoint reached: не достигнут", result["results"][0]["failures"])


if __name__ == "__main__":
    unittest.main()
