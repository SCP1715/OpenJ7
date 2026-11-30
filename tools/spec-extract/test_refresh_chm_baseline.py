from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).with_name("refresh_chm_baseline.py")


def write_spec(path: Path, algorithm: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "### `SPEC-test-001` — fixture\n"
        "<!-- SEMANTIC:algorithm:BEGIN -->\n"
        f"{algorithm}\n"
        "<!-- SEMANTIC:algorithm:END -->\n",
        encoding="utf-8",
    )


class RefreshChmBaselineTests(unittest.TestCase):
    def test_linear_disposition_counts_as_effective_chm_ready(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            spec_root = root / "spec"
            baseline_path = root / "baseline.json"
            write_spec(
                spec_root / "test" / "SPEC.md",
                "1. Store the value. Побочные эффекты: RAM updated.",
            )
            baseline_path.write_text(json.dumps({
                "cohort_item_ids": ["SPEC-test-001"],
                "linear_dispositions": [{
                    "item_id": "SPEC-test-001",
                    "linear": True,
                    "basis": "No CFG conditional branch.",
                }],
            }), encoding="utf-8")

            result = subprocess.run(
                [
                    sys.executable, str(SCRIPT),
                    "--spec-root", str(spec_root),
                    "--baseline", str(baseline_path),
                    "--apply",
                ],
                check=False,
                capture_output=True,
                text=True,
                encoding="utf-8",
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("CHM-ready 1/1 (100.00%); structural=0, linear=1", result.stdout)
            saved = json.loads(baseline_path.read_text(encoding="utf-8"))
            self.assertEqual(saved["observed_ready_count"], 0)
            self.assertEqual(saved["accepted_linear_count"], 1)
            self.assertEqual(saved["effective_chm_ready_count"], 1)

    def test_linear_disposition_rejects_a_named_branch(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            spec_root = root / "spec"
            baseline_path = root / "baseline.json"
            write_spec(
                spec_root / "test" / "SPEC.md",
                "1. BR-001: evaluate a condition. Побочные эффекты: none.",
            )
            baseline_path.write_text(json.dumps({
                "cohort_item_ids": ["SPEC-test-001"],
                "linear_dispositions": [{
                    "item_id": "SPEC-test-001",
                    "linear": True,
                    "basis": "No CFG conditional branch.",
                }],
            }), encoding="utf-8")

            result = subprocess.run(
                [
                    sys.executable, str(SCRIPT),
                    "--spec-root", str(spec_root),
                    "--baseline", str(baseline_path),
                ],
                check=False,
                capture_output=True,
                text=True,
                encoding="utf-8",
            )

            self.assertEqual(result.returncode, 2)
            self.assertIn("linear=true requires numbered steps and no named branches", result.stderr)


if __name__ == "__main__":
    unittest.main()
