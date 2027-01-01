"""Read the embedded history coverage rows without evaluating any page code."""
import json,csv,sys,io
line=next(s for s in open(sys.argv[1]) if s.startswith('const embedded = '))
payload=json.loads(line.split(' = ',1)[1].strip().rstrip(';'))
rows=csv.DictReader(io.StringIO(payload['data/history-coverage.tsv']),delimiter='\t')
with open('schools.tsv','w') as out:
    writer=csv.writer(out,delimiter='\t',lineterminator='\n')
    writer.writerow(['school','domain','path'])
    for r in rows:
        if r['path']:writer.writerow([r['institution'],r['domains'],r['path']])
