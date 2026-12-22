"""Find History leads in Common Crawl. The input group is frozen at 20 Dec 2026."""

import argparse
import csv
import gzip
import hashlib
import json
import re
import sys
from bisect import bisect_left
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlsplit, unquote
from urllib.request import Request, urlopen

CRAWL = 'CC-MAIN-2026-51'
BASE = f'https://data.commoncrawl.org/cc-index/collections/{CRAWL}/indexes/'
CLUSTER_SHA = '6e58ab92114192adb2668d6781dc7c91f4d3180d44532ba31bc5aaab58fb4f34'
HERE = Path(__file__).resolve().parent
USER_AGENT = 'Blackball-Syllabus/1.0 (+https://github.com/bl4ckb4ll/syllabus)'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def rows(path):
    with path.open(encoding='utf8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def alias(url):
    """Conservatively drop apparent duplicates, retaining original URLs in results."""
    parsed = urlsplit(url)
    return ((parsed.hostname or '').removeprefix('www.'), parsed.path.rstrip('/'), parsed.query)


def roster(history):
    """Select 205 former lead-bearing units minus 67 subsequent recoveries."""
    followup = history / 'followup'
    queue = rows(followup / 'queue.tsv')
    recovered = {r['unitid'] for path in followup.glob('*/campuses.tsv') for r in rows(path)}
    targets = {r['unitid'] for r in queue} - recovered
    receipts = {r['url']: r['status'] for r in rows(followup / 'receipts.tsv')}
    extracted = {r['unitid'] for r in queue if receipts.get(r['url']) == 'extracted'}
    if len(targets) != 138 or len(targets & extracted) != 85:
        raise ValueError('check History followup version')
    hosts = defaultdict(set)
    for year in [2024, 2025]:
        for r in rows(history / f'frame/institutions{year}.tsv'):
            if r['unitid'] in targets and r['domain']:
                hosts[r['domain']].add(r['unitid'])
    if set.union(*hosts.values()) != targets:
        raise ValueError('missing domain')
    # Suppress leads and known course URLs from both national passes.
    prior = {r['url'] for path in ('discovery/hits', 'cc-national/output/candidates',
                                   'followup/queue', 'followup/sources')
             for r in rows(history / (path + '.tsv'))}
    prior.update(r['source'] for r in rows(history / 'portals/sections.tsv'))
    for path in history.glob('*/courses.tsv'):
        prior.update(r['source'] for r in rows(path))
    return hosts, {alias(url) for url in prior}


def index(cache, online):
    path = cache / 'cluster.idx'
    if not path.exists() and online:
        with urlopen(Request(BASE + path.name, headers={'User-Agent': USER_AGENT}), timeout=120) as r:
            data = r.read(128 * 1024**2)
        if sha(data) != CLUSTER_SHA:
            raise ValueError('unexpected cluster.idx response')
        path.write_bytes(data)
    if sha(path.read_bytes()) != CLUSTER_SHA:
        raise ValueError('cluster.idx changed')
    # Retain the immediate predecessor even for the lexically first .edu key.
    entries = []
    previous = None
    with path.open(encoding='utf8') as f:
        for line in f:
            if line.startswith('edu,'):
                if not entries:
                    entries.append(previous)
                entries.append(line.rstrip().split('\t'))
            elif entries:
                break
            else:
                previous = line.rstrip().split('\t')
    return entries


def plan(entries, domains):
    """Every SURT prefix covers the bare host and subdomains, plus a boundary block."""
    keys = [e[0] for e in entries]
    selected = set()
    for domain in domains:
        if not domain.endswith('.edu'):
            raise ValueError('expected an .edu domain')
        prefix = ','.join(reversed(domain.split('.')))
        start = bisect_left(keys, prefix + ')') - 1
        if start < 0:
            raise ValueError('missing predecessor')
        selected.update(range(start, bisect_left(keys, prefix + '-')))
    spans = []
    for i in sorted(selected):
        _, file, offset, length, _ = entries[i]
        start, end = int(offset), int(offset) + int(length) - 1
        if spans and spans[-1][0] == file and start == spans[-1][2] + 1 and end - spans[-1][1] < 8 * 1024**2:
            spans[-1] = file, spans[-1][1], end
        else:
            spans.append((file, start, end))
    return spans


def span_name(span):
    file, start, end = span
    return f'{file}.{start}-{end}'


def fetch_range(url, start, end):
    request = Request(url, headers={'User-Agent': USER_AGENT, 'Accept-Encoding': 'identity',
                                    'Range': f'bytes={start}-{end}'})
    with urlopen(request, timeout=90) as r:
        m = re.fullmatch(fr'bytes {start}-{end}/(\d+)', r.headers.get('Content-Range', ''))
        if r.status != 206 or not m or int(m[1]) <= end:
            raise ValueError('invalid range response')
        data = r.read(end - start + 2)
    if len(data) != end - start + 1:
        raise ValueError('wrong size')
    return data


def acquire(cache, span):
    path = cache / span_name(span)
    if path.exists():
        return
    file, start, end = span
    data = fetch_range(BASE + file, start, end)
    gzip.decompress(data)  # verify the gzip members before caching
    temporary = path.with_suffix('.' + str(start) + '.part')
    temporary.write_bytes(data)
    temporary.replace(path)


def download(cache, spans):
    failures = []
    def job(span):
        try:
            acquire(cache, span)
        except Exception as e:
            failures.append(span)
            print(span_name(span), str(e), file=sys.stderr)
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(job, spans))
    if failures:
        raise ValueError(f'{len(failures)} ranges missing, rerun to resume')


