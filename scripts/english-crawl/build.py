import zipfile, csv, json, re, hashlib, urllib.parse
from collections import Counter
from pathlib import Path
from programs import sources

schools = {x[2]: x[1] for x in csv.reader(open("schools.tsv"), delimiter="\t")}
selected = {x[0]: x[1:] for x in csv.reader(open("selections.tsv"), delimiter="\t")}
reviewed = {x[0]: x[1:] for x in csv.reader(open("reviewed.tsv"), delimiter="\t")}
discoveries = {x[0]: x[1:] for x in csv.reader(open("discoveries.tsv"), delimiter="\t")}
tyler = {x[0]: x[1:] for x in csv.reader(open("tyler.tsv"), delimiter="\t")}
sulross = {x[0]: x[1:] for x in csv.reader(open("sulross.tsv"), delimiter="\t")}
corrections = {
    x[0]: x[1:] for x in csv.reader(open("review-extra.tsv"), delimiter="\t")
}
plans = {
    tuple(x[:3]): x[3:]
    for x in csv.reader(open("additional-plans.tsv"), delimiter="\t")
}
texas = dict(
    zip(
        "PHOH57 HWIPPI YG3KSI ZQV44S DDTKS5 2IW6FK EV3OFT WLOS3C 2UUOPT O35XMC 5FBVOD 7T7TS5 J3A2N7 3NWGYM".split(),
        ["Survey"] * 3
        + [
            "Separate core survey",
            "Language",
            "Shakespeare",
            "American",
            "American",
            "British",
            "British",
            "World",
            "Advanced elective",
            "Advanced elective",
            "Senior seminar",
        ],
    )
)


def mapping(domain, code, prefix="ENGL"):
    if (
        domain == "utep.edu"
        and prefix in ("ENGL", "ENG")
        and code in "3311 3316 3323 3374 4316 4317".split()
    ):
        return "Listed option"
    if domain == "tamusa.edu":
        if code in "2370 3310 3312 3315".split():
            return "Named course"
        if code in "3304 3325 3331 3344 4398 4341".split():
            return "Listed option"
    if domain == "apus.edu":
        label = prefix + code
        if label in "ENGL115 ENGL210 ENGL235 LITR319 ENGL300 ENGL402 LITR410".split():
            return "Named course"
        if label in "LITR311 LITR315 LITR350 LITR354".split():
            return "Listed option"
        if (
            label
            in "LITR215 LITR218 LITR222 LITR225 LITR231 LITR233 LITR331 LITR333 LITR335 LITR336 LITR339 LITR357 LITR403 LITR408 ENGL125 ENGL220 ENGL221 ENGL226 ENGL280 ENGL320 ENGL322 ENGL420".split()
        ):
            return "General concentration option"
    if domain == "msutexas.edu":
        if code in ("2013", "4001"):
            return "Named course"
        if code in "3513 4513 4523 4533 4553".split():
            return "Listed option"
        if re.fullmatch("[34][0-9]{3}", code):
            return "Advanced elective"
    if domain == "dickinson.edu":
        if code in ("101", "220", "403", "404"):
            return "Named course"
        if code in ("221", "222") or re.fullmatch("3[0-9]{2}", code):
            return "Listed option"
    if domain == "sulross.edu":
        if code in "3312 3303 3316 4300 2322 2323".split():
            return "Named course"
        if code in "4306 2327 4308 2328 3304 4305 3315 3317 4320 4302 4307".split():
            return "Listed option"
        if re.fullmatch("[34][0-9]{3}", code):
            return "Advanced elective"
    if domain == "sjsu.edu":
        if code in "50 60 70 100W 101 125".split():
            return "Named course"
        if (
            code
            in "123A 123B 123C 123D 144 145 117A 162 163 165 166 169 113 115 116 117B 121 122 126 140A 140B 141 142 146 147 148 149 150 151 152 153 160 161 167 168 171 176 177 181 182 183 184".split()
        ):
            return "Listed option"
        if code in ["1A", "2"]:
            return "Preparation"
    if domain == "tamiu.edu":
        if code == "4399":
            return "Named course"
        if (
            code
            in "2322 2323 2327 2328 2332 2333 2345 2351 3390 4313 4390 4322 4323 4324 4325 3330 3331 3332 3333 3334 4330 4331 4334 4335 4336 4337 4339 3320 3321 3322 3323 3324 3325 3326 3327 4320 4321 3341 3342 3351 3352 3380 4340 4341 4342 4343 4347".split()
        ):
            return "Listed option"
        if re.fullmatch("[34][0-9]{3}", code):
            return "Advanced elective"
    if domain == "ysu.edu":
        if code in "2650 3700 3751 3755 3706 3710 3711 3712 3713".split():
            return "Named course"
        if (
            code
            in "4890 4899 3771 4830 4831 4863 4881 3770 3780 4862 4864 4871".split()
        ):
            return "Listed option"
    if domain == "uttyler.edu":
        if code == "3308":
            return "Named course"
        if (
            code
            in "3361 3362 3363 3364 3375 3376 4371 4372 4373 4374 4376 4378 4380 4393 4300 4301 4305 4310 4315 4320 4325 4330 4335 4341 4345 4348 4350 4355 4360 4362 4365 4368".split()
        ):
            return "Listed option"
    return ""


