"""Text derivatives of public documents, with OCR for scans. Originals stay intact."""
from capture import *
import zipfile, io
from lxml import etree

def document_type(u):
    status=receipt(u)[2]
    if status!='other':return status
    sample=payload(u)[:8]
    if sample.startswith(b'PK\x03\x04'):return 'docx'
    if sample.startswith(b'\xd0\xcf\x11\xe0'):return 'doc'
    return 'other'

def text_of(u):
    f=stem(u).with_suffix('.txt')
    if f.exists():
        existing=f.read_text(errors='replace')
        if existing.count('ÿ')<35 and ('lauren-kalman-art' not in u or stem(u).with_suffix('.ocr').exists()):return existing
    kind=document_type(u)
    if kind=='html':
        doc=page(u)
        for e in doc.xpath('//style|//script|//noscript|//svg|//nav|//footer|//form'):
            e.drop_tree()
        items=doc.xpath('//main') or doc.xpath('//article') or doc.xpath('//body')
        parts=[]
        for section in items:
            for elem in section.xpath('.//p|.//div|.//br|.//li|.//tr|.//h1|.//h2|.//h3|.//h4|.//h5|.//td'):
                elem.tail='\n'+(elem.tail or '')
            parts.append('\n'.join(s for s in map(plain,section.text_content().splitlines()) if s))
        value='\n'.join(parts)
    elif kind=='pdf':
        value=pdf_text(u)
        if value.count('ÿ')>=35 or len(plain(value))<180 or 'lauren-kalman-art' in u:
            import fitz
            with fitz.open(stream=payload(u),filetype='pdf') as pdf:
                parts=[]
                for p in pdf:
                    bitmap=p.get_pixmap(dpi=182,colorspace=fitz.csGRAY)
                    result=subprocess.run(['tesseract','stdin','stdout','-l','eng'],input=bitmap.tobytes('png'),capture_output=True,env=dict(os.environ,OMP_THREAD_LIMIT='1'),timeout=75)
                    parts.append(result.stdout.decode('utf8','replace'))
                value='\f'.join(parts)
                save(stem(u).with_suffix('.ocr'),b'ocr\n')
    elif kind=='docx':
        with zipfile.ZipFile(io.BytesIO(payload(u))) as z:
            xml=etree.fromstring(z.read('word/document.xml'),parser=etree.XMLParser(resolve_entities=False,no_network=True))
        value='\n'.join(''.join(p.itertext()) for p in xml.iter('{*}p'))
    elif kind=='doc':
        with tempfile.TemporaryDirectory() as folder:
            incoming=Path(folder)/'document.doc'
            incoming.write_bytes(payload(u))
            subprocess.run(['soffice','-env:UserInstallation='+(Path(folder)/'office').as_uri(),'--headless','--convert-to','txt:Text (encoded):UTF8','--outdir',folder,str(incoming)],capture_output=True,timeout=65)
            result=incoming.with_suffix('.txt')
            value=result.read_text(errors='replace') if result.exists() else ''
    else:return ''
    save(f,value.encode())
    return value
if __name__=='__main__':
    import sys
    for path in sys.argv[1:]:
        for rec in rows(path):
            u=rec[5] if path=='people.tsv' else rec[0]
            if document_type(u) in ('pdf','html','doc','docx'):
                try:
                    n=len(text_of(u))
                    if n<150: print('short',n,rec[1],flush=True)
                except Exception as exc:print(type(exc).__name__,rec[1],flush=True)
