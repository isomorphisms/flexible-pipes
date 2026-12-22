# Wayne State teaching statements, research and CVs

Collected on 22 December 2026 for Blackball. Start with the [teaching statements and paired documents](statements.md). The [department table](catalog/departments.tsv) includes units where the search has produced no teaching statement yet.

| Evidence | People | What counted |
|---|---:|---|
| Teaching statement or philosophy | 26 | 9 dedicated pages, 5 teaching portfolios, 11 people with an embedded passage, 1 combined teaching and research document |
| Teaching statement and CV | 13 | At least one CV, professional record or résumé by the same person |
| Teaching, CV and substantive research material | 7 | Five directory appointments and two historical appointments |
| Teaching, CV and explicitly titled research statement | 1 | Monica M. White, a former Sociology professor. The statements are from her Wisconsin tenure packet |
| Formal research statement | 3 | A document or section explicitly labeled as a research statement |
| Research material, including the three formal statements | 40 | Also includes project descriptions, research narratives, a joint account and research sections in profiles |
| CV or professional record | 246 | 250 different files or web pages. Seven authors held postdoctoral appointments |
| Postdoctoral appointment | 23 | Fifteen faculty or pharmacology directory entries, seven lab listings and one historical placement |

The 26 authors span 17 units. The directory and supplemental sources account for 21 professors. The historical group adds four professors and one postdoc. For the seven matches in the wider research category, see Michael Fuhlhage, Adrienne Jankens, Amy Latawiec, Yanchao Liu, Resh Mahabir, Andrew Feig and Monica M. White. A set can include sections of the same file and work from different years.

The historical postdoc, Lauren Chaby, has a teaching statement and a research narrative. The date of her teaching statement is unresolved. For the remaining 22 postdocs there is no verified teaching statement in this collection. A missing item records what this search obtained. It says nothing about what exists privately or how well anybody teaches.

## Reading the evidence

- [People](catalog/people.tsv) gives appointment sources, titles, units and document flags. The key links a person across the tables.
- [Documents](catalog/documents.tsv) records source and resolved URLs, passage locations, capture times, file sizes, SHA-256 digests of original and extracted text, and the offline path stem. A shared document may support multiple rows. Count distinct original digests for file totals.
- [Gaps](catalog/gaps.tsv) records 19 profile requests, 11 CV candidates and three other items that could not be included. This list covers the selected requests. It cannot measure undiscovered pages.
- [Sealed cache](https://github.com/isomorphisms/flexible-pipes/tree/61bb4d41b32d46d19bc9ff041994819eaa337f58/scripts/teaching/wayne) holds the downloaded originals and searchable derivatives on a separate data branch. The reading copy opens at `index.html` after extraction. Some CVs contain home addresses. Keep the decryption key and unsealed files private.

The archive has 1,815 distinct captures. They include 1,548 HTML pages, 219 PDFs, 25 DOCX and 23 DOC files. It includes professional profiles, CVs, teaching portfolios, syllabi, interviews and other source material. A single copy can appear in several people's folders. The fields in [documents.tsv](catalog/documents.tsv) distinguish the original from OCR or text extraction. Check the original for exact wording, page references or typography. The college's three unsigned samples remain unattributed.

## Scope and gaps

The starting points were Wayne State's [faculty directory](https://wayne.edu/faculty), the [Liberal Arts and Sciences directories](https://clasprofiles.wayne.edu/department/mathematics), the [medical faculty roster](https://facaffairs.med.wayne.edu/faculty-roster), the [Pharmacology roster](https://pharmacology.med.wayne.edu/students/postdocs) and selected lab and faculty websites. There are 1,517 named records, including 11 historical appointments, across 94 department, program, center and college groupings. The 94 rows are reporting groups for this search, not a count of official departments.

The directory pass retained professor and postdoc titles, including clinical, teaching and adjunct professorships. It excluded emeriti, other job titles and the large affiliate and voluntary medical rosters, with a targeted exception for Patricia Nouhan. Additional verified cases appear in [additional.tsv](additional.tsv). For counts, each person appears in one unit. A cross-listed instructor can teach in several. Faculty whose school pages gave no clear department are grouped at college level. Directory listings establish an affiliation at the time of the source, without confirming present employment.

The postdoc search was selective. Faculty directories often omit postdocs. Lab membership pages, older portfolio sites, course pages and individual syllabi still need further rounds. Academic profiles were checked for linked documents and first-person language. The research_lead tag marks 139 profile passages for further reading. These do not by themselves count as research statements. Short biographies, interviews, course lists, award citations, mentorship descriptions, pedagogical essays and the lab's collective teaching philosophy are separate from the teaching-statement count. Abhilash Pandya’s joint accomplishments summary is separately indexed. Archived evidence from other institutions includes Matt Charnley’s Rutgers portfolio and White’s Wisconsin statements.

Only public professional sources were in scope. Login redirects, shared storage and restricted pages were excluded. Some public pages rate-limited requests. Discovery of additional personal sites stopped at an authentication boundary, leaving that part of coverage incomplete. A profile with no document link, a failed request and a substantive statement are different observations.

## Reproducing the inventory

[restore.py](restore.py) verifies the sealed archive against a known SHA-256 checksum, decrypts it with the private key, and verifies the bytes and text for each row. The key is in the private reading copy. The archive branch explains how to use it. [verify.py](verify.py) checks the published tables, counts and person joins without the key.

The source files in this directory document the acquisition method. Use a private working directory. Python 3.12, lxml, cryptography, PyMuPDF, Poppler, LibreOffice and Tesseract with English data were used. The dated tables are a snapshot. A new crawl against current pages can differ.

1. [capture.py](capture.py) stores source bytes and receipts under a URL digest. [roster.py](roster.py) reads the pages in [directories.tsv](directories.tsv) and constructs the initial candidate frame. [discover.py](discover.py) selects public Wayne State PDF and Word document links. The exact URLs for this batch are retained in [linked.tsv](linked.tsv).
2. [selected.tsv](selected.tsv) lists additional source URLs, types and locators. [embedded.tsv](embedded.tsv) identifies evidence found inside a profile or CV. These are hand-reviewed selections, not the result of applying a keyword count. [convert.py](convert.py) produces text and OCR derivatives.
3. [build.py](build.py) creates the four catalog tables from captures, candidate roles, selections and CV links. [write_index.py](write_index.py) regenerates the reading guide. [package_cache.py](package_cache.py) prepares a separate private reading copy and sealed archive. Never commit working directories, unsealed archives or keys.
