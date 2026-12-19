import csv, json, sys

line = next(x for x in open(sys.argv[1]) if x.startswith("const embedded = "))
data = json.JSONDecoder().raw_decode(line.split(" = ", 1)[1])[0]
schools = {}
for row in csv.DictReader(
    data["data/history-coverage.tsv"].splitlines(), delimiter="\t"
):
    if row["path"]:
        schools[row["unitid"]] = [row["institution"], row["domains"], "history"]
regional = sys.argv[2]
domains = {
    r["id"]: r["domain"]
    for r in csv.DictReader(open(regional + "/programs.tsv"), delimiter="\t")
}
for r in csv.DictReader(open(regional + "/courses.tsv"), delimiter="\t"):
    key = r["unitid"]
    if not key:
        key = {
            "Villanova University": "villanova.edu",
            "Windward Community College": "windward.hawaii.edu",
        }[r["school"]]
        domains[key] = key
    if key not in schools:
        schools[key] = [r["school"], domains[key], "regional"]
    elif schools[key][-1] == "history":
        schools[key][-1] = "both"
for code, (school, domain, source) in schools.items():
    print(
        code,
        school,
        domain.removeprefix("web.").removeprefix("www2."),
        source,
        sep="\t",
    )
