"""Build a person-level table, document inventory and department counts from local captures."""
from convert import *
from roster import pattern
import unicodedata

statements = {'teaching','portfolio','embedded','combined'}
research = {'research','combined'}
broad_research = research | {'research_narrative','projects','research_profile','joint'}
out = Path('catalog')
out.mkdir(exist_ok=True)
def unit_for(k, unit, title, profile):
    if k=='al0615':return 'Mathematics'
    if k=='ba8704':return 'Biological Sciences'
    if k=='ct4442':return 'Computer Science'
    if k=='ek4612':return 'Teacher Education'
    if unit=='Biochemistry':return 'Biochemistry, Microbiology and Immunology'
    if unit=='Pharmacy and Health Sciences' and document_type(profile)=='html':
        h=page(profile).xpath('//h2[normalize-space()="Department"]')
        if h:
            part=plain(h[0].tail or '')
            sib=h[0].getnext()
            if not part and sib is not None and sib.tag!='h2':part=plain(sib.text_content())
            if part in ('Wayne State University Physician Assistant Studies','WSUPAS'):return 'Physician Assistant Studies'
            if part.startswith("Pathologists' Assistant"):return "Pathologists' Assistant Program"
            if part=='Clinical/Medical Laboratory Science':return 'Medical Laboratory Science'
            if 1<len(part)<65 and not re.search(r'\d|@',part):return part
    groups={
      'Engineering':['Engineering Technology','Computer Science','Biomedical Engineering','Civil and Environmental Engineering','Electrical and Computer Engineering','Industrial and Systems Engineering','Mechanical Engineering','Chemical Engineering and Materials Science','Construction Management'],
      'Business':['Technology, Information Systems and Analytics','Global Supply Chain Management','Accounting','Finance','Marketing','Management'],
      'Education':['Teacher Education','Kinesiology, Health and Sport Studies','Theoretical and Behavioral Foundations','Administrative and Organizational Studies']}
    for s in groups.get(unit,[]):
        if s.lower() in title.lower().replace('&','and').replace(', and',' and'):return s
    if unit in groups or unit=='Pharmacy and Health Sciences':return unit+' (college listing)'
    return unit.replace(' And ',' and ').replace('Classical and Modern Languages Literatures and Cultures','Classical and Modern Languages, Literatures and Cultures')

def people():
    ans={}
    for k,name,title,unit,group,profile,source in rows('people.tsv'):
        if not pattern.search(title):continue
        title=plain(re.sub(r'\+?\d{7,}','',title)).strip()
        typ='postdoc' if re.search(r'post[- ]?doc',title,re.I) else 'professor'
        dept=unit_for(k,unit,title,profile)
        ans[k]=[k,name,dept,typ,'directory',title,source,profile]
    for k,name,title,unit,src,scope in rows('additional.tsv'):
        ans[k]=[k,name,unit,'postdoc' if 'Postdoc' in title else 'professor',scope,title,src,src]
    return ans

def slug(s):
    clean=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()
    return re.sub('[^a-z0-9]+','-',clean).strip('-')[:65]

def eligible_cv(u):
    return document_type(u) in ('pdf','doc','docx') and len(plain(text_of(u)))>=500

