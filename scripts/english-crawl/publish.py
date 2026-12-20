"""Export the public GitHub reader and evidence. Never copy source documents."""

import csv, json, html, collections, sys, re
from pathlib import Path
from urllib.parse import urlsplit
from build import selected, sulross, texas, schools

RESEARCH = "https://github.com/isomorphisms/flexible-pipes/tree/english-common-crawl/scripts/english-crawl"
SITE = "https://github.com/bl4ckb4ll/blackball/tree/english-major/education/english"
PREVIEW = "https://raw.githack.com/bl4ckb4ll/blackball/english-major/education/english/index.html"
ROUTES = [
    (
        "San José State University",
        "2025 general literature plan",
        selected,
        "Seven core courses, two named courses and three literature electives. Preparation, language study and general education are outside the selection.",
    ),
    (
        "Texas A&M International University",
        "2026–27 English BA",
        texas,
        "Thirteen courses cover 39 major hours. ENGL 2328 is a separate core survey. Course titles are expanded for readability. The textbook lists follow the university’s edition and ISBN information.",
    ),
    (
        "Sul Ross State University",
        "2021–22 English BA",
        sulross,
        "Twelve courses cover the major slots on page 3. The examples combine campuses, including Rio Grande College. The British Short Story can replace Shakespeare.",
    ),
]
PUBLIC = {
    "Selected syllabus",
    "Syllabus candidate",
    "Public outline",
    "Open course page",
    "Code needs review",
}


def syllabus(r):
    return r["kind"] in ("Selected syllabus", "Syllabus candidate")


def matched(r):
    return syllabus(r) and r["role"] and r["role"] != "Preparation"


def records():
    result = []
    inventory = {r["digest"]: r for r in json.load(open("inventory.json"))}
    for r in csv.DictReader(open("evidence.tsv"), delimiter="\t"):
        if r["kind"] not in PUBLIC or r["observed"] != r["digest"]:
            continue
        assert r["source"] in ("WARC", "Matching campus copy")
        r["opaque"] = r["opaque"] == "True"
        r["mime"] = inventory[r["digest"]]["mime"]
        for key in ["program", "url", "landing"]:
            if r[key]:
                u = urlsplit(r[key])
                assert (
                    u.scheme in ("http", "https")
                    and u.hostname
                    and not u.username
                    and not u.password
                )
        assert not re.search(
            r"(?i)passcode|meeting id|zoom\.us/|meeting password|[?&](token|key|password|signature|auth)=",
            str(r),
        )
        result.append(r)
    return result


def link(text, url):
    return (
        "["
        + clean(text)
        + "]("
        + url.replace(" ", "%20").replace("(", "%28").replace(")", "%29")
        + ")"
    )


def clean(value):
    return re.sub(
        r"([\[\]|*\\`])", r"\\\1", html.escape(" ".join(value.split()), quote=False)
    )


def module_links(rows):
    modules = collections.defaultdict(dict)
    for r in sorted(rows, key=lambda r: r["capture"]):
        if r["kind"] == "Open course page":
            slug, part = r["url"].split("/courses/")[1].split("/pages/")
            modules[slug][part.strip("/")] = r
    return modules


def counts(rows):
    a = [r for r in rows if syllabus(r)]
    b = [r for r in rows if matched(r)]
    return (
        len(a),
        len({r["domain"] for r in a}),
        len(b),
        len({(r["domain"], r["prefix"], r["code"]) for r in b}),
    )


def readme(rows):
    n, domains, matches, codes = counts(rows)
    modules = module_links(rows)
    pairs = [g for g in modules.values() if "syllabus" in g and "readings" in g]
    calendar = sum("calendar" in g for g in pairs)
    parts = [
        "# What would you read in an English major?",
        f"[Search the HTML reader]({PREVIEW}) · [Browse all 175 schools](schools.md) · [MIT Literature](mit.md) · [Scraping and assembly code]({RESEARCH})",
        "If raw.githack.com shows an external content notice, choose **Open the page**. You can also read the course lists here on GitHub.",
        "Three possible selections follow. Each course links to the university’s original address. Instructors and years vary. No individual student’s transcript is implied. A current university page may have moved or changed.",
        f"Across ten Common Crawl snapshots and a separate 38-snapshot search for two Sul Ross courses, {n:,} distinct documents on {domains} school domains passed the syllabus screen. Of these, {matches:,} have a possible place in a reviewed curriculum, covering {codes:,} school, subject and number combinations. Some are electives or conditional matches. Different sections and versions can share a course number.",
        f"MIT’s separate Literature program has {len(pairs)} offerings with both a syllabus and readings. Of these, {calendar} also have a calendar.",
        "Jump to [San José State](#san-josé-state-university) · [Texas A&M International](#texas-am-international-university) · [Sul Ross State](#sul-ross-state-university).",
    ]
    picks = {r["digest"][:6]: r for r in rows if r["slot"]}
    for name, caption, ids, info in ROUTES:
        first = picks[next(iter(ids))]
        parts.extend(["## " + name, link(caption, first["program"]) + ". " + info])
        for k in ids:
            r = picks[k]
            title = r["title"]

            parts.append(
                "**"
                + link(r["prefix"] + " " + r["code"] + " · " + title, r["url"])
                + "**  \n"
                + clean(
                    r["slot"] + " · " + r["term"] + " · extracted lines " + r["lines"]
                )
                + "  \n"
                + clean(r["notes"])
            )
    parts.extend(
        [
            "## How to check a course",
            "The [school directory](schools.md) includes the degree links, public outlines and records still needing a code check. A digest verifies the captured bytes. The screen combines automated identification and manual checks. Some syllabi are representative examples. Some archived files end early. Zero results mean the search did not identify a qualifying document. The linked degree plans were consulted separately.",
            "The [capture table](captures.tsv) contains the original URL, timestamp in UTC, Common Crawl WARC path, byte offset, length and digest. To fetch one source, save the table alongside [replay.py]("
            + RESEARCH
            + "/replay.py) and run the following in the scripts directory after installing the [dependencies]("
            + RESEARCH
            + ").",
            "    python replay.py " + picks["RVIA6B"]["digest"] + " captures.tsv",
            "The [HTML file](index.html) is self-contained. Save it and open it in a browser to search locally. The web preview uses raw.githack.com. This repository publishes metadata, reading notes and source addresses. Original documents remain with the universities and Common Crawl.",
        ]
    )
    return "\n\n".join(parts) + "\n"


