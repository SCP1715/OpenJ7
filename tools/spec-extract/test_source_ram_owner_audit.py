"""Regression tests for conservative RAM source-to-CFG owner mapping."""

import unittest

from source_ram_owner_audit import build


def _cfg(owners):
    return {
        "functions": [{
            "id": "FN_ROOT",
            "entry": "0x1000",
            "calls": [],
            "vector_roots": ["0x0000"],
        }],
        "instruction_owner": {
            f"0x{address:04X}": ["FN_ROOT"] for address in owners
        },
    }


def _xref(symbols=None, macros=None):
    return {
        "schema": "test-source-xref",
        "symbols": symbols or [],
        "macro_expansion_references": macros or [],
    }


def _instruction(address, statement, opcode):
    return {"address": address, "source_statement": statement, "bytes": bytes(opcode)}


def _disasm(address, opcode):
    return {"address": address, "bytes": list(opcode)}


class SourceRamOwnerAuditTests(unittest.TestCase):
    def test_direct_reference_maps_only_after_reference_byte_match(self):
        opcode = [0x75, 0x20, 0x01]
        xref = _xref([{
            "name": "RAM_20",
            "value": 0x20,
            "references": [{
                "file": "j7es.asm",
                "line": 10,
                "label": "ENTRY",
                "mnemonic": "mov",
                "operand": "RAM_20",
                "access": "write",
                "bit_index": None,
                "macro_definition": False,
            }],
        }])

        result = build(
            _cfg([0x1000]), xref,
            [_instruction(0x1000, "MOV RAM_20,#0x01", opcode)],
            [{"assembled_address": 0x1000, "label": "ENTRY"}],
            {0x1000: opcode[0], 0x1001: opcode[1], 0x1002: opcode[2]},
            [_disasm(0x1000, opcode)],
        )

        self.assertEqual(result["mapped_reference_count"], 1)
        cell = result["memory_cells"][0]
        self.assertEqual(cell["writer_function_ids"], ["FN_ROOT"])
        self.assertEqual(cell["writer_root_contexts"], ["reset"])
        self.assertEqual(cell["reader_root_contexts"], [])
        self.assertEqual(cell["root_contexts"], ["reset"])
        self.assertFalse(cell["cross_root_dataflow_candidate"])
        self.assertEqual(cell["references"][0]["mapping_status"], "function-mapped")

    def test_multiple_cfg_owners_are_counted_as_ambiguous_not_unique(self):
        opcode = [0x75, 0x20, 0x01]
        cfg = _cfg([0x1000])
        cfg["functions"].append({
            "id": "FN_OTHER",
            "entry": "0x2000",
            "calls": [],
            "vector_roots": [],
        })
        cfg["instruction_owner"]["0x1000"] = ["FN_ROOT", "FN_OTHER"]
        xref = _xref([{
            "name": "RAM_20",
            "value": 0x20,
            "references": [{
                "file": "j7es.asm",
                "line": 10,
                "label": "ENTRY",
                "mnemonic": "mov",
                "operand": "RAM_20",
                "access": "write",
                "bit_index": None,
                "macro_definition": False,
            }],
        }])

        result = build(
            cfg, xref,
            [_instruction(0x1000, "MOV RAM_20,#0x01", opcode)],
            [{"assembled_address": 0x1000, "label": "ENTRY"}],
            {0x1000: opcode[0], 0x1001: opcode[1], 0x1002: opcode[2]},
            [_disasm(0x1000, opcode)],
        )

        reference = result["memory_cells"][0]["references"][0]
        self.assertEqual(result["mapped_reference_count"], 1)
        self.assertEqual(result["unique_owner_reference_count"], 0)
        self.assertEqual(result["ambiguous_owner_reference_count"], 1)
        self.assertEqual(result["unmapped_reference_count"], 0)
        self.assertEqual(reference["mapping_status"], "multi-function-ambiguous")

    def test_direct_reference_matches_reference_access_role(self):
        write_opcode = [0x88, 0x20]
        read_opcode = [0xE5, 0x20]
        xref = _xref([{
            "name": "RAM_20",
            "value": 0x20,
            "references": [
                {
                    "file": "j7es.asm",
                    "line": 10,
                    "label": "ENTRY",
                    "mnemonic": "mov",
                    "operand": "RAM_20",
                    "access": "write",
                    "bit_index": None,
                    "macro_definition": False,
                },
                {
                    "file": "j7es.asm",
                    "line": 11,
                    "label": "ENTRY",
                    "mnemonic": "mov",
                    "operand": "RAM_20",
                    "access": "read",
                    "bit_index": None,
                    "macro_definition": False,
                },
            ],
        }])
        write_row = _disasm(0x1000, write_opcode)
        write_row["direct_access"] = [{
            "address": 0x20, "mode": "W", "kind": "byte",
        }]
        read_row = _disasm(0x1002, read_opcode)
        read_row["direct_access"] = [{
            "address": 0x20, "mode": "R", "kind": "byte",
        }]

        result = build(
            _cfg([0x1000, 0x1002]), xref,
            [
                _instruction(0x1000, "MOV RAM_20,R0", write_opcode),
                _instruction(0x1002, "MOV A,RAM_20", read_opcode),
            ],
            [{"assembled_address": 0x1000, "label": "ENTRY"}],
            {
                0x1000: write_opcode[0], 0x1001: write_opcode[1],
                0x1002: read_opcode[0], 0x1003: read_opcode[1],
            },
            [write_row, read_row],
        )

        references = result["memory_cells"][0]["references"]
        self.assertEqual(references[0]["listing_candidate_pcs"], ["0x1000"])
        self.assertEqual(references[0]["candidate_pcs"], ["0x1000"])
        self.assertEqual(references[1]["listing_candidate_pcs"], ["0x1002"])
        self.assertEqual(references[1]["candidate_pcs"], ["0x1002"])

    def test_reader_and_writer_root_contexts_are_kept_separate(self):
        cfg = _cfg([0x1000, 0x2000])
        cfg["functions"].append({
            "id": "FN_ISR",
            "entry": "0x2000",
            "calls": [],
            "vector_roots": ["0x001B"],
        })
        cfg["instruction_owner"]["0x2000"] = ["FN_ISR"]
        write_opcode = [0x75, 0x20, 0x01]
        read_opcode = [0xE5, 0x20]
        xref = _xref([{
            "name": "RAM_20",
            "value": 0x20,
            "references": [
                {
                    "file": "j7es.asm", "line": 10, "label": "ENTRY",
                    "mnemonic": "mov", "operand": "RAM_20",
                    "access": "write", "bit_index": None,
                    "macro_definition": False,
                },
                {
                    "file": "j7es.asm", "line": 20, "label": "ISR",
                    "mnemonic": "mov", "operand": "A,RAM_20",
                    "access": "read", "bit_index": None,
                    "macro_definition": False,
                },
            ],
        }])

        result = build(
            cfg, xref,
            [
                _instruction(0x1000, "MOV RAM_20,#0x01", write_opcode),
                _instruction(0x2000, "MOV A,RAM_20", read_opcode),
            ],
            [
                {"assembled_address": 0x1000, "label": "ENTRY"},
                {"assembled_address": 0x2000, "label": "ISR"},
            ],
            {
                0x1000: write_opcode[0], 0x1001: write_opcode[1],
                0x1002: write_opcode[2], 0x2000: read_opcode[0],
                0x2001: read_opcode[1],
            },
            [_disasm(0x1000, write_opcode), _disasm(0x2000, read_opcode)],
        )

        cell = result["memory_cells"][0]
        self.assertEqual(cell["reader_root_contexts"], ["vector:0x001B"])
        self.assertEqual(cell["writer_root_contexts"], ["reset"])
        self.assertTrue(cell["reset_and_interrupt_root_candidate"])
        self.assertTrue(cell["cross_root_dataflow_candidate"])
        self.assertEqual(
            cell["cross_root_handoff_directions"], ["reset-write-to-interrupt-read"]
        )
        self.assertEqual(result["reset_and_interrupt_root_candidate_count"], 1)
        self.assertEqual(result["cross_root_dataflow_candidate_count"], 1)

    def test_tail_call_transfers_interrupt_root_context(self):
        cfg = _cfg([0x1000, 0x3000])
        cfg["functions"][0]["calls"] = []
        cfg["functions"].append({
            "id": "FN_ISR",
            "entry": "0x2000",
            "calls": [],
            "tail_calls": ["0x3000"],
            "vector_roots": ["0x001B"],
        })
        cfg["functions"].append({
            "id": "FN_TAIL_TARGET",
            "entry": "0x3000",
            "calls": [],
            "tail_calls": [],
            "vector_roots": [],
        })
        cfg["instruction_owner"]["0x2000"] = ["FN_ISR"]
        cfg["instruction_owner"]["0x3000"] = ["FN_TAIL_TARGET"]

        write_opcode = [0x75, 0x20, 0x01]
        read_opcode = [0xE5, 0x20]
        xref = _xref([{
            "name": "RAM_20",
            "value": 0x20,
            "references": [
                {
                    "file": "j7es.asm", "line": 10, "label": "ENTRY",
                    "mnemonic": "mov", "operand": "RAM_20",
                    "access": "write", "bit_index": None,
                    "macro_definition": False,
                },
                {
                    "file": "j7es.asm", "line": 20, "label": "TAIL_TARGET",
                    "mnemonic": "mov", "operand": "A,RAM_20",
                    "access": "read", "bit_index": None,
                    "macro_definition": False,
                },
            ],
        }])

        result = build(
            cfg, xref,
            [
                _instruction(0x1000, "MOV RAM_20,#0x01", write_opcode),
                _instruction(0x3000, "MOV A,RAM_20", read_opcode),
            ],
            [
                {"assembled_address": 0x1000, "label": "ENTRY"},
                {"assembled_address": 0x3000, "label": "TAIL_TARGET"},
            ],
            {
                0x1000: write_opcode[0], 0x1001: write_opcode[1],
                0x1002: write_opcode[2], 0x3000: read_opcode[0],
                0x3001: read_opcode[1],
            },
            [_disasm(0x1000, write_opcode), _disasm(0x3000, read_opcode)],
        )

        cell = result["memory_cells"][0]
        self.assertEqual(cell["reader_root_contexts"], ["vector:0x001B"])
        self.assertEqual(
            cell["cross_root_handoff_directions"], ["reset-write-to-interrupt-read"]
        )

    def test_direct_byte_in_register_bank_range_is_shared_storage(self):
        cfg = _cfg([0x1000, 0x2000])
        cfg["functions"].append({
            "id": "FN_ISR",
            "entry": "0x2000",
            "calls": [],
            "vector_roots": ["0x001B"],
        })
        cfg["instruction_owner"]["0x2000"] = ["FN_ISR"]
        write_opcode = [0x75, 0x00, 0x01]
        read_opcode = [0xE5, 0x00]
        xref = _xref([{
            "name": "RAM_0",
            "value": 0x00,
            "references": [
                {
                    "file": "j7es.asm", "line": 10, "label": "ENTRY",
                    "mnemonic": "mov", "operand": "RAM_0",
                    "access": "write", "bit_index": None,
                    "macro_definition": False,
                },
                {
                    "file": "j7es.asm", "line": 20, "label": "ISR",
                    "mnemonic": "mov", "operand": "A,RAM_0",
                    "access": "read", "bit_index": None,
                    "macro_definition": False,
                },
            ],
        }])

        result = build(
            cfg, xref,
            [
                _instruction(0x1000, "MOV RAM_0,#0x01", write_opcode),
                _instruction(0x2000, "MOV A,RAM_0", read_opcode),
            ],
            [
                {"assembled_address": 0x1000, "label": "ENTRY"},
                {"assembled_address": 0x2000, "label": "ISR"},
            ],
            {
                0x1000: write_opcode[0], 0x1001: write_opcode[1],
                0x1002: write_opcode[2], 0x2000: read_opcode[0],
                0x2001: read_opcode[1],
            },
            [_disasm(0x1000, write_opcode), _disasm(0x2000, read_opcode)],
        )

        cell = result["memory_cells"][0]
        self.assertIn("fixed direct internal-RAM byte", cell["addressing_note"])
        self.assertTrue(cell["reset_and_interrupt_root_candidate"])
        self.assertTrue(cell["cross_root_dataflow_candidate"])
        self.assertEqual(
            cell["cross_root_handoff_directions"], ["reset-write-to-interrupt-read"]
        )
        self.assertEqual(result["reset_and_interrupt_root_candidate_count"], 1)

    def test_macro_expansion_requires_active_matching_statement_in_callsite_owner(self):
        call_opcode = [0x00]
        branch_opcode = [0x30, 0x09, 0x0B]
        macro = {
            "symbol": "RAM_21",
            "value": 0x21,
            "access": "read",
            "bit_index": 1,
            "callsite": {
                "file": "j7es.asm",
                "line": 20,
                "label": "CALLER",
                "statement": "SAMPLE_MACRO",
            },
            "macro_chain": ["SAMPLE_MACRO"],
            "expanded_statement": {
                "file": "macros.asm",
                "line": 4,
                "mnemonic": "jnb",
                "operand": "RAM_21.1",
            },
        }

        result = build(
            _cfg([0x1000, 0x1003]), _xref(macros=[macro]),
            [
                _instruction(0x1000, "NOP", call_opcode),
                _instruction(0x1003, "JNB RAM_21.1,0x1010", branch_opcode),
            ],
            [{"assembled_address": 0x1000, "label": "CALLER"}],
            {
                0x1000: call_opcode[0],
                0x1003: branch_opcode[0],
                0x1004: branch_opcode[1],
                0x1005: branch_opcode[2],
            },
            [_disasm(0x1000, call_opcode), _disasm(0x1003, branch_opcode)],
        )

        self.assertEqual(result["mapped_reference_count"], 1)
        reference = result["memory_cells"][0]["references"][0]
        self.assertEqual(reference["provenance"], "active-macro-expansion-candidate")
        self.assertEqual(reference["function_ids"], ["FN_ROOT"])
        self.assertEqual(reference["bit_address"], 9)
        self.assertEqual(
            reference["mapping_basis"], "callsite-function+expanded-statement"
        )

    def test_macro_definition_entry_owner_takes_precedence_over_relocated_callsite(self):
        call_opcode = [0x00]
        branch_opcode = [0x30, 0x09, 0x0B]
        cfg = _cfg([0x1000, 0x2000])
        cfg["functions"][0]["id"] = "FN_CALLSITE"
        cfg["functions"].append({
            "id": "FN_MACRO_BODY",
            "entry": "0x2000",
            "calls": [],
            "vector_roots": ["0x0023"],
        })
        cfg["instruction_owner"]["0x1000"] = ["FN_CALLSITE"]
        cfg["instruction_owner"]["0x2000"] = ["FN_MACRO_BODY"]
        macro = {
            "symbol": "RAM_21",
            "value": 0x21,
            "access": "read",
            "bit_index": 1,
            "callsite": {
                "file": "j7es.asm", "line": 20,
                "label": "CALLER", "statement": "SAMPLE_MACRO",
            },
            "macro_chain": ["SAMPLE_MACRO"],
            "definition_entry_label": "MACRO_BODY_ENTRY",
            "expanded_statement": {
                "file": "macros.asm", "line": 4,
                "mnemonic": "jnb", "operand": "RAM_21.1",
            },
        }

        result = build(
            cfg, _xref(macros=[macro]),
            [
                _instruction(0x1000, "NOP", call_opcode),
                _instruction(0x2000, "JNB RAM_21.1,0x200D", branch_opcode),
            ],
            [
                {"assembled_address": 0x1000, "label": "CALLER"},
                {"assembled_address": 0x2000, "label": "MACRO_BODY_ENTRY"},
            ],
            {
                0x1000: call_opcode[0],
                0x2000: branch_opcode[0],
                0x2001: branch_opcode[1],
                0x2002: branch_opcode[2],
            },
            [_disasm(0x1000, call_opcode), _disasm(0x2000, branch_opcode)],
        )

        reference = result["memory_cells"][0]["references"][0]
        self.assertEqual(reference["function_ids"], ["FN_MACRO_BODY"])
        self.assertEqual(reference["root_contexts"], ["vector:0x0023"])
        self.assertEqual(
            reference["mapping_basis"],
            "definition-entry-function+expanded-statement",
        )

    def test_byte_mismatch_does_not_assign_a_function_owner(self):
        reference_opcode = [0x75, 0x20, 0x01]
        candidate_opcode = [0x75, 0x20, 0x02]
        xref = _xref([{
            "name": "RAM_20",
            "value": 0x20,
            "references": [{
                "file": "j7es.asm",
                "line": 10,
                "label": "ENTRY",
                "mnemonic": "mov",
                "operand": "RAM_20",
                "access": "write",
                "bit_index": None,
                "macro_definition": False,
            }],
        }])

        result = build(
            _cfg([0x1000]), xref,
            [_instruction(0x1000, "MOV RAM_20,#0x01", candidate_opcode)],
            [{"assembled_address": 0x1000, "label": "ENTRY"}],
            {0x1000: candidate_opcode[0], 0x1001: candidate_opcode[1], 0x1002: candidate_opcode[2]},
            [_disasm(0x1000, reference_opcode)],
        )

        reference = result["memory_cells"][0]["references"][0]
        self.assertEqual(result["unmapped_reference_count"], 1)
        self.assertEqual(reference["function_ids"], [])
        self.assertEqual(reference["listing_candidate_pcs"], ["0x1000"])
        self.assertEqual(reference["unmapped_reason"], "instruction-byte-mismatch")

    def test_reference_bytes_can_be_verified_outside_reachable_disassembly(self):
        opcode = [0x05, 0x51]
        xref = _xref([{
            "name": "RAM_51",
            "value": 0x51,
            "references": [{
                "file": "j7es.asm",
                "line": 10,
                "label": "ENTRY",
                "mnemonic": "inc",
                "operand": "RAM_51",
                "access": "read-write",
                "bit_index": None,
                "macro_definition": False,
            }],
        }])
        reference_bin = bytes(0x1000) + bytes(opcode)

        result = build(
            _cfg([]), xref,
            [_instruction(0x1000, "INC RAM_51", opcode)],
            [{"assembled_address": 0x1000, "label": "ENTRY"}],
            {0x1000: opcode[0], 0x1001: opcode[1]},
            [],
            reference_bin,
        )

        reference = result["memory_cells"][0]["references"][0]
        self.assertEqual(reference["candidate_pcs"], ["0x1000"])
        self.assertEqual(reference["function_ids"], [])
        self.assertEqual(reference["mapping_status"], "unmapped")
        self.assertEqual(reference["unmapped_reason"], "cfg-owner-not-found")
        self.assertEqual(result["unmapped_reason_counts"], {"cfg-owner-not-found": 1})

    def test_active_label_without_statement_match_has_distinct_reason(self):
        xref = _xref([{
            "name": "RAM_22",
            "value": 0x22,
            "references": [{
                "file": "j7es.asm",
                "line": 10,
                "label": "ENTRY",
                "mnemonic": "mov",
                "operand": "RAM_22",
                "access": "write",
                "bit_index": None,
                "macro_definition": False,
            }],
        }])

        result = build(
            _cfg([0x1000]), xref,
            [_instruction(0x1000, "MOV A,#0x22", [0x74, 0x22])],
            [{"assembled_address": 0x1000, "label": "ENTRY"}],
            {0x1000: 0x74, 0x1001: 0x22},
            [_disasm(0x1000, [0x74, 0x22])],
        )

        reference = result["memory_cells"][0]["references"][0]
        self.assertEqual(reference["label_candidate_pcs"], ["0x1000"])
        self.assertEqual(reference["listing_candidate_pcs"], [])
        self.assertEqual(reference["unmapped_reason"], "active-label-no-statement-match")
        self.assertEqual(
            result["unmapped_reason_counts"], {"active-label-no-statement-match": 1}
        )
        self.assertEqual(
            result["unmapped_by_source_file"],
            {"j7es.asm": {"active-label-no-statement-match": 1}},
        )

    def test_source_label_can_restrict_fallback_to_its_cfg_function(self):
        label_opcode = [0x00]
        reference_opcode = [0x75, 0x20, 0x01]
        xref = _xref([{
            "name": "RAM_20",
            "value": 0x20,
            "references": [{
                "file": "j7es.asm",
                "line": 12,
                "label": "ENTRY",
                "mnemonic": "mov",
                "operand": "RAM_20",
                "access": "write",
                "bit_index": None,
                "macro_definition": False,
            }],
        }])

        result = build(
            _cfg([0x1000, 0x1010]), xref,
            [
                _instruction(0x1000, "NOP", label_opcode),
                _instruction(0x1010, "MOV RAM_20,#0x01", reference_opcode),
            ],
            [
                {"assembled_address": 0x1000, "label": "ENTRY"},
                {"assembled_address": 0x1005, "label": "MACRO_LOCAL"},
            ],
            {
                0x1000: label_opcode[0],
                0x1010: reference_opcode[0],
                0x1011: reference_opcode[1],
                0x1012: reference_opcode[2],
            },
            [
                _disasm(0x1000, label_opcode),
                _disasm(0x1010, reference_opcode),
            ],
        )

        reference = result["memory_cells"][0]["references"][0]
        self.assertEqual(result["mapped_reference_count"], 1)
        self.assertEqual(reference["mapping_basis"], "label-function+statement")
        self.assertEqual(reference["candidate_pcs"], ["0x1010"])
        self.assertEqual(reference["function_ids"], ["FN_ROOT"])

    def test_absent_listing_label_has_distinct_reason(self):
        xref = _xref([{
            "name": "RAM_22",
            "value": 0x22,
            "references": [{
                "file": "j7es.asm", "line": 10, "label": "OMITTED",
                "mnemonic": "mov", "operand": "RAM_22",
                "access": "write", "bit_index": None,
                "macro_definition": False,
            }],
        }])
        result = build(
            _cfg([0x1000]), xref,
            [_instruction(0x1000, "MOV RAM_22,#0x01", [0x75, 0x22, 0x01])],
            [],
            {0x1000: 0x75, 0x1001: 0x22, 0x1002: 0x01},
            [_disasm(0x1000, [0x75, 0x22, 0x01])],
        )

        reference = result["memory_cells"][0]["references"][0]
        self.assertEqual(reference["label_candidate_pcs"], [])
        self.assertEqual(reference["unmapped_reason"], "no-active-listing-label")

    def test_immediate_address_constant_is_not_counted_as_memory_access(self):
        xref = _xref([{
            "name": "RAM_22",
            "value": 0x22,
            "references": [{
                "file": "j7es.asm",
                "line": 10,
                "label": "ENTRY",
                "mnemonic": "mov",
                "operand": "#RAM_22",
                "access": "read",
                "bit_index": None,
                "macro_definition": False,
            }],
        }])

        result = build(
            _cfg([0x1000]), xref,
            [_instruction(0x1000, "MOV A,#RAM_22", [0x74, 0x22])],
            [{"assembled_address": 0x1000, "label": "ENTRY"}],
            {0x1000: 0x74, 0x1001: 0x22},
            [_disasm(0x1000, [0x74, 0x22])],
        )

        self.assertEqual(result["reference_count"], 0)
        self.assertEqual(result["ignored_nonmemory_reference_count"], 1)


if __name__ == "__main__":
    unittest.main()
