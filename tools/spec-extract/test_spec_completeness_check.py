"""Проверки адресного выбора ветвей для scope-аудита CFG."""

import tempfile
import json
import re
import unittest
from pathlib import Path

from spec_completeness_check import (
    RESET_FUNCTION_IDS,
    algorithm_step_blocks,
    check_reset_roster,
    check_algorithm_language,
    inspect,
    named_branch_is_explicit,
    parse_cfg_branch_scope,
    scoped_branch_edges,
    scoped_conditional_successors,
    unscoped_branch_sites,
    vector_execution_profile,
    vector_function_ids,
)
from semantic_markers import extract_semantic_block


class SemanticMarkerTests(unittest.TestCase):
    def test_semantic_block_must_be_unique_and_balanced(self) -> None:
        text, error = extract_semantic_block(
            "<!-- SEMANTIC:algorithm:BEGIN -->step<!-- SEMANTIC:algorithm:END -->",
            "algorithm",
        )
        self.assertEqual(text, "step")
        self.assertIsNone(error)

        text, error = extract_semantic_block(
            "<!-- SEMANTIC:algorithm:BEGIN -->one<!-- SEMANTIC:algorithm:END -->"
            "<!-- SEMANTIC:algorithm:BEGIN -->two<!-- SEMANTIC:algorithm:END -->",
            "algorithm",
        )
        self.assertEqual(text, "")
        self.assertIn("begin=2, end=2", error)

        text, error = extract_semantic_block(
            "<!-- SEMANTIC:algorithm:BEGIN -->unclosed", "algorithm"
        )
        self.assertEqual(text, "")
        self.assertIn("begin=1, end=0", error)


class AlgorithmStepBlockTests(unittest.TestCase):
    def test_asm_transliteration_is_rejected(self) -> None:
        errors = check_algorithm_language("SPEC-test-001", "1. Прочитать бит. JNZ 0x1234")
        self.assertEqual(len(errors), 1)
        self.assertIn("ASM-transliteration detected", errors[0])

    def test_additional_8051_mnemonics_are_rejected(self) -> None:
        for mnemonic in (
            "MOV A,R3",
            "CLR C",
            "JNZ 0x1234",
            "DJNZ R2,0xC06D",
            "MOVX A,@DPTR",
            "MOV A,#0x10",
            "INC DPTR",
            "PUSH DPSEL",
            "SETB TI0",
            "NOP",
        ):
            with self.subTest(mnemonic=mnemonic):
                errors = check_algorithm_language("SPEC-test-003", mnemonic)
                self.assertEqual(len(errors), 1)
                self.assertIn("ASM-transliteration detected", errors[0])

    def test_behavioral_algorithm_passes_asm_guard(self) -> None:
        self.assertEqual(
            check_algorithm_language(
                "SPEC-test-002",
                "1. Проверить флаг. BR-001: если флаг равен 1, перейти к шагу 2.",
            ),
            [],
        )

    def test_continuation_lines_count_as_step_effects_and_branch_targets(self) -> None:
        algorithm = (
            "1. Check pending latch. BR-001: условие `latch=1`, taken → шаг 2,\n"
            "   fallthrough → шаг 3. Побочные эффекты: чтение latch.\n"
            "2. Publish request. Побочные эффекты: запись request.\n"
            "   Дополнительная строка без номера.\n"
            "3. Return. Побочные эффекты: возврат.\n"
        )

        blocks = algorithm_step_blocks(algorithm)

        self.assertEqual(len(blocks), 3)
        self.assertIn("Побочные эффекты:", blocks[0])
        self.assertEqual(len(re.findall(r"шаг\s+\d+", blocks[0])), 2)

    def test_unattached_prose_does_not_create_an_algorithm_step(self) -> None:
        self.assertEqual(algorithm_step_blocks("intro\n\nmore prose\n"), [])

    def test_branch_targets_can_be_step_numbers_or_reference_bin_addresses(self) -> None:
        self.assertTrue(named_branch_is_explicit(
            "BR-001, шаг 1: условие `x=0`; taken — `0x1000`; "
            "fallthrough — `0x1002`.",
            "001",
        ))
        self.assertTrue(named_branch_is_explicit(
            "BR-001: если `x=0`, перейти к шагу 3; иначе перейти к шагу 2.",
            "001",
        ))
        self.assertTrue(named_branch_is_explicit(
            "BR-002: при `CY=0` taken ведёт к шагу 4; "
            "при `CY=1` fallthrough ведёт к шагу 5.",
            "002",
        ))
        self.assertFalse(named_branch_is_explicit(
            "BR-001: условие `x=0`; taken — yes; fallthrough — no.",
            "001",
        ))


