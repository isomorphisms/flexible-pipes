from fetch import *
def shortlist():
    for p in sorted(Path('text').glob('*')):
        s=p.read_text()
        info=json.loads(Path('checks',p.name+'.json').read_text())
        code=re.search(r'\b(?:phil(?:os(?:ophy)?)?|phi|phl|phly|php|phh|phm|phz|phs|phli|phlos|philosop|philo|phlu|phls|phly|phie|philsy|phlg|philosophical studies)[\s:#._–-]{0,5}[A-Z]?\d{2,5}[A-Z]?\b',s[:1800],re.I)
        if not code and not re.search(r'\b(philosophy|philosophical|epistemology|metaphysics|ethics|Concepts of Human Nature)\b',s[:650],re.I):continue
        if len(s)<1200:continue
        if not re.search('grading|grade|assessment|midterm|paper[s]? |exam|assignments?',s,re.I):continue
        if not re.search('readings?|textbook|texts|books|schedule|week [1I]|required materials',s,re.I):continue
        yield p.name,info,code[0] if code else '-',s
if __name__=='__main__':
    for key,info,code,s in shortlist():
        print(key[:6],info['domain'].split('.')[0],code,s[:85])
