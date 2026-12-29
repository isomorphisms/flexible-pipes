"""Rehydrate the frozen selection only. No CDX scan, search or roster expansion."""
import argparse
import concurrent.futures
import csv
import hashlib
import json
import re
import subprocess
import unicodedata
from pathlib import Path
from urllib.parse import urlsplit

from htmltext import html_text

ROOT = Path(__file__).resolve().parents[1]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def require(test, message):
    if not test:
        raise ValueError(message)


def rows(path):
    with open(path, encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def save(path, fields, records):
    fields = fields.split()
    lines = ['\t'.join(fields)]
    for record in records:
        cells = [str(record[field]) for field in fields]
        require(not any(re.search(r'[\t\r\n]', cell) for cell in cells), str(cells))
        lines.append('\t'.join(cells))
    path.write_text('\n'.join(lines) + '\n', encoding='utf-8')


def key(url):
    return digest(url.encode())[:20]


def selection(directory):
    pairs = [line.split() for line in (ROOT / 'selected.tsv').read_text().splitlines()]
    selected = dict(pairs)
    require(len(selected) == len(pairs) == 357, 'wrong selected ledger')
    owners = rows(directory / 'syllabi.tsv')
    by_hash = {r['sha256']: r for r in owners}
    require(len(owners) == len(by_hash) == 349, 'wrong source directory')
    urls = {r['id']: r['url'] for r in owners}
    for name in ('discovery.jsonl', 'extra.jsonl'):
        for line in (ROOT / name).read_text().splitlines():
            for url in json.loads(line)['urls']:
                urls[key(url)] = url
    for r in rows(directory / 'captures.tsv'):
        urls[key(r['url'])] = r['url']
    checks = {r['id']: r for r in rows(directory / 'checks.tsv')}
    result = []
    for k, sha in selected.items():
        src = by_hash[sha]
        url = urls[k]
        require(key(url) == k and checks[k]['sha256'] == sha and checks[k]['http'] == '200', k)
        require(key(src['url']) == src['id'] and selected[src['id']] == sha, k)
        result.append(dict(id=k, url=url, sha256=sha, document=src['id'], school=src['school'],
                           relation='primary' if k == src['id'] else 'alias'))
    linked = rows(directory / 'readings/linked.tsv')
    require(len({r['id'] for r in result + linked}) == len(result) + len(linked), 'duplicate source')
    for r in linked:
        parent = next(s for s in owners if s['id'] == r['document'])
        require(key(r['url']) == r['id'] and r['url'] == parent['url'].replace('/syllabus/', '/readings/')
                and urlsplit(r['url']).hostname in ('ocw.mit.edu', 'live.ocw.mit.edu'), r['url'])
        result.append(dict(r, relation='linked', school=parent['school']))
    return result


def extract(data):
    if b'%PDF' not in data[:1024]:
        return {'html': html_text(data)}
    output = {}
    for mode, opts in [('layout', ['-layout']), ('text', [])]:
        run = subprocess.run(['pdftotext', *opts, '-', '-'], input=data, capture_output=True,
                             check=True, timeout=30)
        output[mode] = run.stdout.decode('utf-8', 'replace')
    return output


def normalize(s):
    return ''.join(ch for ch in unicodedata.normalize('NFKD', s).casefold() if ch.isalnum())


def lines(views):
    for mode, text in views.items():
        for page, section in enumerate(text.split('\f'), 1):
            for number, line in enumerate(section.splitlines(), 1):
                if line.strip():
                    yield mode, page, number, line.strip()


def location(mode, page, line):
    return f'HTML line {line}' if mode == 'html' else f'PDF p. {page}, {mode} line {line}'


def capture(row, cache, download):
    path = cache / row['id']
    if not path.exists() and download:
        run = subprocess.run(['curl', '-fsSL', '--proto', '=https,http', '--max-time', '45',
                              '--max-filesize', '10000000', '--retry', '1', '--', row['url']],
                             capture_output=True, check=True, timeout=100)
        path.write_bytes(run.stdout)
    data = path.read_bytes()
    require(0 < len(data) <= 10000000, row['id'])
    return data


def prepare(record, cache, queue, download):
    try:
        data = capture(record, cache, download)
        sha = digest(data)
        state = 'original' if sha == record['sha256'] else 'changed'
        views = extract(data)
        if record['relation'] != 'alias':
            with (queue / (record['id'] + '.txt')).open('w') as f:
                for mode, page, line, text in lines(views):
                    cue = bool(re.search(r'read|text|book|ISBN|optional|bibliograph|recommend|week|schedul', text, re.I))
                    print(location(mode, page, line), '*' if cue else '', text, sep='\t', file=f)
        return dict(record, observed=sha, state=state)
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        return dict(record, observed='', state=type(exc).__name__)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path, help='Blackball education/philosophy directory')
    parser.add_argument('cache', type=Path, help='private raw response directory')
    parser.add_argument('queue', type=Path, help='private review directory')
    parser.add_argument('--download', action='store_true', help='fetch only missing cache entries')
    args = parser.parse_args()
    for folder in (args.cache, args.queue):
        folder.mkdir(exist_ok=True, parents=True)
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        results = list(pool.map(lambda s: prepare(s, args.cache, args.queue, args.download),
                                selection(args.directory)))
    save(args.queue / 'inventory.tsv', 'id document relation school url sha256 observed state', results)
    print(len(results), 'sources including linked schedules')
    if any(not r['observed'] for r in results):
        raise SystemExit('incomplete retrieval, see inventory.tsv')


if __name__ == '__main__':
    main()
