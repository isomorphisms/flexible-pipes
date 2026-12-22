"""Create a private offline reading copy and a sealed repository copy of the captures."""
from convert import *
from build import statements, broad_research, out
import html as markup
import secrets, shutil, zipfile, sys

def link(path,title):
    return '<a href="'+markup.escape(path,quote=True)+'">'+markup.escape(title)+'</a>'

def guide(records):
    entries=defaultdict(list)
    for r in records:entries[r[0]].append(r)
    people=rows(out/'people.tsv')[1:]
    result=['''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Wayne State • Faculty documents</title>
<style>body{font:17px/1.5 system-ui;background:#fbfaf6;color:#1c3130;max-width:60rem;margin:2rem auto;padding:0 1rem}a{color:#075c64}h1,h2{line-height:1.15;font-family:Georgia,serif}h2{margin:2rem 0 .6rem}summary{cursor:pointer;padding:.65rem 0}article,details{border-top:1px solid #b5c6c1}small{color:#516363}ul{padding-left:1.2rem}li{margin:.7rem 0}a{margin-right:.6em}nav{display:flex;gap:6px;flex-wrap:wrap}nav a{font-size:14px}strong{color:#034e40}</style>
<h1>Wayne State faculty documents</h1>
<p>22 December 2026 · Private reading copy for Blackball</p>
<p>Search this page for a person or department. Open a name to see the documents. Text and originals work offline after extraction. The web links go to the source. Downloaded HTML is saved as source text so opening it won't run the original page.</p>
<p>Some statements predate the Wayne appointment or describe a different institution. A statement records what the author says. A profile alone does not establish how a class was taught.</p>
<h2>Teaching statements</h2><nav>''']
    for r in people:
        if r[8]=='1':result.append(link('#'+r[0],r[1]))
    result.append('</nav><h2>Departments and programs</h2><nav>')
    for row in rows(out/'departments.tsv')[1:]:
        result.append(link('#unit-'+digest(row[0].encode())[:10],row[0]))
    result.append('</nav>')
    unit=''
    for k,name,dept,role,scope,title,source,profile,teach,formal,broad,cv,tags in people:
        if dept!=unit:
            result.append('<h2 id="unit-'+digest(dept.encode())[:10]+'">'+markup.escape(dept)+'</h2>')
            unit=dept
        labels=[s for s,v in [('Teaching statement',teach),('Formal research statement',formal),('Research material',broad if formal=='0' else '0'),('CV',cv)] if v=='1']
        head='<b>'+markup.escape(name)+'</b> · '+markup.escape(title)+' <small>('+scope+')</small> <strong>'+' · '.join(labels)+'</strong>'
        result.append('<details id="'+k+'"'+(' open' if teach=='1' else '')+'><summary>'+head+'</summary>'+link(source,'Appointment source')+'<ul>')
        for r in sorted(entries[k],key=lambda r:r[3]=='profile'):
            fn=r[11]
            result.append('<li>'+markup.escape(r[3].replace('_',' '))+' · '+markup.escape(r[4])+'<br>'+link(fn+'.txt','Text' if r[10]!='OCR' else 'OCR text')+link(fn+suffix(r[5]),'Original '+r[5].upper())+link(r[12],'Web')+'</li>')
        result.append('</ul></details>')
    result.append('<h2>Unsigned college samples</h2>')
    for r in records:
        if r[3]=='unsigned':result.append('<p>'+markup.escape(r[4])+' '+link(r[11]+'.txt','Text')+link(r[11]+suffix(r[5]),'Original')+'</p>')
    return '\n'.join(result).encode()

def suffix(fmt):
    return '.html.txt' if fmt=='html' else '.'+fmt

def zip_content(dest, records, mode):
    files={}
    with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for f in sorted(out.glob('*.tsv')):
            z.write(f,f.name)
        if mode!='text':z.writestr('index.html',guide(records))
        for r in records:
            u=r[12]
            for ext,val,h in [('.txt',text_of(u).encode(),r[9]),(suffix(r[5]),payload(u),r[8])]:
                if ext!='.txt' and mode=='text':continue
                path=r[11]+ext
                assert digest(val)==h
                if path not in files:
                    files[path]=h
                    z.writestr(path,val)
                else:assert files[path]==h
    with zipfile.ZipFile(dest) as z:
        assert z.testzip() is None
        for path,h in files.items():assert digest(z.read(path))==h
        print(mode,len(files),dest.stat().st_size,digest(dest.read_bytes()),flush=True)

def seal(src,dest,key):
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    import base64
    cipher=AESGCM(base64.urlsafe_b64decode(key.read_bytes().strip()))
    nonce=os.urandom(12)
    sealed=cipher.encrypt(nonce,src.read_bytes(),None)
    save(dest,nonce+sealed)
    assert cipher.decrypt(nonce,sealed,None)==src.read_bytes()
    print('verified',dest.name,dest.stat().st_size,digest(dest.read_bytes()),flush=True)

if __name__=='__main__':
    os.umask(0o077)
    key=root/'Wayne-State-2026-12-22.key'
    if not key.exists():save(key,__import__('base64').urlsafe_b64encode(secrets.token_bytes(32))+b'\n')
    data=rows(out/'documents.tsv')[1:]
    for mode in ['text','full']:
        f=root/('wayne-'+mode+'.zip')
        zip_content(f,data,mode)
        seal(f,root/(f.name+'.aes'),key)
    dest=Path('Wayne-State-2026-12-22.zip')
    shutil.copyfile(root/'wayne-full.zip',dest)
    with zipfile.ZipFile(dest,'a') as z:z.write(key,key.name)
    with zipfile.ZipFile(dest) as z:
        assert z.testzip() is None
        assert z.read(key.name)==key.read_bytes()
        print('reading copy checked',len(z.namelist()),dest.stat().st_size)
