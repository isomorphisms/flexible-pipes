import tempfile
import unittest
from pathlib import Path

from build import DOCUMENTS, build, load, validate
from cache import keep, capture


class Pairing(unittest.TestCase):
    def setUp(self):
        self.sources, self.people, self.checks, self.pins, _ = load()

    def rejects(self):
        with self.assertRaises(ValueError):
            validate(self.sources, self.people, self.checks, self.pins)

    def test_surname(self):
        self.people['ray']['research_statement'] = self.people['arunima-ray']['research_statement']
        self.rejects()

    def test_overview(self):
        self.people['nnadi']['research_statement'] = 'P042'
        self.rejects()

    def test_cv_as_handout(self):
        self.checks[0]['material_ids'] = 'P012'
        self.rejects()

    def test_dead_link(self):
        self.sources['W002']['status'] = 'unavailable'
        self.rejects()

    def test_shared_dossier(self):
        from urllib.parse import urldefrag
        urls = [self.sources[self.people['stavrova'][k]]['url'] for k in DOCUMENTS]
        self.assertEqual(len({urldefrag(u).url for u in urls}), 1)
        self.assertEqual(len(set(urls)), 3)

    def test_cache_detects_changes(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            sha = keep(root, b'original')
            with self.assertRaises(ValueError):
                keep(root, b'other', {'sha256': sha})
            (root / sha).write_bytes(b'corrupt')
            with self.assertRaises(ValueError):
                keep(root, b'original')

    def test_reviewed_batch(self):
        _, people, _, pins, pending = load()
        self.assertEqual((len(people), len(pending)), (49, 0))
        pairs = [p for p in people.values() if p['research_statement'] != '-']
        self.assertEqual((len(pairs), sum(p['cv'] != '-' for p in pairs)), (33, 30))
        self.assertEqual(sum('revision' in p for p in pins.values()), 24)
        self.assertEqual(sum('archive_url' in p for p in pins.values()), 3)

    def test_changed_document_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(capture(Path(d), only=['wong'], download=lambda url: b'%PDF-wrong'), 3)
            self.assertFalse(any(len(p.name) == 64 for p in Path(d).iterdir()))

    def test_unpinned_document_not_promoted(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(capture(Path(d), live=True, only=['holland'], download=lambda url: b'sign in'), 0)
            receipt = next(Path(d).glob('*.tsv')).read_text()
            self.assertEqual(receipt.count('needs_review'), 3)
            self.assertNotIn('verified', receipt)

    def test_rebuild(self):
        with tempfile.TemporaryDirectory() as d:
            a, b = Path(d) / 'a', Path(d) / 'b'
            build(a)
            build(b)
            self.assertEqual({x.name: x.read_bytes() for x in a.iterdir()},
                             {x.name: x.read_bytes() for x in b.iterdir()})


if __name__ == '__main__':
    unittest.main()
