"""Revisit the cited public catalog pages. This never classifies a curriculum."""
import argparse
import concurrent.futures
import hashlib
import json
import re
import subprocess
import tempfile
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urldefrag, urlsplit

from frame import read, write


class Body(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ignore = 0
        self.text = []

    def handle_starttag(self, tag, attrs):
        if tag in ('style', 'script'):
            self.ignore += 1

    def handle_endtag(self, tag):
        if tag in ('style', 'script'):
            self.ignore = max(0, self.ignore - 1)

    def handle_data(self, data):
        if not self.ignore:
            self.text.append(data)


def get(cache, url, refresh=False):
    if urlsplit(url).scheme not in ('http', 'https'):
        raise ValueError(url)
    key = hashlib.sha256(url.encode()).hexdigest()
    meta = cache / (key + '.json')
    if meta.exists() and not refresh:
        return json.loads(meta.read_text())
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / 'response'
        result = subprocess.run([
            'curl', '-sSL', '--proto', '=https,http', '--max-time', '40',
            '--max-filesize', '32000000', '--retry', '1', '--retry-max-time', '45',
            '-w', '%{http_code}', '-o', str(path), url], capture_output=True)
        row = dict(url=url, checked=datetime.now(timezone.utc).date().isoformat(),
                   http=result.stdout.decode().strip() or '000', sha256='', observation='unavailable')
        if not result.returncode and row['http'] == '200':
            payload = path.read_bytes()
            row['sha256'] = hashlib.sha256(payload).hexdigest()
            if payload.startswith(b'%PDF'):
                found = subprocess.run(['pdftotext', str(path), '-'], timeout=60, capture_output=True)
                text = found.stdout.decode('utf8', 'replace')
            else:
                page = Body()
                page.feed(payload.decode('utf8', 'replace'))
                text = ' '.join(page.text)
            summary = re.sub(r'\s+', ' ', text).strip()
            (cache / (key + '.txt')).write_text(summary)
            row['observation'] = 'philosophy-text' if re.search(r'philosoph', summary, re.I) else 'inspect'
    meta.write_text(json.dumps(row))
    return row


def urls(folder):
    return sorted({urldefrag(r['source_url'])[0] for path in (
        folder / 'majors.tsv', folder.parent / 'readings/programs.tsv') for r in read(path)})


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folder', type=Path)
    ap.add_argument('cache', type=Path)
    ap.add_argument('output', type=Path)
    ap.add_argument('--refresh', action='store_true')
    args = ap.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        write(args.output, list(pool.map(lambda u: get(args.cache, u, args.refresh), urls(args.folder))))