# Broad first pass on CDX keys. Only inspect the URL of a successful capture.
POSSIBLE = re.compile(rb'hist|syllab|[._/-](?:his|hst|amh|euh|afh|lah|woh|ash)[._+%-]*\d')
CODE = re.compile(r'(?:^|[^a-z])(?:hist(?:ory)?|his|hst|amh|euh|afh|lah|woh|ash)[._+ /-]*'
                  r'(?!(?:19|20)\d\d(?!\d))[1-9]\d{1,4}(?!\d)')
SUBJECT = re.compile(r'(?:^|[./_-])(?:history|hist)(?:[./_-]|$)')
OTHER = re.compile(r'(?:art|natural|oral|medical|music|church)[-_.+ ]*history|history-(?:of|art|and-systems)-'
                   r'|/(?:news[^/]*|events?|faculty|alumni|articles?|archives?|tags?|research|'
                   r'about(?:-us)?|who-we-are|blog|stories|publications|profiles|voices|exhibits)/'
                   r'|(?:^|[/_.-])(?:grad|graduate|graduates|phd|masters?|ma|minors?|thesis|alumni|profiles)'
                   r'(?:$|[/_.-])|/(?:19|20)\d\d/\d\d/\d\d/'
                   r'|curriculum-vitae|major-themes|learningcontract|major-by-career|news-history'
                   r'|history-timeline|membership-requirements|/research-facilities|/cadetstudent'
                   r'|/pre-law|/outreach/|/student-showcase/|/law/|^law\.|/[^/]+-research/history'
                   r'|/gender_studies/history|core-curriculum|/index\.php/\d{4}/|\.acquiadev\.')
DOCUMENT = re.compile(r'\.(?:pdf|docx?|rtf|txt)$')
DEGREE = re.compile(r'(?:^|[./_-])(?:majors?|requirements?|bachelors?|ba|bs|b-a|b-s|curriculum|'
                    r'checklist|degree-plan|program-of-study)(?:[./_-]|$)')
PROGRAM = re.compile(r'/(?:undergraduate|programs?|academics|degrees?)(?:/[^/]+){0,4}/history/?$')


