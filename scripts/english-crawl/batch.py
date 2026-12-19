from fetch import candidates, save, Path
from crawl import ThreadPoolExecutor, blocked
from resume import ranked
import sys


def batch(crawl):
    rows = {r["digest"]: r for r in candidates(crawl + "/cdx*.jsonl")}
    work = sorted(
        (
            r
            for d, r in rows.items()
            if not (Path("texts") / d).exists() and not (Path("origin") / d).exists()
        ),
        key=ranked,
    )
    print(len(work), flush=True)
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(lambda r: None if blocked.is_set() else save(r), work))


if __name__ == "__main__":
    batch(sys.argv[1])
