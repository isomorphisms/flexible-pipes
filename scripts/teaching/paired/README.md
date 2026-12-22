# Pairing public teaching and research statements

[Blackball’s course examples](https://github.com/bl4ckb4ll/blackball/tree/education/paired-statements-20261222/education/teaching) start with the material a student can try. This directory records the document matches and builds the comparison.

The first pass covered the 47 teaching accounts in [the discovery log](../sources.tsv) at [af01bf3](https://github.com/isomorphisms/flexible-pipes/commit/af01bf37b089c2976561a0ec2b773e1271aa3c08) and two additional philosophy instructors. It is a convenience sample, heavily weighted toward mathematicians who published application material. It cannot estimate the share of faculty who supply notes or prioritize research.

## Review

1. Choose the author from the institution or author's professional pages. Check the byline, field, institution, dates, author links and course roles. Record the reason for the match in [people.tsv](people.tsv). Use one persistent person ID. Do not join on surname or use the name on a hosting directory alone. Resolve any identical names explicitly before adding the second person.
2. Cite a stable source ID. Keep earlier T numbers and add new records to [additional.tsv](additional.tsv). A document has a role. A CV, research overview, plan, publication, or profile cannot fill the research statement slot. Where a dossier contains three actual sections, record the separate page locators. The [edition choices](editions.tsv) resolve archived links and revised documents without counting them twice.
3. Log each claim and the corresponding student evidence separately in [checks.tsv](checks.tsv). Source person means the instructor associated with a record. Actual authorship can belong to a department or third party. Use the setting, term, named instructor, syllabus, page and version to check the association manually. Do not transfer an assignment between terms, sections or institutions. Never collect individual student records, contact details or private course content.
4. Keep public copies, assigned readings, homework, instructions to prepare, restricted access policies, dated source history and personal accounts separate. None by itself establishes what reached an individual student on time. Keep contrary examples and missing observations. An account repeated in a CV is still one person's account.
5. When adding a source version, verify original bytes and record the source revision, relative path, Git blob and SHA-256 in [snapshots.tsv](snapshots.tsv). Web page captures and repository source files are distinct. The three earlier Wayback records use [the original capture table](../captures.tsv). A link alone has no version guarantee.

## Reproduce

Use Python 3.11 or later. The programs resolve source files relative to their own directory. From here, `python3 test_pairs.py` checks the reviewed batch, identity and document roles, changed content, unverified responses, and rebuilds. `python3 build.py OUTPUT` writes the comparison, version index and portable tables into an output directory. The introductory essay in Blackball is edited separately. Additional teaching records in the discovery log appear in unreviewed.tsv until explicitly matched. Update the reviewed batch counts when expanding the cohort.

The cache is optional and private. Use `python3 cache.py CACHE` to retrieve only the versioned records. It uses curl and stores original files by SHA-256 outside the checkout. `--repository-only` omits the Wayback records. `--import-dir DIR` disables network access and reads files named by source ID, without extension. A repeated `--person` restricts acquisition to the selected authors' documents. Add `--live` to try unversioned URLs, subject to availability and the hosts' terms. The program never logs in. It makes one request per unique URL within each run and retains separate receipts. Avoid sharing raw CV files or cache directories.

Each receipt reports verified bytes, a response needing review, or a failed request. Unversioned content always needs inspection, including a successful HTML response that may just be a viewer. A changed pinned source fails verification. No capture updates a pairing decision. Runtime checks enforce references and roles, while the human reviewer still has to check identity, quoted meaning, term and authorship.

The first run verified 24 repository files from locally acquired source bytes, then read them from the cache. The three Wayback checksums came from the earlier log. Remote refresh through curl and the availability of every live link remain untested.
