"""Publish only reviewed document fingerprints. Changed documents return to review."""
from review import *
from html import escape as e
from collections import Counter

def table(name,fields,rows):
    with open(name,'w') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n')
        w.writerow(fields.split())
        w.writerows(rows)

schools={normalize(r['domain']):r['school'] for r in csv.DictReader(open('schools.tsv'),delimiter='\t')}
assert len(schools)==167
records=[json.loads(p.read_text()) for p in sorted(Path('ranges').glob('*.json'))]
assert len(records)==205 and all('error' not in r for r in records)
assert set().union(*(set(r['domains']) for r in records))==schools.keys()
hits={h['url']:h for r in records for h in r['hits']}
archive={a['url']:a for a in (json.loads(p.read_text()) for p in Path('archive').glob('*.json')) if 'error' not in a}
linked={u:a for a in archive for u in archive[a]['links']}
checks=[json.loads(p.read_text()) for p in sorted(Path('checks').glob('*.json'))]
table('ranges.tsv','file bytes domains rows matches',[(r['file'],r['span'],','.join(r['domains']),r['rows'],len(r['hits'])) for r in records])
table('checks.tsv','id domain http chars sha256 result',[(r['id'],r['domain'],r.get('http',''),r.get('chars',''),r.get('sha256',''),r.get('error','ok').split(':')[0][:60]) for r in checks])
table('captures.tsv','url timestamp filename offset length digest',[[h[k] for k in 'url timestamp filename offset length digest'.split()] for h in hits.values()])
accepted=dict(line.strip().split() for line in open('selected.tsv'))
rows=[]
seen=set()
for key,info,code,s in shortlist():
    if accepted.get(key)!=info['sha256']:continue
    norm=hashlib.sha256(re.sub(r'\W','',s.lower()).encode()).hexdigest()
    if norm in seen:continue
    seen.add(norm)
    url=info['url']
    domain=info['domain']
    route='Archived syllabus' if url in archive else 'Archived department link' if url in linked else 'Crawl index' if url in hits else 'University search'
    term=re.search(r'\b(?:Spring|Fall|Summer|Winter|Autumn)\s*(?:Term|Semester|Session [AB])?[, ]*(?:19|20)\d\d\b',s[:1200],re.I)
    label='Sample or draft' if re.search('syllabi_samples|sample syllabus|master syllabus|draft|tentative term|semester year|course sample',s[:400]+' '+url,re.I) or url in linked else 'Course document'
    if 'ocw.mit.edu/courses/' in url:code=url.split('/courses/')[1].split('-')[0]+'.'+url.split('/courses/')[1].split('-')[1].upper()
    if code=='-':code='Syllabus'
    topics=[]
    for term_name in ['Introduction to Philosophy','Intro to Philosophy','Introduction to Ethics','Ancient Philosophy','Modern Philosophy','Medieval Philosophy','History of Philosophy','Western Philosophy','Philosophy of Mind','Philosophy of Science','Philosophy of Religion','Philosophy of Law','Philosophy of Art','Philosophy of Film','Philosophy of Food','Philosophy of Mathematics','Engineering Ethics','Political Philosophy','Critical Thinking','Metaphysics','Epistemology','Existentialism','Ethics','Logic','Feminism','Philosophical Problems','Moral Philosophy','Moral Issues','Philosophy and Feminism','Bioethics','Race and Racism','Philosophical Analysis','Theory of Knowledge','Ethical Theory','Philosophy of Love','African Philosophy','Analytic Philosophy','Social Philosophy','Decision Theory','Environmental Philosophy','Biomedical Ethics','Moral Psychology','Philosophical Perspectives','Issues in Brain Science','Problems of Philosophy','Indian Philosophies','Pragmatism','Philosophy and Evolution','Philosophy and Religion','Philosophy and the Arts','Philosophy and Pop Culture','Free Will','Love and Justice','Philosophy of Ecology','Testimony','Philosophy of the Universe','Political Theory','Meaning of Life','Philosophy of History','Self-Knowledge','Perception','Contemporary Philosophy','Aesthetics','Digital Property','Environmental Ethics']:
        if re.search(r'\b'+term_name+r'\b',s[:350],re.I):topics.append(term_name)
    topic=max(topics,key=len,default='')
    if url.endswith('phil_0010_2264_ramirez.pdf'): code,topic='PHIL 0010','Concepts of Human Nature'
    if url.endswith('HumPl9_FA0910.pdf'): code,topic='Hum/Pl 9','Knowledge and Reality'
    if 'HPS.Pl_124' in url: code,topic='HPS/Pl 124','Philosophy of Space and Time'
    if domain=='uog.edu':
        match=re.search('PI [0-9]+',s[:300])
        if match:code=match[0]
    names=', '.join(n for n in 'Plato Aristotle Epicurus Confucius Zhuangzi Augustine Aquinas Machiavelli Descartes Spinoza Leibniz Hobbes Locke Berkeley Hume Rousseau Kant Hegel Marx Mill Nietzsche Peirce Frege Russell Wittgenstein Heidegger Sartre Beauvoir Fanon Arendt Rawls Nozick Foucault Kripke Nagel Putnam Quine Singer Nussbaum'.split() if re.search(r'\b'+n+r'\b',s))
    rows.append([schools[domain],code.upper(),topic,term[0].title() if term else '',label,names,route,url,info['sha256'],key])