def build():
    people_map=people()
    items=defaultdict(list)
    selected=rows('selected.tsv')
    automatic=rows('linked.tsv')
    errors=[]
    def add(k,u,kind,location):
        if k not in people_map and kind!='unsigned':raise ValueError((k,u))
        if document_type(u) not in ('pdf','html','docx','doc') or not plain(text_of(u)):
            errors.append([k,kind,receipt(u)[2],u])
            return
        if (k,u,kind) not in items:items[k,u,kind]=[location]
    for k,name,unit,role,scope,title,src,u in people_map.values():
        if scope!='historical' or '/profile/' in u or k in ('saifullah','dicarlo','evans','chaby','vanhees'):
            add(k,u,'profile','Appointment page or group roster')
    for k,u,tag,note in selected:add(k,u,tag,note)
    for u,k,tag,profile in automatic:
        if k not in people_map:continue
        if tag=='cv' and eligible_cv(u):add(k,u,'cv','Linked CV, résumé or Wayne State professional record')
        elif tag=='cv':errors.append([k,tag,document_type(u),u])
    for k,tag,note in rows('embedded.tsv'):
        u=people_map[k][-1]
        if k=='an7995':u=next(r[0] for r in automatic if r[1]==k)
        add(k,u,tag,note)
    # These pages give useful leads. Check their actual language before promotion.
    for k,person in people_map.items():
        u=person[-1]
        if (k,u,'profile') not in items or person[4] not in ('directory','supplement'):continue
        if any((k,u,kind) in items for kind in broad_research):continue
        paras=[s for s in text_of(u).splitlines() if len(s)>=200 and re.search(r'\b(?:my (?:current )?(?:research|work|lab|scholarship)|I (?:investigate|study|examine|explore|research|focus on))\b',s,re.I)]
        if paras:add(k,u,'research_lead','First-person research language in profile, unreviewed')
    kinds=defaultdict(set)
    paths={}
    documents=[]
    for k,u,tag in sorted(items):
        location=items[k,u,tag][0]
        row=people_map.get(k,[k,'Unattributed',{'music':'Music','comm':'Communication','art':'Art and Design'}.get(k)])
        name,unit=row[1:3]
        _,final,status,h,size,dt=receipt(u)
        raw=payload(u)
        txt=text_of(u).encode()
        assert digest(raw)==h and len(raw)==int(size) and len(txt)>0
        if (k,h) not in paths:
            paths[k,h]=slug(unit)+'/'+slug(name)[:42]+'-'+k+'/'+h[:12]
        pref=paths[k,h]
        kinds[k].add(tag)
        documents.append([k,unit,name,tag,location,document_type(u),dt,size,h,digest(txt),'OCR' if stem(u).with_suffix('.ocr').exists() else 'text',pref,u,final])
    documents.sort(key=lambda r:(r[1],r[2],r[3],r[12]))
    save_rows(out/'documents.tsv',[['key','unit','name','kind','locator','format','captured_utc','bytes','sha256','text_sha256','extraction','relative_stem','source','resolved']]+documents)
    save_rows(out/'gaps.tsv',[['key','kind','response','source']]+sorted(errors))
    data=[]
    for k,r in people_map.items():
        tags=kinds[k]
        data.append(r+[int(bool(tags&statements)),int(bool(tags&research)),int(bool(tags&broad_research)),int('cv'in tags),','.join(sorted(tags))])
    data.sort(key=lambda r:(r[2],r[1]))
    save_rows(out/'people.tsv',[['key','name','unit','role','scope','title','appointment_source','profile','teaching','formal_research','any_reviewed_research','cv','document_types']]+data)
    summary=[]
    for unit in sorted(set(r[2] for r in data)):
        group=[r for r in data if r[2]==unit]
        summary.append([unit,len(group),sum(r[3]=='postdoc' for r in group),sum(r[4]=='historical' for r in group),sum('profile' in kinds[r[0]] for r in group),*[sum(r[i] for r in group)for i in range(8,12)],sum(r[8]*r[10]*r[11] for r in group)])
    save_rows(out/'departments.tsv',[['unit','people','postdocs','historical','profiles','teaching','formal_research','any_reviewed_research','cv','teaching_research_cv']]+summary)
    print('columns', [sum(r[i] for r in summary) for i in range(1,10)],'units',len(summary),'rows',len(documents),'unique sources',len({r[8] for r in documents}))
    print('types',Counter(r[3] for r in documents),'gaps',Counter(r[1] for r in errors))
    print('three',[(r[1],r[4]) for r in data if r[8]*r[10]*r[11]],'postdocs',Counter((r[4],r[8],r[10],r[11])for r in data if r[3]=='postdoc'))
    print('statements',Counter((r[3],r[4])for r in data if r[8]),'profile people',Counter(r[4]for r in data))
if __name__=='__main__':build()