def directories(out, rows):
    groups = collections.defaultdict(list)
    for r in rows:
        groups[r["domain"]].append(r)
    parts = [
        "# University sources",
        "[English major](README.md) · [Archive addresses](captures.tsv) · [MIT literature pages](mit.md)",
        "The first count includes only syllabus candidates with a verified digest. The second counts the subset with a possible major match. The third includes those documents, partial outlines, open course pages and uncertain course codes. Zeroes describe this search only.",
        "School | Syllabi | Major matches | All records\n---|---:|---:|---:",
    ]
    files = collections.defaultdict(list)
    for i, (d, n) in enumerate(sorted(schools.items(), key=lambda x: x[1])):
        a = groups[d]
        title = clean(n)
        if a:
            stem = "courses-" + d[0] + ".md"
            anchor = d.replace(".", "")
            title = link(n, stem + "#" + anchor)
            section = files[stem]
            section.extend(
                ["## " + d, "**" + clean(n) + "** · [School directory](schools.md)"]
            )
            for r in a:
                label = " ".join(
                    x
                    for x in [r["prefix"] if r["code"] else "", r["code"], r["title"]]
                    if x
                )
                summary = " · ".join(
                    x
                    for x in [
                        r["term"],
                        r["kind"],
                        r["source"],
                        r["capture"][:8],
                        r["digest"][:10],
                    ]
                    if x
                )
                paragraph = link(label, r["url"]) + "  \n" + clean(summary)
                if r["role"]:
                    paragraph += " · " + link(r["role"], r["program"])
                if r["notes"]:
                    paragraph += "  \n" + clean(r["notes"])
                section.append(paragraph)
        parts.append(
            f"{title} | {sum(map(syllabus,a))} | {sum(bool(matched(r)) for r in a)} | {len(a)}"
        )
    (out / "schools.md").write_text(
        "\n\n".join(parts[:4]) + "\n" + "\n".join(parts[4:]) + "\n"
    )
    for name, section in files.items():
        (out / name).write_text("\n\n".join(section) + "\n")
    lines = [
        "# MIT Literature",
        "[English major](README.md) · [School directory](schools.md)",
        "Latest verified pages per course and term. Missing components remain unlinked.",
    ]
    for slug, g in sorted(module_links(rows).items()):
        lines.append(
            "**"
            + clean(slug.replace("-", " "))
            + "**  \n"
            + " · ".join(
                link(k, g[k]["url"]) if k in g else k + " missing"
                for k in ("syllabus", "readings", "calendar")
            )
        )
    (out / "mit.md").write_text("\n\n".join(lines) + "\n")


def export_captures(out, rows):
    fields = "domain prefix code kind source capture digest mime url filename offset length".split()
    with (out / "captures.tsv").open("w") as f:
        w = csv.DictWriter(
            f, fields, delimiter="\t", extrasaction="ignore", lineterminator="\n"
        )
        w.writeheader()
        w.writerows(rows)


def export_reader(out, rows):
    scans = []
    for path in sorted(Path(".").glob("CC-MAIN-*/blocks.json")):
        jobs = json.loads(path.read_text())
        n = sum(
            (path.parent / (f + str(pos) + ".jsonl")).exists() for f, pos, size in jobs
        )
        assert n == len(jobs)
        scans.append([path.parent.name, n, len(jobs)])
    assert len(scans) == 10
    data = dict(
        rows=rows,
        schools=schools,
        scans=scans,
        picks=list(selected) + list(texas) + list(sulross),
    )
    template = Path("reader.html").read_text()
    template = (
        template.replace("Index only</option>", "Codes needing review</option>")
        .replace('r.source === "Index only"', 'r.kind === "Code needs review"')
        .replace(" leads · ", " public records · ")
    )
    template = template.replace(
        "metadata, notes and embedded texts.",
        "metadata and reading notes. Original texts are available through the university links or by replaying a capture.",
    )
    template = template.replace(
        "</header>",
        f'<p><a href="{SITE}">GitHub directory</a> · <a href="{RESEARCH}">Scraping code</a></p></header>',
    )
    for r in rows:
        assert "body" not in r
    (out / "index.html").write_text(
        template.replace(
            "DATA_HERE",
            json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace(
                "<", "\\u003c"
            ),
        )
    )


def publish(out):
    rows = records()
    out.mkdir(exist_ok=True, parents=True)
    (out / "README.md").write_text(readme(rows))
    directories(out, rows)
    export_captures(out, rows)
    export_reader(out, rows)
    print(len(rows), counts(rows))


if __name__ == "__main__":
    publish(Path(sys.argv[1]))
