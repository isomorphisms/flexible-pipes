"""Keep full public source versions outside Git. Never turn a download into a reviewed pair."""
import argparse
import hashlib
import os
import subprocess
import tempfile
from pathlib import Path
from urllib.parse import urldefrag

from build import DOCUMENTS, HERE, load, origin, write


def fetch(url):
    result = subprocess.run([
        'curl', '-fsSL', '--proto', '=https,http', '--max-time', '40',
        '--max-filesize', '32000000', '--retry', '1', '--retry-max-time', '45',
        url], check=True, capture_output=True)
    return result.stdout


def keep(root, payload, pin=None):
    sha = hashlib.sha256(payload).hexdigest()
    if not payload or (pin and sha != pin['sha256']):
        raise ValueError('missing or changed bytes')
    dest = root / sha
    if dest.exists():
        if dest.read_bytes() != payload:
            raise ValueError('cache corruption')
    else:
        with tempfile.NamedTemporaryFile(dir=root, delete=False) as tmp:
            tmp.write(payload)
        os.replace(tmp.name, dest)
    return sha


def capture(root, imported=None, live=False, only=(), repository_only=False, download=fetch):
    sources, people, _, pins, _ = load()
    root = root.resolve()
    if root.is_relative_to(HERE.parents[2]):
        raise ValueError('choose a private directory outside the checkout')
    root.mkdir(parents=True, exist_ok=True, mode=0o700)
    if only:
        selected = {people[key][k] for key in only for k in DOCUMENTS} - {'-'}
    else:
        selected = set(pins)
        if live:
            selected.update(p[k] for p in people.values() for k in DOCUMENTS if p[k] != '-')
    if repository_only:
        selected = {sid for sid in selected if 'revision' in pins.get(sid, {})}
        if not selected:
            raise ValueError('no repository sources selected')
    rows = []
    fetched = {}
    failures = 0
    for sid in sorted(selected):
        pin = pins.get(sid)
        url = origin(pin, raw=True) if pin else urldefrag(sources[sid]['url']).url
        result = dict(source_id=sid, url=url, sha256='', status='')
        try:
            if not pin and not live:
                raise ValueError('unversioned source requires --live')
            if pin and (root / pin['sha256']).exists():
                data = (root / pin['sha256']).read_bytes()
            elif imported:
                data = (imported / sid).read_bytes()
            else:
                if url not in fetched:
                    fetched[url] = download(url)
                data = fetched[url]
            if pin and 'bytes' in pin and len(data) != int(pin['bytes']):
                raise ValueError('unexpected archive length')
            if url.lower().endswith('.pdf') and not data.startswith(b'%PDF-'):
                raise ValueError('expected PDF')
            result['sha256'] = keep(root, data, pin)
            result['status'] = 'verified' if pin else 'needs_review'
        except (OSError, subprocess.CalledProcessError, ValueError) as exc:
            result['status'] = 'failed_' + type(exc).__name__
            failures += 1
        rows.append(result)
    with tempfile.NamedTemporaryFile(dir=root, suffix='.tsv', delete=False) as tmp:
        receipt = Path(tmp.name)
    write(receipt, rows)
    print(f'{len(rows)} requests, {failures} failures. Receipt {receipt}')
    return failures


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('cache', type=Path)
    cli.add_argument('--import-dir', type=Path, help='local source files named by ID, no network')
    cli.add_argument('--repository-only', action='store_true', help='verify the Git source subset only')
    cli.add_argument('--live', action='store_true', help='also retrieve unpinned document URLs for review')
    cli.add_argument('--person', action='append', default=[], help='limit to this person’s documents, repeatable')
    args = cli.parse_args()
    raise SystemExit(bool(capture(args.cache, args.import_dir, args.live, args.person, args.repository_only)))
