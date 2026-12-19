"""Find English courses in collections with no subject in the file name."""

import json, re, urllib.parse
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from fetch import save
from crawl import blocked


def pooled(r):
    u = urllib.parse.urlsplit(r["url"])
    return int(r["length"]) < 12000000 and (
        (u.hostname == "syllabus.chaminade.edu" and u.path == "/get_syllabus")
        or (
            u.hostname == "web-app.usc.edu"
            and re.search(r"/soc/syllabus/\d+/32\d+\.pdf$", u.path)
        )
        or (u.hostname == "digitalcommons.njit.edu" and "hum-syllabi" in u.query)
        or (
            u.hostname == "digitalmeasures.utep.edu"
            and re.search(r"/ai/(rlgunn|jmortiz7|madame4|lex)/schteach/", u.path)
        )
    )


def search():
    hits = {}
    for path in sorted(Path(".").glob("CC-MAIN-*/cdx*.jsonl")):
        for l in path.open():
            if not any(
                x in l
                for x in [
                    "syllabus.chaminade.edu",
                    "web-app.usc.edu",
                    "digitalcommons.njit.edu",
                    "digitalmeasures.utep.edu",
                ]
            ):
                continue
            r = json.loads(l)
            if pooled(r):
                hits[r["digest"]] = r
    Path("pool.json").write_text(json.dumps(hits))
    print(len(hits), flush=True)
    with ThreadPoolExecutor(5) as pool:
        list(pool.map(lambda r: None if blocked.is_set() else save(r), hits.values()))


if __name__ == "__main__":
    search()


def identified():
    for key, r in json.loads(Path("pool.json").read_text()).items():
        p = Path("texts") / key
        if not p.exists():
            continue
        start = " ".join(p.read_text()[:900].split())[:470]
        prefix = "en|english" if "chaminade.edu" in r["url"] else "english|engl|eng|crw"
        if re.search(r"\b(?:" + prefix + r")\s*[-:]?\s*[1-4]\d\d", start, re.I):
            yield r
