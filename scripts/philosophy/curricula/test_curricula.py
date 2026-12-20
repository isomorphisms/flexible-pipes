import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from frame import count, read, write
from coverage import major, original_school, unique
from sources import Body, urls


def record(**updates):
    return dict(dict(UNITID='123', AWLEVEL='5', CIPCODE='38.0101',
                     MAJORNUM='1', XCTOTALT='R', CTOTALT='0'), **updates)


class Review(unittest.TestCase):
    def test_first_and_second_and_zero(self):
        data = [record(), record(MAJORNUM='2', CTOTALT='5'), record(CIPCODE='38.0201'),
                record(CIPCODE='38.0102'), record(AWLEVEL='7')]
        self.assertEqual(count(data, {'123'}), {('123', '1'): 0, ('123', '2'): 5})
        for bad in [[record(XCTOTALT='Z')], [record(), record()], [record(UNITID='456')]]:
            with self.assertRaises(ValueError):
                count(bad, {'123'})

    def test_school_identity(self):
        with self.assertRaises(ValueError):
            unique([{'domain': 'a.edu'}, {'domain': 'a.edu'}], 'domain')

    def test_heading_without_rule(self):
        row = dict(school='A', state='MI', domain='a.edu', program='BA', source_url='https://a.edu',
                   locator='Major', support='direct', total='120', prescribed='', choices='',
                   upper_level='', capstone='')
        with self.assertRaises(ValueError):
            major(row)
        major(dict(row, choices='one logic class'))

    def test_general_education_and_minor_do_not_qualify(self):
        rules = [dict(rule=x, note='') for x in ['general-education', 'minor', 'sample-plan', 'program-status']]
        self.assertEqual(original_school(dict(school='A', major_rules='0'), rules), 'none')
        rules.append(dict(rule='distribution', note='Indexed source only. Two courses.'))
        self.assertEqual(original_school(dict(school='A', major_rules='1'), rules), 'indexed')
        rules.append(dict(rule='choose-one', note='Two different routes.'))
        self.assertEqual(original_school(dict(school='A', major_rules='2'), rules), 'direct')

    def test_tsv(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'test.tsv'
            records = [{'a': 'Θ', 'b': '', 'c': 'Meet "A"'}]
            write(path, records)
            self.assertEqual(read(path), records)
            with self.assertRaises(ValueError):
                write(path, [dict(a='x\ny')])

    def test_ignore_scripts_and_fragments(self):
        html = Body()
        html.feed('<script>philosophy</script><style>nav{}</style><p>Arts</p>')
        self.assertEqual(html.text, ['Arts'])
        with patch('sources.read', return_value=[{'source_url': 'https://a.edu/#page=5'},
                                                 {'source_url': 'https://a.edu/#page=6'}]):
            self.assertEqual(urls(Path('data')), ['https://a.edu/'])


if __name__ == '__main__':
    unittest.main()