def compact(s):
    return " ".join(s.split())


def safe_text(raw):
    return re.sub(
        r"(?im)^.*(?:passcode|meeting id|zoom\.us/|meeting password).*$",
        "[online meeting details omitted]",
        raw,
    )


def analyze(r):
    u = r["url"]
    h = urllib.parse.urlparse(u).hostname
    domain = next(d for d in schools if h == d or h.endswith("." + d))
    key = r["digest"]
    p = Path("texts") / key
    o = Path("origin") / key
    row = dict(
        school=schools[domain],
        domain=domain,
        url=u,
        capture=r["timestamp"],
        digest=key,
        filename=r["filename"],
        offset=r["offset"],
        length=r["length"],
        source="Index only",
        observed="",
        retrieved="",
        landing="",
        kind="Lead",
        code="",
        term="",
        title="",
        slot="",
        role="",
        notes="",
        materials="",
        schedule="",
        lines="",
        program=sources.get(domain, ""),
        chars=0,
        opaque=False,
        prefix="",
    )
    if p.exists():
        s = p.read_text()
        row.update(source="WARC", observed=key)
    elif o.exists():
        obj = json.loads(o.read_text())
        s = obj["text"]
        row.update(
            source=(
                "Matching campus copy"
                if obj["digest"] == key
                else "Different campus copy"
            ),
            observed=obj["digest"],
            retrieved=obj["time"],
            landing=obj["url"],
        )
    else:
        return row
    if len(s.strip()) < 400:
        row.update(kind="Insufficient text")
        return row
    text = compact(s[:2200])
    lines = s.split("\n")
    m = re.search(
        r"\b(?:english|engl|eng|litr|crw)[\s.:-]*(\d{1,4}[a-z]{0,2})\b",
        text[:950],
        re.I,
    )
    code = m[1].upper() if m else ""
    prefix = m[0][:3].upper() if m else ""
    row["prefix"] = {"ENG": "ENGL", "LIT": "LITR", "CRW": "CRW"}.get(prefix, "")
    if m and m[0].upper().startswith("ENG") and not m[0].upper().startswith("ENGL"):
        row["prefix"] = "ENG"
    if domain == "chaminade.edu":
        found = re.search(r"\b(?:EN|English)\s*([1-4]\d\d)\b", text[:470], re.I)
        if found:
            code = found[1]
            row["prefix"] = "EN"
    term = re.search(
        r"(?i)\b(spring|fall|summer|winter)\s*(?:i{1,2}\s*)?20\d\d", text[:950]
    )
    term = term[0].title() if term else ""
    title = ""
    if domain == "sulross.edu":
        title = {
            "3312": "Advanced composition",
            "3303": "Structure and history of English",
            "3316": "Foundations of literacy studies",
            "4300": "Portfolio capstone",
            "2322": "British literature I",
            "2323": "British literature II",
            "4306": "American literature I",
            "2327": "American literature I",
            "4308": "American literature II",
            "4320": "World literature option",
            "4307": "American literature option",
        }.get(code, "")
    if h in ["catalog.tamiu.edu", "catalog.ysu.edu"]:
        title = lines[0].split(" - ", 1)[-1][:110]
    elif domain == "sjsu.edu" and "· English" in text:
        title = (
            text.split("· English", 1)[1]
            .split("Literature", 1)[-1]
            .split("ENGL")[0]
            .split("Section")[0]
            .strip()
        )
        if len(title) > 100:
            title = ""
    elif h == "ocw.mit.edu":
        title = u.split("/courses/")[-1].split("/")[0].replace("-", " ")
        code = ""
    if domain == "njit.edu" and code in ("340", "352"):
        title = {"340": "Oral Presentation", "352": "Technical Writing"}[code]
    if domain == "chaminade.edu" and code in ("101", "102"):
        title = {
            "101": "Introduction to Expository Writing",
            "102": "Expository Writing",
        }[code]
    if not title:
        title = urllib.parse.unquote(u.split("/")[-1])[:105] or "Course page"
    materials = ""
    schedule = ""
    for i, line in enumerate(lines):
        a = re.sub(r"^[^a-zA-Z]+", "", line).strip().lower().rstrip(":")
        if not materials and re.fullmatch(
            r"(course materials|required (?:books|texts.*|readings|materials)|texts|textbooks?|books and materials|books|course texts)",
            a,
        ):
            materials = str(i + 1)
        if not schedule and re.fullmatch(
            r"(?:tentative )?(?:course |weekly |class |reading |assignment )?(?:schedule|calendar|outline|timeline)(?: of readings.*)?|week 1|week one",
            a,
        ):
            schedule = str(i + 1)
    indicators = sum(
        bool(re.search(pat, s, re.I))
        for pat in [
            r"grad(?:ing|es)|assessment",
            r"assignments?|essays?|exams?",
            r"schedule|calendar|week\s*\d|week one",
            r"readings?|textbooks?|isbn|course materials",
            r"office hours|instructor|learning outcomes",
        ]
    )
    kind = "Other document"
    if h == "ocw.mit.edu":
        kind = "Open course page"
    elif h == "catalog.ysu.edu" and "Syllabus" in text:
        kind = "Public outline"
    elif (
        code
        and len(s) > 3000
        and indicators >= 4
        and re.search(
            "syllab|/schteach/|/english/docs/|/literature-languages/files/|msutexas.edu/storage|/english/faculty-resources/",
            u,
            re.I,
        )
    ):
        kind = "Syllabus candidate"
    if re.search(r"course[ -]*descriptions", urllib.parse.unquote(u), re.I):
        kind = "Course descriptions"
    if domain == "uttyler.edu" and re.search(r"/(?:span|fren)-", u):
        kind = "Other department"
    if domain == "sjsu.edu":
        code = code.lstrip("0")
    if re.search(r"engl[-_ ]?5[0-9]{3}", u, re.I) and domain == "uttyler.edu":
        kind = "Graduate / other"
    if domain == "unlv.edu" and code.startswith("7"):
        kind = "Graduate / other"
    if domain == "washington.edu" and "mhcc.blackboard.com" in s:
        kind = "External campus"
    if domain == "luc.edu" and text.upper().startswith(("1 LITR", "LITR")):
        kind = "Related literature"
    if (
        domain == "sjsu.edu"
        and kind == "Syllabus candidate"
        and not re.search(
            r"ENGL?[ _-]*0*" + re.escape(code) + r"(?![A-Z0-9])",
            urllib.parse.unquote(u).split("/")[-1],
            re.I,
        )
        and code
    ):
        kind = "Code needs review"
    if "sample" in u.lower() or h == "odp.library.tamu.edu":
        kind = "Sample"
    if "valencia.unm.edu" in u:
        row["school"] = "University of New Mexico • Valencia campus"
    if (
        domain == "sjsu.edu"
        and code.isdigit()
        and int(code) >= 200
        or domain
        in (
            "utep.edu",
            "tamiu.edu",
            "tamusa.edu",
            "uttyler.edu",
            "ysu.edu",
            "msutexas.edu",
            "sulross.edu",
        )
        and code.isdigit()
        and int(code) >= 5000
    ):
        kind = "Graduate / other"
    if row["prefix"] == "CRW" and domain != "utep.edu":
        kind = "Related writing"
    if key[:6] in ("EPZHHR", "BU4KXH"):
        kind = "Public outline"
    if key[:6] in ("M5SHVM", "C5IRBY"):
        kind = "Syllabus candidate"
    if domain == "utep.edu" and "crw" in urllib.parse.unquote(u).lower():
        row["prefix"] = "CRW"
    if key[:6] in reviewed:
        row["prefix"], code, title = reviewed[key[:6]]
        kind = "Syllabus candidate"
    if h == "www.english.txst.edu" and u.endswith("first-year.html"):
        kind = "Course descriptions"
    if domain in {"kennesaw.edu", "umd.edu"} and code.startswith("7"):
        kind = "Graduate / other"
    if domain == "utep.edu" and row["prefix"] == "CRW":
        filename_code = re.search(r"/CRW[ _-]*(\d{4})", urllib.parse.unquote(u), re.I)
        if filename_code and filename_code[1] != code and kind == "Syllabus candidate":
            kind = "Code needs review"
    if key in corrections:
        row["prefix"], code, title, kind, row["notes"] = corrections[key]
    if domain == "sulross.edu":
        file_code = re.search(r"/ENGL?_(\d{4})_", u, re.I)
        if file_code and code and file_code[1] != code and kind == "Syllabus candidate":
            kind = "Code needs review"
    role = (
        mapping(domain, code, row["prefix"])
        if kind in ("Syllabus candidate", "Public outline")
        else ""
    )
    match = plans.get((domain, row["prefix"], code))
    if match and kind in ("Syllabus candidate", "Public outline"):
        role, year, plan, row["program"], reason = match

    row.update(
        kind=kind,
        code=code,
        term=term,
        title=title,
        role=role,
        materials=materials,
        schedule=schedule,
        chars=len(safe_text(s)),
    )
    prefix = key[:6]
    from opaque import pooled

    row["opaque"] = (
        pooled(r)
        and domain != "utep.edu"
        and bool(code)
        and kind in ("Syllabus candidate", "Public outline")
    )
    if prefix in discoveries:
        title, loc, note = discoveries[prefix]
        row.update(title=title, lines=loc, notes=note)
    if prefix in tyler:
        expected, title, loc, note = tyler[prefix]
        assert h == "www.uttyler.edu" and row["observed"] == key and code == expected
        row.update(title=title, lines=loc, notes=note)
    if h == "catalog.ysu.edu" and role and "Course Readings" in lines:
        i = lines.index("Course Readings")
        end = next(
            (
                j
                for j in range(i + 5, len(lines))
                if lines[j].startswith(
                    (
                        "The course readings",
                        "Additional Course Materials",
                        "Course Learning",
                        "How to Succeed",
                    )
                )
            ),
            i + 5,
        )
        note = " · ".join(
            dict.fromkeys(
                compact(x) for x in lines[i + 5 : end] if compact(x) and x != "Required"
            )
        )
        if note:
            row.update(notes=note, lines=f"{i+1}–{end}")
    if prefix in sulross:
        expected, title, term, slot, loc, note = sulross[prefix]
        assert (
            expected == code and domain == "sulross.edu" and row["observed"] == key
        ), (prefix, code)
        row.update(title=title, term=term, slot=slot, lines=loc, notes=note)
    if prefix in selected:
        expected, title, term, slot, loc, note = selected[prefix]
        assert expected == code and domain == "sjsu.edu" and row["observed"] == key, (
            prefix,
            code,
        )
        row.update(title=title, term=term, slot=slot, lines=loc, notes=note)
    if prefix in texas:
        row["title"] = {
            "2322": "British Literature through Neoclassicism",
            "2323": "British Literature from the Romantics to the Present",
            "2327": "American Literature to the Civil War",
            "2328": "American Literature from the Civil War to the Present",
            "3326": "British Literature from 1900 to World War II",
            "3333": "Late Twentieth-Century American Literature",
            "3334": "Early Nineteenth-Century American Literature",
            "3390": "History of the English Language",
            "4307": "Creative Writing Workshop · Poetry",
            "4321": "Major British Authors · Ulysses",
            "4323": "Shakespeare in Performance",
            "4330": "Studies in American Literature",
            "4342": "The Bible as Literature",
            "4399": "Senior Seminar",
        }[code]
        assert h == "catalog.tamiu.edu" and row["observed"] == key
        i = lines.index("Textbooks")
        end = next(
            j
            for j in range(i + 5, len(lines))
            if lines[j].strip() in ["Other Course Materials", "Grading Criteria"]
        )
        note = " · ".join(
            compact(x)
            for x in "\n".join(lines[i + 5 : end]).split("Required\n")
            if compact(x)
        )
        row.update(slot=texas[prefix], notes=note, lines=f"{i+1}–{end}")
    if match and role:
        row["notes"] = " ".join([row["notes"], plan, "(" + year + ").", reason]).strip()
    if row["slot"]:
        assert role and kind == "Syllabus candidate", (prefix, role, kind)
        row["kind"] = "Selected syllabus"
    return row


