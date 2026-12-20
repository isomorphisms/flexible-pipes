"""Scan full institutional SURT prefixes directly from the Common Crawl cluster index."""
from bisect import bisect_left, bisect_right
import gzip, hashlib
from fetch import *

root='https://data.commoncrawl.org/cc-index/collections/CC-MAIN-2026-51/indexes/'
idx=Path('cluster.idx')
if not idx.exists():
    r=requests.get(root+'cluster.idx',timeout=120)
    r.raise_for_status()
    idx.write_bytes(r.content)
if hashlib.sha256(idx.read_bytes()).hexdigest()!='6e58ab92114192adb2668d6781dc7c91f4d3180d44532ba31bc5aaab58fb4f34':
    raise ValueError('cluster changed')
entries=[line.rstrip().split('\t') for line in idx.open()]
keys=[r[0] for r in entries]
domains=[normalize(r['domain']) for r in csv.DictReader(open('schools.tsv'),delimiter='\t')]
work={}
for d in domains:
    prefix=','.join(reversed(d.split('.')))
    start=bisect_right(keys,prefix+')')-1
    end=bisect_left(keys,prefix+'-')
    for i in range(start,end):
        work.setdefault(i,[]).append(d)

def scan(group):
    file,offset,size,schools=group
    target=Path('ranges')/(file+'-'+str(offset)+'.json')
    if target.exists() and 'error' not in json.loads(target.read_text()):return
    span=f'{offset}-{offset+size-1}'
    result=dict(file=file,span=span,domains=sorted(schools),hits=[])
    try:
        r=requests.get(root+file,headers={'Range':'bytes='+span},timeout=45)
        if r.status_code!=206 or not r.headers.get('Content-Range','').startswith('bytes '+span+'/') or len(r.content)!=size:
            raise ValueError(f'range failure {r.status_code}')
        lines=gzip.decompress(r.content).splitlines()
        result['rows']=len(lines)
        for line in lines:
            key,ts,payload=line.split(b' ',2)
            if not re.search(rb'phil|/phi[-_0-9]|/phl[-_0-9]|ethics|epistemology|metaphysics',key):continue
            if not re.search(rb'syll|\.pdf|\.doc|/courses?/|/phi[l]?[-_0-9]',key):continue
            row=json.loads(payload)
            host=urlsplit(row['url']).hostname or ''
            if row.get('status')=='200' and any(host==d or host.endswith('.'+d) for d in schools):
                row['timestamp']=ts.decode()
                result['hits'].append(row)
    except Exception as e:
        result['error']=str(e)
    target.write_text(json.dumps(result)+'\n')
    print(file,offset,len(result['hits']),result.get('error',''),flush=True)

groups=[]
for i,schools in sorted(work.items()):
    _,file,start,length,_=entries[i]
    start,length=int(start),int(length)
    if groups and groups[-1][0]==file and sum(groups[-1][1:3])==start and groups[-1][2]<4500000:
        groups[-1][2]+=length
        groups[-1][3].update(schools)
    else: groups.append([file,start,length,set(schools)])
print(len(groups),sum(g[2] for g in groups),flush=True)
Path('ranges').mkdir(exist_ok=True)
with concurrent.futures.ThreadPoolExecutor(10) as pool:
    list(pool.map(scan,groups))
