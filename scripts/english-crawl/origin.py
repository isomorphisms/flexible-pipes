from fetch import json, re, Path, parse, urllib, base64, hashlib
from crawl import requests, time, ThreadPoolExecutor
from collections import defaultdict
from datetime import datetime, timezone

approved = {
    "sjsu.edu",
    "www.sjsu.edu",
    "catalog.tamiu.edu",
    "catalog.ysu.edu",
    "www.uttyler.edu",
    "digitalmeasures.utep.edu",
    "directory.msutexas.edu",
    "apps.tamusa.edu",
    "blogs.dickinson.edu",
    "www.amu.apus.edu",
    "ocw.mit.edu",
    "valencia.unm.edu",
    "www.york.cuny.edu",
    "blogs.baruch.cuny.edu",
    "www.smu.edu",
    "www.fau.edu",
}


def priority(r):
    u = r["url"].lower()
    return (
        bool(re.search(r"engl[ _-]?(1a|1b|1s|2_|100wb|130[12]|155[01])", u)),
        "syll" not in u,
        u,
    )


def batch(rows):
    for r in sorted(rows, key=priority):
        dest = Path("origin") / r["digest"]
        if dest.exists() or (Path("texts") / r["digest"]).exists():
            continue
        time.sleep(0.7)
        try:
            url = r["url"]
            response = requests.get(url, stream=True, timeout=16, allow_redirects=False)
            if (
                url.startswith("https://sjsu.edu/")
                and response.status_code in (301, 302, 307, 308)
                and response.headers.get("Location")
                == url.replace("https://sjsu.edu/", "https://www.sjsu.edu/")
            ):
                url = response.headers["Location"]
                response.close()
                response = requests.get(
                    url, stream=True, timeout=16, allow_redirects=False
                )
            with response:
                if response.status_code in (429, 403):
                    break
                if response.status_code != 200:
                    raise ValueError(response.status_code)
                payload = response.raw.read(16000000, decode_content=True)
                if len(payload) >= 16000000:
                    raise ValueError("oversize")
                digest = base64.b32encode(hashlib.sha1(payload).digest()).decode()
                t = parse(payload, r)
                dest.write_text(
                    json.dumps(
                        dict(
                            url=url,
                            digest=digest,
                            time=datetime.now(timezone.utc).isoformat(),
                            text=t,
                        )
                    )
                )
                print(digest == r["digest"], len(t), r["url"], flush=True)
        except Exception as e:
            print("ERROR", str(e)[:80], r["url"], flush=True)


if __name__ == "__main__":
    Path("origin").mkdir(exist_ok=True)
    tasks = defaultdict(list)
    for r in json.load(open("inventory.json")):
        u = urllib.parse.urlsplit(r["url"])
        if (
            u.scheme == "https"
            and u.netloc in approved
            and not re.search("/cv/|newsletter|/feed/", u.path, re.I)
        ):
            if u.netloc == "sjsu.edu" and not re.search(
                r"engl[_ -]?(?:[5-7]0|1[0-8][0-9])", u.path, re.I
            ):
                continue
            tasks[u.netloc].append(r)
    parts = []
    for host, rows in tasks.items():
        n = 1
        parts.extend(rows[i::n] for i in range(n))
    with ThreadPoolExecutor(18) as pool:
        list(pool.map(batch, parts))
