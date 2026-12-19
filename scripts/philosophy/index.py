"""Query Common Crawl for each supplied school, preserving request and capture coordinates."""
import csv, json, re, time, concurrent.futures, requests, sys
from pathlib import Path

def query(row):
    domain, pattern = row
    target = Path('index') / (pattern.replace('/','_').replace('*','ALL')+'.json')
    if target.exists():
        return
    params = dict(url=pattern, output='json')
    url = f'https://index.commoncrawl.org/{crawl}-index'
    log = dict(domain=domain,pattern=pattern,request=requests.Request('GET',url,params=params).prepare().url,hits=[])
    try:
        response = requests.get(url,params=params,timeout=50)
        log['http'] = response.status_code
        if response.status_code == 200:
            rows = [json.loads(line) for line in response.content.splitlines() if line.strip()]
            log['rows'] = len(rows)
            log['hits'] = [r for r in rows if r.get('status')=='200' and re.search(r'syll|\.pdf|/courses?/|/phil\w*[-_ ]?\d',r['url'],re.I)]
        else:
            log['error'] = response.text[:180]
    except Exception as e:
        log['error'] = str(e)
    target.write_text(json.dumps(log,ensure_ascii=False)+'\n')
    print(pattern,log.get('http'),len(log['hits']),flush=True)
    time.sleep(1)

if __name__=='__main__':
    crawl = sys.argv[1]
    Path('index').mkdir(exist_ok=True)
    with open('schools.tsv') as f:
        work = [(r['domain'],'philosophy.'+r['domain']+'/*') for r in csv.DictReader(f,delimiter='\t')]
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        list(pool.map(query, work))
