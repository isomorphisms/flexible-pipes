"""Scan only the Sul Ross course archive prefix in each chosen crawl."""

import json, re, gzip, requests, sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from threading import Event

stop = Event()
base = "https://data.commoncrawl.org/cc-index/collections/"
prefix = b"edu,sulross,srinfo)/hb2504/uploads/syllabi/"


def one(version):
    if stop.is_set():
        return
    tag = "CC-MAIN-" + version
    dest = Path(tag + ".json")
    if dest.exists():
        return
    root = base + tag + "/indexes/"
    jobs = []
    matches = []
    try:
        with requests.get(root + "cluster.idx", stream=True, timeout=90) as response:
            if response.status_code in [403, 429]:
                stop.set()
            response.raise_for_status()
            previous = None
            for l in response.iter_lines(chunk_size=1024 * 256):
                key, file, pos, n, *_ = l.split(b"\t")
                if key < prefix:
                    previous = (file, int(pos), int(n))
                    continue
                if previous:
                    jobs.append(previous)
                    previous = None
                if key.startswith(prefix):
                    jobs.append((file, int(pos), int(n)))
                else:
                    break
        print(tag, len(jobs), flush=True)
        counts = 0
        for f, p, n in jobs:
            url = root + f.decode()
            r = requests.get(url, headers={"Range": f"bytes={p}-{p+n-1}"}, timeout=60)
            if r.status_code in [403, 429]:
                stop.set()
            assert r.status_code == 206 and r.headers["content-range"].startswith(
                f"bytes {p}-{p+n-1}/"
            ), r.status_code
            for l in gzip.decompress(r.content).splitlines():
                if not l.startswith(prefix):
                    continue
                counts += 1
                key, stamp, data = l.split(b" ", 2)
                if re.search(rb"eng[l]?[_-]?(3304|4305)", key):
                    matches.append(dict(json.loads(data), timestamp=stamp.decode()))
        dest.write_text(
            json.dumps(
                dict(
                    records=counts,
                    jobs=[(f.decode(), p, n) for f, p, n in jobs],
                    matches=matches,
                ),
                indent=2,
            )
        )
        print(tag, counts, len(matches), flush=True)
    except Exception as exc:
        print(tag, repr(exc), flush=True)


if __name__ == "__main__":
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(one, sys.argv[1:]))
