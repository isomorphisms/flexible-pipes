"""Cache only linked public research materials. Run from a fresh private working directory."""
import concurrent.futures, contextlib, hashlib, os, re, subprocess, tempfile, time
from pathlib import Path
from threading import BoundedSemaphore, Lock
from datetime import datetime, timezone
from urllib.parse import urljoin, urldefrag, urlsplit, quote
from urllib.request import Request, build_opener, HTTPRedirectHandler
class PublicOnly(HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, msg, headers, newurl):
        target=urlsplit(newurl)
        host=target.hostname or ''
        if (host!=urlsplit(request.full_url).hostname or target.username or target.password
                or re.search(r'login|sign.in|sharepoint|auth|sso\.',newurl,re.I)):
            raise HTTPError(request.full_url,code,"redirect outside public page",headers,fp)
        return super().redirect_request(request,fp,code,msg,headers,newurl)
opener=build_opener(PublicOnly)

from urllib.error import HTTPError
from lxml import html
from collections import defaultdict, Counter

root = Path.cwd() / '.flexible-pipes' / 'wayne'
root.mkdir(parents=True, exist_ok=True)
semaphores = defaultdict(lambda:BoundedSemaphore(3))
guard = Lock()
delay = {}

def digest(data):
    return hashlib.sha256(data).hexdigest()

def plain(value):
    return ' '.join(str(value).split())

def save(path, content):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temp:
        temp.write(content)
    os.replace(temp.name, path)

def save_rows(path, rows):
    save(Path(path), ''.join('\t'.join(map(plain,row))+'\n' for row in rows).encode())

def rows(path):
    return [line.split('\t') for line in Path(path).read_text().splitlines() if line]

def stem(url):
    return root / digest(urldefrag(url)[0].strip().encode())

def receipt(url):
    path = stem(url).with_suffix('.tsv')
    return rows(path)[0] if path.exists() else [url,'','pending','','','']

def payload(url):
    path = stem(url)
    return path.read_bytes() if path.exists() else b''

def page(url):
    raw = payload(url)
    if not raw or raw.startswith(b'%PDF'):
        return None
    return html.fromstring(raw.replace(b'\x00',b''),parser=html.HTMLParser(encoding='UTF-8'),base_url=receipt(url)[1] or url)

def anchors(element, base):
    for a in element.xpath('.//a[@href]'):
        href = a.get('href').strip()
        if not href or href.startswith(('#','mailto:','tel:','javascript:')): continue
        target = urldefrag(urljoin(base,href))[0]
        if target.startswith(('http://','https://')):
            yield a, target, plain(a.text_content())

def collect_one(url, refresh=False):
    path = stem(url)
    if not refresh and path.with_suffix('.tsv').exists():
        return receipt(url)[2]
    final, status, checksum, size = '', 'failed', '', 0
    host = urlsplit(url).hostname
    if not host or not url.startswith(('https://','http://')):
        raise ValueError(url)
    if re.search(r'login|sign.in|sharepoint|auth|sso\.',host,re.I) or urlsplit(url).username or urlsplit(url).password:
        raise ValueError('Expected a public document host')
    with semaphores[host]:
        with guard:
            now = time.monotonic()
            start = max(now,delay.get(host,0))
            delay[host] = start + 0.45
        time.sleep(max(0,start - time.monotonic()))
        try:
            request = Request(quote(url,safe=':/%?&=,+;~@!$()*-._'),headers={'User-Agent':'FlexiblePipes/1.0 (public academic documents; https://github.com/isomorphisms/flexible-pipes)'})
            with opener.open(request,timeout=14) as source:
                final = source.url
                if urlsplit(final).hostname in {'login.wayne.edu','accounts.google.com','login.microsoftonline.com'}:
                    status='login'
                else:
                    data = source.read(32000001)
                    if 0 < len(data) <= 32000000 and source.status==200:
                        checksum, size = digest(data),len(data)
                        save(path,data)
                        status='pdf' if data[:5]==b'%PDF-' else 'html' if b'html' in data[:2200].lower() else 'other'
                    else: status='oversize_or_empty'
        except HTTPError as err:
            status = str(err.code)
            if err.code==429:
                with guard:
                    delay[host]=time.monotonic()+max(10,int(err.headers.get('Retry-After','20')) if err.headers.get('Retry-After','').isdigit() else 20)
        except Exception as e:
            status = type(e).__name__
        path.with_suffix('.txt').unlink(missing_ok=True)
        path.with_suffix('.ocr').unlink(missing_ok=True)
        if not checksum:
            path.unlink(missing_ok=True)
        save_rows(path.with_suffix('.tsv'),[[url,final,status,checksum,size,datetime.now(timezone.utc).isoformat(timespec='seconds')]])
        return status

def download(urls, workers=12, refresh=False):
    unique = list(dict.fromkeys(urldefrag(url)[0].strip() for url in urls))
    print('URLs',len(unique),'new',sum(not stem(u).with_suffix('.tsv').exists() for u in unique),flush=True)
    with concurrent.futures.ThreadPoolExecutor(workers) as pool:
        tasks = [pool.submit(collect_one,url,refresh) for url in unique]
        totals=Counter()
        for i, task in enumerate(concurrent.futures.as_completed(tasks),1):
            totals[task.result()]+=1
            if i%100==0: print(i,dict(totals),flush=True)
        print(dict(totals),flush=True)

def pdf_text(url):
    data = payload(url)
    if not data.startswith(b'%PDF-'): return ''
    path = stem(url).with_suffix('.txt')
    if not path.exists():
        try:
            p = subprocess.run(['pdftotext','-enc','UTF-8',str(stem(url)),'-'],capture_output=True,timeout=45)
            save(path,p.stdout)
        except subprocess.TimeoutExpired:
            return ''
    return path.read_text(errors='replace')

def directory_urls():
    index = 'https://wayne.edu/faculty'
    math = 'https://clasprofiles.wayne.edu/department/mathematics'
    download([index,math])
    directory = [url for a,url,text in anchors(page(index), index)
        if urlsplit(url).hostname != 'wayne.edu' and any(k in url for k in ('/faculty','/graduate-faculty-roster','/people/senior-lecturers'))]
    directory += [url for a,url,text in anchors(page(math), math) if '/department/' in url]
    return list(dict.fromkeys(directory+['https://cfpca.wayne.edu/faculty-resources','https://cfpca.wayne.edu/departments']))

if __name__=='__main__':
    import sys
    if sys.argv[1]=='directories':
        links=directory_urls()
        save_rows('directories.tsv',[[link] for link in links])
        download(links)
    else:
        download([row[0] for row in rows(sys.argv[1])],refresh='--refresh' in sys.argv)
