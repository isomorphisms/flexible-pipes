# Philosophy syllabus collection

A standalone research job. No model is needed to repeat downloads. Run from this directory in a fresh copy with Python 3.12, Poppler pdftotext, requests, beautifulsoup4 and warcio. Use an empty output directory for a different crawl.

1. The input is the 167 rows with a populated path in the Blackball history directory. To reconstruct it use `python roster.py Blackball-history-167.html`. The domain normalization broadens four host prefixes for search. Check the actual campus before drawing program conclusions.
2. `python blocks.py` downloads the December 2026 Common Crawl cluster index, verifies its SHA-256, computes institutional SURT intervals and requests contiguous compressed index blocks. Keep the predecessor block at every boundary. A failed range can be retried by repeating the command. The optional earlier HTTP probe `python index.py CC-MAIN-2026-51` tests philosophy subdomains only. Its 503s and timeouts are why the job uses the direct index files.
3. `python archive.py` reads WARC ranges for syllabus-like URLs among the filtered captures. `python links.py` preserves the Pitt sample PDFs and MIT reading links. The filter can miss opaque filenames, departments with different abbreviations, and hosts outside the domain. Hits also include irrelevant PDFs and course listings.
4. Run `python fetch.py discovery.jsonl`, `python fetch.py extra.jsonl`, then `python fetch.py links.jsonl`. The first two inputs freeze both university search passes including queries and result URLs. To refresh, discovery.mjs records the two host-specific search functions. Call batch and secondBatch with normalized domains, from the parent of an empty run directory. Search rankings can change. Each download uses a URL-derived key, a 10 MB cap and up to 30 PDF pages for inspection. Delete failed checks to retry. Archived material and current downloads are separate.
5. `python review.py` shows the broad candidates. `python screen_docs.py` prints a narrower incremental queue. Review course identity, assessment and reading evidence before adding URL key and document SHA-256 to selected.tsv. Never approve by a keyword hit alone. The supplied file records human-readable heading review by the assistant with automated body checks, including supplemental checks outside the narrow queue. No claim of line-by-line review.
6. `python build.py` emits the HTML and TSVs. Changed documents drop out until reviewed. Comparison uses normalized extracted text, so variants may remain and identical first 30 pages may collapse. Code, topic, term and name matching are heuristics. No course is automatically identified as required for a major.

The raw cache stays local. The public outputs link to the institution. Large transfers include 108 MiB of index keys, about 559 MB of index ranges and the institutional responses. These scripts are exploratory and have no scheduled execution.

## Assigned readings

[Rehydrate the selected URLs and verify reviewed assignments](readings/README.md). This stage uses the original selection without another discovery pass.

## Major requirements

[Rebuild the philosophy reporting frame and check campus coverage](curricula/README.md). Catalog work leaves the original syllabus selection unchanged.
