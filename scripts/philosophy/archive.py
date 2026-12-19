"""Recover syllabus pages and direct department links from the archived HTTP response."""
import gzip,io
from urllib.parse import urljoin
from fetch import *
from warcio.archiveiterator import ArchiveIterator

def recover(row):
    url=row['url']
    key=hashlib.sha256(url.encode()).hexdigest()[:20]
    dest=Path('archive',key+'.json')
    if dest.exists() and 'error' not in json.loads(dest.read_text()):return
    span=str(row['offset'])+'-'+str(int(row['offset'])+int(row['length'])-1)
    data=dict(url=url,span=span,links=[])
    try:
        r=requests.get('https://data.commoncrawl.org/'+row['filename'],headers={'Range':'bytes='+span},timeout=40)
        if r.status_code!=206 or len(r.content)!=int(row['length']):raise ValueError(str(r.status_code))
        rec=next(ArchiveIterator(io.BytesIO(r.content),check_digests='raise'))
        if rec.rec_headers.get_header('WARC-Target-URI')!=url:raise ValueError('wrong URL')
        body=rec.content_stream().read()
        data.update(sha256=hashlib.sha256(body).hexdigest(),timestamp=row['timestamp'])
        if body.startswith(b'%PDF'):s=subprocess.run(['pdftotext','-','-'],input=body,capture_output=True,timeout=12).stdout.decode(errors='replace')
        else:
            doc=BeautifulSoup(body,'html.parser')
            s=doc.get_text(' ',strip=True)
            data['links']=sorted({urljoin(url,a['href']) for a in doc.select('a[href]') if re.search(r'\.pdf|/readings/',a['href'],re.I)})
        Path('archive',key+'.txt').write_text(' '.join(s.split()))
    except Exception as e:data['error']=str(e)
    dest.write_text(json.dumps(data))
    print(url[:65],len(data['links']),data.get('error',''),flush=True)

Path('archive').mkdir(exist_ok=True)
hits=[h for p in Path('ranges').glob('*.json') for h in json.loads(p.read_text())['hits'] if re.search('syll',h['url'],re.I)]
with concurrent.futures.ThreadPoolExecutor(5) as pool:list(pool.map(recover,hits))
