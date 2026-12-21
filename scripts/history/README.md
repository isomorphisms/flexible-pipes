# History leads for 138 unresolved reporting units

The [earlier follow-up](https://github.com/bl4ckb4ll/syllabus/tree/015a30239d16cb626835d2df90528c8aa71239c3/planning/2026-12-18-history/followup) left 138 of 205 units without a reviewed reading. Its receipts show extractable text for 85. This job keeps that group fixed, even as new assignments appear in the Reading Room. It subtracts the recovered campuses from the earlier queue, checks the prior receipts and excludes previously surfaced URLs before selecting new leads.

On December 21, 2026, a targeted scan of [CC-MAIN-2026-51](https://data.commoncrawl.org/cc-index/collections/CC-MAIN-2026-51/indexes/cluster.idx) covered 132 directory domains. The [134 ranges](ranges.tsv) contain 3,675,000 index rows including neighboring hosts. [156 URLs](leads.tsv) on 50 domains survived selection. The 82 degree, 10 program-page, 31 syllabus or reading, and 33 course-file signals describe URL patterns. The [14 selected captures](selected.tsv) include four pages with actual History major rules, two section syllabi with readings, and examples of exclusions. The checks reproduce the bytes. Judgments about dates, course level, campus and assignment role require reading the sources.

For example, two Arizona State filings contain the same online HST 304 syllabus. Neither establishes a campus. Another application attaches a dated HST 301 syllabus. Its footnote gives students a choice of two books for one assignment. The General Studies filing alone establishes no placement in a History major. Stanford's Kant page points toward History 34Q, but the assignment must come from a separate schedule.

## Replay

Use Python 3.12 and the standard library. Set HISTORY to the absolute path of [planning/2026-12-18-history](https://github.com/bl4ckb4ll/syllabus/tree/015a30239d16cb626835d2df90528c8aa71239c3/planning/2026-12-18-history) in that Syllabus checkout. Use a private absolute CACHE directory outside Git. Run from the Flexible Pipes root. First check the ledgers offline.

```
python3 scripts/history/test_history.py
```

To populate a new cache, budget about 470 MB of download and 500 MB of disk. Repeat either command to resume missing files. The index run checks the cluster digest and compares both regenerated tables byte for byte. A different output can be inspected separately with `--output NEW_DIRECTORY`.

```
python3 scripts/history/history_index.py "$HISTORY" "$CACHE" --download
python3 scripts/history/archive.py "$CACHE" --download
```

The [exploratory pipeline](../../pipelines/history-leads.json) replays both stages offline and runs the tests. It uses the existing local runner and has no deployment or scheduling step.

```
python3 scripts/run-pipeline-legacy.py history-leads --param "history=$HISTORY" --param "cache=$CACHE" --runs-root "$CACHE/runs"
```

## Trace a URL

- Follow the one-based range and decompressed line numbers in leads.tsv. The index path is the sibling of cluster.idx named by the range file. Bounds are inclusive. Planning includes the predecessor block for each reversed domain and merges contiguous blocks up to 8 MiB. The script requires HTTP 206, exact byte bounds and valid gzip members.
- The latest successful capture wins within a group of likely aliases. Scheme, leading www and trailing slash are ignored for comparison. Prior URLs come from discovery hits, November crawl candidates, follow-up queue and sources, portal sections and the first national course collections. The heuristic may collapse distinct pages or miss aliases. Query-bearing, opaque, atypically numbered and noninstitutional URLs can be missed. Adjacent fields, proposals and unrecognized graduate programs can pass.
- The candidate UNITIDs are target units sharing a directory domain, including both ASU units and six Ohio University units. No URL assigns a campus, reading or major automatically. A capture date gives no catalog year. Blank periods indicate uncertain dates.
- Archive retrieval uses the WARC filename under https://data.commoncrawl.org/ with the indicated compressed offset and length. The reader supports the selected complete unencoded HTTP 200 records. It checks target URI, timestamp, length, block and payload digests, CDX digest and the reviewed SHA-256. Its printed key names a private .body file containing the archived HTTP payload. Use Poppler pdftotext with layout preservation for PDF page references. Keep all source bodies, extracted text and runtime receipts outside Git.

## Revisit the catalog evidence

The Syllabus [History major table](https://github.com/bl4ckb4ll/syllabus/blob/research/history-rules-20261221/planning/2026-12-21-history/requirements/majors.tsv) includes direct reviews, earlier work, indexed excerpts and plans held outside the rule count. Set MAJORS to its absolute file path, PRIVATE to a private cache outside Git and REVISIT to a new output file. Run from this repository's root with Python 3.12, curl and Poppler.

```
python3 scripts/history/catalogs.py "$MAJORS" "$PRIVATE" "$REVISIT"
```

The [revisit](catalogs.py) uses the Philosophy project's bounded downloader and HTML/PDF text extraction. Shared URLs are checked once without fragments. Reuse the cache for offline comparisons after a complete pass. Use a fresh directory or add `--refresh` to issue new requests. The date, HTTP outcome, body hash and History text signal describe that retrieval only. Dynamic pages can change, a spreadsheet may need a separate reader, and the reviewed version may have come from an archived capture. Inspect the actual major heading, campus and catalog year before counting any rule. No request in this script supplies a new assignment.
