"""Verify Common Crawl WARC payload digests and extract British literature syllabi."""

import json, hashlib, base64, io, requests, subprocess
from pathlib import Path
from warcio.archiveiterator import ArchiveIterator


def replay(r):
    a = int(r["offset"])
    b = a + int(r["length"]) - 1
    res = requests.get(
        "https://data.commoncrawl.org/" + r["filename"],
        headers={"Range": f"bytes={a}-{b}"},
        timeout=60,
    )
    assert res.status_code == 206 and res.headers["content-range"].startswith(
        f"bytes {a}-{b}/"
    )
    record = next(ArchiveIterator(io.BytesIO(res.content)))
    assert (
        record.rec_type == "response"
        and record.rec_headers.get_header("WARC-Target-URI") == r["url"]
    )
    body = record.raw_stream.read()
    assert base64.b32encode(hashlib.sha1(body).digest()).decode() == r["digest"]
    pdf = next(ArchiveIterator(io.BytesIO(res.content))).content_stream().read()
    assert pdf.startswith(b"%PDF")
    path = Path(r["digest"] + ".pdf")
    path.write_bytes(pdf)
    subprocess.run(["pdftotext", "-layout", str(path), r["digest"]], check=True)
    return dict(r, sha256=hashlib.sha256(pdf).hexdigest())


if __name__ == "__main__":
    rows = [
        r
        for p in sorted(Path(".").glob("CC-MAIN-*.json"))
        for r in json.loads(p.read_text())["matches"]
        if r["status"] == "200"
    ]
    hits = list(map(replay, rows))
    Path("verified.json").write_text(json.dumps(hits, indent=2))
