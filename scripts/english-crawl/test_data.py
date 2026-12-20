import csv, zipfile, collections, json
from pathlib import Path
from build import mapping, plans

assert mapping("sjsu.edu", "100WB") == ""
assert mapping("sjsu.edu", "100W") == "Named course"
assert mapping("tamiu.edu", "1301") == ""
assert mapping("tamiu.edu", "4323") == "Listed option"
assert mapping("tamiu.edu", "5301") == ""
assert mapping("uttyler.edu", "3308") == "Named course"
with zipfile.ZipFile("English-syllabi.zip") as z:
    assert z.testzip() is None
    rows = list(csv.DictReader(open("evidence.tsv"), delimiter="\t"))
    assert len(set(a["digest"] for a in rows)) == len(rows)
    assert len(z.read("schools.tsv").splitlines()) == 175
    assert len(json.loads(z.read("inventory.json"))) == len(rows)
    feature = [a for a in rows if a["slot"]]
    assert collections.Counter(a["domain"] for a in feature) == {
        "sjsu.edu": 12,
        "tamiu.edu": 14,
        "sulross.edu": 12,
    }
    assert all(a["source"] == "WARC" and a["observed"] == a["digest"] for a in feature)
    assert len([a for a in feature if a["slot"] == "Separate core survey"]) == 1
    names = set(z.namelist())
    for a in rows:
        saved = "texts/" + a["digest"] + ".txt" in names
        eligible = a["kind"] in (
            "Selected syllabus",
            "Syllabus candidate",
            "Open course page",
            "Code needs review",
            "Public outline",
        ) and a["source"] in ("WARC", "Matching campus copy")
        assert saved == eligible
        if saved:
            assert len(z.read("texts/" + a["digest"] + ".txt").decode()) == int(
                a["chars"]
            )
for source in [
    "tyler.tsv",
    "discoveries.tsv",
    "reviewed.tsv",
    "selections.tsv",
    "sulross.tsv",
    "review-extra.tsv",
]:
    for line in csv.reader(open(source), delimiter="\t"):
        matches = [row for row in rows if row["digest"].startswith(line[0])]
        assert (
            len(matches) == 1 and matches[0]["observed"] == matches[0]["digest"]
        ), line
assert mapping("utep.edu", "3374", "CRW") == ""
assert mapping("utep.edu", "3374", "ENGL") == "Listed option"
assert mapping("apus.edu", "319", "LITR") == "Named course"
assert mapping("apus.edu", "319", "ENGL") == ""
assert mapping("dickinson.edu", "403") == "Named course"


assert set(plans) <= set(
    (r["domain"], r["prefix"], r["code"]) for r in rows if r["role"] and r["program"]
)
assert len(set(r["domain"] for r in rows if r["role"])) == 27
assert len(set(r["slot"] for r in feature if r["domain"] == "sulross.edu")) == 12
assert all(not r["role"] for r in rows if r["kind"] == "Code needs review")

print("All evidence checks passed")
