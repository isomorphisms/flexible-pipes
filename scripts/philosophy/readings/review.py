"""Verify located evidence and build school coverage."""
from argparse import ArgumentParser
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
from urllib.parse import urljoin

from sources import capture, digest, rows, save, selection, require
from evidence import Evidence

COURSE_FIELDS = 'document kind code title term instructor gen_ed notes anchor locator'
WORK_FIELDS = 'id document source role author title edition portion date anchor locator'
ROLES = {'scheduled', 'required', 'optional', 'bibliography', 'listed'}
KINDS = {'offering', 'undated', 'master', 'sample', 'draft', 'unresolved', 'other', 'variant'}
ASSIGNED = {'scheduled', 'required'}
PROGRAM = {'prescribed', 'choose-one', 'distribution', 'elective'}


def indexed(records, field):
    result = {row[field]: row for row in records}
    require(len(result) == len(records) and '' not in result, 'duplicate or empty ' + field)
    return result


def record_id(row):
    # Stable across reordering and locator or role corrections.
    values = [row[k] for k in ('document', 'source', 'author', 'title', 'portion', 'date', 'edition')]
    return 'ph-' + digest('\t'.join(values).encode())[:20]


def is_assignment(course, work):
    return course['kind'] == 'offering' and work['role'] in ASSIGNED


def verify_sources(directory, cache, records, courses, readings):
    require(len(records) == len(selection(directory)), 'inventory length')
    inventory = indexed(records, 'id')
    tasks = defaultdict(list)
    for row in courses:
        tasks[row['document']].append(row)
    for row in readings:
        tasks[row['source']].append(row)
    def check(src):
        k = src['id']
        tracked = inventory[k]
        require(all(tracked[f] == value for f, value in src.items()), 'altered selection ' + k)
        data = capture(src, cache, False)
        require(digest(data) == tracked['observed'], 'new bytes, review again ' + k)
        state = 'original' if tracked['sha256'] == tracked['observed'] else 'changed'
        require(tracked['state'] == state, 'wrong version ' + k)
        if src['relation'] == 'linked':
            parent = (cache / src['document']).read_text()
            links = re.findall('href="([^"]+)"', parent)
            require(src['url'] in {urljoin(inventory[src['document']]['url'], u) for u in links},
                    'reading page not linked ' + k)
        if tasks[k]:
            evidence = Evidence(data)
            for row in tasks[k]:
                ref = evidence.locate(row['anchor'], row.get('date', ''))
                require(ref == row['locator'], 'locator changed ' + k + ' ' + ref + ' ' + row['locator'])
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(check, selection(directory)))


def validate(inventory, courses, readings, schools, programs):
    docs = indexed(courses, 'document')
    sources = indexed(inventory, 'id')
    roster = indexed(schools, 'school')
    require(len(roster) == 167, 'history roster')
    require(set(docs) == {r['id'] for r in inventory if r['relation'] == 'primary'}, 'review every primary')
    indexed(readings, 'id')
    for doc in courses:
        require(doc['kind'] in KINDS and doc['anchor'] and doc['locator'], doc['document'])
        if doc['kind'] == 'offering':
            require(doc['term'] and (doc['code'] or doc['title']), doc['document'])
    for row in readings:
        source = sources[row['source']]
        require(row['document'] in docs and source['document'] == row['document']
                and source['relation'] != 'alias', 'wrong source ' + row['id'])
        require(row['id'] == record_id(row) and row['role'] in ROLES and row['title']
                and row['anchor'] and row['locator'], 'incomplete reading ' + row['id'])
    for row in programs:
        require(row['rule'] in PROGRAM | {'general-education', 'minor', 'sample-plan', 'program-status'}
                and row['school'] in roster and row['program'] and row['locator'] and row['note']
                and row['source_url'].startswith(('http://','https://')), str(row))


def coverage(inventory, courses, readings, schools, programs):
    sources = indexed(inventory, 'id')
    docs = indexed(courses, 'document')
    assigned = [r for r in readings if is_assignment(docs[r['document']], r)]
    for school in schools:
        name = school['school']
        ids = {k for k in docs if sources[k]['school'] == name}
        require(len(ids) == int(school['selected']), name)
        rules = [p['rule'] for p in programs if p['school'] == name]
        works = [r for r in assigned if r['document'] in ids]
        count = len({r['document'] for r in works})
        yield dict(school, assigned_documents=count, unresolved=len(ids)-count, assignments=len(works),
                   changed=sum(sources[k]['state']=='changed' for k in ids),
                   major_rules=sum(r in PROGRAM for r in rules), program_evidence=len(rules))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('cache', type=Path)
    parser.add_argument('--update-coverage', action='store_true')
    args = parser.parse_args()
    base = args.directory / 'readings'
    inventory, courses, readings, programs = [rows(base / (f + '.tsv')) for f in
                                               ('inventory', 'documents', 'readings', 'programs')]
    schools = rows(args.directory / 'coverage.tsv')
    validate(inventory, courses, readings, schools, programs)
    verify_sources(args.directory, args.cache, inventory, courses, readings)
    stats = list(coverage(inventory, courses, readings, schools, programs))
    fields = 'school domain selected assigned_documents unresolved assignments changed major_rules program_evidence'
    if args.update_coverage:
        save(base / 'coverage.tsv', fields, stats)
    require(rows(base / 'coverage.tsv') == [{k: str(r[k]) for k in fields.split()} for r in stats],
            'stale coverage')
    print(len(courses), 'documents,', len(readings), 'records,',
          sum(r['assignments'] for r in stats), 'required or scheduled in dated offerings')


if __name__ == '__main__':
    main()
