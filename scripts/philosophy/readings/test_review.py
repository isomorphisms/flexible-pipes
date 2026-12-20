import unittest
from unittest.mock import patch

from evidence import Evidence
from review import is_assignment, record_id, indexed
from sources import html_text, normalize


class TestEvidence(unittest.TestCase):
    def test_visible(self):
        raw = b'<script>Required</script><p>Week 2</p><div>Plato, <i>Apology</i></div>'
        self.assertNotIn('Required', html_text(raw))
        self.assertEqual(Evidence(raw).locate('PLATO Apology'), 'HTML line 2')
        with self.assertRaises(ValueError):
            Evidence(raw).locate('Crito')

    def test_date_preference(self):
        raw = b'<div>Republic</div><p>' + b'x'*80 + b'</p><p>May 8 Republic</p>'
        self.assertEqual(Evidence(raw).locate('Republic','May 8'), 'HTML line 3')

    def test_ligature_and_page(self):
        self.assertEqual(normalize('reﬂexion'), 'reflexion')
        with patch('evidence.extract', return_value={'layout':'first\fsecond\nthird'}):
            evidence = Evidence(b'')
            self.assertEqual(evidence.locate('second third'), 'PDF p. 2, layout line 1–2')
            with self.assertRaises(ValueError):
                evidence.locate('first second')

    def test_only_assigned_offerings(self):
        for kind in ['other','variant','unresolved','undated','draft','master','sample','offering']:
            for role in ['listed','optional','bibliography','scheduled','required']:
                self.assertEqual(is_assignment(dict(kind=kind),dict(role=role)),
                                 kind=='offering' and role in ('required','scheduled'))

    def test_identity(self):
        item = dict(document='d', source='s', author='X', title='Y', portion='I', date='3', edition='')
        self.assertNotEqual(record_id(item), record_id(dict(item, portion='II')))
        self.assertNotEqual(record_id(item), record_id(dict(item, source='e')))
        self.assertEqual(record_id(item), record_id(dict(item, locator='HTML line 12')))
        with self.assertRaises(ValueError):
            indexed([item,item], 'document')


if __name__ == '__main__':
    unittest.main()
