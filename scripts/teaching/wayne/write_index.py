"""Make the faculty guide legible in the repository without exposing the private corpus."""
from build import *
import sys

def md(value):
    return value.replace('|','&#124;').replace('<','&lt;').replace('>','&gt;')

def link(name,url):
    return '['+md(name)+']('+url.replace(' ','%20').replace('(','%28').replace(')','%29')+')'

def render():
    p=rows(out/'people.tsv')[1:]
    docs=rows(out/'documents.tsv')[1:]
    bykey=defaultdict(list)
    for d in docs:bykey[d[0]].append(d)
    fields={'teaching':'Statement','portfolio':'Portfolio','combined':'Combined statement',
            'embedded':'Embedded','cv':'CV','research':'Research statement',
            'research_narrative':'Narrative','projects':'Projects','research_profile':'Profile','joint':'Joint summary'}
    def col(k,allowed):
        result=[]
        for r in bykey[k]:
            if r[3] not in allowed:continue
            label=fields[r[3]]
            if label=='Combined statement' and allowed==broad_research:label='Research statement'
            if r[3]=='cv' and any(t[3]=='cv' and t[8]==r[8] for t in bykey[k] if t is not r):
                if link(label,r[12])in result:continue
            result.append(link(label,r[12]))
        return ' · '.join(result) or '—'
    lines=['# Wayne State teaching statements by department','',
          'Each name opens an appointment source. The other links open documents at their original sites. An empty cell means the cache has no qualifying item for that person. The [inventory](catalog/documents.tsv) gives page numbers, sections, capture dates and checksums.','',
          'A research narrative explains work or questions in prose. A projects page describes individual projects. Only a link labeled “Research statement” in the research column indicates a document or section explicitly presented as one.','']
    for group,section in [(False,'Directory and supplemental appointments'),(True,'Historical appointments')]:
        lines+=['## '+section,'','| Unit | Author | Teaching | Research | CV | Teaching passage |','|---|---|---|---|---|---|']
        for r in p:
            if r[8]!='1' or (r[4]=='historical')!=group:continue
            k=r[0]
            place=' · '.join(d[4] for d in bykey[k] if d[3] in statements)
            name=link(r[1],r[6])+(' (postdoc)' if r[3]=='postdoc' else '')
            lines+=['| '+' | '.join([md(r[2]),name,col(k,statements),col(k,broad_research),col(k,{'cv'}),md(place)])+' |']
        lines+=['']
    lines+=['## Additional research statements and combined accounts','']
    for r in p:
        if r[8]=='0' and any(d[3] in research|{'joint'} for d in bykey[r[0]]):
            lines+=['- '+link(r[1],r[6])+' · '+r[2]+' · '+col(r[0],research|{'joint'})+(' · historical' if r[4]=='historical' else '')]
    lines+=['','## Postdoctoral appointments','','Lab rosters may be out of date. Historical records have a separate label.','',
            '| Unit | Postdoc | Evidence comes from | Teaching | Research | CV |','|---|---|---|---|---|---|']
    for r in p:
        if r[3]!='postdoc':continue
        k=r[0]
        lines+=['| '+' | '.join([md(r[2]),link(r[1],r[7]),r[4],col(k,statements),col(k,broad_research),col(k,{'cv'})])+' |']
    (out.parent/'statements.md').write_text('\n'.join(lines)+'\n')

if __name__=='__main__':render()
