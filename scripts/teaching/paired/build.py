"""Resolve reviewed document pairs and export the student-facing Blackball tables."""
import argparse
import re
import sys
from pathlib import Path
from urllib.parse import urldefrag, urlsplit

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'philosophy' / 'curricula'))
from frame import read, write

DOCUMENTS = ('teaching_statement', 'research_statement', 'cv')
TIMING = {'public_copy', 'advance_policy', 'dated_source', 'restricted_policy',
          'assigned_reading', 'assigned_homework', 'syllabus', 'account_only'}


def index(rows, field):
    result = {}
    for row in rows:
        key = row[field]
        if not key or key in result:
            raise ValueError(f'duplicate or blank {field}: {key}')
        result[key] = row
    return result


def validate(sources, people, checks, pins):
    used = set()
    for person in people.values():
        documents = set()
        for field in ('identity_source', *DOCUMENTS):
            sid = person[field]
            if sid == '-' and field in ('research_statement', 'cv'):
                continue
            source = sources[sid]
            identity = field == 'identity_source'
            kinds = {'profile', 'teaching_page', 'cv'} if identity else {field}
            if (source['person'] != person['person'] or source['kind'] not in kinds
                    or source['status'] != 'text' or (sid in used and not (field == 'cv' and person['identity_source'] == sid))):
                raise ValueError(f"check {person['person_id']} {field} {sid}")
            if identity:
                used.add(sid)
                continue
            url = source['url']
            bare, section = urldefrag(url)
            if any(urldefrag(other).url == bare and
                   (not re.fullmatch(r'page=[1-9][0-9]*', section) or
                    not re.fullmatch(r'page=[1-9][0-9]*', urldefrag(other).fragment))
                   for other in documents):
                raise ValueError(f'check dossier sections {url}')
            if url in documents:
                raise ValueError(f'duplicate document {url}')
            documents.add(url)
            used.add(sid)
    for row in checks:
        person = people[row['person_id']]['person']
        if row['timing'] not in TIMING or not row['open_question']:
            raise ValueError(row)
        if (row['timing'] == 'account_only') != (row['material_ids'] == '-'):
            raise ValueError(row)
        for field in ('account_ids', 'material_ids'):
            if field == 'material_ids' and row[field] == '-':
                continue
            if not row[field].strip():
                raise ValueError(row)
            for sid in row[field].split():
                s = sources[sid]
                if s['person'] != person or s['status'] != 'text':
                    raise ValueError(f'wrong person or unread {sid}')
                if field == 'material_ids' and s['kind'] in (*DOCUMENTS, 'profile', 'research_overview'):
                    raise ValueError(f'self-description used as material {sid}')
                used.add(sid)
        if row['timing'] == 'dated_source' and not pins.keys() & set(row['material_ids'].split()):
            raise ValueError('missing dated source')
    for sid, pin in pins.items():
        if (sid not in used or not re.fullmatch(r'[a-f0-9]{64}', pin['sha256'])
                or not all(re.fullmatch(r'[a-f0-9]{40}', pin[k]) for k in ('revision', 'git_blob'))
                or not re.fullmatch(r'[\w.-]+/[\w.-]+', pin['repository'])
                or '..' in pin['path'] or pin['path'].startswith('/')):
            raise ValueError(pin)
    for sid in used:
        if urlsplit(sources[sid]['url']).scheme not in ('http', 'https'):
            raise ValueError(sid)
    return used


def link(label, url):
    return f"[{label}]({url.replace(' ', '%20').replace('(', '%28').replace(')', '%29')})"


def origin(pin, raw=False):
    if 'archive_url' in pin:
        return pin['archive_url']
    host = 'raw.githubusercontent.com' if raw else 'github.com'
    part = '' if raw else 'blob/'
    return f"https://{host}/{pin['repository']}/{part}{pin['revision']}/{pin['path']}"


