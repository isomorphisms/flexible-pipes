import sys, requests, bisect, gzip, re, json, time, hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import threading

blocked = threading.Event()
ROOT = "https://data.commoncrawl.org/"


def get(path, start, length):
    if blocked.is_set():
        raise PermissionError("archive paused")
    end = start + length - 1
    for i in range(3):
        try:
            with requests.get(
                ROOT + path,
                headers={"Range": f"bytes={start}-{end}"},
                timeout=45,
                stream=True,
            ) as r:
                if r.status_code in (403, 429):
                    blocked.set()
                    raise PermissionError(r.status_code)
                if r.status_code != 206 or not r.headers.get(
                    "Content-Range", ""
                ).startswith(f"bytes {start}-{end}/"):
                    raise ValueError((r.status_code, r.headers.get("Content-Range")))
                body = r.content
                if len(body) != length:
                    raise ValueError("truncated")
                return body
        except PermissionError:
            raise
        except Exception:
            if i == 2:
                raise
            time.sleep(2**i)


def scan(crawl):
    base = "cc-index/collections/" + crawl + "/indexes/"
    idx = Path(crawl + ".idx")
    if not idx.exists():
        r = requests.get(ROOT + base + "cluster.idx", timeout=120)
        r.raise_for_status()
        idx.write_bytes(r.content)
    out = Path(crawl)
    out.mkdir(exist_ok=True)
    prefixes = [
        ",".join(reversed(line.split("\t")[2].split(".")))
        for line in open("schools.tsv")
    ]
    keys = []
    blocks = []
    for line in idx.open():
        key, f, pos, size, *_ = line.rstrip().split("\t")
        keys.append(key.split(" ")[0])
        blocks.append((f, int(pos), int(size)))
    ids = sorted(
        set(
            j
            for p in prefixes
            for suffix in [")", ","]
            for j in range(
                max(0, bisect.bisect_left(keys, p + suffix) - 1),
                bisect.bisect_left(keys, p + chr(ord(suffix) + 1)),
            )
        )
    )
    jobs = []
    for j in ids:
        f, pos, size = blocks[j]
        if (
            jobs
            and jobs[-1][0] == f
            and sum(jobs[-1][1:]) == pos
            and jobs[-1][2] < 8000000
        ):
            jobs[-1][2] += size
        else:
            jobs.append([f, pos, size])
    print(len(jobs), sum(j[2] for j in jobs), flush=True)
    pattern = re.compile(
        rb"engl|literat|/lit[0-9_/-]|syllab|syll[._/-]|shakespear|britlit|amerlit|creative.writ|(?:^|[^a-z])(?:eng|lit|aml|enl|crw|litr|lits|enwr|elc|enls|enlt|eh|en)(?:%20|[-_+.])*[0-9]{3}|/21l-",
        re.I,
    )

    def part(job):
        f, pos, size = job
        dest = out / (f + str(pos) + ".jsonl")
        if dest.exists() or blocked.is_set():
            return
        try:
            raw = get(base + f, pos, size)
            rows = []
            for line in gzip.decompress(raw).splitlines():
                key, stamp, data = line.split(b" ", 2)
                if not pattern.search(key):
                    continue
                host = key.split(b")")[0].decode(errors="replace")
                if not any(host == p or host.startswith(p + ",") for p in prefixes):
                    continue
                r = json.loads(data)
                if r["status"] == "200":
                    rows.append(json.dumps(dict(r, timestamp=stamp.decode())))
            tmp = dest.with_suffix(".tmp")
            tmp.write_text("".join(x + "\n" for x in rows))
            tmp.replace(dest)
            print(f, pos, len(rows), flush=True)
        except Exception as e:
            print("ERROR", job, e, flush=True)

    (out / "blocks.json").write_text(json.dumps(jobs))
    with ThreadPoolExecutor(5) as pool:
        list(pool.map(part, jobs))


if __name__ == "__main__":
    scan(sys.argv[1])