rows.sort()
table('syllabi.tsv','school code_hint topic_hint term_hint type names_mentioned route url sha256 id',rows)
counts=Counter(r[0] for r in rows)
tried=Counter(r['domain'] for r in checks)
table('coverage.tsv','school domain checked selected',[(school,d,tried[d],counts[school]) for d,school in schools.items()])
print(len(rows),len(counts),len(checks),len(hits),Counter(r[6] for r in rows),Counter(r[4] for r in rows))
out=['''<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1"><title>Philosophy syllabi · Blackball</title>
<style>body{margin:auto;max-width:900px;background:#f8f5eb;color:#202d29;font:17px/1.45 system-ui;padding:1em}h1,h2{font-family:Georgia,serif;line-height:1.1}h1{font-size:2.6em;margin:.35em 0}h2{margin:0 0 .5em}section{border-top:2px solid #204f43;padding:1em 0}article{padding:.6em 0;border-top:1px solid #cdcaba}a{color:#005549;font-weight:650}small{color:#59584d;display:block}header{position:sticky;top:0;background:#f8f5eb;padding:.65em 0}input{font:inherit;padding:.55em;width:100%;box-sizing:border-box;border:1px solid #456;background:white}summary{cursor:pointer}b{color:#884325}details{margin:1em 0}</style>
<b>BLACKBALL &nbsp; / &nbsp; DECEMBER 2026</b><h1>Philosophy syllabi</h1>''',f'<strong>{len(rows)} documents · {len(counts)} of 167 schools</strong>', '''<p>Open a course document at its university. Course codes, topics and terms are extracted hints. Names are mentions anywhere in the document and may include instructors or optional authors. Check the syllabus for assigned texts.</p><details><summary>Scope and sources</summary><p>Schools come from the history directory. Includes undergraduate, graduate and sample material. Common Crawl CC-MAIN-2026-51 supplied archived pages and leads. University search supplemented those results. A link can change. Each row represents a distinct document after exact text deduplication. Sections and revisions can overlap.</p></details>''']
missing=sorted(set(schools.values())-counts.keys())
out.append(f'<details><summary>{len(missing)} schools without a confirmed match</summary><p>'+e(' · '.join(missing))+'</p></details>')
out.append('<header><input type=search aria-label="Search syllabi" placeholder="School, topic, name or course code"><small id=count></small></header>')
for school in sorted(counts):
    out.append('<section><h2>'+e(school)+'</h2>')
    for name,code,topic,term,label,names,route,url,sha,key in rows:
        if name!=school:continue
        out.append('<article><a href="'+e(url)+'">'+e(' · '.join(filter(None,[code,topic,term])))+' ↗</a><small>'+e(label+' · '+route)+'</small>'+('<div>Mentions '+e(names)+'</div>' if names else '')+'</article>')
    out.append('</section>')
out.append('''<script>const input=document.querySelector("input");function filter(){let n=0;for(const s of document.querySelectorAll("section")){let m=0;for(const a of s.querySelectorAll("article")){const t=(s.firstChild.textContent+" "+a.textContent).toLowerCase();a.hidden=!input.value.toLowerCase().split(/ +/).every(w=>t.includes(w));if(!a.hidden)m++}s.hidden=!m;n+=m}document.getElementById("count").textContent=n+" documents"}input.oninput=filter;filter()</script></html>''')
Path('Blackball-philosophy.html').write_text(''.join(out))
