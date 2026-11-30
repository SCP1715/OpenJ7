"""Проверяет различение byte-address и bit-address в xref."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from source_xref import (
    extract,
    load_symbols,
    macro_expansion_references,
    numeric_address_aliases,
    render_bit_report,
)


def ref(bit_index: int | None, bit_address: int | None = None) -> dict:
    return {
        "bit_index": bit_index,
        "bit_address": bit_address,
        "file": "fixture.asm",
        "line": 1,
        "label": "FIXTURE",
        "mnemonic": "mov",
        "operand": "RAM",
        "access": "read",
        "macro_definition": False,
    }


class NumericAddressAliasTests(unittest.TestCase):
    def test_reports_equal_numeric_byte_and_bit_addresses_as_distinct(self) -> None:
        result = {
            "source_root": "fixture",
            "ram_map_sha256": "HASH",
            "symbols": [
                {
                    "name": "RAM_2A",
                    "value": 0x2A,
                    "value_hex": "0x2A",
                    "references": [ref(1, 0x51)],
                },
                {
                    "name": "RAM_51",
                    "value": 0x51,
                    "value_hex": "0x51",
                    "references": [ref(None)],
                },
            ],
        }

        self.assertEqual(
            numeric_address_aliases(result),
            [{
                "numeric_value": 0x51,
                "byte_symbols": ["RAM_51"],
                "bit_symbols": ["RAM_2A.1"],
            }],
        )
        report = render_bit_report(result)
        self.assertIn("`RAM_51`", report)
        self.assertIn("`RAM_2A.1`", report)
        self.assertIn("`0x51`", report)

    def test_does_not_report_noncolliding_namespaces(self) -> None:
        result = {
            "source_root": "fixture",
            "ram_map_sha256": "HASH",
            "symbols": [
                {
                    "name": "RAM_2A",
                    "value": 0x2A,
                    "value_hex": "0x2A",
                    "references": [ref(1, 0x51)],
                },
                {
                    "name": "RAM_52",
                    "value": 0x52,
                    "value_hex": "0x52",
                    "references": [ref(None)],
                },
            ],
        }

        self.assertEqual(numeric_address_aliases(result), [])


class MacroExpansionXrefTests(unittest.TestCase):
    def test_macro_call_does_not_replace_the_enclosing_source_label(self) -> None:
        with TemporaryDirectory() as temporary:
            source_root = Path(temporary)
            (source_root / "j7es_ram.asm").write_text(
                "FLAG equ 20h\n", encoding="utf-8"
            )
            (source_root / "fixture.asm").write_text(
                "READ_BYTE MACRO\n"
                "    MOV A, FLAG\n"
                "ENDM\n"
                "ENTRY:\n"
                "    READ_BYTE\n"
                "    MOV R0, FLAG\n",
                encoding="utf-8",
            )

            result = extract(source_root, source_root / "j7es_ram.asm")

        references = next(
            symbol["references"] for symbol in result["symbols"]
            if symbol["name"] == "FLAG"
        )
        direct = next(reference for reference in references if not reference["macro_definition"])
        self.assertEqual(direct["line"], 6)
        self.assertEqual(direct["label"], "ENTRY")

    def test_nested_macro_xref_resolves_callsite_and_ram_operand(self) -> None:
        with TemporaryDirectory() as temporary:
            source_root = Path(temporary)
            (source_root / "j7es_ram.asm").write_text(
                "FLAG equ 20h\n", encoding="utf-8"
            )
            (source_root / "fixture.asm").write_text(
                "READ_BYTE MACRO ARG\n"
                "READ_BYTE_ENTRY:\n"
                "    MOV A, ARG\n"
                "ENDM\n"
                "WRAP_READ MACRO ARG\n"
                "    READ_BYTE ARG\n"
                "ENDM\n"
                "ENTRY:\n"
                "    WRAP_READ FLAG\n",
                encoding="utf-8",
            )

            result = extract(source_root, source_root / "j7es_ram.asm")

        references = result["macro_expansion_references"]
        self.assertEqual(result["macro_expansion_reference_count"], 1)
        self.assertEqual(references[0]["symbol"], "FLAG")
        self.assertEqual(references[0]["access"], "read")
        self.assertEqual(references[0]["macro_chain"], ["WRAP_READ", "READ_BYTE"])
        self.assertEqual(references[0]["definition_entry_label"], "READ_BYTE_ENTRY")
        self.assertEqual(references[0]["callsite"]["line"], 9)
        self.assertEqual(references[0]["callsite"]["label"], "ENTRY")
        self.assertEqual(references[0]["expanded_statement"]["operand"], "FLAG")

    def test_macro_conditionals_are_not_silently_selected(self) -> None:
        with TemporaryDirectory() as temporary:
            source_root = Path(temporary)
            (source_root / "j7es_ram.asm").write_text(
                "LOW_FLAG equ 20h\nHIGH_FLAG equ 21h\n", encoding="utf-8"
            )
            (source_root / "fixture.asm").write_text(
                "READ_SELECTED MACRO\n"
                "    IF SELECT_LOW\n"
                "        MOV A, LOW_FLAG\n"
                "    ELSE\n"
                "        MOV A, HIGH_FLAG\n"
                "    ENDIF\n"
                "ENDM\n"
                "ENTRY:\n"
                "    READ_SELECTED\n",
                encoding="utf-8",
            )

            symbols = load_symbols(source_root / "j7es_ram.asm")
            references = macro_expansion_references(source_root, symbols)

        self.assertEqual(
            {item["symbol"] for item in references}, {"LOW_FLAG", "HIGH_FLAG"}
        )


if __name__ == "__main__":
    unittest.main()
