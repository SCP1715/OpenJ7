"""Проверки синхронизации примечаний coverage с семантическим текстом SPEC."""

import json
import tempfile
import unittest
from pathlib import Path

from coverage_gen import generate


class CoverageGenerationTests(unittest.TestCase):
    def _generate(
        self,
        contract: str,
        status: str = "draft",
        legacy_note: str = "Автоматический каркас; семантический контракт ещё не внесён.",
        coverage_note: str | None = None,
        linkage: str | None = None,
        tier: str = "A",
    ) -> str:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            spec_dir = root / "reset-and-startup"
            spec_dir.mkdir()
            spec = spec_dir / "SPEC.md"
            spec.write_text(
                "# MOD02 reset-and-startup\n\n"
                f"| `SPEC-reset-test` | Example | IDs | {status} | {tier} |\n\n"
                "### `SPEC-reset-test` — Example\n\n"
                f"- Tier: {tier}\n- Status: {status}\n"
                + (f"- Linkage: {linkage}\n" if linkage is not None else "")
                + "<!-- SEMANTIC:contract:BEGIN -->"
                + f"{contract}"
                + "<!-- SEMANTIC:contract:END -->\n"
                + (
                    "<!-- SEMANTIC:coverage-note:BEGIN -->"
                    f"{coverage_note}"
                    "<!-- SEMANTIC:coverage-note:END -->\n"
                    if coverage_note is not None else ""
                ),
                encoding="utf-8",
            )
            legacy = root / "legacy.md"
            legacy.write_text(
                "| Module | Item ID | Tier | Статус | Векторы | SFR | Variables | Tables | Следующее действие |\n"
                "|---|---|---|---|---:|---|---|---|---|\n"
                "| `MOD02` reset-and-startup | `SPEC-reset-test` | A | draft | 0 | — | — | — | "
                f"{legacy_note} |\n",
                encoding="utf-8",
            )
            output = root / "coverage.md"
            generate(root, output, legacy)
            return output.read_text(encoding="utf-8")

    def test_filled_contract_replaces_stale_scaffold_note(self) -> None:
        result = self._generate("Проверяемый контракт.")

        self.assertIn(
            "Контракт внесён; полнота и доказательства ещё требуют проверки.",
            result,
        )
        self.assertNotIn("Автоматический каркас; семантический контракт ещё не внесён.", result)

    def test_empty_contract_keeps_scaffold_note(self) -> None:
        result = self._generate("")

        self.assertIn("Автоматический каркас; семантический контракт ещё не внесён.", result)

    def test_semantic_tier_and_status_override_legacy_summary(self) -> None:
        result = self._generate(
            "Проверяемый контракт.",
            status="reviewed",
            tier="A-helper",
        )

        self.assertIn("`SPEC-reset-test` | A-helper | reviewed", result)
        self.assertIn(
            "Контракт проверен по исходнику/спецификации; независимая проверка "
            "дополняет доказательства и не блокирует закрытие.",
            result,
        )

    def test_reviewed_note_replaces_legacy_physical_gate_wording(self) -> None:
        result = self._generate(
            "Проверяемый контракт.",
            status="reviewed",
            legacy_note="Контракт описан; независимая проверка остаётся обязательной.",
        )

        self.assertIn(
            "Контракт проверен по исходнику/спецификации; независимая проверка "
            "дополняет доказательства и не блокирует закрытие.",
            result,
        )
        self.assertNotIn("независимая проверка остаётся обязательной", result)

    def test_unassigned_skeleton_does_not_override_module_spec_tier(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            module = root / "reset-and-startup"
            unassigned = root / "unassigned"
            module.mkdir()
            unassigned.mkdir()
            (module / "SPEC.md").write_text(
                "# MOD02 reset-and-startup\n\n"
                "| `SPEC-shared` | Helper | MOD00_FN1000 | reviewed | A-helper |\n\n"
                "### `SPEC-shared` — Helper\n\n"
                "- Function ID: `MOD00_FN1000`\n"
                "- Tier: A-helper\n- Status: reviewed\n"
                "<!-- SEMANTIC:contract:BEGIN -->Измеримый контракт.<!-- SEMANTIC:contract:END -->\n",
                encoding="utf-8",
            )
            (unassigned / "SPEC.md").write_text(
                "# Автоматический каркас\n\n"
                "### `SPEC-shared` — Placeholder\n\n"
                "- Function ID: `MOD00_FN1000`\n"
                "- Tier: A\n- Status: draft\n",
                encoding="utf-8",
            )
            output = root / "coverage.md"

            generate(root, output)

            result = output.read_text(encoding="utf-8")

        self.assertIn("`SPEC-shared` | A-helper | reviewed", result)
        self.assertNotIn("unassigned | `SPEC-shared`", result)

    def test_locked_contract_replaces_stale_legacy_note(self) -> None:
        result = self._generate("Контракт проверен.", "locked")

        self.assertIn(
            "Контракт зафиксирован; границы и остаточные вопросы указаны в SPEC.",
            result,
        )
        self.assertNotIn(
            "Контракт внесён; полнота и доказательства ещё требуют проверки.",
            result,
        )

    def test_draft_contract_replaces_stale_locked_note(self) -> None:
        result = self._generate(
            "Контракт требует проверки.",
            "draft",
            "Контракт зафиксирован; границы и остаточные вопросы указаны в SPEC.",
        )

        self.assertIn(
            "Контракт внесён; полнота и доказательства ещё требуют проверки.",
            result,
        )
        self.assertNotIn(
            "Контракт зафиксирован; границы и остаточные вопросы указаны в SPEC.",
            result,
        )

    def test_spec_coverage_note_replaces_legacy_coverage_note(self) -> None:
        result = self._generate(
            "Контракт проверен.",
            "draft",
            "Старая заметка coverage.",
            "Актуальная заметка из SPEC.",
        )

        self.assertIn("Актуальная заметка из SPEC.", result)
        self.assertNotIn("Старая заметка coverage.", result)

    def test_source_listing_bin_linkage_is_emitted(self) -> None:
        linkage = (
            "`MOD02_FN1234` | source=sample.asm:1-2@"
            "8d9a1a6e71368e6c3dc0a478d62a273d9e0d984f | "
            "listing=0x1234 | bin=0x1234 | bytes=22"
        )
        result = self._generate("Контракт.", linkage=linkage)

        self.assertIn("| Linkage | Следующее действие |", result)
        self.assertIn(
            "MOD02_FN1234: sample.asm:1-2@8d9a1a6e71368e6c3dc0a478d62a273d9e0d984f "
            "→ listing 0x1234 → BIN 0x1234 [22]",
            result,
        )

    def test_function_id_inherits_exact_source_listing_and_bin_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            module = root / "reset-and-startup"
            module.mkdir()
            (module / "SPEC.md").write_text(
                "# MOD02 reset-and-startup\n\n"
                "| `SPEC-summary` | Summary | MOD00_FN1000 | reviewed | A |\n\n"
                "### `SPEC-summary` — Summary\n\n"
                "The chain uses `MOD00_FN1000`.\n\n"
                "### `SPEC-function` — Function source record\n\n"
                "- Function ID: `MOD00_FN1000`\n"
                "- Source evidence: `source.asm:12-14`, commit `8d9a1a6e71368e6c3dc0a478d62a273d9e0d984f`\n"
                "- Listing evidence: entry PC `0x1000`, bytes `22`\n"
                "- BIN evidence: PC `0x1000`, bytes `22`, exact match\n",
                encoding="utf-8",
            )
            output = root / "coverage.md"

            generate(root, output)

            result = output.read_text(encoding="utf-8")

        self.assertIn("MOD00_FN1000: source_evidence=", result)
        self.assertIn("source.asm:12-14", result)
        self.assertIn("listing_evidence=", result)
        self.assertIn("bin_evidence=", result)

    def test_contract_without_binary_function_gets_explicit_normative_tag(self) -> None:
        result = self._generate("Нормативное требование.", status="reviewed")

        self.assertIn(
            "normative-spec-tag: reset-and-startup/SPEC.md#SPEC-reset-test",
            result,
        )

    def test_generation_is_idempotent_when_output_is_reused_as_legacy_input(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            spec_dir = root / "reset-and-startup"
            spec_dir.mkdir()
            (spec_dir / "SPEC.md").write_text(
                "# MOD02 reset-and-startup\n\n"
                "| `SPEC-reset-test` | Example | IDs | draft | A |\n\n"
                "### `SPEC-reset-test` — Example\n\n"
                "- Tier: A\n- Status: draft\n"
                "<!-- SEMANTIC:contract:BEGIN -->Контракт."
                "<!-- SEMANTIC:contract:END -->\n",
                encoding="utf-8",
            )
            output = root / "coverage.md"
            output.write_text(
                "# Реестр покрытия\n\n"
                "| Module | Item ID | Tier | Статус | Векторы | SFR | Variables | Tables | Следующее действие |\n"
                "|---|---|---|---|---:|---|---|---|---|\n"
                "| `MOD02` reset-and-startup | `SPEC-reset-test` | A | draft | 0 | — | — | — | Заметка |\n",
                encoding="utf-8",
            )

            generate(root, output)
            first = output.read_text(encoding="utf-8")
            generate(root, output)
            second = output.read_text(encoding="utf-8")

            self.assertEqual(first, second)
            self.assertEqual(first.count("| Module | Item ID |"), 1)
            self.assertEqual(
                first.count("<!-- Generated by tools/spec-extract/coverage_gen.py;"),
                1,
            )

    def test_previous_coverage_is_snapshotted_before_regeneration(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            module = root / "reset-and-startup"
            module.mkdir()
            (module / "SPEC.md").write_text(
                "# MOD02 reset-and-startup\n\n"
                "| `SPEC-new` | New item | IDs | draft | A |\n\n"
                "### `SPEC-new` — New item\n\n"
                "- Tier: A\n- Status: draft\n"
                "<!-- SEMANTIC:contract:BEGIN -->Контракт."
                "<!-- SEMANTIC:contract:END -->\n",
                encoding="utf-8",
            )
            output = root / "COVERAGE.md"
            previous = (
                "# Previous coverage\n\n"
                "| Module | Item ID | Tier | Status |\n"
                "|---|---|---|---|\n"
                "| `MOD02` reset-and-startup | `SPEC-old` | A | draft |\n"
            )
            output.write_text(previous, encoding="utf-8")

            generate(root, output)

            snapshot_path = root / "_generated" / "coverage-prev.json"
            snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
            current = output.read_text(encoding="utf-8")

        self.assertEqual(snapshot["schema"], "openj7.coverage-snapshot.v1")
        self.assertTrue(snapshot["captured_at_utc"].endswith("+00:00"))
        self.assertEqual(snapshot["item_ids"], ["SPEC-old"])
        self.assertEqual(snapshot["row_count"], 1)
        self.assertEqual(snapshot["tier_counts"], {"A": 1})
        self.assertEqual(snapshot["tier_item_ids"], {"A": ["SPEC-old"]})
        self.assertEqual(snapshot["markdown"], previous)
        self.assertIn("`SPEC-new`", current)
        self.assertNotIn("`SPEC-old`", current)

    def test_retired_legacy_rows_are_archived_and_not_counted_as_current(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            module = root / "reset-and-startup"
            module.mkdir()
            (module / "SPEC.md").write_text(
                "# MOD02 reset-and-startup\n\n"
                "| `SPEC-new` | Current item | IDs | locked | A-core |\n\n"
                "### `SPEC-new` — Current item\n\n"
                "- Tier: A-core\n- Status: locked\n"
                "<!-- SEMANTIC:contract:BEGIN -->Контракт."
                "<!-- SEMANTIC:contract:END -->\n",
                encoding="utf-8",
            )
            output = root / "COVERAGE.md"
            output.write_text(
                "# Coverage\n\n"
                "| Module | Item ID | Tier | Статус | Векторы | SFR | Variables | Tables | Следующее действие |\n"
                "|---|---|---|---|---:|---|---|---|---|\n"
                "| `MOD02` reset | `SPEC-old` | A | draft | 0 | — | — | — | Legacy note |\n",
                encoding="utf-8",
            )

            generate(root, output)
            current = output.read_text(encoding="utf-8")
            archive_path = root / "COVERAGE-legacy.md"
            archive = archive_path.read_text(encoding="utf-8")
            generate(root, output)
            archive_after_repeat = archive_path.read_text(encoding="utf-8")

        self.assertIn("`SPEC-new`", current)
        self.assertNotIn("`SPEC-old`", current)
        self.assertIn("`SPEC-old`", archive)
        self.assertIn("Legacy note", archive)
        self.assertEqual(archive, archive_after_repeat)

    def test_previous_snapshot_is_archived_before_replacement(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            module = root / "reset-and-startup"
            generated = root / "_generated"
            module.mkdir()
            generated.mkdir()
            (module / "SPEC.md").write_text(
                "# MOD02 reset-and-startup\n\n"
                "| `SPEC-new` | New item | IDs | draft | A |\n\n"
                "### `SPEC-new` — New item\n\n"
                "- Tier: A\n- Status: draft\n"
                "<!-- SEMANTIC:contract:BEGIN -->Контракт."
                "<!-- SEMANTIC:contract:END -->\n",
                encoding="utf-8",
            )
            output = root / "COVERAGE.md"
            output.write_text(
                "# Previous coverage\n\n"
                "| Module | Item ID | Tier | Status |\n"
                "|---|---|---|---|\n"
                "| `MOD02` reset-and-startup | `SPEC-old` | A | draft |\n",
                encoding="utf-8",
            )
            old_snapshot = {
                "schema": "openj7.coverage-snapshot.v1",
                "captured_at_utc": "2026-11-01T21:00:00+00:00",
                "item_ids": ["SPEC-older"],
            }
            (generated / "coverage-prev.json").write_text(
                json.dumps(old_snapshot), encoding="utf-8"
            )

            generate(root, output)

            archive = generated / "coverage-prev-20261101T210000Z.json"
            archived = json.loads(archive.read_text(encoding="utf-8"))
            current_previous = json.loads(
                (generated / "coverage-prev.json").read_text(encoding="utf-8")
            )

        self.assertEqual(archived, old_snapshot)
        self.assertEqual(current_previous["item_ids"], ["SPEC-old"])
        self.assertTrue(current_previous["captured_at_utc"].endswith("+00:00"))

    def test_variable_column_comes_from_spec_index_metadata(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            spec_dir = root / "reset-and-startup"
            spec_dir.mkdir()
            (spec_dir / "SPEC.md").write_text(
                "# MOD02 reset-and-startup\n\n"
                "| `SPEC-reset-test` | Example | MOD00_FN061D, "
                "MOD00_VAR00092, MOD00_VAR00093 | draft | A |\n\n"
                "### `SPEC-reset-test` — Example\n\n"
                "- Tier: A\n- Status: draft\n"
                "<!-- SEMANTIC:contract:BEGIN -->Контракт."
                "<!-- SEMANTIC:contract:END -->\n",
                encoding="utf-8",
            )
            legacy = root / "legacy.md"
            legacy.write_text(
                "| Module | Item ID | Tier | Статус | Векторы | SFR | Variables | Tables | Следующее действие |\n"
                "|---|---|---|---|---:|---|---|---|---|\n"
                "| `MOD02` reset-and-startup | `SPEC-reset-test` | A | draft | 0 | — | — | — | Заметка |\n",
                encoding="utf-8",
            )
            output = root / "coverage.md"
            generate(root, output, legacy)
            result = output.read_text(encoding="utf-8")

            self.assertIn(
                "| MOD00_VAR00092, MOD00_VAR00093 |",
                result,
            )

    def test_variable_range_is_expanded_before_coverage_generation(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            spec_dir = root / "reset-and-startup"
            spec_dir.mkdir()
            (spec_dir / "SPEC.md").write_text(
                "# MOD02 reset-and-startup\n\n"
                "| `SPEC-reset-test` | Example | MOD02_VAR01..03 | draft | A |\n\n"
                "### `SPEC-reset-test` — Example\n\n"
                "- Tier: A\n- Status: draft\n"
                "<!-- SEMANTIC:contract:BEGIN -->Контракт."
                "<!-- SEMANTIC:contract:END -->\n",
                encoding="utf-8",
            )
            output = root / "coverage.md"
            generate(root, output)

            self.assertIn(
                "| MOD02_VAR01, MOD02_VAR02, MOD02_VAR03 |",
                output.read_text(encoding="utf-8"),
            )

    def test_compact_four_column_spec_table_is_counted(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            module = root / "protections"
            module.mkdir()
            (module / "SPEC.md").write_text(
                "# Ограничения и защитные реакции — MOD10\n\n"
                "| ID | Контракт | Ресурсы | Статус |\n"
                "|---|---|---|---|\n"
                "| `SPEC-cut-001` | Global cutoff | "
                "`MOD10_FN02`, `MOD10_VAR09..15`, `MOD10_TBL07..10` | draft |\n",
                encoding="utf-8",
            )
            output = root / "COVERAGE.md"

            generate(root, output)

            result = output.read_text(encoding="utf-8")

        self.assertIn("`SPEC-cut-001` | A | draft", result)
        self.assertIn("MOD10_VAR09, MOD10_VAR10", result)
        self.assertIn("MOD10_TBL07..10", result)

    def test_generated_skeleton_ids_override_summary_variables(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            spec_dir = root / "reset-and-startup"
            spec_dir.mkdir()
            (spec_dir / "SPEC.md").write_text(
                "# MOD02 reset-and-startup\n\n"
                "| `SPEC-reset-test` | Example | MOD02_VAR01 | draft | A |\n\n"
                "### `SPEC-reset-test` — Example\n\n"
                "- Tier: A\n- Status: draft\n"
                "- Переменные: MOD00_VAR64@IDATA:0x64, MOD00_VAR65@IDATA:0x65\n"
                "<!-- SEMANTIC:contract:BEGIN -->Контракт."
                "<!-- SEMANTIC:contract:END -->\n",
                encoding="utf-8",
            )
            output = root / "coverage.md"
            generate(root, output)

            result = output.read_text(encoding="utf-8")
            self.assertIn("| MOD00_VAR64, MOD00_VAR65 |", result)
            self.assertNotIn("| MOD02_VAR01 |", result)

    def test_generated_skeleton_tables_override_stale_coverage_value(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            spec_dir = root / "reset-and-startup"
            spec_dir.mkdir()
            (spec_dir / "SPEC.md").write_text(
                "# MOD02 reset-and-startup\n\n"
                "| `SPEC-reset-test` | Example | MOD00_FNDF24 | draft | A |\n\n"
                "### `SPEC-reset-test` — Example\n\n"
                "- Tier: A\n- Status: draft\n"
                "- Таблицы: AUTO_CODE_A5A0@0xA5A0 candidate\n"
                "<!-- SEMANTIC:contract:BEGIN -->Контракт."
                "<!-- SEMANTIC:contract:END -->\n",
                encoding="utf-8",
            )
            legacy = root / "legacy.md"
            legacy.write_text(
                "| Module | Item ID | Tier | Статус | Векторы | SFR | Variables | Tables | Следующее действие |\n"
                "|---|---|---|---|---:|---|---|---|---|\n"
                "| `MOD02` reset-and-startup | `SPEC-reset-test` | A | draft | 0 | — | — | — | Заметка |\n",
                encoding="utf-8",
            )
            output = root / "coverage.md"
            generate(root, output, legacy)

            result = output.read_text(encoding="utf-8")
            self.assertIn("| AUTO_CODE_A5A0@0xA5A0 candidate |", result)
            self.assertNotIn("| — | Заметка |", result)

    def test_generated_skeleton_metadata_overrides_duplicate_spec_rows(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            spec_dir = root / "diagnostics"
            spec_dir.mkdir()
            (spec_dir / "SPEC.md").write_text(
                "# MOD07 diagnostics\n\n"
                "| `SPEC-test` | Summary | MOD07_VAR12..15 | draft | A |\n"
                "| `SPEC-test` | Interface | MOD07_VAR12..15 | draft | A |\n\n"
                "### `SPEC-test` — Example\n\n"
                "- Tier: B\n- Status: draft\n"
                "- Переменные: MOD07_VAR12..15, MOD07_VAR22\n"
                "- Таблицы: `CODE[0x5F30]`\n"
                "<!-- SEMANTIC:contract:BEGIN -->Контракт."
                "<!-- SEMANTIC:contract:END -->\n",
                encoding="utf-8",
            )
            output = root / "coverage.md"
            generate(root, output)

            result = output.read_text(encoding="utf-8")
            self.assertIn(
                "| MOD07_VAR12, MOD07_VAR13, MOD07_VAR14, MOD07_VAR15, MOD07_VAR22 |",
                result,
            )
            self.assertIn("| `CODE[0x5F30]` |", result)


if __name__ == "__main__":
    unittest.main()
