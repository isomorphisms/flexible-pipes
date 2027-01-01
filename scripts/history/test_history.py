"""Offline checks of selection boundaries, manifests and WARC verification."""

import gzip
import json
import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from collections import Counter

from archive import archive_digest, payload
from history_index import HERE, alias, classify, plan, rows, scan, span_name


class Selection(unittest.TestCase):
    def test_candidates(self):
        hosts = {'example.edu': {'111111', '222222'}}
        for path, expected in [
            ('/history/undergraduate/major/requirements', 'major_or_degree'),
            ('/programs/history', 'program_page'),
            ('/class/history34q/readings/Kant/Critique.html', 'syllabus_or_readings'),
            ('/gsc/hst_301_signed.pdf', 'course_file'),
            ('/4510_History_Syllabus_Spring_2023.pdf', 'syllabus_or_readings')
        ]:
            self.assertEqual(classify('https://dept.example.edu' + path, hosts), ('example.edu', expected))
        for url in ('https://notexample.edu/history-ba', 'https://example.edu/history-major?token=test',
                    'https://user@example.edu/history-ba', 'https://example.edu/courses/history-phd/',
                    'https://example.edu/login/history-major', 'https://example.edu/programs/history-minor',
                    'https://example.edu/art-history-ba', 'https://example.edu/history/graduate/requirements'):
            self.assertIsNone(classify(url, hosts))

    def test_boundary_blocks(self):
        entries = [('edu,a)/', 'a', 0, 35, 0), ('edu,b)/', 'a', 35, 10, 1),
                   ('edu,b,www)/', 'b', 0, 18, 2), ('edu,b-campus)/', 'b', 18, 5, 3)]
        self.assertEqual(plan(entries, ['b.edu']), [('a', 0, 44), ('b', 0, 17)])

    def test_previous_urls_and_latest_success(self):
        data = []
        for day, status, path in [(1, '200', 'history-ba'), (2, '200', 'history-ba/'),
                                  (3, '403', 'history-ba/'), (4, '200', 'history-major/')]:
            meta = dict(status=status, url='https://a.edu/' + path, filename='file', offset='1',
                        length='20', digest='digest')
            data.append(f'edu,a)/{path} 2026120{day}123456 {json.dumps(meta)}\n')
        with TemporaryDirectory() as directory:
            cache = Path(directory)
            data = gzip.compress(''.join(data).encode())
            span = 'sample', 30, 29 + len(data)
            (cache / span_name(span)).write_bytes(data)
            receipts, leads = scan(cache, [span], {'a.edu': {'222222', '111111'}},
                                   {alias('http://www.a.edu/history-major')})
            self.assertEqual(receipts[0][-1], 4)
            self.assertEqual(len(leads), 1)
            self.assertEqual(leads[0][1], '111111|222222')
            self.assertEqual(leads[0][4:7], ('20261202123456', 1, 2))

    def test_warc(self):
        url = 'https://a.edu/history-major'
        body = b'major details'
        block = b'HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\n\r\n' + body
        raw = ('WARC/1.0\r\nWARC-Type: response\r\nWARC-Date: 2026-12-01T12:34:56Z\r\n'
               f'WARC-Target-URI: {url}\r\nContent-Length: {len(block)}\r\n'
               f'WARC-Block-Digest: sha1:{archive_digest(block)}\r\n'
               f'WARC-Payload-Digest: sha1:{archive_digest(body)}\r\n\r\n').encode() + block + b'\r\n\r\n'
        data = gzip.compress(raw)
        lead = dict(url=url, capture='20261201123456', length=str(len(data)), digest=archive_digest(body))
        self.assertEqual(payload(data, lead), body)
        for field in ['capture', 'url', 'digest', 'length']:
            with self.assertRaises(ValueError):
                payload(data, {**lead, field: '0'})
        changed = gzip.compress(raw.replace(b'details', b'changed'))
        with self.assertRaises(ValueError):
            payload(changed, dict(lead, length=str(len(changed))))

    def test_manifest(self):
        ranges = rows(HERE / 'ranges.tsv')
        self.assertEqual(len(ranges), 134)
        self.assertEqual(sum(int(r['records']) for r in ranges), 3675000)
        leads = rows(HERE / 'leads.tsv')
        self.assertEqual(len(set(alias(r['url']) for r in leads)), len(leads))
        self.assertEqual(Counter(r['signal'] for r in leads),
                         dict(major_or_degree=82, program_page=10, course_file=33, syllabus_or_readings=31))
        for lead in leads:
            n = int(lead['range'])
            self.assertTrue(1 <= n <= len(ranges))
            self.assertTrue(1 <= int(lead['record']) <= int(ranges[n - 1]['records']))
            self.assertEqual(classify(lead['url'], {lead['domain']}), (lead['domain'], lead['signal']))
        selected = rows(HERE / 'selected.tsv')
        self.assertEqual(len(selected), 14)
        for r in selected:
            self.assertIn(r['url'], {lead['url'] for lead in leads})
            self.assertRegex(r['sha256'], r'^[0-9a-f]{64}$')


if __name__ == '__main__':
    unittest.main()