def build():
    rows = [analyze(r) for r in json.load(open("inventory.json"))]
    rows.sort(key=lambda a: (a["school"], a["code"], a["term"], a["url"]))
    picks = {a["digest"][:6]: a for a in rows if a["slot"]}
    assert len(picks) == 38
    assert len({(r["domain"], r["code"]) for r in picks.values()}) == 38
    scans = []
    for p in sorted(Path(".").glob("CC-MAIN-*/blocks.json")):
        jobs = json.loads(p.read_text())
        done = sum(
            (p.parent / (f + str(pos) + ".jsonl")).exists() for f, pos, size in jobs
        )
        scans.append([p.parent.name, done, len(jobs)])
    data = dict(
        rows=rows,
        schools=schools,
        scans=scans,
        picks=list(selected) + list(texas) + list(sulross),
    )

    def render():
        return (
            Path("reader.html")
            .read_text()
            .replace(
                "DATA_HERE",
                json.dumps(data, ensure_ascii=False).replace("<", "\\u003c"),
            )
        )

    def captured(row):
        if row["source"] == "WARC":
            raw = (Path("texts") / row["digest"]).read_text()
            return safe_text(raw)
        return safe_text(
            json.loads((Path("origin") / row["digest"]).read_text())["text"]
        )

    featured = list(picks.values()) + [
        row
        for row in rows
        if (
            (row["domain"] not in ("tamiu.edu", "sjsu.edu") and row["role"])
            or row["opaque"]
            or row["digest"][:6] in reviewed
            or row["digest"][:6] in discoveries
            or row["kind"] == "Open course page"
        )
        and row["observed"] == row["digest"]
    ]
    featured = list({row["digest"]: row for row in featured}.values())
    for row in featured:
        row["body"] = captured(row)
    Path("English-major.html").write_text(render())
    for row in featured:
        del row["body"]
    with open("evidence.tsv", "w") as file:
        writer = csv.DictWriter(file, rows[0].keys(), delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)
    with zipfile.ZipFile("English-syllabi.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for name in [
            "schools.tsv",
            "evidence.tsv",
            "selections.tsv",
            "review-extra.tsv",
            "additional-plans.tsv",
            "sulross.tsv",
            "british/verified.json",
            "british/snapshots.txt",
            "tyler.tsv",
            "discoveries.tsv",
            "reviewed.tsv",
            "inventory.json",
        ]:
            z.write(name)
        for path in sorted(Path("british").glob("CC-MAIN-*.json")):
            z.write(path)
        for path in Path(".").glob("CC-MAIN-*/blocks.json"):
            jobs = json.loads(path.read_text())
            z.writestr(
                str(path),
                json.dumps(
                    [
                        [
                            f,
                            pos,
                            size,
                            (path.parent / (f + str(pos) + ".jsonl")).exists(),
                        ]
                        for f, pos, size in jobs
                    ]
                ),
            )
        for row in rows:
            if row["kind"] in [
                "Syllabus candidate",
                "Selected syllabus",
                "Public outline",
                "Open course page",
                "Code needs review",
            ] and row["source"] in ["WARC", "Matching campus copy"]:
                row["body"] = captured(row)
                z.writestr("texts/" + row["digest"] + ".txt", row["body"])
        z.writestr("English-major-offline.html", render())
    print(scans, Counter(r["source"] for r in rows), Counter(r["kind"] for r in rows))
    print(Counter(r["domain"] for r in rows if r["role"]))


if __name__ == "__main__":
    build()
