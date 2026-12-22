"""Read the sealed Flexible Pipes archive offline and verify each document and text derivative."""
from pathlib import Path
import argparse, base64, csv, hashlib, io, os, zipfile
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

sealed_sha='127c5114c4af025ce06d29096bb224f1f8ccb4db7647cfb2801d32ef188085c2'
zip_sha='0571c2b2f6e5e7fe5f007b67e75573349d8328f7ed1b8b046accff725db012c0'

def check(blob, expected, name):
    if hashlib.sha256(blob).hexdigest()!=expected:
        raise ValueError('Checksum mismatch for '+name)

def restore(folder, key, output):
    data=b''.join((folder/('part-%03d'%i)).read_bytes() for i in range(1,35))
    check(data,sealed_sha,'sealed archive')
    plain=AESGCM(base64.urlsafe_b64decode(key.read_bytes().strip())).decrypt(data[:12],data[12:],None)
    check(plain,zip_sha,'reading archive')
    sources=set()
    with zipfile.ZipFile(io.BytesIO(plain)) as z:
        with z.open('documents.tsv') as t:
            rows=list(csv.DictReader(io.TextIOWrapper(t,encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE))
        for r in rows:
            stem=r['relative_stem']
            ext='.html.txt' if r['format']=='html' else '.'+r['format']
            check(z.read(stem+ext),r['sha256'],stem+ext)
            check(z.read(stem+'.txt'),r['text_sha256'],stem+'.txt')
            sources.add(r['sha256'])
        if z.testzip() is not None:raise ValueError('Damaged ZIP')
    print(len(rows),'evidence rows,',len(sources),'unique originals verified.')
    if output:
        os.umask(0o077)
        with output.open('xb') as f:f.write(plain)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('sealed',type=Path,help='Directory of numbered parts')
    p.add_argument('key',type=Path,help='Private key from the offline reading copy')
    p.add_argument('--output',type=Path,help='New private ZIP file. Verify only if omitted.')
    args=p.parse_args()
    restore(args.sealed,args.key,args.output)
