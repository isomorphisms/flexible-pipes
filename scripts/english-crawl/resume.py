from fetch import save, json, Path, re
from crawl import blocked, ThreadPoolExecutor
from origin import priority


def ranked(r):
    u = r["url"].lower()
    return (
        "syll" not in u,
        not re.search(
            r"ysu.edu/syllabi|uttyler.edu/.*engl|utep.edu|msutexas|/english/docs/syllabi|tamusa.edu|tamiu.edu|dickinson.edu/syllab|apus.edu/.+syllab",
            u,
        ),
        priority(r),
    )


def run():
    Path("texts").mkdir(exist_ok=True)
    rows = sorted(json.load(open("inventory.json")), key=ranked)

    def one(r):
        if blocked.is_set():
            return
        if (Path("texts") / r["digest"]).exists():
            return
        p = Path("origin") / r["digest"]
        if p.exists() and json.loads(p.read_text())["digest"] == r["digest"]:
            return
        save(r)

    with ThreadPoolExecutor(8) as pool:
        list(pool.map(one, rows))


if __name__ == "__main__":
    run()
