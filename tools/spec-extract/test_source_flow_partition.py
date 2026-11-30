"""Проверяет полное и однозначное разбиение branch crosswalk."""

import unittest

from source_flow_partition import partition_crosswalk


def record(pc: str, source_matches: list[dict], statement: str, previous: str = "") -> dict:
    return {
        "pc": pc,
        "branch_targets": ["0x0001"],
        "fallthrough_targets": ["0x0002"],
        "byte_match": True,
        "source_file_matches": source_matches,
        "source_statement": statement,
        "previous_instruction": {"source_statement": previous},
    }


class SourceFlowPartitionTests(unittest.TestCase):
    def test_partitions_main_capture_hip_and_reset_regions(self) -> None:
        crosswalk = {
            "schema": "openj7-source-branch-crosswalk/v1",
            "function_id": "MOD00_FNDF24",
            "branch_site_count": 4,
            "records": [
                record("0x18E8", [{"file": "j7es.asm", "line": 4548}], "jnb ACC.6, x"),
                record(
                    "0x217C", [], "jnz ??0004", "xrl A,#CAPTURE_LAUNCH_CUTOFF_MODE"
                ),
                record(
                    "0x1C16", [{"file": "j7es_hip9011_m.asm", "line": 82}], "jb ADCON0.4, x"
                ),
                record("0xDF35", [{"file": "j7es.asm", "line": 19939}], "cjne A,#55h, x"),
            ],
        }

        result = partition_crosswalk(crosswalk)

        self.assertEqual(result["assigned_count"], 4)
        self.assertEqual(
            {row["region_id"] for row in result["records"]},
            {"startup-init", "ram-capture-launch_cutoff", "hip9011-adc-poll", "reset-memory-device"},
        )

    def test_rejects_ambiguous_candidates_across_regions(self) -> None:
        crosswalk = {
            "schema": "openj7-source-branch-crosswalk/v1",
            "function_id": "MOD00_FNDF24",
            "branch_site_count": 1,
            "records": [
                record(
                    "0x2000",
                    [
                        {"file": "j7es.asm", "line": 4550},
                        {"file": "j7es.asm", "line": 5800},
                    ],
                    "jz x",
                )
            ],
        }

        with self.assertRaisesRegex(ValueError, "cross region boundary"):
            partition_crosswalk(crosswalk)

    def test_rejects_duplicate_program_counters(self) -> None:
        row = record("0x18E8", [{"file": "j7es.asm", "line": 4548}], "jnb ACC.6, x")
        crosswalk = {
            "schema": "openj7-source-branch-crosswalk/v1",
            "function_id": "MOD00_FNDF24",
            "branch_site_count": 2,
            "records": [row, row.copy()],
        }

        with self.assertRaisesRegex(ValueError, "duplicate branch PC"):
            partition_crosswalk(crosswalk)

    def test_carries_source_and_reference_image_provenance(self) -> None:
        crosswalk = {
            "schema": "openj7-source-branch-crosswalk/v1",
            "function_id": "MOD00_FNDF24",
            "branch_site_count": 1,
            "records": [
                record("0x18E8", [{"file": "j7es.asm", "line": 4548}], "jnb ACC.6, x")
            ],
        }
        source_audit = {
            "schema": "openj7-source-image-audit/v1",
            "reference_bin_sha256": "bin-hash",
            "input_hashes": {"source_sha256": "source-hash"},
        }

        result = partition_crosswalk(crosswalk, source_audit, "crosswalk-hash")

        self.assertEqual(result["source_sha256"], "source-hash")
        self.assertEqual(result["reference_bin_sha256"], "bin-hash")
        self.assertEqual(result["crosswalk_sha256"], "crosswalk-hash")

    def test_partitions_non_branch_instructions_without_expanding_branch_scope(self) -> None:
        crosswalk = {
            "schema": "openj7-source-branch-crosswalk/v1",
            "function_id": "MOD00_FNDF24",
            "branch_site_count": 1,
            "records": [
                record("0x33AF", [{"file": "j7es.asm", "line": 8938}], "jc code_47A0")
            ],
            "instruction_source_records": [
                {
                    "pc": "0x33AD",
                    "source_file_matches": [{"file": "j7es.asm", "line": 8937}],
                },
                {
                    "pc": "0x33AF",
                    "source_file_matches": [{"file": "j7es.asm", "line": 8938}],
                },
            ],
        }

        result = partition_crosswalk(crosswalk)

        region = next(row for row in result["regions"] if row["id"] == "injection-phase-idle")
        self.assertEqual(region["pcs"], ["0x33AF"])
        self.assertEqual(region["instruction_pcs"], ["0x33AD", "0x33AF"])
        self.assertEqual(result["assigned_instruction_count"], 2)
        self.assertEqual(result["unassigned_instruction_pcs"], [])

    def test_infers_only_unmatched_instruction_between_same_region_anchors(self) -> None:
        crosswalk = {
            "schema": "openj7-source-branch-crosswalk/v1",
            "function_id": "MOD00_FNDF24",
            "branch_site_count": 2,
            "records": [
                record("0x336B", [{"file": "j7es.asm", "line": 8926}], "jnz x"),
                record("0x33AF", [{"file": "j7es.asm", "line": 8938}], "jc x"),
            ],
            "instruction_source_records": [
                {
                    "pc": "0x336B",
                    "source_file_matches": [{"file": "j7es.asm", "line": 8926}],
                    "source_file_match_status": "UNIQUE",
                },
                {
                    "pc": "0x33AD",
                    "source_file_matches": [],
                    "source_file_match_status": "NOT_FOUND",
                },
                {
                    "pc": "0x33AF",
                    "source_file_matches": [{"file": "j7es.asm", "line": 8938}],
                    "source_file_match_status": "UNIQUE",
                },
                {
                    "pc": "0x33A0",
                    "source_file_matches": [
                        {"file": "j7es.asm", "line": 5701},
                        {"file": "j7es.asm", "line": 5717},
                    ],
                    "source_file_match_status": "AMBIGUOUS",
                },
            ],
        }

        result = partition_crosswalk(crosswalk)

        region = next(row for row in result["regions"] if row["id"] == "injection-phase-idle")
        self.assertEqual(region["exact_instruction_pcs"], ["0x336B", "0x33AF"])
        self.assertEqual(region["inferred_instruction_pcs"], ["0x33AD"])
        self.assertEqual(result["unassigned_instruction_pcs"], ["0x33A0"])
        self.assertEqual(result["ambiguous_instruction_pcs"], ["0x33A0"])


if __name__ == "__main__":
    unittest.main()