def classify(url, hosts):
    if len(url) > 600 or '?' in url or '#' in url or re.search(r'[\x00-\x20\\@]', url):
        return
    parsed = urlsplit(url)
    host = parsed.hostname
    if parsed.scheme not in ('https', 'http') or not host or host != parsed.netloc.lower():
        return
    domain = host
    while domain not in hosts:
        if '.' not in domain:
            return
        domain = domain.split('.', 1)[1]
    s = unquote(host + parsed.path).lower()
    if re.search(r'[\x00-\x1f@?&=]|login|password|token', s) or OTHER.search(s):
        return
    course = CODE.search(s)
    if not course and not SUBJECT.search(s):
        return
    if (course or re.search(r'(^|[./])hist(?:ory)?[./_-]|history[_-]syllab', s)) and (
        re.search(r'syllab|(?:\d|[._-])syl[.-]|/readings?[./]|reading[-_]?list', s)
    ):
        return domain, 'syllabus_or_readings'
    if course and DOCUMENT.search(s) and not re.search(r'proposal|tenure|assessment|newsletter', s):
        return domain, 'course_file'
    if not course and DEGREE.search(s) and not re.search(r'non-thesis|/careers|/transfer/|/assessment/', s):
        return domain, 'major_or_degree'
    if not course and (PROGRAM.search(s) or re.fullmatch(r'history\.[^/]+/undergraduate/?', s)):
        return domain, 'program_page'


def scan(cache, spans, hosts, prior):
    receipts, latest = [], {}
    for n, span in enumerate(spans, 1):
        path = cache / span_name(span)
        file, start, end = span
        if path.stat().st_size != end - start + 1:
            raise ValueError('invalid span size')
        with gzip.open(path, 'rb') as f:
            count = 0
            for count, line in enumerate(f, 1):
                key, timestamp, payload = line.split(b' ', 2)
                if not POSSIBLE.search(key):
                    continue
                meta = json.loads(payload)
                url = meta['url']
                if meta.get('status') != '200':
                    continue
                match = classify(url, hosts)
                if match is None or alias(url) in prior:
                    continue
                domain, signal = match
                lead = (timestamp.decode(), n, count, domain, signal, url,
                        meta['filename'], meta['offset'], meta['length'], meta['digest'])
                key = alias(url)
                if key not in latest or latest[key][0] < lead[0]:
                    latest[key] = lead
        receipts.append((n, file, start, end, sha(path.read_bytes()), count))
    leads = []
    for ts, n, line, domain, signal, url, filename, offset, length, digest in latest.values():
        leads.append((domain, '|'.join(sorted(hosts[domain])), signal, url, ts, n, line,
                      filename, offset, length, digest))
    return receipts, sorted(leads)


def table(header, values):
    lines = [header.split(), *values]
    if not all(len(r) == len(lines[0]) and not any(re.search(r'[\t\n\r]', str(v)) for v in r) for r in lines):
        raise ValueError('invalid TSV')
    return ''.join('\t'.join(map(str, row)) + '\n' for row in lines).encode('utf8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('history', type=Path, help='syllabus/planning/2026-12-18-history')
    parser.add_argument('cache', type=Path)
    parser.add_argument('--download', action='store_true', help='fetch missing files only')
    parser.add_argument('--output', type=Path, help='write to a new directory instead of verifying')
    args = parser.parse_args()
    hosts, prior = roster(args.history)
    if args.download:
        args.cache.mkdir(exist_ok=True, parents=True)
    spans = plan(index(args.cache, args.download), hosts)
    if args.download:
        download(args.cache, spans)
    receipts, leads = scan(args.cache, spans, hosts, prior)
    tables = {
        'ranges.tsv': table('range file start end sha256 records', receipts),
        'leads.tsv': table('domain candidate_unitids signal url capture range record warc offset length digest', leads)
    }
    if args.output:
        args.output.mkdir(parents=True)
    for name, data in tables.items():
        if args.output:
            (args.output / name).write_bytes(data)
        elif (HERE / name).read_bytes() != data:
            raise ValueError('replay mismatch: ' + name)
        print(name, sha(data))
    print(len(hosts), 'domains,', len(spans), 'ranges,', len(leads), 'candidate URLs')


if __name__ == '__main__':
    main()
