"""Проверки полного и воспроизводимого Tier-manifest по CFG."""

import json
import tempfile
import unittest
from pathlib import Path

from tier_assignment_gen import build_assignment


class TierAssignmentTests(unittest.TestCase):
    def test_assigns_reset_and_vector_roots_and_keeps_other_functions_open(self) -> None:
        cfg = {
            "vector_roots": [
                {"slot": "0x0000", "name": "reset", "entry": "0x1000"},
                {"slot": "0x000B", "name": "timer-0", "entry": "0x1100"},
            ],
            "functions": [
                {"id": "MOD00_FN1000", "entry": "0x1000", "calls": [], "tail_calls": []},
                {"id": "MOD00_FN1100", "entry": "0x1100", "calls": [], "tail_calls": []},
                {"id": "MOD00_FN1200", "entry": "0x1200", "calls": [], "tail_calls": []},
            ],
        }
        cfg_bytes = json.dumps(cfg, separators=(",", ":")).encode("utf-8")

        with tempfile.TemporaryDirectory() as temporary:
            result = build_assignment(cfg, cfg_bytes, Path(temporary), {"memory_cells": []})

        by_id = {row["function_id"]: row["tier"] for row in result["assignments"]}
        self.assertEqual(by_id, {
            "MOD00_FN1000": "A-core",
            "MOD00_FN1100": "A-core",
            "MOD00_FN1200": "UNASSIGNED",
        })
        self.assertEqual(result["function_count"], 3)
        self.assertEqual(result["counts"]["A-core"], 2)
        self.assertEqual(result["counts"]["UNASSIGNED"], 1)

    def test_assigns_a_core_before_spec_closure(self) -> None:
        cfg = {
            "vector_roots": [],
            "functions": [
                {"id": "MOD00_FNAE94", "entry": "0xAE94", "calls": [], "tail_calls": []},
            ],
        }
        cfg_bytes = json.dumps(cfg, separators=(",", ":")).encode("utf-8")

        with tempfile.TemporaryDirectory() as temporary:
            result = build_assignment(cfg, cfg_bytes, Path(temporary), {"memory_cells": []})

        assignment = result["assignments"][0]
        self.assertEqual(assignment["tier"], "A-core")
        self.assertEqual(assignment["basis"], "Инициализатор reset-пути: заполнение XDATA перед рабочим циклом.")
        self.assertEqual(result["counts"]["A-core"], 1)

    def test_assigns_timer_call_descendants_before_timer_spec_exists(self) -> None:
        cfg = {
            "vector_roots": [],
            "functions": [
                {"id": "MOD00_FND8C9", "entry": "0xD8C9", "calls": [], "tail_calls": ["0xBFFA"]},
                {"id": "MOD00_FNBFFA", "entry": "0xBFFA", "calls": [], "tail_calls": []},
            ],
        }
        cfg_bytes = json.dumps(cfg, separators=(",", ":")).encode("utf-8")

        with tempfile.TemporaryDirectory() as temporary:
            result = build_assignment(cfg, cfg_bytes, Path(temporary), {"memory_cells": []})

        self.assertEqual([row["tier"] for row in result["assignments"]], ["A-core", "A-core"])

    def test_assigns_verified_pure_helpers_before_measurements(self) -> None:
        cfg = {
            "vector_roots": [],
            "functions": [
                {"id": "MOD00_FNAF37", "entry": "0xAF37", "calls": [], "tail_calls": []},
            ],
        }
        cfg_bytes = json.dumps(cfg, separators=(",", ":")).encode("utf-8")

        with tempfile.TemporaryDirectory() as temporary:
            result = build_assignment(cfg, cfg_bytes, Path(temporary), {"memory_cells": []})

        self.assertEqual(result["assignments"][0]["tier"], "A-helper")

    def test_does_not_classify_shared_ram_function_as_helper(self) -> None:
        cfg = {
            "vector_roots": [],
            "functions": [
                {"id": "MOD00_FNAF37", "entry": "0xAF37", "calls": [], "tail_calls": []},
            ],
        }
        cfg_bytes = json.dumps(cfg, separators=(",", ":")).encode("utf-8")
        ram_audit = {"memory_cells": [{
            "writer_function_ids": ["MOD00_FNAF37"],
            "reader_function_ids": [],
        }]}

        with tempfile.TemporaryDirectory() as temporary:
            with self.assertRaisesRegex(ValueError, "общие данные"):
                build_assignment(cfg, cfg_bytes, Path(temporary), ram_audit)

    def test_batch_first_pass_assigns_by_ram_sfr_and_call_graph(self) -> None:
        cfg = {
            "vector_roots": [{"slot": "0x0000", "name": "reset", "entry": "0x1000"}],
            "functions": [
                {"id": "MOD00_FN1000", "entry": "0x1000", "calls": ["0x1200", "0x1300", "0x1400", "0x1600"], "tail_calls": []},
                {"id": "MOD00_FN1200", "entry": "0x1200", "calls": [], "tail_calls": []},
                {"id": "MOD00_FN1300", "entry": "0x1300", "calls": [], "tail_calls": []},
                {"id": "MOD00_FN1400", "entry": "0x1400", "calls": [], "tail_calls": []},
                {"id": "MOD00_FN1500", "entry": "0x1500", "calls": [], "tail_calls": []},
                {"id": "MOD00_FN1600", "entry": "0x1600", "calls": [], "tail_calls": []},
            ],
        }
        cfg_bytes = json.dumps(cfg, separators=(",", ":")).encode("utf-8")
        ram_audit = {"memory_cells": [{
            "writer_function_ids": ["MOD00_FN1200"],
            "reader_function_ids": [],
        }]}
        sfr_map = {"sfr": [
            {"names": ["P1"], "writes": ["MOD00_FN1300"]},
            {"names": ["TMOD"], "writes": ["MOD00_FN1400"]},
            {"names": ["ACC"], "writes": ["MOD00_FN1200"]},
        ]}

        with tempfile.TemporaryDirectory() as temporary:
            result = build_assignment(
                cfg, cfg_bytes, Path(temporary), ram_audit, sfr_map,
                batch_first_pass=True,
            )

        by_id = {row["function_id"]: row for row in result["assignments"]}
        self.assertEqual(by_id["MOD00_FN1200"]["tier"], "A-core")
        self.assertEqual(by_id["MOD00_FN1300"]["first_pass_category"], "new-A-core")
        self.assertEqual(by_id["MOD00_FN1400"]["tier"], "B")
        self.assertEqual(by_id["MOD00_FN1500"]["tier"], "C")
        self.assertEqual(by_id["MOD00_FN1600"]["tier"], "A-helper")
        self.assertEqual(by_id["MOD00_FN1600"]["first_pass_category"], "new-A-helper")
        self.assertEqual(result["first_pass"]["unassigned_after_pass"], 0)


if __name__ == "__main__":
    unittest.main()
