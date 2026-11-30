"""Проверки согласованности результатов branch-проб с ожидаемым PC."""

import unittest
import tempfile
import hashlib
import json
from pathlib import Path
from unittest.mock import patch

from emu import to_hex
from vecgen import (
    branch_pc_check,
    checkpoint_pc_check,
    compact_tracepoint_module,
    expected_snapshot_check,
    generate,
    merge_measured_vectors,
)


class BranchVectorValidationTests(unittest.TestCase):
    def test_stack_growth_tracepoint_observations_are_preserved(self) -> None:
        scenario = {
            "id": "stack-growth-scan",
            "start": "reset",
            "run_cycles": 100,
            "tracepoints": [{"id": "sp_0010", "address": "0x0010"}],
            "stack_probe": {"mode": "all-growth", "tracepoint_count": 1},
        }
        run = {
            "exit_code": 0,
            "ini": "stack.ini",
            "log": "stack.log",
            "snapshot": {
                "values": {"PC": 0xFF002130, "SP": 0xC7},
                "snapshot_complete": True,
                "tracepoints": [
                    {"id": "sp_0010", "values": {"PC": 0xFF000010, "STATES": 42, "SP": 0xC7}}
                ],
            },
        }

        with tempfile.TemporaryDirectory() as temporary:
            image = Path(temporary) / "reference.bin"
            image.write_bytes(bytes(0x10000))
            with patch("vecgen.execute", return_value=run):
                result = generate(
                    [scenario], image, Path("simulator.uvproj"), Path("UV4.exe"),
                    Path(temporary), Path("REG509.H"), True,
                )

        vector = result["vectors"][0]
        self.assertEqual(vector["tracepoint_observations"], run["snapshot"]["tracepoints"])
        self.assertEqual(vector["preconditions"]["stack_probe"], scenario["stack_probe"])
        self.assertNotIn("tracepoints", vector["snapshot_after"])

    def test_large_tracepoint_output_is_summarized_and_hash_linked(self) -> None:
        scenario = {
            "id": "large-stack-growth-scan",
            "start": "reset",
            "run_cycles": 100,
            "tracepoints": [{"id": "sp_0010", "address": "0x0010"}],
        }
        run = {
            "exit_code": 0,
            "ini": "stack.ini",
            "log": "stack.log",
            "snapshot": {
                "values": {"PC": 0xFF002130},
                "snapshot_complete": True,
                "tracepoints": [
                    {"id": "sp_0010", "values": {"PC": 0xFF000010, "STATES": 42, "SP": 0xC7}},
                    {"id": "sp_0010", "values": {"PC": 0xFF000010, "STATES": 43, "SP": 0xD1}},
                    {"id": "sp_0020", "values": {"PC": 0xFF000020, "STATES": 44, "SP": 0xC5}},
                ],
            },
        }

        with tempfile.TemporaryDirectory() as temporary:
            image = Path(temporary) / "reference.bin"
            image.write_bytes(bytes(0x10000))
            with patch("vecgen.TRACEPOINT_INLINE_LIMIT", 2), patch(
                "vecgen.execute", return_value=run
            ):
                result = generate(
                    [scenario], image, Path("simulator.uvproj"), Path("UV4.exe"),
                    Path(temporary), Path("REG509.H"), True,
                )

        summary = result["vectors"][0]["tracepoint_observation_summary"]
        self.assertEqual(summary["count"], 3)
        self.assertEqual(summary["unique_tracepoint_ids"], 2)
        self.assertEqual(summary["numeric_extrema"]["SP"]["maximum"]["value"], 0xD1)
        self.assertEqual(summary["numeric_extrema"]["SP"]["maximum"]["tracepoint_id"], "sp_0010")
        self.assertNotIn("tracepoint_observations", result["vectors"][0])

    def test_compactor_keeps_large_evidence_in_hash_linked_summary(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            log = root / "trace.log"
            log.write_bytes(b"complete simulator trace")
            log_hash = hashlib.sha256(log.read_bytes()).hexdigest().upper()
            values = [
                {"id": "sp_0010", "values": {"PC": 0xFF000010, "STATES": 42, "SP": 0xC7}},
                {"id": "sp_0010", "values": {"PC": 0xFF000010, "STATES": 43, "SP": 0xD1}},
                {"id": "sp_0020", "values": {"PC": 0xFF000020, "STATES": 44, "SP": 0xC5}},
            ]
            module_path = root / "vectors.json"
            module_path.write_text(
                json.dumps({
                    "vectors": [{
                        "id": "large-stack-growth-scan",
                        "snapshot_after": {"values": {"PC": 0xFF002130}, "tracepoints": values},
                        "tracepoint_observations": values,
                        "trace": {"log": str(log), "log_sha256": log_hash},
                    }, {
                        "id": "inline-only-stack-growth-scan",
                        "snapshot_after": {"values": {"PC": 0xFF002130}},
                        "tracepoint_observations": values,
                        "trace": {"log": str(log), "log_sha256": log_hash},
                    }]
                }),
                encoding="utf-8",
            )
            with patch("vecgen.TRACEPOINT_INLINE_LIMIT", 2):
                self.assertEqual(compact_tracepoint_module(module_path), 2)
            rows = json.loads(module_path.read_text(encoding="utf-8"))["vectors"]
            row = rows[0]

        self.assertNotIn("tracepoints", row["snapshot_after"])
        self.assertNotIn("tracepoint_observations", row)
        self.assertEqual(row["tracepoint_observation_summary"]["count"], 3)
        self.assertEqual(
            row["tracepoint_observation_summary"]["raw_log"]["sha256"],
            log_hash,
        )
        self.assertEqual(rows[1]["tracepoint_observation_summary"]["count"], 3)

    def test_scenario_links_multiple_spec_items_to_generated_vector(self) -> None:
        scenario = {
            "id": "shared-contract-vector",
            "spec_item": "SPEC-PRIMARY",
            "spec_items": ["SPEC-SECONDARY-A", "SPEC-SECONDARY-B"],
        }
        run = {
            "exit_code": 0,
            "ini": "probe.ini",
            "log": "probe.log",
            "snapshot": {"values": {"PC": 0xFF000100}, "snapshot_complete": True},
        }

        with tempfile.TemporaryDirectory() as temporary:
            image = Path(temporary) / "reference.bin"
            image.write_bytes(bytes(0x10000))
            with patch("vecgen.execute", return_value=run):
                result = generate(
                    [scenario], image, Path("simulator.uvproj"), Path("UV4.exe"),
                    Path(temporary), Path("REG509.H"), True,
                )

        vector = result["vectors"][0]
        self.assertEqual(vector["spec_item"], "SPEC-PRIMARY")
        self.assertEqual(vector["spec_items"], ["SPEC-SECONDARY-A", "SPEC-SECONDARY-B"])

    def test_taken_self_loop_requires_post_step_pc_to_match_target(self) -> None:
        scenario = {
            "stimulus": {
                "selected_outcome": "taken",
                "branch_successor": "0x0852",
                "fallthrough_successor": "0x0855",
            }
        }

        result = branch_pc_check(scenario, {"values": {"PC": 0xFF000852}})

        self.assertEqual(result, {
            "expected_pc": "0x0852",
            "observed_pc": "0x0852",
            "matches": True,
        })
        self.assertFalse(branch_pc_check(scenario, {"values": {"PC": 0xFF000855}})["matches"])

    def test_non_branch_vector_has_no_branch_pc_oracle(self) -> None:
        self.assertIsNone(branch_pc_check({}, {"values": {"PC": 0xFF000100}}))

    def test_natural_reset_run_is_not_labeled_debugger_seeded(self) -> None:
        scenario = {"id": "natural-reset", "start": "reset", "run_cycles": 17}
        run = {
            "exit_code": 0,
            "ini": "natural.ini",
            "log": "natural.log",
            "snapshot": {
                "values": {"PC": 0xFF002130, "I_0049": 215},
                "snapshot_complete": True,
            },
        }

        with tempfile.TemporaryDirectory() as temporary:
            image = Path(temporary) / "reference.bin"
            image.write_bytes(bytes(0x10000))
            with patch("vecgen.execute", return_value=run) as execute_mock:
                result = generate(
                    [scenario], image, Path("simulator.uvproj"), Path("UV4.exe"),
                    Path(temporary), Path("REG509.H"), True, timeout=300,
                )
        execute_mock.assert_called_once_with(
            image, scenario, Path("simulator.uvproj"), Path("UV4.exe"),
            Path(temporary), Path("REG509.H"), 300,
        )

        vector = result["vectors"][0]
        self.assertEqual(vector["oracle_status"], "measured")
        self.assertEqual(vector["preconditions"]["run_cycles"], 17)
        self.assertEqual(vector["observations"][0]["checkpoint"], "reset-started checkpoint")
        self.assertIn("Reset-started", vector["coverage"][0])
        self.assertTrue(all("Debugger-seeded" not in item for item in vector["coverage"]))

    def test_analog_input_stimulus_is_recorded_without_marking_ram_seed(self) -> None:
        scenario = {
            "id": "reset-with-ain-input",
            "start": "reset",
            "set_vtreg": [{"name": "AIN0", "value": 1.2}],
            "breakpoints": ["0x2130"],
        }
        run = {
            "exit_code": 0,
            "ini": "ain.ini",
            "log": "ain.log",
            "snapshot": {"values": {"PC": 0xFF002130}, "snapshot_complete": True},
        }

        with tempfile.TemporaryDirectory() as temporary:
            image = Path(temporary) / "reference.bin"
            image.write_bytes(bytes(0x10000))
            with patch("vecgen.execute", return_value=run):
                result = generate(
                    [scenario], image, Path("simulator.uvproj"), Path("UV4.exe"),
                    Path(temporary), Path("REG509.H"), True,
                )

        vector = result["vectors"][0]
        self.assertEqual(
            vector["preconditions"]["simulator_analog_inputs"],
            [{"name": "AIN0", "value": 1.2}],
        )
        self.assertEqual(vector["observations"][0]["checkpoint"], "reset-started checkpoint")
        self.assertEqual(vector["oracle_status"], "measured")
        self.assertIn("AIN0=1.2 V", vector["coverage"][0])
        self.assertNotIn("default-input", " ".join(vector["coverage"]))
        self.assertIn("simulator stimuli", vector["limitations"][0])

    def test_checkpoint_injection_is_recorded_as_seeded_not_natural(self) -> None:
        scenario = {
            "id": "marker-match-checkpoint-injection",
            "start": "reset",
            "checkpoint_sequence": [
                {
                    "id": "before-marker-read",
                    "breakpoint": "0x1951",
                    "actions_after_snapshot": {
                        "set_ram": [{"space": "X", "address": "0xF8C2", "bytes": [0x55]}],
                    },
                },
                {"id": "after-marker-read", "breakpoint": "0x1957"},
            ],
        }
        run = {
            "exit_code": 0,
            "ini": "seeded.ini",
            "log": "seeded.log",
            "snapshot": {
                "values": {"PC": 0xFF001957, "X_F8C2": 0x55},
                "snapshot_complete": True,
                "checkpoints": [
                    {"id": "before-marker-read", "values": {"PC": 0xFF001951, "X_F8C2": 0}},
                    {"id": "after-marker-read", "values": {"PC": 0xFF001957, "X_F8C2": 0x55}},
                ],
            },
        }

        with tempfile.TemporaryDirectory() as temporary:
            image = Path(temporary) / "reference.bin"
            image.write_bytes(bytes(0x10000))
            with patch("vecgen.execute", return_value=run):
                result = generate(
                    [scenario], image, Path("simulator.uvproj"), Path("UV4.exe"),
                    Path(temporary), Path("REG509.H"), True,
                )

        vector = result["vectors"][0]
        injections = vector["preconditions"]["debugger_state_writes"]["checkpoint_actions"]
        self.assertEqual(injections[0]["checkpoint"], "before-marker-read")
        self.assertEqual(injections[0]["actions"]["set_ram"][0]["bytes"], [0x55])
        self.assertEqual(vector["oracle_status"], "measured")
        self.assertTrue(vector["checkpoint_validation"]["matches"])
        self.assertIn("debugger actions were injected", vector["coverage"][0])
        self.assertIn("does not prove natural marker retention", vector["coverage"][1])
        self.assertIn("Checkpoint state was debugger-injected", vector["limitations"][0])

    def test_commanded_reset_is_recorded_as_control_not_state_seed(self) -> None:
        scenario = {
            "id": "marker-retention-across-reset",
            "start": "reset",
            "checkpoint_sequence": [
                {
                    "id": "marker-published",
                    "breakpoint": "0x2105",
                    "actions_after_snapshot": {"reset": True},
                },
                {"id": "after-reset", "breakpoint": "0x1957"},
            ],
        }
        run = {
            "exit_code": 0,
            "ini": "warm-reset.ini",
            "log": "warm-reset.log",
            "snapshot": {
                "values": {"PC": 0xFF001957, "X_F8C2": 0x55},
                "snapshot_complete": True,
                "checkpoints": [
                    {"id": "marker-published", "values": {"PC": 0xFF002105, "X_F8C2": 0x55}},
                    {"id": "after-reset", "values": {"PC": 0xFF001957, "X_F8C2": 0x55}},
                ],
            },
        }

        with tempfile.TemporaryDirectory() as temporary:
            image = Path(temporary) / "reference.bin"
            image.write_bytes(bytes(0x10000))
            with patch("vecgen.execute", return_value=run):
                result = generate(
                    [scenario], image, Path("simulator.uvproj"), Path("UV4.exe"),
                    Path(temporary), Path("REG509.H"), True,
                )

        vector = result["vectors"][0]
        self.assertEqual(vector["preconditions"]["debugger_state_writes"]["checkpoint_actions"], [])
        self.assertEqual(
            vector["preconditions"]["checkpoint_control_actions"],
            [{"checkpoint": "marker-published", "actions": {"reset": True}}],
        )
        self.assertIn("commanded reset(s)", vector["coverage"][0])
        self.assertNotIn("debugger-seeded", " ".join(vector["coverage"]))
        self.assertIn("not evidence of a particular physical reset cause", vector["limitations"][0])

    def test_checkpoint_sequence_requires_each_expected_stop(self) -> None:
        scenario = {
            "checkpoint_sequence": [
                {"id": "timer-entry", "breakpoint": "0x061D", "repeat": 2},
                {"id": "release", "breakpoint": "0x064F"},
            ]
        }
        snapshot = {
            "checkpoints": [
                {"id": "timer-entry-01", "values": {"PC": 0xFF00061D}},
                {"id": "timer-entry-02", "values": {"PC": 0xFF00061D}},
                {"id": "release", "values": {"PC": 0xFF00064F}},
            ]
        }

        result = checkpoint_pc_check(scenario, snapshot)

        self.assertTrue(result["matches"])
        self.assertEqual(result["expected_count"], 3)
        self.assertFalse(checkpoint_pc_check(scenario, {"checkpoints": snapshot["checkpoints"][:2]})["matches"])
        wrong = dict(snapshot)
        wrong["checkpoints"] = [dict(item) for item in snapshot["checkpoints"]]
        wrong["checkpoints"][1]["values"] = {"PC": 0xFF00064F}
        self.assertFalse(checkpoint_pc_check(scenario, wrong)["matches"])

    def test_expected_snapshot_checks_indirect_ram_range_and_sfr(self) -> None:
        scenario = {
            "stimulus": {
                "expected_snapshot": {
                    "I:0xC0..0xC2": ["0xFF", "0x00", "0x80"],
                    "PSW": "0x00",
                }
            }
        }

        result = expected_snapshot_check(scenario, {
            "values": {"I_00C0": 255, "I_00C1": 0, "I_00C2": 128, "PSW": 0}
        })

        self.assertTrue(result["matches"])
        self.assertEqual(result["checks"]["I:0xC0..0xC2"]["observed"], [255, 0, 128])

    def test_expected_snapshot_mismatch_is_reported(self) -> None:
        scenario = {"stimulus": {"expected_snapshot": {"I:0xC0": "0xFF"}}}

        result = expected_snapshot_check(scenario, {"values": {"I_00C0": 0xFE}})

        self.assertFalse(result["matches"])

    def test_expected_values_are_checked_at_each_repeated_checkpoint(self) -> None:
        scenario = {
            "checkpoint_sequence": [{
                "id": "entry",
                "breakpoint": "0x061D",
                "repeat": 2,
                "expected_snapshots": [
                    {"I:0x46": "0x14"},
                    {"I:0x46": "0x13"},
                ],
            }]
        }
        snapshot = {"checkpoints": [
            {"id": "entry-01", "values": {"I_0046": 0x14}},
            {"id": "entry-02", "values": {"I_0046": 0x13}},
        ]}

        result = expected_snapshot_check(scenario, snapshot)

        self.assertTrue(result["matches"])
        snapshot["checkpoints"][1]["values"]["I_0046"] = 0x12
        self.assertFalse(expected_snapshot_check(scenario, snapshot)["matches"])

    def test_mismatched_snapshot_cannot_be_marked_measured(self) -> None:
        scenario = {
            "id": "branch-mismatch",
            "branch": "BB_0001->0x0001",
            "stimulus": {
                "selected_outcome": "taken",
                "branch_successor": "0x0001",
                "fallthrough_successor": "0x0003",
            },
        }
        run = {
            "exit_code": 0,
            "ini": "probe.ini",
            "log": "probe.log",
            "snapshot": {"values": {"PC": 0xFF000003}, "snapshot_complete": True},
        }

        with tempfile.TemporaryDirectory() as temporary:
            image = Path(temporary) / "reference.bin"
            image.write_bytes(bytes(0x10000))
            with patch("vecgen.execute", return_value=run):
                result = generate(
                    [scenario], image, Path("simulator.uvproj"), Path("UV4.exe"),
                    Path(temporary), Path("REG509.H"), True,
                )

        self.assertEqual(result["status"], "incomplete")
        self.assertEqual(result["vectors"][0]["oracle_status"], "branch-mismatch")
        self.assertFalse(result["vectors"][0]["branch_validation"]["matches"])

    def test_expected_state_mismatch_cannot_be_merged_as_measured(self) -> None:
        scenario = {
            "id": "state-mismatch",
            "stimulus": {"expected_snapshot": {"I:0xC0": "0xFF"}},
        }
        run = {
            "exit_code": 0,
            "ini": "probe.ini",
            "log": "probe.log",
            "snapshot": {"values": {"PC": 0xFF000100, "I_00C0": 0xFE}, "snapshot_complete": True},
        }

        with tempfile.TemporaryDirectory() as temporary:
            image = Path(temporary) / "reference.bin"
            image.write_bytes(bytes(0x10000))
            with patch("vecgen.execute", return_value=run):
                result = generate(
                    [scenario], image, Path("simulator.uvproj"), Path("UV4.exe"),
                    Path(temporary), Path("REG509.H"), True,
                )

        self.assertEqual(result["status"], "incomplete")
        self.assertEqual(result["vectors"][0]["oracle_status"], "snapshot-mismatch")

    def test_partial_batch_merges_measured_rows_only(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            image = directory / "reference.bin"
            image.write_bytes(bytes(0x10000))
            image_hash = hashlib.sha256(image.read_bytes()).hexdigest().upper()
            module_path = directory / "vectors.json"
            module_path.write_text(json.dumps({
                "reference_image": {"bin_sha256": image_hash},
                "vectors": [],
            }), encoding="utf-8")

            merged = merge_measured_vectors({
                "status": "incomplete",
                "vectors": [
                    {"id": "branch-ok", "oracle_status": "measured"},
                    {"id": "branch-mismatch", "oracle_status": "branch-mismatch"},
                ],
            }, module_path, image)

            self.assertEqual(merged, 1)
            self.assertEqual(
                json.loads(module_path.read_text(encoding="utf-8"))["vectors"],
                [{"id": "branch-ok", "oracle_status": "measured"}],
            )

    def test_hex_reference_is_canonicalized_after_bytewise_bin_verification(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            image = directory / "reference.bin"
            image.write_bytes(bytes(range(256)) * 256)
            hex_path = directory / "reference.hex"
            hex_text = to_hex(image.read_bytes())
            hex_path.write_text(hex_text, encoding="ascii")
            hex_hash = hashlib.sha256(hex_path.read_bytes()).hexdigest().upper()
            bin_hash = hashlib.sha256(image.read_bytes()).hexdigest().upper()
            module_path = directory / "vectors.json"
            module_path.write_text(json.dumps({
                "reference_image": {"path": str(hex_path), "sha256": hex_hash},
                "vectors": [],
            }), encoding="utf-8")

            merged = merge_measured_vectors({
                "status": "measured",
                "vectors": [{"id": "verified-hex-image", "oracle_status": "measured"}],
            }, module_path, image)

            result = json.loads(module_path.read_text(encoding="utf-8"))
            self.assertEqual(merged, 1)
            self.assertEqual(result["reference_image"]["sha256"], hex_hash)
            self.assertEqual(result["reference_image"]["bin_sha256"], bin_hash)
            self.assertEqual(result["reference_image"]["encoding"], "Intel HEX")

    def test_hex_reference_with_different_payload_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            image = directory / "reference.bin"
            image.write_bytes(bytes(0x10000))
            hex_path = directory / "reference.hex"
            hex_text = to_hex(image.read_bytes())
            hex_path.write_text(hex_text, encoding="ascii")
            image.write_bytes(b"\x01" + bytes(0xFFFF))
            module_path = directory / "vectors.json"
            module_path.write_text(json.dumps({
                "reference_image": {
                    "path": str(hex_path),
                    "sha256": hashlib.sha256(hex_path.read_bytes()).hexdigest().upper(),
                },
                "vectors": [],
            }), encoding="utf-8")

            with self.assertRaisesRegex(ValueError, "byte-for-byte"):
                merge_measured_vectors({
                    "status": "measured",
                    "vectors": [{"id": "wrong-image", "oracle_status": "measured"}],
                }, module_path, image)

    def test_identical_nonbranch_vector_links_without_branch_validation(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            image = directory / "reference.bin"
            image.write_bytes(bytes(0x10000))
            image_hash = hashlib.sha256(image.read_bytes()).hexdigest().upper()
            module_path = directory / "vectors.json"
            evidence = {
                "function_id": "F1",
                "branch": None,
                "stimulus": {"profile": "reset-started path"},
                "preconditions": {"start": "reset"},
                "observations": [{"values": {"PC": "0x0102"}}],
                "snapshot_after": {"values": {"PC": "0x0102"}},
                "reference_image": {"sha256": image_hash},
            }
            existing = {"id": "same-edge", "oracle_status": "measured", "spec_item": "SPEC-A", **evidence}
            incoming = {"id": "same-edge", "oracle_status": "measured", "spec_item": "SPEC-B", **evidence}
            module_path.write_text(json.dumps({
                "reference_image": {"bin_sha256": image_hash},
                "vectors": [existing],
            }), encoding="utf-8")

            merged = merge_measured_vectors({
                "status": "measured", "vectors": [incoming],
            }, module_path, image)

            rows = json.loads(module_path.read_text(encoding="utf-8"))["vectors"]
            self.assertEqual(merged, 0)
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["spec_items"], ["SPEC-B"])

    def test_conflicting_duplicate_measured_vector_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            image = directory / "reference.bin"
            image.write_bytes(bytes(0x10000))
            image_hash = hashlib.sha256(image.read_bytes()).hexdigest().upper()
            module_path = directory / "vectors.json"
            evidence = {
                "function_id": "F1",
                "branch": "BB_0100->0x0102",
                "stimulus": {"instruction_pc": "0x0100"},
                "preconditions": {"start_pc": "0x0100"},
                "branch_validation": {"matches": True, "observed_pc": "0x0102"},
                "observations": [{"values": {"PC": "0x0102"}}],
                "snapshot_after": {"values": {"PC": "0x0102"}},
                "reference_image": {"sha256": image_hash},
            }
            existing = {"id": "same-edge", "oracle_status": "measured", "spec_item": "SPEC-A", **evidence}
            incoming = {"id": "same-edge", "oracle_status": "measured", "spec_item": "SPEC-B", **evidence}
            incoming["branch_validation"] = {"matches": False, "observed_pc": "0x0103"}
            module_path.write_text(json.dumps({
                "reference_image": {"bin_sha256": image_hash},
                "vectors": [existing],
            }), encoding="utf-8")

            with self.assertRaisesRegex(ValueError, "конфликт измерений"):
                merge_measured_vectors({
                    "status": "measured", "vectors": [incoming],
                }, module_path, image)


if __name__ == "__main__":
    unittest.main()
