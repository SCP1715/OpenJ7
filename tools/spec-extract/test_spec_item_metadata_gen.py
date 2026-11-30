import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from spec_item_metadata_gen import (
    ITEM_RE,
    _metadata_block,
    _listing_row,
    _first_scope_pc,
    _item_frontmatter,
    _primary_function_ids,
    _replace_item_metadata,
    _scope_addresses,
    _source_lines,
)


class ScopeAddressTests(unittest.TestCase):
    def test_item_body_stops_before_next_items_frontmatter(self) -> None:
        text = (
            "---\nid: SPEC-one\nmodule: reset-and-startup\n---\n"
            "### `SPEC-one` — Первый\nТекст первого пункта.\n"
            "---\nid: SPEC-two\nmodule: reset-and-startup\n---\n"
            "### `SPEC-two` — Второй\nТекст второго пункта.\n"
        )

        matches = list(ITEM_RE.finditer(text))

        self.assertEqual([match.group("item") for match in matches], ["SPEC-one", "SPEC-two"])
        self.assertNotIn("id: SPEC-two", matches[0].group("body"))

    def test_metadata_replacement_targets_its_own_frontmatter_and_keeps_heading(self) -> None:
        text = (
            "---\nid: SPEC-one\nmodule: reset-and-startup\n---\n"
            "### `SPEC-one` — Первый\nТекст первого пункта.\n"
            "---\nid: SPEC-two\nmodule: reset-and-startup\n---\n"
            "### `SPEC-two` — Второй\nТекст второго пункта.\n"
        )
        first = next(ITEM_RE.finditer(text))
        block = "---\nid: SPEC-one\nmodule: updated\n---"
        self.assertIsNotNone(_item_frontmatter(text, first.start(), "SPEC-one"))

        updated = _replace_item_metadata(text, first.start(), "SPEC-one", block)

        self.assertIn("---\nid: SPEC-one\nmodule: updated\n---\n### `SPEC-one`", updated)
        self.assertIn("---\nid: SPEC-two\nmodule: reset-and-startup\n---\n### `SPEC-two`", updated)

    def test_metadata_keeps_cfg_bin_entry_separate_from_listing_scope_pc(self) -> None:
        block = _metadata_block(
            item_id="SPEC-reset-test",
            module="reset-and-startup",
            tier="A-core",
            status="locked",
            address_bin=0x061D,
            address_listing=0x0632,
            source_file="source/j7es.asm",
            reference_name="TF1_0",
            function_id="MOD00_FN061D",
            sfrs=[],
            variables=[],
            tables=[],
        )

        self.assertIn("address_bin: 0x061D", block)
        self.assertIn("address_listing: 0x0632", block)

    def test_only_explicit_function_fields_define_item_ownership(self) -> None:
        body = (
            "- Function ID: MOD00_FN061D\n"
            "- CFG Functions: `MOD00_FN061D`, `MOD00_FNDF24`\n"
            "See `MOD00_FN0105` in a related contract.\n"
        )

        self.assertEqual(
            _primary_function_ids(body), {"MOD00_FN061D", "MOD00_FNDF24"}
        )

    def test_markdown_code_ticks_are_accepted(self) -> None:
        body = "- CFG branch scope: `0x061D..0x0658`\n"

        self.assertEqual(_scope_addresses(body, "SPEC-test"), (0x061D, 0x0658))

    def test_scope_pc_skips_non_instruction_start_byte(self) -> None:
        crosswalk = {
            "records": [
                {"pc": "0x08AA"},
                {"pc": "0x08AC"},
                {"pc": "0x08AE"},
                {"pc": "0x08F1"},
            ]
        }

        self.assertEqual(_first_scope_pc(crosswalk, 0x08AB, 0x08F1), 0x08AC)

    def test_plain_address_range_is_accepted(self) -> None:
        body = "- CFG branch scope: 0x0658..0x06BB\n"

        self.assertEqual(_scope_addresses(body, "SPEC-test"), (0x0658, 0x06BB))

    def test_missing_range_is_reported_with_item_id(self) -> None:
        with self.assertRaisesRegex(ValueError, "SPEC-test"):
            _scope_addresses("- CFG branch scope: not assigned\n", "SPEC-test")

    def test_source_lines_reads_crosswalk_object_records(self) -> None:
        crosswalk = {
            "records": [
                {
                    "pc": "0x1000",
                    "source_file_matches": [{"file": "j7es.asm", "line": 12}],
                },
                {
                    "pc": "0x1001",
                    "source_file_matches": [{"file": "other.asm", "line": 30}],
                },
                {
                    "pc": "0x1002",
                    "source_file_matches": [{"file": "j7es.asm", "line": 99}],
                },
            ]
        }

        self.assertEqual(_source_lines(crosswalk, 0x1000, 0x1002, "source/j7es.asm"), (12, 12))

    def test_listing_row_tolerates_ansi_comment_bytes(self) -> None:
        with TemporaryDirectory() as temporary:
            path = Path(temporary) / "asem.lst"
            path.write_bytes(b"2713:\t061D\tC0 D0\tpush PSW; comment \x93\n")

            self.assertEqual(_listing_row(path, 0x061D), (1, "C0 D0"))


if __name__ == "__main__":
    unittest.main()
