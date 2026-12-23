"""Проверки индексов карт в A2L после вставки записей .j7."""

from __future__ import annotations

import sys
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from gen_rc5_a2l import map_source_record_indices  # noqa: E402


class Rc5A2lRecordIndexTests(unittest.TestCase):
    def test_maps_source_records_across_separate_insertions(self):
        source = [{"index": 100 + index} for index in range(8)]
        groups = [
            {"source_record_index": 2, "target_record_index": 2,
             "record_count": 1},
            {"source_record_index": 5, "target_record_index": 6,
             "record_count": 3},
        ]
        bindings = [{"record_index": index} for index in range(4)]

        result = map_source_record_indices(source, bindings, groups)

        self.assertEqual(result, {
            100: 0, 101: 1, 102: 3, 103: 4,
            104: 5, 105: 9, 106: 10, 107: 11,
        })

    def test_rejects_insertion_group_with_wrong_target_index(self):
        source = [{"index": index} for index in range(4)]
        groups = [{"source_record_index": 2, "target_record_index": 3,
                   "record_count": 1}]

        with self.assertRaisesRegex(ValueError, "Индекс группы"):
            map_source_record_indices(source, [{"record_index": 3}], groups)


if __name__ == "__main__":
    unittest.main()
