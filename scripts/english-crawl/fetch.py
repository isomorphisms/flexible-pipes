from crawl import get, Path, json, re, hashlib
import io, base64, subprocess, urllib.parse
from bs4 import BeautifulSoup
from warcio.archiveiterator import ArchiveIterator


def doc_skip(u, code):
    return not (
        code
        or "syll" in u
        or "ocw.mit" in u
        or re.search(r"course|fall|spring|summer|seminar", u)
    )


def candidates(pattern="CC-MAIN-*/cdx*.jsonl"):
    for path in sorted(Path(".").glob(pattern), reverse=True):
        for line in path.open():
            r = json.loads(line)
            u = urllib.parse.unquote_plus(r["url"]).lower()
            code = re.search(
                r"(?<![a-z])(?:eng[l]?|litr?|aml|enl|crw|lits|enwr|enls|enlt|eh|en|21l)[ ._-]*\d{3}",
                u,
            )
            subject = code or re.search(
                r"english[./]|/english|shakespeare|literature|creative.writ|/21l-", u
            )
            if "honors.ufl.edu/calendar/" in u:
                continue
            if "longwood.edu" in u and "calendar" in u:
                continue
            if "/feed/" in u:
                continue
            if re.search(
                r"repository.yu.edu|quill-archive|catalog.olemiss.edu|eng403_chap|/newsletter/|digitalworlds.ufl.edu/|/grad-newsletters/",
                u,
            ):
                continue
            if not subject or int(r["length"]) > 12000000:
                continue
            if re.search(
                r"events/calendar|chem.pitt|floodwall|newsletters|/cv/|/blse/|/the-big-read/|angela-reyes|eatingsmart|/hracademy/|course-schedule|/engineering|/etd\.|/resources/mit|/21l-.*?\.pdf",
                u,
            ):
                continue
            if "ocw.mit" in u and not re.search(
                r"/21l-.*?/pages/(syllabus|readings|calendar|schedule)/?$", u
            ):
                continue
            if doc_skip(u, code):
                continue
            doc = re.search(r"\.pdf|\.docx?", u) or "pdf" in r["mime"]
            if (
                "syll" in u
                or (
                    doc
                    and (
                        code
                        or re.search(r"english\.|/english/|shakespeare|literature", u)
                    )
                )
                or (
                    code and re.search(r"reading|schedule|calendar|assignment|/21l-", u)
                )
            ):
                if "my.blc.edu" in u and "?" in u:
                    continue
                yield r


def extract(r):
    data = get(r["filename"], int(r["offset"]), int(r["length"]))
    record = next(ArchiveIterator(io.BytesIO(data)))
    if (
        record.rec_type != "response"
        or record.rec_headers.get_header("WARC-Target-URI") != r["url"]
    ):
        raise ValueError("target")
    body = record.raw_stream.read()
    digest = base64.b32encode(hashlib.sha1(body).digest()).decode()
    if digest != r["digest"]:
        raise ValueError("digest")
    record = next(ArchiveIterator(io.BytesIO(data)))
    payload = record.content_stream().read(30000000)
    return parse(payload, r)


def parse(payload, r):
    if b"%PDF-" in payload[:1024]:
        return subprocess.run(
            ["pdftotext", "-layout", "-", "-"],
            input=payload,
            capture_output=True,
            timeout=25,
            check=True,
        ).stdout.decode()
    if (
        payload.startswith(bytes.fromhex("D0CF11E0A1B11AE1"))
        and r["mime"] == "application/msword"
    ):
        from tempfile import TemporaryDirectory

        with TemporaryDirectory() as folder:
            root = Path(folder)
            document = root / "source.doc"
            document.write_bytes(payload)
            subprocess.run(
                [
                    "soffice",
                    "-env:UserInstallation=" + (root / "profile").as_uri(),
                    "--headless",
                    "--convert-to",
                    "txt:Text (encoded):UTF8",
                    "--outdir",
                    folder,
                    str(document),
                ],
                capture_output=True,
                timeout=45,
                check=True,
            )
            return (root / "source.txt").read_text(encoding="utf-8-sig")
    if payload.startswith(b"PK"):
        import zipfile
        from xml.etree import ElementTree as ET

        xml = zipfile.ZipFile(io.BytesIO(payload)).read("word/document.xml")
        return "\n".join(
            "".join(p.itertext())
            for p in ET.fromstring(xml).iter(
                "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p"
            )
        )
    if "html" not in r["mime"]:
        raise ValueError("unsupported")
    soup = BeautifulSoup(payload, "html.parser")
    for e in soup.select("nav,header,footer,script,style"):
        e.decompose()
    return (soup.find("main") or soup).get_text("\n", strip=True)


def save(r):
    Path("texts").mkdir(exist_ok=True)
    path = Path("texts") / r["digest"]
    if path.exists():
        return
    try:
        t = extract(r)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(t)
        tmp.replace(path)
        print(len(t), r["url"], flush=True)
    except Exception as e:
        print("ERROR", str(e)[:100], r["url"], flush=True)
