from fetch import *
links={}
for p in Path('archive').glob('*.json'):
    record=json.loads(p.read_text())
    if 'www.philosophy.pitt.edu/' in record['url']:
        links['pitt.edu']=record['links']
    if 'ocw.mit.edu/courses/24-' in record['url']:
        links.setdefault('mit.edu',[]).extend(record['links'])
with open('links.jsonl','w') as f:
    for domain,urls in links.items():
        print(json.dumps(dict(domain=domain,urls=sorted(set(urls)))),file=f)
