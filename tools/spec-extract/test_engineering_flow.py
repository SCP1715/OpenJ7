import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from pycparser import c_ast, c_parser

from engineering_flow import CFlow, read_math_flows, render_reference_pages


class EngineeringFlowTests(unittest.TestCase):
    def test_nested_arithmetic_and_bitwise_operations_are_distinct(self):
        tree = c_parser.CParser().parse("int demo(int a,int b,int c,int d) { return ((a+b)*c)|d; }")
        function = next(node for node in tree.ext if isinstance(node, c_ast.FuncDef))
        flow = CFlow(function, "demo.c", 0).build()
        labels = [node["label"] for node in flow.nodes]
        self.assertEqual(labels, ["demo", "t1 = a + b", "t2 = t1 * c", "t3 = t2 | d", "return t3"])
        self.assertEqual([(a, b) for a, b, _ in flow.edges], [("N0", "N1"), ("N1", "N2"), ("N2", "N3"), ("N3", "N4")])

    def test_real_functions_expose_operations_branches_and_calls(self):
        root = Path(__file__).resolve().parents[2]
        flows = {flow.function.decl.name: flow for flow in read_math_flows(root)}
        absolute = flows["openj7_abs_signed_byte_bits"]
        labels = [node["label"] for node in absolute.nodes]
        self.assertTrue(any(" & " in label for label in labels))
        self.assertTrue(any("~" in label for label in labels))
        self.assertEqual({edge[2] for edge in absolute.edges} & {"Да", "Нет"}, {"Да", "Нет"})
        calls = {node["call"] for node in flows["openj7_scale_event_interval"].nodes if node["call"]}
        self.assertEqual(calls, {"openj7_double_u16_saturating", "openj7_multiply_u16_u8_q8"})

    def test_short_circuit_is_rejected_instead_of_reordered(self):
        tree = c_parser.CParser().parse("int demo(int a,int b) { return a && b; }")
        with self.assertRaisesRegex(ValueError, "short-circuit"):
            CFlow(tree.ext[0], "demo.c", 0).build()

    def test_reference_branch_and_call_links_follow_cfg(self):
        first = {"id": "MOD00_FN0100", "entry": "0x0100", "blocks": [
            {"start": "0x0100", "end_exclusive": "0x0102", "instructions": ["0x0100"],
             "successors": [{"kind": "branch", "to": "0x0104"}, {"kind": "fallthrough", "to": "0x0102"}]},
            {"start": "0x0102", "end_exclusive": "0x0104", "instructions": ["0x0102"],
             "successors": [{"kind": "call", "to": "0x0200"}, {"kind": "fallthrough", "to": "0x0104"}]},
            {"start": "0x0104", "end_exclusive": "0x0105", "instructions": ["0x0104"], "successors": []}]}
        second = {"id": "MOD00_FN0200", "entry": "0x0200", "blocks": [
            {"start": "0x0200", "end_exclusive": "0x0201", "instructions": ["0x0200"], "successors": []}]}
        def row(mnemonic, operands, flow, targets):
            return {"mnemonic": mnemonic, "operands": operands, "flow": flow, "targets": targets,
                    "bytes": "00", "direct_access": "[]"}
        disasm = {0x100: row("JZ", "0x0104", "conditional", "[260]"),
                  0x102: row("LCALL", "0x0200", "call", "[512]"),
                  0x104: row("RET", "", "return", "[]"), 0x200: row("RET", "", "return", "[]")}
        cfg = {"functions": [first, second], "call_graph": {"edges": [
            {"from": first["id"], "to": second["id"], "kind": "call"}]}}
        item = SimpleNamespace(item_id="SPEC-test-001", metadata={"openj7_name": first["id"]}, body="CFG branch scope: `0x0102..0x0104`")
        with tempfile.TemporaryDirectory() as temporary:
            site = Path(temporary)
            (site / "diagrams").mkdir()
            functions, items = render_reference_pages(site, [item], cfg, disasm, {}, lambda _: "<html><body>", languages=("ru",))
            content = (site / "ru" / functions[first["id"]]).read_bytes().decode("cp1251")
            self.assertIn('href="ref-0100-000.html#bb-0104"', content)
            self.assertIn('href="ref-0100-000.html#bb-0102"', content)
            self.assertIn('href="ref-0200-000.html"', content)
            self.assertEqual(items[item.item_id], "ref-0100-000.html#bb-0102")
            callee = (site / "ru" / functions[second["id"]]).read_bytes().decode("cp1251")
            self.assertIn('href="ref-0100-000.html"', callee)


if __name__ == "__main__":
    unittest.main()
