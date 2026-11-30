"""Проверки защиты модульных журналов от потери измеренных векторов."""

import json
import tempfile
import unittest
from pathlib import Path

from vector_snapshots import check_spec_snapshots, preserve_before_overwrite


class VectorSnapshotTests(unittest.TestCase):
    @staticmethod
    def _vector(vector_id: str, *, seeded: bool = False) -> dict:
        writes = {"set_ram": [{"address": "0x22", "value": 1}]} if seeded else {}
        return {
            "id": vector_id,
            "function_id": "MOD00_FN0105",
            "oracle_status": "measured",
            "preconditions": {"start": "reset", "debugger_state_writes": writes},
            "stimulus": {},
        }

    @staticmethod
    def _write_vectors(path: Path, vectors: list[dict]) -> None:
        path.write_text(
            json.dumps({"vectors": vectors}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    def test_archive_preserves_exact_previous_bytes_and_skips_duplicate(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            current = Path(temporary) / "reset-and-startup" / "vectors.json"
            current.parent.mkdir()
            original = b'{"vectors": []}\r\n'
            current.write_bytes(original)

            snapshot = preserve_before_overwrite(current)
            self.assertIsNotNone(snapshot)
            self.assertRegex(snapshot.name, r"^vectors-\d{4}-\d{2}-\d{2}T\d{12}Z\.json$")
            self.assertEqual(snapshot.read_bytes(), original)
            self.assertEqual(preserve_before_overwrite(current), snapshot)
            self.assertEqual(len(list(current.parent.glob("vectors-*.json"))), 1)

    def test_guard_reports_natural_and_total_count_decrease_with_function_id(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            module = Path(temporary) / "reset-and-startup"
            module.mkdir()
            current = module / "vectors.json"
            self._write_vectors(
                current,
                [self._vector("NAT-1"), self._vector("NAT-2"), self._vector("SEED-1", seeded=True)],
            )
            snapshot = preserve_before_overwrite(current)
            self.assertIsNotNone(snapshot)
            self._write_vectors(current, [self._vector("NAT-1"), self._vector("SEED-1", seeded=True)])

            errors = check_spec_snapshots(Path(temporary))

            self.assertIn(
                "reset-and-startup/MOD00_FN0105: vector snapshot regression natural 2->1",
                errors,
            )
            self.assertIn(
                "reset-and-startup/MOD00_FN0105: vector snapshot regression measured total 3->2",
                errors,
            )

    def test_guard_allows_non_decreasing_counts(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            module = Path(temporary) / "reset-and-startup"
            module.mkdir()
            current = module / "vectors.json"
            self._write_vectors(current, [self._vector("NAT-1")])
            preserve_before_overwrite(current)
            self._write_vectors(current, [self._vector("NAT-1"), self._vector("NAT-2")])

            self.assertEqual(check_spec_snapshots(Path(temporary)), [])

    def test_guard_accepts_evidence_backed_retired_false_attribution(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            module = root / "diagnostics"
            module.mkdir()
            current = module / "vectors.json"
            ids = ("NEG-HEADER", "NEG-CHECKSUM", "NEG-ADDRESS")
            old = [self._vector(vector_id) for vector_id in ids]
            self._write_vectors(current, old)
            preserve_before_overwrite(current)
            corrected = [dict(vector) for vector in old]
            for vector in corrected:
                vector.pop("function_id")
            self._write_vectors(current, corrected)
            (root / "vector-attribution-corrections.json").write_text(
                json.dumps({
                    "schema": "openj7.vector-attribution-corrections/v1",
                    "corrections": [{
                        "module_id": "diagnostics",
                        "vector_id": vector_id,
                        "from_function_id": "MOD00_FN0105",
                        "to_function_id": None,
                        "reason": "The probe is a module-level negative control.",
                        "evidence": "The target function checkpoint was not reached.",
                    } for vector_id in ids],
                }),
                encoding="utf-8",
            )

            self.assertEqual(check_spec_snapshots(root), [])

    def test_guard_rejects_attribution_correction_that_drops_the_vector(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            module = root / "diagnostics"
            module.mkdir()
            current = module / "vectors.json"
            old = self._vector("NEG-HEADER")
            self._write_vectors(current, [old])
            preserve_before_overwrite(current)
            self._write_vectors(current, [])
            (root / "vector-attribution-corrections.json").write_text(
                json.dumps({
                    "schema": "openj7.vector-attribution-corrections/v1",
                    "corrections": [{
                        "module_id": "diagnostics",
                        "vector_id": "NEG-HEADER",
                        "from_function_id": "MOD00_FN0105",
                        "to_function_id": None,
                        "reason": "The probe is a module-level negative control.",
                        "evidence": "The target function checkpoint was not reached.",
                    }],
                }),
                encoding="utf-8",
            )

            errors = check_spec_snapshots(root)

            self.assertIn(
                "diagnostics/NEG-HEADER: attribution correction requires the "
                "measured vector to remain in the current journal",
                errors,
            )


if __name__ == "__main__":
    unittest.main()
