from pathlib import Path
import json
import struct
import tempfile
import unittest

from paginate_chm_site import apply_diagram_overrides, extract_topics, rewrite_links


class PaginateChmSiteTests(unittest.TestCase):
    def test_embedded_act_context_does_not_steal_ignition_diagram(self):
        with tempfile.TemporaryDirectory() as directory:
            page = Path(directory) / 'injection-ignition.md'
            page.write_text(
                '# Module\n\n<a id="spec-ign-005"></a>\n'
                '## `SPEC-ign-005` — helper\nHelper contract.\n'
                '## SPEC-act-001 — stop\nStop contract.\n'
                '## Checks\nLimits.\n'
                '<!-- CHM-DIAGRAM:SPEC-ign-005 -->\n![image](diagram.png)\n'
                '<a id="spec-ign-003"></a>\n## `SPEC-ign-003` — other\nOther contract.\n',
                encoding='utf-8',
            )
            _, topics = extract_topics(page)

        by_id = {topic.item_id: topic.body for topic in topics}
        self.assertIn('Stop contract.', by_id['SPEC-act-001'])
        self.assertNotIn('Stop contract.', by_id['SPEC-ign-005'])
        self.assertIn('CHM-DIAGRAM:SPEC-ign-005', by_id['SPEC-ign-005'])
        self.assertNotIn('CHM-DIAGRAM:SPEC-ign-005', by_id['SPEC-act-001'])
        self.assertIn('Other contract.', by_id['SPEC-ign-003'])

    def test_cross_topic_fragment_points_to_its_own_page(self):
        root = Path('site/spec/modules')
        source = root / 'module--SPEC-one.md'
        target = root / 'module--SPEC-two.md'
        text = '[target](old.md#spec-two-part01)'
        self.assertEqual(
            rewrite_links(text, source, {'spec-two': target}),
            '[target](module--SPEC-two.md#spec-two-part01)',
        )

    def test_wide_override_requires_explicit_exception(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            site = root / 'site'
            (site / 'assets' / 'diagrams').mkdir(parents=True)
            locales = {}
            for locale in ('ru', 'en'):
                page = site / locale / 'topic.md'
                page.parent.mkdir()
                page.write_text('![SPEC-test](../../assets/diagrams/SPEC-test.png)', encoding='utf-8')
                locales[locale] = {'spec-test': page}
            image = root / 'candidate.png'
            image.write_bytes(b'\x89PNG\r\n\x1a\n' + b'\x00' * 8 + struct.pack('>II', 400, 100))
            manifest = root / 'overrides.json'
            data = {'SPEC-test': {'ru': ['candidate.png'], 'en': ['candidate.png']}}
            manifest.write_text(json.dumps(data), encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'aspect limit'):
                apply_diagram_overrides(site, locales, manifest)
            data['SPEC-test']['allow_wide'] = True
            manifest.write_text(json.dumps(data), encoding='utf-8')
            apply_diagram_overrides(site, locales, manifest)
            self.assertIn('### Схема', locales['ru']['spec-test'].read_text(encoding='utf-8'))
            self.assertIn('### Diagram', locales['en']['spec-test'].read_text(encoding='utf-8'))


if __name__ == '__main__':
    unittest.main()
