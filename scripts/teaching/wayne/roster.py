"""Build a Wayne directory frame and retrieve the public role pages."""
from capture import *
from itertools import zip_longest

def cards(url):
    doc=page(url)
    if doc is None: return
    if '/faculty-roster' in url:
        for row in doc.xpath('//tr[td[@class="name"]]'):
            name,title,unit,kind,_,key = [plain(c.text_content()) for c in row.xpath('td')]
            if not re.fullmatch('[a-z]{2}[0-9]{4}',key): continue
            yield [key,name,title,unit,kind,'https://wayne.edu/people/'+key,url]
        return
    subjects = {'education':'Education','engineering':'Engineering','nursing':'Nursing','cfpca':'Fine Arts','comm':'Communication','theatreanddance':'Theatre and Dance','socialwork':'Social Work','ilitchbusiness':'Business','law':'Law','applebaum':'Pharmacy and Health Sciences','sis':'Information Sciences','honors':'Honors'}
    unit=subjects.get(urlsplit(url).hostname.split('.')[0],url.split('/')[-1].replace('-',' ').title())
    if '/students/postdocs' in url: unit='Pharmacology'
    if '/art/' in url: unit='Art and Design'
    if '/music/' in url: unit='Music'
    for a,link,label in anchors(doc,receipt(url)[1]):
        match=re.search(r'/profile/([a-z]{2}\d{4})/?$',link)
        if not match or 'profile-img' in a.get('class',''): continue
        parent=a.getparent()
        labels=[plain(s) for s in parent.itertext() if plain(s)]
        labels=list(dict.fromkeys(s for s in labels if '@' not in s and not re.search(r'\d{3}[-. )]',s)))
        if not labels:continue
        name=labels[0]
        role=' '.join(labels[1:])[:240]
        header=a.xpath('preceding::h2[1]|preceding::h3[1]')
        group=parent.get('data-card') or (plain(header[-1].text_content()) if header else '')
        yield [match[1],name,role,unit,group,link,url]

pattern = re.compile(r'\b(?:prof(?:ess?or)?s?\.?|post[- ]?doc(?:toral)?s?)\b',re.I)
def batch(directories):
    people={}
    for url in directories:
        for row in cards(url):
            key,name,role,unit,group,link,source=row
            if not pattern.search(role) and not re.search(r'full.time faculty|chair|post[- ]?doc',group+' '+role,re.I): continue
            if group in ('Voluntary Faculty','Affiliate Faculty') and 'Nouhan' not in name: continue
            if re.search('emerit',role+' '+group,re.I): continue
            if key not in people or ('/department/' in source and 'Center' not in unit):people[key]=row
    return list(people.values())

def ordered(records):
    families=defaultdict(list)
    for row in records: families[urlsplit(row[5]).hostname].append(row[5])
    return [url for group in zip_longest(*families.values()) for url in group if url]

if __name__=='__main__':
    import sys
    directories=[r[0] for r in rows('directories.tsv')]
    extra=['https://cfpca.wayne.edu/music/faculty-staff','https://pharmacology.med.wayne.edu/students/postdocs']
    download(extra)
    directories=directories+extra
    people=batch(directories)
    save_rows('people.tsv',people)
    save_rows('appointments.tsv',[row for d in directories for row in cards(d)])
    print('By host:',Counter(urlsplit(r[5]).hostname for r in people),flush=True)
    if 'get' in sys.argv:
        download(ordered(people),workers=22)