def load():
    frame = read(HERE.parent / 'sources.tsv')
    other = read(HERE / 'additional.tsv')
    sources = index(frame + other, 'source_id')
    people = index(read(HERE / 'people.tsv'), 'person_id')
    index(people.values(), 'person')  # require manual disambiguation of homonyms
    checks = read(HERE / 'checks.tsv')
    pins = index(read(HERE / 'snapshots.tsv'), 'source_id')
    used = validate(sources, people, checks, pins)
    used.update(s['source_id'] for s in other)
    index([sources[sid] for sid in used], 'url')
    selected = {p['teaching_statement'] for p in people.values()}
    for row in read(HERE / 'editions.tsv'):
        old, new = row['log_id'], row['review_id']
        if (new not in selected or sources[old]['person'] != sources[new]['person']
                or sources[old]['kind'] != 'teaching_statement' or old in selected):
            raise ValueError(row)
        selected.add(old)
    pending = [s for s in frame if s['kind'] == 'teaching_statement'
               and s['source_id'] not in selected]
    for r in read(HERE.parent / 'captures.tsv'):
        sid = r['source_id']
        if sid in used:
            if r['archive_url'] != sources[sid]['url'] or sid in pins or not re.fullmatch('[a-f0-9]{64}', r['sha256']):
                raise ValueError(r)
            pins[sid] = r
    return {k: sources[k] for k in sorted(used)}, people, checks, pins, pending


def build(out):
    sources, people, checks, pins, pending = load()
    out.mkdir(parents=True, exist_ok=True)
    write(out / 'sources.tsv', list(sources.values()))
    write(out / 'people.tsv', list(people.values()))
    write(out / 'checks.tsv', checks)
    write(out / 'snapshots.tsv', [p for p in pins.values() if 'revision' in p])
    write(out / 'captures.tsv', [p for p in pins.values() if 'archive_url' in p])
    if pending:
        write(out / 'unreviewed.tsv', pending)
    elif (out / 'unreviewed.tsv').exists():
        raise ValueError('remove obsolete unreviewed.tsv from build output')
    paired = [p for p in people.values() if p['research_statement'] != '-']
    triples = [p for p in paired if p['cv'] != '-']
    count = sum(all(p[f] in pins for f in DOCUMENTS) for p in triples)

    def cite(sid, label=None):
        if sid == '-':
            return 'Unverified'
        return link(label or sid, sources[sid]['url'])

    def cites(ids):
        return ' · '.join(cite(i) for i in ids.split()) if ids != '-' else ''

    review = ['# Compare the documents', '', f'{len(people)} instructors reviewed for pairs, {len(paired)} with both statements, '
              f'{len(triples)} with both statements and a CV. {len(pins)} files have exact '
              f'[source versions](versions.md), including {count} complete trios.']
    if pending:
        review += ['', f'Another [{len(pending)} teaching records](unreviewed.tsv) await pairing.']
    review += ['', '[Read the course examples](#check-a-particular-class) · [How to use this collection](README.md)', '',
               'Open a name to check the match. “Unverified” can mean an unreadable file, a link we could not find or a different kind of document. Dates vary.',
               '', '| Instructor | Teaching | Research | CV | How the documents fit together |',
               '| --- | --- | --- | --- | --- |']
    for p in sorted(people.values(), key=lambda r: r['person'].split()[-1]):
        docs = [cite(p[k], label) for k, label in zip(DOCUMENTS, ('Teaching', 'Research', 'CV'))]
        review.append('| ' + ' | '.join([cite(p['identity_source'], p['person']), *docs, p['basis_and_limits']]) + ' |')
    review += ['', '## Check a particular class', '',
               'Open the numbered links to inspect each document. Source IDs and page references are in [the source list](sources.tsv).', '']
    for r in checks:
        name = people[r['person_id']]['person']
        review += [f"### {r['setting']} · {r['term']}", '',
                   f"**{name}** · {cites(r['account_ids'])}", '', r['account'], '',
                   (r['student_evidence'] + ' ' + cites(r['material_ids'])).rstrip(), '', r['open_question'], '']
    (out / 'compare.md').write_text('\n'.join(review), encoding='utf8')
    versions = ['# Exact source versions', '',
                'The [repository records](snapshots.tsv) identify the source files we verified. Their checksums apply to the underlying files, including notebooks that render as web pages. The [three archive records](captures.tsv) come from the earlier Wayne State investigation. We carried their checksums forward without fetching those PDFs again.', '',
                '| ID | Version checked | Public page or file |', '| --- | --- | --- |']
    for sid, pin in pins.items():
        versions.append(f"| {sid} | {link(origin(pin).split('/')[-1], origin(pin))} | {cite(sid, sources[sid]['person'])} |")
    (out / 'versions.md').write_text('\n'.join(versions) + '\n', encoding='utf8')
    print(review[2], len(pending), 'awaiting review')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    build(parser.parse_args().output)
