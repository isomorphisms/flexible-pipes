"""Read permalink candidates, retaining hash and retrieval outcomes."""
import concurrent.futures, hashlib, json, re, subprocess, requests, csv
from pathlib import Path
from urllib.parse import urlsplit
from bs4 import BeautifulSoup

def fetch(item):
    domain,url = item
    key = hashlib.sha256(url.encode()).hexdigest()[:20]
    target = Path('checks')/(key+'.json')
    if target.exists() and 'cannot use a string' not in target.read_text(): return
    info = dict(domain=domain,url=url,id=key)
    try:
        with requests.get(url,timeout=18,stream=True) as r:
            info.update(http=r.status_code,final=r.url)
            r.raise_for_status()
            data = bytearray()
            for chunk in r.iter_content(65536):
                data.extend(chunk)
                if len(data)>10000000: raise ValueError('over 10 MB')
        info['sha256']=hashlib.sha256(data).hexdigest()
        if b'%PDF' in data[:1024]:
            s=subprocess.run(['pdftotext','-f','1','-l','30','-','-'],input=data,capture_output=True,timeout=12).stdout.decode(errors='replace')
        else:
            s=BeautifulSoup(bytes(data),'html.parser').get_text(' ',strip=True)
        s=' '.join(s.split())
        Path('text',key).write_text(s)
        info['chars']=len(s)
    except Exception as e: info['error']=str(e)[:160]
    target.write_text(json.dumps(info))

def normalize(d):
    return re.sub(r'^(web\.|www2\.|suny\.|newbrunswick\.)','',d)

if __name__=='__main__':
    for folder in ['checks','text']:Path(folder).mkdir(exist_ok=True)
    work={}
    def add(domain,url):
        host=urlsplit(url).hostname or ''
        if host==domain or host.endswith('.'+domain):
            if not re.search(r'catalog|bulletin|handbook|template|/archives?/|/minutes/',url,re.I):
                work[url]=domain
    import sys
    for line in open(sys.argv[1]):
        r=json.loads(line)
        for url in r['urls']:
            if sys.argv[1]=='discovery.jsonl' or re.search(r'phil|phl|/phi|syll|plato|socrates|metaphys|epistemol|ethic|/courses?/|\.pdf',url,re.I): add(r['domain'],url)
    for p in sorted(Path('ranges').glob('*.json')):
        r=json.loads(p.read_text())
        for h in r['hits']:
            for d in r['domains']:
                if re.search(r'syll|/phi(?:l|los)?[-_0-9]+/?$|/phi(?:l|los)?[-_0-9]+\.pdf|/teaching/.*phil.*pdf',h['url'],re.I): add(d,h['url'])
    with concurrent.futures.ThreadPoolExecutor(14) as pool:
        list(pool.map(fetch,[(d,u) for u,d in work.items()]))
