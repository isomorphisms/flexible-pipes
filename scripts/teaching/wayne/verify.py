"""Offline checks on this particular snapshot. No network access or decryption key needed."""
from pathlib import Path
from collections import defaultdict, Counter
import csv, re

def read(name):
    with open(Path(__file__).parent/'catalog'/(name+'.tsv'),newline='',encoding='utf8') as f:
        return list(csv.DictReader(f,delimiter='\t',quoting=csv.QUOTE_NONE))

def check():
    people=read('people')
    units=read('departments')
    docs=read('documents')
    assert len(people)==len(set(r['key'] for r in people))==1517
    assert len(units)==len(set(r['unit'] for r in people))==94
    assert len(docs)==1993
    assert len({r['sha256'] for r in docs})==1815
    assert len({r['sha256'] for r in docs if r['kind']=='cv'})==250
    assert len(read('gaps'))==33
    authors={p['key']:p for p in people}
    tags=defaultdict(set)
    for d in docs:
        for f in ['source','resolved']:
            assert d[f].startswith(('https://','http://'))
            assert all(t not in d[f].lower() for t in ('login.wayne.edu','sharepoint.com','access_token','?'))
        assert int(d['bytes'])>0
        assert re.fullmatch('[a-f0-9]{64}',d['sha256'])
        assert re.fullmatch('[a-f0-9]{64}',d['text_sha256'])
        assert d['relative_stem'].endswith(d['sha256'][:12])
        if d['kind']=='unsigned':assert d['key'] not in authors
        else:
            p=authors[d['key']]
            assert p['unit']==d['unit'] and p['name']==d['name']
            tags[d['key']].add(d['kind'])
    for p in people:
        assert '@' not in p['name']+p['title']
        got=tags[p['key']]
        assert p['document_types']==','.join(sorted(got))
        for col,criteria in [('teaching',{'teaching','portfolio','embedded','combined'}),
                ('formal_research',{'research','combined'}),('cv',{'cv'}),
                ('any_reviewed_research',{'research','combined','joint','projects','research_narrative','research_profile'})]:
            assert int(p[col])==int(bool(got & criteria))
    for row in units:
        group=[p for p in people if p['unit']==row['unit']]
        assert len(group)==int(row['people'])
        assert sum(p['role']=='postdoc' for p in group)==int(row['postdocs'])
        assert sum(p['scope']=='historical' for p in group)==int(row['historical'])
        assert sum('profile' in tags[p['key']] for p in group)==int(row['profiles'])
        for col in ['teaching','formal_research','any_reviewed_research','cv']:
            assert sum(int(p[col]) for p in group)==int(row[col])
        assert sum(p['teaching']==p['cv']==p['any_reviewed_research']=='1' for p in group)==int(row['teaching_research_cv'])
    ts=[r for r in people if r['teaching']=='1']
    assert len(ts)==26 and len({p['unit'] for p in ts})==17
    assert sum(r['cv']=='1' for r in ts)==13
    assert sum(r['cv']==r['formal_research']=='1' for r in ts)==1
    assert sum(r['cv']==r['any_reviewed_research']=='1' for r in ts)==7
    assert sum(r['cv']=='1' for r in people)==246
    assert sum(r['role']=='postdoc' and r['cv']=='1' for r in people)==7
    print('Verified 94 reporting groups, 1,517 people, 1,993 evidence rows and 1,815 distinct source hashes.')

if __name__=='__main__':check()
