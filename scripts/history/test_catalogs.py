import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from catalogs import revisit, sha256


class CatalogReview(unittest.TestCase):
    def test_one_revisit_per_url_even_for_distinct_campuses(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            ledger = directory / 'campuses.tsv'
            ledger.write_text('unitid\turl\n1\thttps://example.edu/ba#page=2\n'
                              '2\thttps://example.edu/ba#page=5\n3\thttps://example.edu/old\n')

            def response(cache, url, refresh):
                if url.endswith('/old'):
                    return dict(url=url, sha256='', observation='unavailable')
                text = cache / (sha256(url.encode()).hexdigest()+'.txt')
                text.write_text('History of the university')
                return dict(url=url, sha256='a'*64)

            with patch('catalogs.get', side_effect=response) as get:
                observations = revisit(ledger, directory)
            self.assertEqual(get.call_count, 2)
            self.assertEqual([r['observation'] for r in observations], ['history-text', 'unavailable'])
            self.assertNotIn('scope', observations[0])


if __name__ == '__main__':
    unittest.main()
