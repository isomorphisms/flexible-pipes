"""Verify the selected December 2026 WARC response records and preserve bodies privately."""

import argparse
import base64
import gzip
import hashlib
import io
from pathlib import Path
import re
from email.parser import BytesHeaderParser

from history_index import CRAWL, HERE, fetch_range, rows, sha


def archive_digest(data):
    # WARC and CDX use Base32 SHA-1 for interoperability.
    return base64.b32encode(hashlib.sha1(data).digest()).decode()


def payload(data, lead):
    """Accept only a single complete, unencoded response matching this CDX capture."""
    if len(data) != int(lead['length']):
        raise ValueError('wrong WARC range length')
    with gzip.GzipFile(fileobj=io.BytesIO(data)) as f:
        record = f.read(16 * 1024**2)
    if len(record) >= 16 * 1024**2 or not record.endswith(b'\r\n\r\n'):
        raise ValueError('oversized or incomplete WARC record')
    header, block = record[:-4].split(b'\r\n\r\n', 1)
    version, fields = header.split(b'\r\n', 1)
    meta = BytesHeaderParser().parsebytes(fields)
    expected = {
        'WARC-Type': 'response', 'WARC-Target-URI': lead['url'], 'Content-Length': str(len(block)),
        'WARC-Block-Digest': 'sha1:' + archive_digest(block),
        'WARC-Payload-Digest': 'sha1:' + lead['digest']
    }
    if version not in (b'WARC/1.0', b'WARC/1.1') or 'WARC-Truncated' in meta:
        raise ValueError('unsupported record')
    if any(meta.get_all(key) != [value] for key, value in expected.items()):
        raise ValueError('WARC identity or digest mismatch')
    if re.sub(r'\D', '', meta['WARC-Date']) != lead['capture']:
        raise ValueError('wrong capture time')
    http, body = block.split(b'\r\n\r\n', 1)
    status, headers = http.split(b'\r\n', 1)
    headers = BytesHeaderParser().parsebytes(headers)
    if not re.match(rb'HTTP/1\.[01] 200(?: |$)', status) or 'Transfer-Encoding' in headers or 'Content-Encoding' in headers:
        raise ValueError('expected an unencoded HTTP 200')
    if archive_digest(body) != lead['digest']:
        raise ValueError('CDX digest mismatch')
    return body


def recover(cache, lead, selection, online):
    start, size = int(lead['offset']), int(lead['length'])
    if start < 0 or not 0 < size <= 8 * 1024**2:
        raise ValueError('unsupported byte range')
    if not re.fullmatch(fr'crawl-data/{CRAWL}/segments/[\d.]+/warc/CC-MAIN-[\d-]+\.warc\.gz', lead['warc']):
        raise ValueError('unsupported archive path')
    key = sha(lead['url'].encode())[:16]
    path = cache / (key + '.warc.gz')
    if path.exists() or not online:
        data = path.read_bytes()
    else:
        data = fetch_range('https://data.commoncrawl.org/' + lead['warc'], start, start + size - 1)
    body = payload(data, lead)
    if sha(body) != selection['sha256']:
        raise ValueError('unexpected response body')
    if not path.exists():
        path.write_bytes(data)
    (cache / (key + '.body')).write_bytes(body)
    print(key, sha(body), lead['url'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cache', type=Path)
    parser.add_argument('--download', action='store_true')
    args = parser.parse_args()
    if args.download:
        args.cache.mkdir(exist_ok=True, parents=True)
    leads = {r['url']: r for r in rows(HERE / 'leads.tsv')}
    selected = rows(HERE / 'selected.tsv')
    if not selected or len({r['url'] for r in selected}) != len(selected):
        raise ValueError('expected distinct source URLs')
    for selection in selected:
        recover(args.cache, leads[selection['url']], selection, args.download)


if __name__ == '__main__':
    main()
