"""Collect links to public CVs and academic statements exposed by the faculty directories."""
from capture import *
import sys
cv = re.compile(r'curriculum vit|\bc\.?v\.?\b|\bvita(?:e)?\b|professional record|r[eé]sum[eé]',re.I)
teaching = re.compile(r'teaching (?:philosophy|statement|portfolio)|philosophy of teaching|statement of teaching',re.I)
research = re.compile(r'(?:statement of research|research (?:statement|philosophy))',re.I)
def find(link):
    doc=page(link)
    if doc is None:return
    for a,url,label in anchors(doc,receipt(link)[1]):
        if len(url)>600 or not urlsplit(url).hostname:continue
        host=urlsplit(url).hostname
        if not (host=='wayne.edu' or host.endswith('.wayne.edu')) or 'dev.' in host:continue
        if urlsplit(url).query or not re.search(r'\.(?:pdf|docx?)$',url,re.I):continue
        name=re.sub('[-_]+',' ',urlsplit(url).path.split('/')[-1])
        desc=label[:120]+' '+(name if name.lower().endswith(('.pdf','.doc','.docx')) else '')
        tag='teaching' if teaching.search(desc) else 'research' if research.search(desc) else 'cv' if cv.search(desc) or '/cv/' in url else ''
        if tag:yield url,tag
def links():
    for key,name,title,unit,group,profile,directory in rows('people.tsv'):
        if receipt(profile)[2]!='html':continue
        for url,tag in find(profile):
            yield url,key,tag,profile
if __name__=='__main__':
    records=list(dict.fromkeys(links()))
    save_rows('linked.tsv',records)
    print(Counter(r[2] for r in records),flush=True)
    if 'get' in sys.argv:download([r[0] for r in records],workers=6)
