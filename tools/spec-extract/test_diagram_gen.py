from __future__ import annotations

import tempfile
import unittest
import re
import xml.etree.ElementTree as ET
from unittest.mock import patch
from pathlib import Path

from diagram_gen import (
    SpecItem,
    WIDE_DIAGRAM_SPLIT_AFTER,
    read_items,
    generate,
    render_mermaid,
    render_linear_snake_svg,
    render_branched_snake_svg,
    split_mermaid,
)


class DiagramGenTests(unittest.TestCase):
    def test_snake_preserves_linear_nodes_edges_and_alternates_rows(self) -> None:
        declarations = ['START(("Начало"))', 'END(("Конец"))']
        declarations += [f'N{i}["Операция {i}"]' for i in range(1, 10)]
        order = ['START', *[f'N{i}' for i in range(1, 10)], 'END']
        edges = [f'{a} --> {b}' for a, b in zip(order, order[1:])]
        mmd = '\n'.join(['flowchart LR', *declarations, 'class START,END startEnd;', *edges])
        result = render_linear_snake_svg(mmd)
        self.assertIsNotNone(result)
        svg = ET.fromstring(result)
        ns = '{http://www.w3.org/2000/svg}'
        nodes = svg.findall(f'{ns}g')
        self.assertEqual([node.attrib['data-node'] for node in nodes], order)
        arrows = svg.findall(f'{ns}polyline')
        self.assertEqual([(a.attrib['data-source'], a.attrib['data-target']) for a in arrows], list(zip(order, order[1:])))
        # На второй строке направление меняется, а переход между строками вертикален.
        self.assertEqual(arrows[3].attrib['points'].split()[0].split(',')[0], arrows[3].attrib['points'].split()[1].split(',')[0])
        self.assertGreater(int(arrows[4].attrib['points'].split()[0].split(',')[0]), int(arrows[4].attrib['points'].split()[1].split(',')[0]))

    def test_snake_rejects_branch_and_truncated_label(self) -> None:
        base = '\n'.join(['flowchart LR', 'START(("Начало"))', 'D{"Флаг?"}',
                          'A["Действие"]', 'END(("Конец"))', 'class D decision;',
                          'START --> D', 'D -->|Да| A', 'D -->|Нет| END', 'A --> END'])
        self.assertIsNone(render_linear_snake_svg(base, minimum_nodes=1))
        truncated = '\n'.join(['flowchart LR', 'START(("Начало"))', 'A["Текст…"]',
                               'END(("Конец"))', 'START --> A', 'A --> END'])
        self.assertIsNone(render_linear_snake_svg(truncated, minimum_nodes=1))

    def test_branched_snake_preserves_every_edge_and_branch_label(self) -> None:
        nodes = ['START(("Начало"))', 'END(("Завершение"))']
        nodes += [f'A{i}_1["Операция этапа {i}"]' for i in range(1, 11)]
        nodes += ['D2_1{"Условие выполнено?"}']
        edges = [
            'START --> A1_1', 'A1_1 --> D2_1', 'D2_1 -->|Да| A3_1',
            'D2_1 -->|Нет| A4_1', 'A3_1 --> A5_1', 'A4_1 --> A5_1',
            'A5_1 --> A6_1', 'A6_1 --> A7_1', 'A7_1 --> A8_1',
            'A8_1 --> A9_1', 'A9_1 --> A10_1', 'A10_1 --> END',
        ]
        mmd = '\n'.join(['flowchart LR', *nodes, 'class START,END startEnd;',
                          'class D2_1 decision;', *edges])
        rendered = render_branched_snake_svg(mmd, minimum_nodes=1)
        self.assertIsNotNone(rendered)
        svg = ET.fromstring(rendered)
        ns = '{http://www.w3.org/2000/svg}'
        self.assertEqual(len(svg.findall(f'{ns}g')), len(nodes))
        routed = svg.findall(f'{ns}polyline')
        self.assertEqual([(edge.attrib['data-source'], edge.attrib['data-target'], edge.attrib['data-label'])
                          for edge in routed], [(edge.split()[0], edge.split()[-1],
                                                  edge.split('|')[1] if '|' in edge else '')
                                                 for edge in edges])
        self.assertEqual(sum(node.attrib.get('data-kind') == 'decision'
                             for node in svg.findall(f'{ns}g')), 1)
        self.assertIn('Да', ''.join((element.text or '') for element in svg.findall(f'{ns}text')))
        self.assertIn('Нет', ''.join((element.text or '') for element in svg.findall(f'{ns}text')))

    def test_generate_writes_one_mmd_and_rejects_stale_parts(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'spec' / 'module').mkdir(parents=True)
            (root / 'spec' / 'module' / 'SPEC.md').write_text('fixture', encoding='utf-8')
            output = root / 'out'
            item = SpecItem('SPEC-snake', '1. Действие.')
            order = ['START', *[f'N{i}' for i in range(1, 10)], 'END']
            mmd = '\n'.join(['flowchart LR', 'START(("Начало"))', 'END(("Конец"))',
                             *[f'N{i}["Операция {i}"]' for i in range(1, 10)],
                             'class START,END startEnd;',
                             *[f'{a} --> {b}' for a, b in zip(order, order[1:])]])
            with patch('diagram_gen._metadata_naming_aliases', return_value={}), \
                 patch('diagram_gen.read_items', return_value=[item]), \
                 patch('diagram_gen.render_mermaid', return_value=mmd):
                paths = generate(root / 'spec', output)
                self.assertEqual([path.name for path in paths], ['SPEC-snake.mmd'])
                self.assertTrue((output / 'SPEC-snake.svg').is_file())
                stale = output / 'SPEC-snake-part01.mmd'
                stale.write_text('user data', encoding='utf-8')
                with self.assertRaisesRegex(ValueError, 'старые части'):
                    generate(root / 'spec', output)
                self.assertEqual(stale.read_text(encoding='utf-8'), 'user data')

    def test_disconnected_branch_keeps_both_original_labels(self) -> None:
        spec_file = Path(__file__).resolve().parents[2] / 'docs' / 'spec' / 'diagnostics' / 'SPEC.md'
        item = next(item for item in read_items(spec_file) if item.item_id == 'SPEC-diagnostics-030')
        output = render_mermaid(item, compact=True)
        self.assertIn('OPENJ7_NOTE: Отдельный фрагмент', output)
        self.assertIn('D3_1 -->|Да| A4_1', output)
        self.assertIn('D3_1 -->|Нет| A4_1', output)

    def test_horizontal_semantic_branch_and_effects_are_separated(self) -> None:
        item = SpecItem(
            "SPEC-example",
            "1. Прочитать входное значение из `R3`. Побочные эффекты: R3 не меняется.\n"
            "2. BR-001: условие: если R3 == 0; taken → шаг 3; fallthrough → шаг 4. "
            "Побочные эффекты: меняется флаг.\n"
            "3. Вызвать helper B0AA.\n"
            "4. Записать результат в IDATA[0x20].\n",
        )
        output = render_mermaid(item, {"R3": "Selector"})
        self.assertIn("flowchart LR", output)
        self.assertIn('D2_1{"Selector == 0?"}', output)
        self.assertIn("D2_1 -->|Да| F3_1", output)
        self.assertIn("D2_1 -->|Нет| V4_1", output)
        self.assertNotIn("BR-001", output)
        self.assertNotIn("Побочные эффекты", output)
        self.assertNotIn("R3", output)
        self.assertIn("classDef decision fill:#fff2cc", output)
        self.assertIn("classDef function fill:#dae8fc", output)
        self.assertIn("classDef variable fill:#d5e8d4", output)

    def test_branch_targets_follow_semantic_action_nodes(self) -> None:
        item = SpecItem(
            "SPEC-reset-036",
            "1. Проверить состояние.\n"
            "2. BR-001: если входной параметр равен 0, taken → шаг 3; "
            "fallthrough → шаг 4.\n"
            "3. Завершить вызов.\n"
            "4. Вернуть результат.\n",
        )
        output = render_mermaid(item)
        self.assertIn('D2_1{"входной параметр равен 0?"}', output)
        self.assertIn("D2_1 -->|Да| F3_1", output)
        self.assertIn("D2_1 -->|Нет| A4_1", output)
        self.assertNotIn("S2", output)

    def test_if_then_else_step_branch_shows_only_the_predicate(self) -> None:
        item = SpecItem(
            "SPEC-example",
            "1. Проверить выбранный параметр. **BR-001:** если параметр равен 0, "
            "перейти к шагу 2; иначе перейти к шагу 3. Побочные эффекты: "
            "читается параметр.\n"
            "2. Очистить бит состояния.\n"
            "3. Вернуть результат.",
        )
        output = render_mermaid(item)
        self.assertIn('D1_1{"параметр равен 0?"}', output)
        self.assertIn("D1_1 -->|Да| V2_1", output)
        self.assertIn("D1_1 -->|Нет| A3_1", output)
        self.assertNotIn("перейти к шагу", output)

    def test_compact_nodes_keep_the_complete_semantic_text(self) -> None:
        full_text = (
            "Для нулевого значения low при установленном флаге "
            "принять весь текущий запрос без дополнительной проверки."
        )
        output = render_mermaid(
            SpecItem("SPEC-full-label", f"1. {full_text}"),
            compact=True,
        ).replace("<br/>", " ")
        self.assertIn(full_text.rstrip("."), output)
        self.assertNotIn("…", output)
        self.assertNotIn("...", output)

    def test_markdown_branch_markup_does_not_turn_read_into_math(self) -> None:
        item = SpecItem(
            "SPEC-example",
            "1. Прочитать входной режим. **BR-001:** если он равен 0, "
            "перейти к шагу 2; иначе перейти к шагу 3.\n"
            "2. Завершить вызов.\n"
            "3. Вернуть результат.",
        )
        output = render_mermaid(item)
        self.assertIn('V1_1[/"Прочитать входной режим"/]', output)
        self.assertNotIn("class M1_1 math", output)
        self.assertNotIn("**", output)

    def test_semantic_labels_correct_grammar_and_english_terms(self) -> None:
        item = SpecItem(
            "SPEC-example",
            "1. Вызвать вспомогательная функция и сохранить value.\n"
            "2. Очистить бит 0 в маске состояния IDATA[0x7A] и перейти к шагу 3.\n"
            "3. Вернуть result.",
        )
        output = render_mermaid(item)
        self.assertIn("вызвать вспомогательную функцию", output)
        self.assertIn("сохранить значение", output)
        self.assertIn("маске состояния", output)
        self.assertNotIn("value", output)
        self.assertNotIn("result", output)
        self.assertNotIn("оперативный параметр и", output)

    def test_helper_case_after_preposition_is_inflected(self) -> None:
        item = SpecItem("SPEC-example", "1. Передать результат в helper B00A.")
        output = render_mermaid(item)
        plain = output.replace("<br/>", " ")
        self.assertIn("во вспомогательную функцию", plain)
        self.assertNotIn("в вспомогательная функция", plain)

    def test_inflected_helper_anglicisms_are_removed(self) -> None:
        item = SpecItem(
            "SPEC-example",
            "1. Передать значение калибровочному helper-у.\n"
            "2. Передать массив helper-ам.\n"
            "3. Проверка выполняется helper-ом.",
        )
        output = render_mermaid(item).replace("<br/>", " ")
        self.assertIn("калибровочной функции", output)
        self.assertIn("вспомогательным функциям", output)
        self.assertIn("вспомогательной функцией", output)
        self.assertNotIn("helper", output)

    def test_cfg_pc_edges_resolve_to_steps_and_are_horizontal(self) -> None:
        item = SpecItem(
            "SPEC-example",
            "1. Блок BB_A000 (0xA000..0xA010): BR-001: условие: "
            "если входной параметр равен нулю; taken → 0xA020; fallthrough → 0xA010.\n"
            "2. Блок BB_A010 (0xA010..0xA020): Переходы CFG: jump → 0xA030.\n"
            "3. Блок BB_A020 (0xA020..0xA030): Выполнить действие.\n"
            "4. Блок BB_A030 (0xA030..0xA040): Завершить вызов.\n",
        )
        output = render_mermaid(item)
        self.assertIn("D1_1 -->|Да| A3_1", output)
        self.assertIn("D1_1 -->|Нет| A2_1", output)
        self.assertIn("A2_1 --> F4_1", output)
        self.assertNotIn("BB_A000", output)
        self.assertNotIn("0xA020", output)

    def test_compact_zero_terminator_becomes_diamond_and_actions(self) -> None:
        item = SpecItem(
            "SPEC-diagnostics-018",
            "1. BR-001: нулевой старший байт адреса завершает список; "
            "иначе перейти к копированию пары. Побочные эффекты: длина увеличивается.\n"
            "2. Скопировать два байта из XDATA[0xF700].\n",
        )
        output = render_mermaid(item)
        self.assertIn('D1_1{"Значение адреса равно нулю?"}', output)
        self.assertIn("D1_1 -->|Да| D1_1_YES", output)
        self.assertIn("D1_1 -->|Нет| D1_1_NO", output)
        self.assertIn("D1_1_YES --> A2_1", output)
        self.assertIn("D1_1_NO --> A2_1", output)

    def test_natural_loop_condition_becomes_diamond_with_two_routes(self) -> None:
        item = SpecItem(
            "SPEC-example",
            "1. Уменьшить счётчик. **BR-001:** если остаток ненулевой, "
            "повторить шаг 1; если остаток равен 0, перейти к шагу 2.\n"
            "2. Завершить вызов.",
        )
        output = render_mermaid(item)
        self.assertIn('D1_1{"остаток ненулевой?"}', output)
        self.assertIn("D1_1 -->|Да| M1_1", output)
        self.assertIn("D1_1 -->|Нет| F2_1", output)

    def test_no_branch_id_does_not_keep_inline_condition_in_rectangle(self) -> None:
        item = SpecItem(
            "SPEC-example",
            "1. Уменьшить счётчик; если остаток не нулевой, повторить шаг 1; "
            "если остаток равен 0, завершить вызов.\n",
        )
        output = render_mermaid(item)
        self.assertIn('D1_1{"остаток не нулевой?"}', output)
        self.assertIn("D1_1 -->|Да| M1_1", output)
        self.assertIn("D1_1_NO --> END", output)

    def test_unfilled_header_field_is_not_misread_as_a_loop(self) -> None:
        item = SpecItem(
            "SPEC-example",
            "1. Подготовить заголовок: F603 пока не заполнен, F604 содержит длину.\n"
            "2. Продолжить формирование ответа.\n",
        )
        output = render_mermaid(item)
        self.assertNotIn("D1_1", output)
        self.assertIn("START -->", output)
        self.assertIn("Завершение", output)

    def test_finishing_a_payload_routes_to_the_next_algorithm_stage(self) -> None:
        item = SpecItem(
            "SPEC-example",
            "1. BR-001: нулевой байт завершает payload; иначе прочитать следующий байт.\n"
            "2. Суммировать payload.\n",
        )
        output = render_mermaid(item)
        self.assertIn("D1_1_YES --> A2_1", output)
        self.assertIn("D1_1_NO --> D1_1", output)

    def test_operation_kinds_use_requested_shapes_and_classes(self) -> None:
        item = SpecItem(
            "SPEC-example",
            "1. Прочитать элемент из CODE[0x7000].\n"
            "2. Умножить результат на 4.\n"
            "3. Записать результат в XDATA[0xF800].\n"
            "4. Использовать лимит 0x20.\n"
            "5. Вызвать функцию `CALC_ALF`.\n",
        )
        output = render_mermaid(item)
        self.assertIn('T1_1[("Прочитать элемент из таблицы CODE<br/>7000")]', output)
        self.assertIn('M2_1["Умножить результат на 4"]', output)
        self.assertIn('V3_1[/"Записать результат в ячейку внешней<br/>памяти F800"/]', output)
        self.assertIn('C4_1{{"Использовать лимит значение 32"}}', output)
        self.assertIn('F5_1(["Вызвать функцию CALC_ALF"])', output)
        self.assertIn("class T1_1 table", output)
        self.assertIn("class M2_1 math", output)
        self.assertIn("class V3_1 variable", output)
        self.assertIn("class C4_1 constant", output)
        self.assertIn("class F5_1 function", output)

    def test_english_algorithm_terms_are_normalized_in_diagram_labels(self) -> None:
        item = SpecItem(
            "SPEC-example",
            "1. Сохранить bank7 selector и указатель source DPTR.\n"
            "2. Копировать CODE table до нулевого terminator.\n"
            "3. Вычислить checksum для payload.",
        )
        output = render_mermaid(item)
        for term in ("банк 7 и селектор", "указатель источника данных", "таблицу констант", "нулевого байта завершения", "контрольную сумму", "полезных данных"):
            self.assertIn(term, output)
        for term in ("bank7", "selector", "source DPTR", "CODE table", "terminator", "checksum", "payload"):
            self.assertNotIn(term, output)

    def test_memory_names_addresses_and_agreement_are_readable(self) -> None:
        item = SpecItem(
            "SPEC-example",
            "1. Вызвать вспомогательная функция и сохранить XDATA-буфер банка 7.\n"
            "2. **BR-001:** если код равен `0x4E`, перейти к шагу 3; иначе перейти к шагу 3.\n"
            "3. Прочитать CODE-список однобайтовых XDATA-адресов по адресу 0xBB8C.\n",
        )
        output = render_mermaid(item)
        self.assertIn("вызвать вспомогательную функцию", output)
        self.assertIn("буфер внешней памяти", output)
        self.assertIn('D2_1{"код равен 78?"}', output)
        self.assertIn("Прочитать список однобайтовых", output)
        self.assertIn("адресов внешней памяти в таблице", output)
        self.assertIn("по адресу BB8C", output)
        self.assertIn("class T3_1 table", output)
        self.assertNotIn("XDATA-буфер", output)
        self.assertNotIn("CODE-список", output)

    def test_flag_and_data_identifiers_are_preserved_without_asm_names(self) -> None:
        item = SpecItem(
            "SPEC-example",
            "1. Если gate SFR-bit 0xE1 сброшен, перейти к шагу 2; иначе перейти к шагу 3.\n"
            "2. Прочитать direct-data 0x57.\n"
            "3. Вернуть результат.",
        )
        output = render_mermaid(item)
        self.assertIn('D1_1{"аппаратный флаг E1 сброшен?"}', output)
        self.assertIn("параметр состояния 57", output)
        self.assertNotIn("gate", output)
        self.assertNotIn("SFR-bit", output)
        self.assertNotIn("direct-data", output)

    def test_inflected_memory_compounds_and_duplicate_value_are_normalized(self) -> None:
        item = SpecItem(
            "SPEC-example",
            "1. Сформировать в XDATA-буфере банка 7 значение.\n"
            "2. Прочитать адрес IDATA-переменной и вернуть значение значение IDATA[0x24].1.\n",
        )
        output = render_mermaid(item)
        plain = output.replace("<br/>", " ")
        self.assertIn("в буфере внешней памяти", output)
        self.assertIn("банка 7", output)
        self.assertIn("Прочитать адрес переменной", output)
        self.assertIn("внутренней памяти", output)
        self.assertIn("значение ячейки внутренней памяти 24 бит 1", plain)
        self.assertNotIn("внешняя память-", output)
        self.assertNotIn("внутренняя память-", output)
        self.assertNotIn("значение значение", output)

    def test_addresses_are_not_emitted_as_flow_node_identifiers(self) -> None:
        item = SpecItem("SPEC-example", "1. Прочитать direct-data 0x7A.3 и проверить R3 == 0.")
        output = render_mermaid(item, {"R3": "Selector"})
        self.assertNotIn("direct-data", output)
        self.assertNotIn("0x7A", output)
        self.assertNotIn("R3", output)

    def test_explicit_step_jump_is_not_rendered_as_fallthrough(self) -> None:
        item = SpecItem(
            "SPEC-reset-036",
            "1. Обработать текущий параметр; затем перейти к шагу 3.\n"
            "2. Этот шаг не достигается по указанному переходу.\n"
            "3. Завершить вызов.",
        )
        output = render_mermaid(item)
        self.assertIn("A1_1 --> F3_1", output)
        self.assertNotIn("A1_2 --> A2_1", output)
        self.assertIn("OPENJ7_NOTE: Отдельный фрагмент", output)

    def test_only_item_with_matching_frontmatter_id_is_read(self) -> None:
        markdown = """---
id: SPEC-reset-001
module: reset-and-startup
---
### `SPEC-reset-001` — sample
<!-- SEMANTIC:algorithm:BEGIN -->
1. Выполнить шаг.
<!-- SEMANTIC:algorithm:END -->
"""
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "SPEC.md"
            path.write_text(markdown, encoding="utf-8")
            self.assertEqual(read_items(path), [SpecItem("SPEC-reset-001", "1. Выполнить шаг.")])

    def test_duplicate_or_unbalanced_algorithm_markers_are_rejected(self) -> None:
        for algorithm_block in (
            "<!-- SEMANTIC:algorithm:BEGIN -->1. A.<!-- SEMANTIC:algorithm:END -->\n"
            "<!-- SEMANTIC:algorithm:BEGIN -->2. B.<!-- SEMANTIC:algorithm:END -->",
            "<!-- SEMANTIC:algorithm:BEGIN -->1. A.",
        ):
            with self.subTest(algorithm_block=algorithm_block):
                markdown = (
                    "### `SPEC-reset-002` — malformed item\n"
                    + algorithm_block
                )
                with tempfile.TemporaryDirectory() as temporary:
                    path = Path(temporary) / "SPEC.md"
                    path.write_text(markdown, encoding="utf-8")
                    with self.assertRaisesRegex(
                        ValueError, "SEMANTIC:algorithm"
                    ):
                        read_items(path)

    def test_legacy_item_without_frontmatter_is_read(self) -> None:
        markdown = """## Legacy section
### `SPEC-diagnostics-001` — legacy item
<!-- SEMANTIC:algorithm:BEGIN -->
1. Выполнить шаг.
<!-- SEMANTIC:algorithm:END -->
"""
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "SPEC.md"
            path.write_text(markdown, encoding="utf-8")
            self.assertEqual(read_items(path), [SpecItem("SPEC-diagnostics-001", "1. Выполнить шаг.")])

    def test_branching_graph_under_file_split_threshold_stays_together(self) -> None:
        item = SpecItem(
            "SPEC-large",
            "1. Прочитать входное значение.\n"
            "2. BR-001: если входное значение равно 0, перейти к шагу 4; иначе перейти к шагу 3.\n"
            "3. Увеличить индекс на 1.\n"
            "4. Сложить входное значение и индекс.\n"
            "5. Умножить результат на 2.\n"
            "6. Записать итоговое значение в буфер.\n",
        )
        rendered = render_mermaid(item, compact=True)
        parts = split_mermaid(rendered)
        self.assertEqual(len(parts), 1)
        self.assertIn("flowchart LR", parts[0])
        self.assertIn("|Да|", parts[0])
        self.assertNotIn("NEXT_P", parts[0])

    def test_generated_compact_labels_keep_all_operations_without_ellipsis(self) -> None:
        item = SpecItem(
            "SPEC-compact",
            "1. Уменьшить индекс на 8, разделить сумму на 2 и записать новые значения.\n"
            "2. Вернуть результат.",
        )
        output = render_mermaid(item, compact=True)
        labels = [
            match.group(1).replace("<br/>", " ")
            for line in output.splitlines()
            if (match := re.search(r'"(.*?)"', line))
        ]
        self.assertTrue(labels)
        self.assertNotIn("…", output)
        self.assertNotIn("...", output)
        self.assertIn(
            'M1_1["Уменьшить<br/>индекс на<br/>8"]',
            output,
        )

    def test_force_flag_does_not_fragment_small_linear_graph(self) -> None:
        item = SpecItem(
            "SPEC-wide",
            "1. Прочитать входное значение.\n"
            "2. Проверить состояние.\n"
            "3. Вычислить результат.\n"
            "4. Записать результат.\n",
        )
        parts = split_mermaid(render_mermaid(item, compact=True), force=True)
        self.assertEqual(len(parts), 1)
        self.assertIn("flowchart TD", parts[0])

    def test_large_linear_graph_stays_single_vertical_diagram(self) -> None:
        item = SpecItem(
            "SPEC-linear-large",
            "".join(f"{step}. Выполнить действие {step}.\n" for step in range(1, 26)),
        )
        parts = split_mermaid(render_mermaid(item, compact=True))
        self.assertEqual(len(parts), 1)
        self.assertIn("flowchart TD", parts[0])
        self.assertNotIn("subgraph REGION_", parts[0])

    def test_large_branching_graph_uses_subgraphs_not_part_files(self) -> None:
        item = SpecItem(
            "SPEC-branch-subgraphs",
            "1. Прочитать первый параметр.\n"
            "2. BR-001: параметр равен нулю; taken → шаг 3; fallthrough → шаг 4.\n"
            + "".join(f"{step}. Выполнить действие {step}.\n" for step in range(3, 23)),
        )
        parts = split_mermaid(render_mermaid(item, compact=True))
        self.assertEqual(len(parts), 1)
        self.assertIn("flowchart LR", parts[0])
        self.assertIn("subgraph REGION_", parts[0])
        self.assertIn("D2_1 -->|Да| A3_1", parts[0])
        self.assertIn("D2_1 -->|Нет| A4_1", parts[0])

    def test_large_loop_is_grouped_as_one_logical_subgraph(self) -> None:
        item = SpecItem(
            "SPEC-loop-subgraph",
            "1. Инициализировать индекс.\n"
            "2. Прочитать очередной элемент.\n"
            "3. BR-001: элемент допустим; taken → шаг 4; fallthrough → шаг 9.\n"
            "4. Нормализовать элемент.\n"
            "5. Рассчитать вклад элемента.\n"
            "6. Добавить вклад к сумме.\n"
            "7. Увеличить индекс.\n"
            "8. BR-002: элементы остались; taken → шаг 2; fallthrough → шаг 9.\n"
            "9. Опубликовать итог.\n",
        )
        parts = split_mermaid(render_mermaid(item, compact=True))
        self.assertEqual(len(parts), 1)
        self.assertIn('subgraph REGION_1["Цикл 1"]', parts[0])
        self.assertIn("direction TB", parts[0])
        self.assertIn("D3_1", parts[0])
        self.assertIn("D8_1", parts[0])
        self.assertIn("D8_1 -->|Нет| A9_1", parts[0])

    def test_short_if_else_and_merge_form_one_non_micro_subgraph(self) -> None:
        item = SpecItem(
            "SPEC-if-else-subgraph",
            "1. Прочитать параметр.\n"
            "2. BR-001: параметр равен нулю; taken → шаг 3; fallthrough → шаг 4.\n"
            "3. Выбрать нулевой результат.\n"
            "4. Выбрать ненулевой результат.\n"
            "5. Сохранить выбранный результат.\n"
            "6. Завершить обработку.\n",
        )
        parts = split_mermaid(render_mermaid(item, compact=True))
        self.assertEqual(len(parts), 1)
        self.assertIn('subgraph REGION_1["Ветвление"]', parts[0])
        self.assertIn("D2_1", parts[0])
        self.assertIn("V3_1", parts[0])
        self.assertIn("V4_1", parts[0])

    def test_short_loop_includes_its_single_setup_step_not_a_micro_part(self) -> None:
        item = SpecItem(
            "SPEC-short-loop",
            "1. Установить два прохода.\n"
            "2. Выполнить сдвиг пары.\n"
            "3. BR-001: проход остался; taken → шаг 2; fallthrough → шаг 4.\n"
            "4. Вернуть результат.\n",
        )
        parts = split_mermaid(render_mermaid(item, compact=True))
        self.assertEqual(len(parts), 1)
        self.assertIn('subgraph REGION_1["Цикл 1"]', parts[0])
        self.assertIn("V1_1", parts[0])
        self.assertIn("A2_1", parts[0])
        self.assertIn("D3_1", parts[0])

    def test_only_branching_graphs_over_40_nodes_split_into_parts(self) -> None:
        algorithm = (
            "1. BR-001: параметр равен нулю; taken → шаг 3; fallthrough → шаг 2.\n"
            + "".join(f"{step}. Выполнить действие {step}.\n" for step in range(2, 46))
        )
        parts = split_mermaid(render_mermaid(SpecItem("SPEC-giant", algorithm), compact=True))
        self.assertGreater(len(parts), 1)
        self.assertLessEqual(len(parts), 3)
        self.assertTrue(all("flowchart LR" in part for part in parts))
        self.assertTrue(all('"curve": "stepAfter"' in part for part in parts))
        for part in parts:
            step_nodes = re.findall(r"(?m)^\s*[A-Z]+\d+_\d+(?:_(?:YES|NO))?(?=\[|\{|\()", part)
            self.assertGreaterEqual(len(step_nodes), 3)

    def test_single_step_linear_operations_stay_together_and_vertical(self) -> None:
        item = SpecItem(
            "SPEC-single-step",
            "1. Снять адрес возврата, восстановить PC и продолжить прерванный код.",
        )
        parts = split_mermaid(render_mermaid(item, compact=True), force=True)
        self.assertEqual(len(parts), 1)
        self.assertIn("flowchart TD", parts[0])
        flattened = parts[0].replace("<br/>", " ")
        self.assertIn("Снять адрес возврата", flattened)
        self.assertIn("восстановить PC", flattened)

    def test_reset_052_generates_one_logically_grouped_graph(self) -> None:
        spec_file = Path(__file__).resolve().parents[2] / "docs" / "spec" / "reset-and-startup" / "SPEC.md"
        item = next(item for item in read_items(spec_file) if item.item_id == "SPEC-reset-052")
        parts = split_mermaid(render_mermaid(item, compact=True))
        self.assertEqual(len(parts), 1)
        self.assertIn("flowchart LR", parts[0])
        self.assertIn("subgraph REGION_", parts[0])
        self.assertIn("D1_1", parts[0])

    def test_wide_diagram_cohort_splits_at_explicit_algorithm_boundaries(self) -> None:
        spec_root = Path(__file__).resolve().parents[2] / "docs" / "spec"
        items = {
            item.item_id: item
            for spec_file in spec_root.glob("*/SPEC.md")
            for item in read_items(spec_file)
        }
        self.assertEqual(len(WIDE_DIAGRAM_SPLIT_AFTER), 26)
        for item_id in WIDE_DIAGRAM_SPLIT_AFTER:
            with self.subTest(item_id=item_id):
                self.assertIn(item_id, items)
                parts = split_mermaid(render_mermaid(items[item_id], compact=True))
                self.assertIn(len(parts), (2, 3))
                self.assertTrue(all("flowchart LR" in part for part in parts))
                self.assertTrue(all("…" not in part for part in parts))

    def test_grouped_branch_labels_remain_attached_to_the_decision_node(self) -> None:
        spec_file = (
            Path(__file__).resolve().parents[2]
            / "docs"
            / "spec"
            / "diagnostics"
            / "SPEC.md"
        )
        item = next(
            item
            for item in read_items(spec_file)
            if item.item_id == "SPEC-diagnostics-001"
        )
        output = "\n".join(
            split_mermaid(render_mermaid(item, compact=True))
        )
        self.assertIn("D2_1 -->|Да| M3_1", output)
        self.assertNotRegex(output, r"REGION_\d+ -->\|Да\|")

    def test_flowchart_uses_orthogonal_routing(self) -> None:
        item = SpecItem(
            "SPEC-routing",
            "1. Проверить состояние. **BR-001:** если флаг установлен, "
            "записать результат; иначе завершить вызов.",
        )
        output = render_mermaid(item, compact=True)
        self.assertIn('"curve": "stepAfter"', output)
        self.assertEqual(
            sum(line.startswith("flowchart ") for line in output.splitlines()),
            1,
        )
        self.assertIn("D1_1 -->|Да|", output)
        self.assertIn("D1_1 -->|Нет|", output)


if __name__ == "__main__":
    unittest.main()
