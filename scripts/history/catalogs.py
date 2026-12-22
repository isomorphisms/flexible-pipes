"""Revisit History catalog citations independently of editorial review."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import re
import sys
from urllib.parse import urldefrag

# Share the Philosophy project’s response cap, PDF handling and private cache.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'philosophy' / 'curricula'))
from sources import get
from frame import read, write


def revisit(majors, cache, refresh=False):
    cache.mkdir(parents=True, exist_ok=True)
    urls = {urldefrag(row['url'])[0] for row in read(majors)}

    def visit(url):
        receipt = get(cache, url, refresh)
        text = cache / (sha256(url.encode()).hexdigest() + '.txt')
        if receipt['sha256']:
            words = text.read_text()
            receipt['observation'] = 'history-text' if re.search(r'\bhistor(?:y|ia)\b', words, re.I) else 'inspect'
        return receipt

    with ThreadPoolExecutor(5) as pool:
        return list(pool.map(visit, sorted(urls)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ['majors', 'cache', 'output']:
        parser.add_argument(field, type=Path)
    parser.add_argument('--refresh', action='store_true')
    args = parser.parse_args()
    write(args.output, revisit(args.majors, args.cache, args.refresh))
