import unittest
from pathlib import Path

from audit_behavioral_sources import classify
from build_chm_pages import Item


class BehavioralSourceAuditTests(unittest.TestCase):
    def item(self, algorithm):
        body = '<!-- SEMANTIC:algorithm:BEGIN -->' + algorithm + '<!-- SEMANTIC:algorithm:END -->'
        return Item('SPEC-test-001', 'test', 'test', {}, body, Path('SPEC.md'))

    def test_assembly_is_flagged(self):
        result = classify(self.item('1. 0xDE5D: JNB bit 0xE1,0xDE7E'))
        self.assertTrue(result['contains_asm'])
        self.assertTrue(result['requires_semantic_review'])

    def test_plain_text_is_not_certified_automatically(self):
        result = classify(self.item('1. Проверить условие и вычислить результат.'))
        self.assertFalse(result['contains_asm'])
        self.assertTrue(result['requires_semantic_review'])

    def test_missing_algorithm_is_recorded(self):
        result = classify(Item('SPEC-test-002', 'test', 'test', {}, '', Path('SPEC.md')))
        self.assertFalse(result['algorithm_present'])


if __name__ == '__main__':
    unittest.main()
