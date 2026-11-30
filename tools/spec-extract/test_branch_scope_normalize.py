import unittest

from branch_scope_normalize import normalize_scope_line


class BranchScopeNormalizeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.function_maps = {
            "MOD00_FN0001": {
                "branch_pcs": {0x0003},
                "branch_starts": {0x0001: 0x0003},
            }
        }

    def test_translates_block_start_but_preserves_branch_pc(self) -> None:
        line = "- CFG branch scope: 0x0001, 0x0003"

        normalized, changes, unresolved = normalize_scope_line(
            line, self.function_maps, ["MOD00_FN0001"]
        )

        self.assertEqual(normalized, "- CFG branch scope: 0x0003, 0x0003")
        self.assertEqual(changes, [{"from": "0x0001", "to": "0x0003"}])
        self.assertEqual(unresolved, [])

    def test_keeps_ranges_and_reports_unknown_points(self) -> None:
        range_line = "- CFG branch scope: 0x0001..0x0004"
        point_line = "- CFG branch scope: 0x0009"

        self.assertEqual(
            normalize_scope_line(range_line, self.function_maps, ["MOD00_FN0001"]),
            (range_line, [], []),
        )
        normalized, changes, unresolved = normalize_scope_line(
            point_line, self.function_maps, ["MOD00_FN0001"]
        )
        self.assertEqual(normalized, point_line)
        self.assertEqual(changes, [])
        self.assertEqual(unresolved, ["0x0009"])

    def test_does_not_guess_owner_for_multi_function_scope(self) -> None:
        line = "- CFG branch scope: 0x0001"

        self.assertEqual(
            normalize_scope_line(
                line,
                self.function_maps,
                ["MOD00_FN0001", "MOD00_FN0002"],
            ),
            (line, [], []),
        )


if __name__ == "__main__":
    unittest.main()
