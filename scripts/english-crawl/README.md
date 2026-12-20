# English major discovery from Common Crawl

This directory contains the runnable research scripts behind the Blackball English reader. These are standalone deterministic stages. No model or registered service is needed.

[Browse the curriculum on GitHub](https://github.com/bl4ckb4ll/blackball/tree/english-major/education/english) or [search the rendered HTML](https://raw.githack.com/bl4ckb4ll/blackball/english-major/education/english/index.html).

## Replay a single course

Save [captures.tsv](https://raw.githubusercontent.com/bl4ckb4ll/blackball/english-major/education/english/captures.tsv) here. Install the dependencies below. This example retrieves Sul Ross Shakespeare in spring 2025 by full payload digest. It verifies the byte range, target URL and digest before extracting the text.

    python replay.py RVIA6BI3DUT3JOZIJJXME2NWQBKQIII7 captures.tsv

## Reproduction

Run in this directory with Python 3.12, Poppler pdftotext (tested with 25.03.0) and the packages in requirements.txt.

    python -m pip install -r requirements.txt
    python run.py

This downloads several GB and can take a long time. Keep the working directory to resume. A denied or rate-limited archive request pauses that stage. Retry later. Other failures appear in stdout. Check the range counts and the index-only rows before interpreting a run. A missing featured record prevents building a misleading route.

To inspect one capture without repeating discovery, copy inventory.json from the reader ZIP into this directory, then pass its full CDX digest to replay.py. That script fetches only the indexed WARC range, checks the target and digest and prints the extracted text. The ZIP also contains extracted texts keyed by digest and evidence.tsv with the capture addresses, classification, program links, source distinctions and line numbers. Line numbers count LF characters starting at 1. They can shift with Poppler versions.

## Stages

1. schools.tsv is the frozen input. To reconstruct it, unpack the previous regional studies source and run the following command.

       python schools.py Blackball-history-167.html education/regional-studies/data > schools.tsv

   The four columns are institutional identifier or fallback domain, name, domain and prior collection. The population comprises institutions with a path in history-coverage.tsv and those represented by regional courses. Some campuses share domains. The MIT and Rhode Island web prefixes and Cortland www2 prefix are broadened to institutional domains.
2. crawl.py takes a single crawl name, for example CC-MAIN-2026-51. It reads the cluster index, selects domain and subdomain blocks including the preceding boundary, coalesces adjacent byte ranges and checks Content-Range. Each cached JSONL contains the URL-pattern matches with status 200. run.py pins ten snapshots. The ZIP block manifests append a completion flag to filename, offset and length.
3. inventory.py filters again by URL, including department paths, course numbers and syllabus names, then chooses the newest capture per CDX digest. The rules deliberately trade recall for manageable retrieval. Opaque URLs, course sites outside the listed domains, some department prefixes, large documents, scans, malformed files and login-only material can be missed. Empty results do not establish absence.
4. resume.py runs fetch.py over missing records. PDF, DOCX and HTML text extraction can lose images or layout. The archive digest is checked before decoding. Optional origin.py retrieves selected missing public campus copies after archive interruptions. For a matching digest resume.py accepts the campus bytes. Changed copies retain separate observations and are excluded from archive counts. A normal archive-only replay can recover records via a different route or leave gaps.
5. programs.py retrieves reference plans separately. build.py contains the transcribed course rules and assembles the reader. The San José State 2025 general plan, Texas A&M International 2026–27 plan and Sul Ross State 2021–22 plan have illustrative choices. UT Tyler 2025–26 and Youngstown State literary studies have partial mappings. No catalog establishes that every student read a given work. Syllabi are evidence of plans, not attendance or completion. For a new catalog review the mapping manually.
6. selections.tsv and tyler.tsv are editorial notes keyed by unique digest prefixes. The Texas A&M International selection in build.py extracts textbook blocks, including edition information exactly as listed. An ISBN may contain an error. The automatic screen counts document versions, not distinct sections, books or degrees. Repeated files with different headers or contents can survive. The public outlines at Youngstown contain login notices. Review before treating any automatic label as an institutional requirement.

## Checks

    python test_data.py
    npm install --no-save jsdom@24
    node test.cjs

The Python checks inspect the ZIP, text lengths, source classification, digest uniqueness and the 38 distinct program selections. The DOM test exercises all three routes, search, pagination, coverage, school navigation and the partial comparisons. Campus texts are retained in the private output bundle. Only code, mappings and original notes belong in this repository.

## Extended search

The latest additions are CC-MAIN-2020-50, CC-MAIN-2021-49 and CC-MAIN-2026-12. The filter excludes University of Florida honors calendar URLs, which matched thousands of event IDs that resembled English codes. For an incremental pass, batch.py accepts one already indexed crawl name. The main entry point includes both passes.

opaque.py downloads a bounded set of records with numeric or ambiguous URLs, including Chaminade syllabus IDs, USC 32xxx sections, NJIT humanities attachments and selected UTEP teaching paths. It screens the start of the extracted text for course identifiers before including records. The screening pool can contain unrelated subjects. The private bundle excludes rejected pool contents. Word 97 files require LibreOffice with the soffice executable on PATH. The reader masks lines containing common meeting access details. The digest refers to the original payload before extraction and filtering.

The extra partial crosswalks use Dickinson's 2025–26 bulletin, Texas A&M San Antonio's 2026–27 literature emphasis, the UTEP English and American literature list, APUS English with general concentration, and the Midwestern State BA map. UTEP's PDF retrieval sometimes returns unusable content. The checked course list is transcribed in build.py and the catalog link remains on each match. CRW and ENGL are distinct at El Paso. Neither MIT literature nor first-year writing is automatically counted toward an English degree.

reviewed.tsv records manually inspected course headings and cross-listings. discoveries.tsv contains additional reading notes. Each uses a six-character digest prefix that must be unique in the input. The MIT tab groups by OpenCourseWare course slug, including term, and shows the latest retrieved instance of each page type. Reader checks cover both the MIT grouping and the numeric archives.

## Filling the British literature slot

The main run calls british/target.py on the 38 crawl IDs in british/snapshots.txt, restricted to the Sul Ross teaching archive. Some of these snapshots also appear in the broad scan. The per-snapshot manifests include searched index blocks even on misses. british/replay_sulross.py checks each matching WARC and extracts the PDFs. The ten captures in british/verified.json reduce to six distinct payloads. Two section files cover the same class. Use british/degree_map.py to check the hash of the university’s own plan. The plan comes from the university. The syllabi come from Common Crawl.

sulross.tsv records notes and line numbers. Term codes remain as codes where the text lacks a semester. The three routes span instructors, terms and sometimes campuses. The 38 selected syllabi include a separate core survey at Texas A&M International. Most titles in that selection are expanded from catalog abbreviations.

## Reviewing and publishing

additional-plans.tsv contains domain, subject, course number, role, plan date, program, source and rationale. Current means visible in December 2026 without a fixed catalog year. review-extra.tsv supplies reviewed headings, decisions and notes keyed by full digest. A match is a course-level comparison. Time, campus, concentration, section and instructor restrictions can affect eligibility.

After the full run, export into an empty directory for Blackball. The public files contain the directory, course notes, metadata, university URLs, extraction references and WARC coordinates. The full-text reader and ZIP stay private.

    python publish.py public
    node test.cjs public/index.html

The December 2026 publication identified 1,857 candidate documents on 46 of 175 school domains. 1,816 were read from WARC records and 41 from public campus copies with the same digest. Of the candidates, 347 have catalog matches outside preparation. The 123 index-only records in the private inventory include truncated or unreadable files and were excluded from public counts. The public capture table also includes outlines, OpenCourseWare pages and documents with uncertain course numbers. The same syllabus can appear in more than one format. Counts do not measure individual student reading or unique courses.

A fresh run starts from the archive. The original search also retained matching copies in the local origin cache. A replay may recover these from the archive directly. Compare rows by digest. Run origin.py separately for the approved campus hosts if necessary, followed by build.py and test_data.py. Keep permission failures and changed copies distinct from archive evidence.
