"""Join reviewed catalog evidence to the national comparison without expanding the syllabus sample."""
import argparse
import re
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlsplit

from frame import read, write, STATES
from sources import urls

RULES = {'prescribed', 'choose-one', 'distribution', 'elective'}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique(rows, key):
    result = {r[key]: r for r in rows}
    require('' not in result and len(result) == len(rows), 'duplicate or missing ' + key)
    return result


def major(row):
    for key in ('school', 'state', 'domain', 'program', 'source_url', 'locator'):
        require(row[key].strip(), (key, row))
    require(row['support'] in ('direct', 'indexed'), row)
    require(any(row[k].strip() for k in ('prescribed', 'choices', 'upper_level', 'capstone')), row)
    url = urlsplit(row['source_url'])
    require(url.scheme in ('http', 'https') and url.hostname, row)
    require(row['state'] in STATES, row)


def original_school(row, observations):
    rules = [r for r in observations if r['rule'] in RULES]
    require(len(rules) == int(row['major_rules']), row['school'])
    if not rules:
        return 'none'
    return 'direct' if any(not r['note'].startswith('Indexed source only') for r in rules) else 'indexed'


def audit(folder):
    scans = unique(read(folder / 'sources.tsv'), 'url')
    require(sorted(scans) == urls(folder), 'run sources.py and review changes')
    for r in scans.values():
        require(r['observation'] in ('philosophy-text', 'inspect', 'unavailable'), r)
        if r['observation'] != 'unavailable':
            require(r['http'] == '200' and re.fullmatch('[0-9a-f]{64}', r['sha256']), r)
        else:
            require(not r['sha256'], r)


def build(folder):
    original = folder.parent / 'readings'
    old = unique(read(original / 'coverage.tsv'), 'school')
    new = unique(read(folder / 'majors.tsv'), 'school')
    require(not old.keys() & new.keys(), 'overlap with original roster')
    mapping = read(folder / 'campuses.tsv')
    require(unique(mapping, 'school').keys() == old.keys() | new.keys(), 'campus list')
    unique(mapping, 'domain')
    frame = unique(read(folder / 'frame.tsv'), 'unitid')
    used = set()
    observations = defaultdict(list)
    for r in read(original / 'programs.tsv'):
        observations[r['school']].append(r)
    # Count only dated primary documents with assignments and a reviewed major-code link.
    primary = {r['id']: r['school'] for r in read(original / 'inventory.tsv') if r['relation'] == 'primary'}
    offerings = {r['document'] for r in read(original / 'documents.tsv') if r['kind'] == 'offering'}
    dated = offerings & {r['document'] for r in read(original / 'readings.tsv')
                         if r['role'] in ('required', 'scheduled')}
    linked = {r['document'] for r in read(original / 'matches.tsv') if r['rule'] in RULES} & dated
    matched = Counter(primary[k] for k in linked)
    output = []
    for m in mapping:
        school = m['school']
        previous = old.get(school, {})
        require(m['domain'] == (previous or new[school])['domain'], school)
        require(m['state'] in STATES | {'GU', 'PR'}, school)
        if previous:
            support = original_school(previous, observations[school])
        else:
            major(new[school])
            require(m['state'] == new[school]['state'], school)
            support = new[school]['support']
        ids = m['unitid'].split('|') if m['unitid'] else []
        for key in ids:
            require(key not in used and key in frame and frame[key]['state'] == m['state'], (key, school))
            used.add(key)
        output.append(dict(**m, origin='history' if previous else 'outline', support=support,
                           assigned_documents=previous.get('assigned_documents', ''),
                           assignments=previous.get('assignments', ''),
                           linked_documents=matched[school] if previous else ''))
    return output


def report(folder, index):
    by_id = {key: r for r in index for key in r['unitid'].split('|') if key}
    frame = read(folder / 'frame.tsv')
    summary = Counter((r['origin'], r['support']) for r in index)
    print('Reviewed schools', sorted(summary.items()))
    print('Original dated assignments, documents, major-linked documents',
          *(sum(int(r[k] or 0) for r in index) for k in ('assignments', 'assigned_documents', 'linked_documents')))
    print('Units by completion and major evidence',
          sorted(Counter((r['status'], by_id.get(r['unitid'], {}).get('support', 'none')) for r in frame).items()))
    gaps = []
    for u in frame:
        school = by_id.get(u['unitid'], {})
        if school.get('support', 'none') != 'none':
            continue
        reason = 'no major rule' if school else 'catalog pending'
        gaps.append(dict(**u, reason=reason))
    return gaps


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folder', type=Path)
    ap.add_argument('--write', action='store_true')
    args = ap.parse_args()
    audit(args.folder)
    rows = build(args.folder)
    for name, table in [('index', rows), ('gaps', report(args.folder, rows))]:
        path = args.folder / (name + '.tsv')
        if args.write:
            write(path, table)
        else:
            require(read(path) == [{k: str(v) for k, v in row.items()} for row in table], name + ' drift')
