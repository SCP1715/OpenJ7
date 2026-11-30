"""Проверки сохранения измеренного natural/seeded membership по функциям."""

import json
import tempfile
import unittest
from pathlib import Path

from vector_profile_snapshot import generate


class VectorProfileSnapshotTests(unittest.TestCase):
    def test_snapshot_deduplicates_alias_and_reports_exact_id_delta(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            generated = root / "_generated"
            generated.mkdir()
            module = root / "reset-and-startup"
            module.mkdir()
            assignment = {
                "assignments": [
                    {"function_id": "MOD00_FN1234", "tier": "A-core"},
                    {"function_id": "MOD00_FN5678", "tier": "A-helper"},
                ]
            }
            (generated / "tier-assignment.json").write_text(
                json.dumps(assignment), encoding="utf-8"
            )
            vectors_path = module / "vectors.json"
            vectors_path.write_text(
                json.dumps(
                    {
                        "vectors": [
                            {
                                "id": "NATURAL-1",
                                "oracle_status": "measured",
                                "function_id": "MOD00_FN1234",
                                "preconditions": {"start": "reset"},
                                "stimulus": {},
                            },
                            {
                                "id": "SEEDED-1",
                                "oracle_status": "measured",
                                "function_id": "MOD00_FN1234",
                                "function_ids": ["MOD00_FN1234"],
                                "preconditions": {
                                    "start": "reset",
                                    "debugger_state_writes": {"IDATA": True},
                                },
                                "stimulus": {},
                            },
                        ]
                    }
                ),
                encoding="utf-8",
            )

            first = generate(root)
            self.assertEqual(first["functions"]["MOD00_FN1234"]["natural_count"], 1)
            self.assertEqual(first["functions"]["MOD00_FN1234"]["seeded_count"], 1)
            self.assertEqual(first["profile_id_delta"], {})

            vectors_path.write_text(
                json.dumps(
                    {
                        "vectors": [
                            {
                                "id": "NATURAL-2",
                                "oracle_status": "measured",
                                "function_id": "MOD00_FN1234",
                                "preconditions": {"start": "reset"},
                                "stimulus": {},
                            }
                        ]
                    }
                ),
                encoding="utf-8",
            )
            second = generate(root)
            previous = json.loads(
                (generated / "vector-profile-prev.json").read_text(encoding="utf-8")
            )

        delta = second["profile_id_delta"]["MOD00_FN1234"]
        self.assertEqual(delta["reset_started"]["added"], ["NATURAL-2"])
        self.assertEqual(delta["reset_started_seeded"]["removed"], ["SEEDED-1"])
        self.assertEqual(previous["functions"]["MOD00_FN1234"]["natural_ids"], ["NATURAL-1"])
        self.assertEqual(
            previous["functions"]["MOD00_FN1234"]["seeded_ids"], ["SEEDED-1"]
        )


if __name__ == "__main__":
    unittest.main()
