from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from stack_probe_gen import build_stack_probe


class StackProbeGeneratorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.disasm = self.root / "disasm.lst"
        self.audit = self.root / "stack-audit.json"
        self.base = self.root / "base.json"
        self._write_fixture()

    def tearDown(self) -> None:
        self.temp.cleanup()

    def _write_fixture(self) -> None:
        binary_sha = "A" * 64
        metadata = {
            "schema": "openj7-mcs51-disassembly/v1",
            "binary_sha256": binary_sha,
            "vector_slots": [{"address": 0, "name": "reset"}],
        }
        lines = [
            "# fixture disassembly",
            "# " + json.dumps(metadata, sort_keys=True),
            "address\tbytes\tmnemonic\toperands\tflow\ttargets\tdirect_access\tdecode_flags",
            '0000\t02 00 10\tLJMP\t0x0010\tjump\t[16]\t[]\t[]',
            '0010\tC0 D0\tPUSH\t0xD0\tnext\t[]\t[{"address":208,"mode":"R","kind":"byte"}]\t[]',
            '0012\t12 00 20\tLCALL\t0x0020\tcall\t[32]\t[]\t[]',
            '0015\t00\tNOP\t\tnext\t[]\t[]\t[]',
            '0020\t22\tRET\t\treturn\t[]\t[]\t[]',
            '0030\t75 81 C3\tMOV\t0x81,#0xC3\tnext\t[]\t[{"address":129,"mode":"W","kind":"byte"}]\t[]',
            '0033\t00\tNOP\t\tnext\t[]\t[]\t[]',
        ]
        self.disasm.write_text("\n".join(lines) + "\n", encoding="utf-8")
        audit = {
            "schema": "openj7-stack-audit/v2",
            "binary_sha256": binary_sha,
            "disasm_sha256": hashlib.sha256(self.disasm.read_bytes()).hexdigest().upper(),
            "stack_pointer_writes_are_literal_c3": True,
            "stack_pointer_write_sites": [
                {"pc": "0x0030", "operands": "0x81,#0xC3"}
            ],
            "roots": [
                {
                    "name": "reset",
                    "entry": "0x0010",
                    "peak_at": "0x0012",
                }
            ],
        }
        self.audit.write_text(json.dumps(audit), encoding="utf-8")
        self.base.write_text(
            json.dumps(
                {
                    "scenarios": [
                        {
                            "id": "BASE-01",
                            "run_cycles": 100,
                            "start": "reset",
                            "breakpoints": ["0x0015"],
                        }
                    ]
                }
            ),
            encoding="utf-8",
        )

    def test_covers_calls_pushes_vectors_and_sp_writes(self) -> None:
        scenario = build_stack_probe(
            self.disasm,
            self.audit,
            self.base,
            scenario_id="STACK-TEST-01",
            mode="all-growth",
        )

        points = {point["address"]: point for point in scenario["tracepoints"]}
        self.assertEqual(
            set(points), {"0x0000", "0x0010", "0x0012", "0x0020", "0x0033"}
        )
        self.assertEqual(points["0x0012"]["id"], "sp_0012")
        self.assertEqual(
            points["0x0012"]["snapshot"],
            {"sfr": ["SP", "PSW", "IEN0", "IEN1", "IEN2", "IEN3"]},
        )
        self.assertEqual(scenario["breakpoints"], [])
        self.assertEqual(scenario["id"], "STACK-TEST-01")
        self.assertEqual(scenario["stack_probe"]["push_sites"], 1)
        self.assertEqual(scenario["stack_probe"]["sp_write_sites"], 1)
        self.assertEqual(scenario["stack_probe"]["tracepoint_count"], 5)

    def test_candidate_mode_limits_points_to_analyzed_roots(self) -> None:
        scenario = build_stack_probe(self.disasm, self.audit, self.base)

        self.assertEqual(
            {point["address"] for point in scenario["tracepoints"]},
            {"0x0000", "0x0010", "0x0012", "0x0033"},
        )
        self.assertEqual(scenario["stack_probe"]["mode"], "candidate")
        self.assertEqual(scenario["stack_probe"]["push_sites"], 1)

    def test_rejects_mismatched_disassembly_hash(self) -> None:
        audit = json.loads(self.audit.read_text(encoding="utf-8"))
        audit["disasm_sha256"] = "0" * 64
        self.audit.write_text(json.dumps(audit), encoding="utf-8")

        with self.assertRaisesRegex(ValueError, "does not match"):
            build_stack_probe(self.disasm, self.audit, self.base)

    def test_rejects_unclassified_stack_pointer_write(self) -> None:
        audit = json.loads(self.audit.read_text(encoding="utf-8"))
        audit["stack_pointer_writes_are_literal_c3"] = False
        self.audit.write_text(json.dumps(audit), encoding="utf-8")

        with self.assertRaisesRegex(ValueError, "not fully classified"):
            build_stack_probe(self.disasm, self.audit, self.base)

    def test_rejects_existing_tracepoints(self) -> None:
        base = json.loads(self.base.read_text(encoding="utf-8"))
        base["scenarios"][0]["tracepoints"] = [{"id": "old", "address": "0x10"}]
        self.base.write_text(json.dumps(base), encoding="utf-8")

        with self.assertRaisesRegex(ValueError, "already has tracepoints"):
            build_stack_probe(self.disasm, self.audit, self.base)


if __name__ == "__main__":
    unittest.main()