class BranchScopeTests(unittest.TestCase):
    def test_scope_uses_branch_instruction_pc_and_accepts_disjoint_ranges(self) -> None:
        function = {"blocks": [
            {
                "id": "BB_1000",
                "start": "0x1000",
                "instructions": ["0x1000", "0x1002"],
                "successors": [
                    {"kind": "branch", "to": "0x1010"},
                    {"kind": "fallthrough", "to": "0x1004"},
                ],
            },
            {
                "id": "BB_2000",
                "start": "0x2000",
                "instructions": ["0x2000", "0x2004"],
                "successors": [
                    {"kind": "branch", "to": "0x2010"},
                    {"kind": "fallthrough", "to": "0x2006"},
                ],
            },
        ]}
        scope = parse_cfg_branch_scope(
            "- CFG branch scope: 0x1002..0x1003; 0x2004..0x2005"
        )

        self.assertEqual(scope["invalid"], [])
        self.assertEqual(scoped_branch_edges(function, scope), {
            ("BB_1000", "0x1010"),
            ("BB_2000", "0x2010"),
        })
        self.assertEqual(scoped_conditional_successors(function, scope), {
            ("BB_1000", "0x1010"),
            ("BB_1000", "0x1004"),
            ("BB_2000", "0x2010"),
            ("BB_2000", "0x2006"),
        })

    def test_unscoped_sites_link_matching_vector_items_without_promoting_scope(self) -> None:
        function = {"blocks": [
            {
                "id": "BB_1000",
                "start": "0x1000",
                "instructions": ["0x1000", "0x1002"],
                "successors": [
                    {"kind": "branch", "to": "0x1010"},
                    {"kind": "fallthrough", "to": "0x1004"},
                ],
            },
            {
                "id": "BB_2000",
                "start": "0x2000",
                "instructions": ["0x2000", "0x2004"],
                "successors": [
                    {"kind": "branch", "to": "0x2010"},
                    {"kind": "fallthrough", "to": "0x2006"},
                ],
            },
        ]}
        scope = parse_cfg_branch_scope("- CFG branch scope: 0x1002")
        vectors = [{
            "spec_item": "SPEC-reset-016",
            "stimulus": {
                "instruction_pc": "0x2004",
                "selected_outcome": "taken",
            },
            "oracle_status": "measured",
            "branch_validation": {"matches": True},
        }]

        report = unscoped_branch_sites(function, [scope], vectors)

        self.assertEqual(report, [{
            "block_id": "BB_2000",
            "branch_pc": "0x2004",
            "candidate_spec_items": ["SPEC-reset-016"],
            "matching_vector_count": 1,
            "measured_matching_vector_count": 1,
            "observed_outcomes": ["taken"],
        }])

    def test_unassigned_skeleton_is_not_semantic_coverage(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            spec_root = Path(temporary)
            unassigned = spec_root / "unassigned"
            unassigned.mkdir()
            (unassigned / "SPEC.md").write_text(
                "### `SPEC-auto-1000` — generated placeholder\n"
                "- Function ID: `MOD00_FN1000`\n"
                "- Tier: A\n"
                "- Status: draft\n"
                "<!-- SEMANTIC:contract:BEGIN -->Требуется заполнить."
                "<!-- SEMANTIC:contract:END -->\n"
                "<!-- SEMANTIC:algorithm:BEGIN -->Требуется заполнить."
                "<!-- SEMANTIC:algorithm:END -->\n",
                encoding="utf-8",
            )

            result = inspect(
                {"functions": [{"id": "MOD00_FN1000", "blocks": []}]},
                {"table_candidates": []},
                spec_root,
            )

        self.assertEqual(result["spec_function_count"], 0)
        self.assertEqual(result["missing_function_items"], ["MOD00_FN1000"])
        self.assertEqual(result["unlinked_cfg_functions"], ["MOD00_FN1000"])
        self.assertFalse(any("empty contract" in error for error in result["errors"]))
        self.assertFalse(any("empty algorithm" in error for error in result["errors"]))


class VectorProfileTests(unittest.TestCase):
    def test_legacy_and_list_function_fields_do_not_duplicate_links(self) -> None:
        vector = {
            "function_id": "MOD00_FN1000",
            "function_ids": ["MOD00_FN1000", "MOD00_FN1001"],
        }

        self.assertEqual(
            vector_function_ids(vector), ["MOD00_FN1000", "MOD00_FN1001"]
        )

    def test_reset_rooted_debugger_stimulus_is_not_reported_as_natural(self) -> None:
        natural = {
            "preconditions": {"start": "reset"},
            "stimulus": {
                "debugger_pc_seed": "none",
                "debugger_data_writes": "none",
                "actions": ["Drive PORT3 VTREG after reset-started checkpoint."],
            },
        }
        seeded = {
            "preconditions": {
                "start": "reset",
                "external_stimulus": "subsequent requests are debugger-seeded",
            },
            "stimulus": {"debugger_data_writes": "TCON=0x4D at PC 0x001B"},
        }
        direct_entry = {
            "preconditions": {"start": "reset", "start_pc": "0x0013"},
            "stimulus": {"instruction_pc": "0x0013"},
        }

        self.assertEqual(vector_execution_profile(natural), "reset_started")
        self.assertEqual(vector_execution_profile(seeded), "reset_started_seeded")
        self.assertEqual(vector_execution_profile(direct_entry), "entry_seeded")


class ResetRosterTests(unittest.TestCase):
    def test_roster_requires_all_37_cfg_functions_but_does_not_validate_categories(self) -> None:
        self.assertEqual(len(RESET_FUNCTION_IDS), 37)
        self.assertEqual(len(set(RESET_FUNCTION_IDS)), 37)
        cfg = {"functions": [{"id": function_id} for function_id in RESET_FUNCTION_IDS]}
        roster = {function_id: {"category": "provisional", "status": "pending"}
                  for function_id in RESET_FUNCTION_IDS}

        self.assertEqual(check_reset_roster(cfg, roster), [])

    def test_missing_reset_function_is_reported_by_id(self) -> None:
        cfg = {"functions": [{"id": function_id} for function_id in RESET_FUNCTION_IDS]}
        roster = {function_id: {} for function_id in RESET_FUNCTION_IDS}
        roster.pop("MOD00_FN08F1")

        errors = check_reset_roster(cfg, roster)

        self.assertEqual(errors, [
            "CFG-функция MOD00_FN08F1 из reset отсутствует в roster"
        ])


class TierCompletenessTests(unittest.TestCase):
    def _helper_fixture(self, temporary: str) -> tuple[dict, dict, Path, dict]:
        spec_root = Path(temporary)
        module = spec_root / "helpers"
        module.mkdir()
        (module / "SPEC.md").write_text(
            "---\n"
            "id: SPEC-helper-1\n"
            "module: helpers\n"
            "tier: A-helper\n"
            "status: reviewed\n"
            "address_bin: 0x1000\n"
            "address_listing: 0x1000\n"
            "source_file: source/j7es.asm\n"
            "reference_name: REF_HELPER\n"
            "openj7_name: MOD00_FN1000\n"
            "parent: null\n"
            "depends_on: []\n"
            "sfrs: []\n"
            "vars: []\n"
            "tables: []\n"
            "---\n"
            "### `SPEC-helper-1` — проверяемый вспомогательный контракт\n"
            "- Function ID: `MOD00_FN1000`\n"
            "- Tier: A-helper\n"
            "- Status: reviewed\n"
            "- Source evidence: pinned.asm:10 @ abc123\n"
            "- Listing evidence: PC `0x1000` bytes 22\n"
            "- BIN evidence: PC `0x1000` bytes 22\n"
            "- Vectors ref: `HELPER-ONE`\n"
            "<!-- SEMANTIC:contract:BEGIN -->"
            "Вход передаётся в регистре R0, выход возвращается в R0;"
            " диапазон и побочные эффекты определены."
            "<!-- SEMANTIC:contract:END -->\n"
            "<!-- SEMANTIC:algorithm:BEGIN -->"
            "1. Выполнить фиксированную операцию и вернуть результат."
            " Побочные эффекты: запись R0; RAM/XDATA/таблицы не меняются."
            "<!-- SEMANTIC:algorithm:END -->\n"
            "#### user_summary\n"
            "n/a, internal helper\n",
            encoding="utf-8",
        )
        (module / "vectors.json").write_text(
            '{"vectors":[{"id":"HELPER-ONE","oracle_status":"measured",'
            '"function_id":"MOD00_FN1000","spec_item":"SPEC-helper-1"}]}',
            encoding="utf-8",
        )
        cfg = {"functions": [{"id": "MOD00_FN1000", "entry": "0x1000", "blocks": []}]}
        tables = {"table_candidates": [{"id": "TABLE-WITHOUT-OWNER"}]}
        tiers = {
            "cfg_sha256": "AA",
            "_verified_cfg_sha256": "AA",
            "assignments": [{"function_id": "MOD00_FN1000", "tier": "A-helper"}],
        }
        return cfg, tables, spec_root, tiers

    def test_duplicate_algorithm_block_is_a_completeness_error(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            cfg, tables, spec_root, tiers = self._helper_fixture(temporary)
            spec_file = spec_root / "helpers" / "SPEC.md"
            content = spec_file.read_text(encoding="utf-8")
            end_marker = "<!-- SEMANTIC:algorithm:END -->\n"
            content = content.replace(
                end_marker,
                end_marker
                + "<!-- SEMANTIC:algorithm:BEGIN -->"
                + "1. Другой алгоритм. Побочные эффекты: нет."
                + "<!-- SEMANTIC:algorithm:END -->\n",
                1,
            )
            spec_file.write_text(content, encoding="utf-8")

            result = inspect(cfg, tables, spec_root, tiers)

        self.assertFalse(result["complete"])
        self.assertTrue(any(
            "SEMANTIC:algorithm requires one balanced marker pair"
            in error
            for error in result["errors"]
        ))

    def test_a_helper_needs_one_measured_vector_and_evidence_not_an_algorithm_branch_sweep(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            cfg, tables, spec_root, tiers = self._helper_fixture(temporary)

            result = inspect(cfg, tables, spec_root, tiers)

        self.assertTrue(result["complete"])
        self.assertEqual(result["F"], {"numerator": 1, "denominator": 1, "percent": 100.0})
        self.assertEqual(result["full_function_counts_by_tier"]["A-helper"], 1)
        self.assertFalse(any("TABLE-WITHOUT-OWNER" in error for error in result["errors"]))
        self.assertEqual(result["vector_profile_counts"]["unclassified"], 1)

    def test_trivial_a_core_needs_one_measured_vector_only_when_cfg_is_branchless(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            spec_root = Path(temporary)
            module = spec_root / "crank-sync"
            module.mkdir()
            (module / "SPEC.md").write_text(
                "---\n"
                "id: SPEC-crank-007\n"
                "module: crank-sync\n"
                "tier: A-core\n"
                "status: locked\n"
                "address_bin: 0x1000\n"
                "address_listing: 0x1000\n"
                "source_file: source/j7es.asm\n"
                "reference_name: REF_STOP\n"
                "openj7_name: MOD00_FN1000\n"
                "parent: null\n"
                "depends_on: []\n"
                "sfrs: [IEN1, P4]\n"
                "vars: [MOD00_VAR26]\n"
                "tables: []\n"
                "---\n"
                "### `SPEC-crank-007` — линейное отключение канала\n"
                "- Function ID: `MOD00_FN1000`\n"
                "- Tier: A-core\n"
                "- Status: locked\n"
                "- Complexity: trivial\n"
                "- Source evidence: source/j7es.asm:1 @ abc123\n"
                "- Listing evidence: PC `0x1000` bytes C2 BD\n"
                "- BIN evidence: PC `0x1000` bytes C2 BD\n"
                "- Vectors ref: `STOP-ONE`\n"
                "<!-- SEMANTIC:contract:BEGIN -->Входов ветви нет; "
                "определены записи SFR и RAM.<!-- SEMANTIC:contract:END -->\n"
                "<!-- SEMANTIC:algorithm:BEGIN -->1. Очистить разрешение и "
                "вернуть управление. Побочные эффекты: IEN1/RAM обновлены; "
                "ветвлений и вызовов нет.<!-- SEMANTIC:algorithm:END -->\n"
                "#### user_summary\n"
                "Линейный короткий core-path.\n",
                encoding="utf-8",
            )
            (module / "vectors.json").write_text(
                '{"vectors":[{"id":"STOP-ONE","oracle_status":"measured",'
                '"function_id":"MOD00_FN1000","spec_item":"SPEC-crank-007"}]}',
                encoding="utf-8",
            )
            cfg = {"functions": [{
                "id": "MOD00_FN1000",
                "entry": "0x1000",
                "instruction_count": 3,
                "calls": [],
                "tail_calls": [],
                "blocks": [{"id": "BB_1000", "start": "0x1000", "successors": []}],
            }]}
            tiers = {
                "cfg_sha256": "AA",
                "_verified_cfg_sha256": "AA",
                "assignments": [{"function_id": "MOD00_FN1000", "tier": "A-core"}],
            }

            result = inspect(cfg, {"table_candidates": []}, spec_root, tiers)

        self.assertTrue(result["complete"], result["errors"])
        self.assertEqual(result["F"], {"numerator": 1, "denominator": 1, "percent": 100.0})

    def test_bin_only_a_core_may_explicitly_omit_source_and_listing_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            cfg, tables, spec_root, tiers = self._helper_fixture(temporary)
            spec_file = spec_root / "helpers" / "SPEC.md"
            spec = spec_file.read_text(encoding="utf-8")
            spec = spec.replace("tier: A-helper", "tier: A-core")
            spec = spec.replace("status: reviewed", "status: locked")
            spec = spec.replace("address_listing: 0x1000", "address_listing: null")
            spec = spec.replace("source_file: source/j7es.asm", "source_file: null")
            spec = spec.replace("reference_name: REF_HELPER", "reference_name: null")
            spec = spec.replace("- Tier: A-helper", "- Tier: A-core")
            spec = spec.replace("- Status: reviewed", "- Status: locked")
            spec = spec.replace(
                "- Source evidence: pinned.asm:10 @ abc123",
                "- Evidence profile: BIN-only\n"
                "- Source evidence: not available; source body is absent.",
            )
            spec = spec.replace(
                "- Listing evidence: PC `0x1000` bytes 22",
                "- Listing evidence: not used; no listing provenance is claimed.",
            )
            spec = spec.replace(
                "- Vectors ref: `HELPER-ONE`",
                "- Vectors ref: `BIN-ONE`, `BIN-TWO`, `BIN-THREE`",
            )
            spec_file.write_text(spec, encoding="utf-8")
            vector_file = spec_root / "helpers" / "vectors.json"
            vector_file.write_text(json.dumps({"vectors": [
                {"id": f"BIN-{name}", "oracle_status": "measured",
                 "function_id": "MOD00_FN1000", "spec_item": "SPEC-helper-1"}
                for name in ("ONE", "TWO", "THREE")
            ]}), encoding="utf-8")
            tiers["assignments"][0]["tier"] = "A-core"

            result = inspect(cfg, tables, spec_root, tiers)

        self.assertTrue(result["complete"], result["errors"])
        self.assertEqual(result["F"], {"numerator": 1, "denominator": 1, "percent": 100.0})

    def test_g2_scope_exclusions_leave_both_f_sides(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            cfg, tables, spec_root, tiers = self._helper_fixture(temporary)
            spec_file = spec_root / "helpers" / "SPEC.md"
            first_item = spec_file.read_text(encoding="utf-8")
            second_item = (
                first_item
                .replace("SPEC-helper-1", "SPEC-helper-2")
                .replace("HELPER-ONE", "HELPER-TWO")
                .replace("MOD00_FN1000", "MOD00_FN1001")
                .replace("0x1000", "0x1002")
            )
            spec_file.write_text(first_item + "\n" + second_item, encoding="utf-8")

            vector_file = spec_root / "helpers" / "vectors.json"
            vectors = json.loads(vector_file.read_text(encoding="utf-8"))
            vectors["vectors"].append({
                "id": "HELPER-TWO",
                "oracle_status": "measured",
                "function_id": "MOD00_FN1001",
                "spec_item": "SPEC-helper-2",
            })
            vector_file.write_text(json.dumps(vectors), encoding="utf-8")

            second_function = dict(cfg["functions"][0])
            second_function.update({"id": "MOD00_FN1001", "entry": "0x1002"})
            second_function["blocks"] = []
            cfg["functions"].append(second_function)
            tiers["assignments"].append({
                "function_id": "MOD00_FN1001",
                "tier": "A-helper",
            })

            result = inspect(
                cfg,
                tables,
                spec_root,
                tiers,
                g2_scope={
                    "excluded_function_ids": ["MOD00_FN1000"],
                    "exclusion_basis_by_id": {"MOD00_FN1000": ["OQ-TEST-001"]},
                },
            )

        self.assertTrue(result["complete"], result["errors"])
        self.assertEqual(result["F"], {"numerator": 1, "denominator": 1, "percent": 100.0})
        self.assertEqual(result["g2_excluded_function_ids"], ["MOD00_FN1000"])
        self.assertEqual(result["g2_excluded_full_function_ids"], ["MOD00_FN1000"])
        self.assertEqual(result["g2_excluded_incomplete_function_ids"], [])
        self.assertEqual(
            result["g2_exclusion_audit"],
            [{
                "function_id": "MOD00_FN1000",
                "basis_oq_ids": ["OQ-TEST-001"],
                "full_spec_contract": True,
                "counted_in_f_numerator": False,
                "excluded_from_f_denominator": True,
                "incomplete_findings": [],
            }],
        )
        self.assertEqual(
            sum(result["vector_profile_counts_by_function"]["MOD00_FN1001"].values()),
            1,
        )

    def test_primary_openj7_name_is_not_compared_with_every_linked_cfg_function(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            cfg, tables, spec_root, tiers = self._helper_fixture(temporary)
            spec_file = spec_root / "helpers" / "SPEC.md"
            content = spec_file.read_text(encoding="utf-8").replace(
                "- Function ID: `MOD00_FN1000`\n",
                "- CFG Functions: `MOD00_FN1000`, `MOD00_FN1001`\n"
                "- Function ID: `MOD00_FN1000`\n",
            )
            spec_file.write_text(content, encoding="utf-8")
            vector_file = spec_root / "helpers" / "vectors.json"
            vector_file.write_text(
                vector_file.read_text(encoding="utf-8").replace(
                    '"function_id":"MOD00_FN1000"',
                    '"function_id":"MOD00_FN1000","function_ids":["MOD00_FN1001"]',
                ),
                encoding="utf-8",
            )
            cfg["functions"].append(
                {"id": "MOD00_FN1001", "entry": "0x1000", "blocks": []}
            )
            tiers["assignments"].append(
                {"function_id": "MOD00_FN1001", "tier": "A-helper"}
            )

            result = inspect(cfg, tables, spec_root, tiers)

        self.assertFalse(any("openj7_name does not match Function ID" in error for error in result["errors"]))

    def test_a_helper_without_bin_evidence_does_not_count_toward_f(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            cfg, tables, spec_root, tiers = self._helper_fixture(temporary)
            spec_file = spec_root / "helpers" / "SPEC.md"
            spec_file.write_text(
                spec_file.read_text(encoding="utf-8").replace(
                    "- BIN evidence: PC `0x1000` bytes 22\n", ""
                ),
                encoding="utf-8",
            )

            result = inspect(cfg, tables, spec_root, tiers)

        self.assertFalse(result["complete"])
        self.assertEqual(result["F"]["numerator"], 0)
        self.assertTrue(any("missing BIN evidence" in error for error in result["errors"]))

    def test_a_helper_without_item_frontmatter_does_not_count_toward_f(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            cfg, tables, spec_root, tiers = self._helper_fixture(temporary)
            spec_file = spec_root / "helpers" / "SPEC.md"
            contents = spec_file.read_text(encoding="utf-8")
            contents = contents[contents.index("### `SPEC-helper-1`"):]
            spec_file.write_text(contents, encoding="utf-8")

            result = inspect(cfg, tables, spec_root, tiers)

        self.assertFalse(result["complete"])
        self.assertEqual(result["F"]["numerator"], 0)
        self.assertTrue(any("incomplete YAML frontmatter" in error for error in result["errors"]))


if __name__ == "__main__":
    unittest.main()
