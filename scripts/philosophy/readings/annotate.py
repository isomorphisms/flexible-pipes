"""Locate curated course and reading anchors in a reviewed response cache."""
from argparse import ArgumentParser
from collections import defaultdict
from pathlib import Path

from evidence import Evidence
from review import COURSE_FIELDS, WORK_FIELDS, indexed, record_id
from sources import digest, require, rows, save


def annotate(directory, cache, output):
    inventory = indexed(rows(directory / 'inventory.tsv'), 'id')
    entries = defaultdict(list)
    documents = rows(directory / 'documents.tsv')
    readings = rows(directory / 'readings.tsv')
    for row in documents:
        entries[row['document']].append(row)
    for row in readings:
        entries[row['source']].append(row)
        row['id'] = record_id(row)
    indexed(readings, 'id')
    indexed(documents, 'document')
    for source, group in entries.items():
        data = (cache / source).read_bytes()
        require(digest(data) == inventory[source]['observed'], 'review new bytes ' + source)
        evidence = Evidence(data)
        for row in group:
            row['locator'] = evidence.locate(row['anchor'], row.get('date', ''))
    output.mkdir(exist_ok=False, parents=True)
    save(output / 'documents.tsv', COURSE_FIELDS, documents)
    save(output / 'readings.tsv', WORK_FIELDS, readings)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path, help='Blackball education/philosophy/readings')
    parser.add_argument('cache', type=Path)
    parser.add_argument('output', type=Path, help='new directory for comparison')
    args = parser.parse_args()
    annotate(args.directory, args.cache, args.output)
