# From selected documents to assigned readings

Use the [Blackball philosophy directory](https://github.com/bl4ckb4ll/blackball/tree/research/philosophy-syllabi-20261219/education/philosophy) and this checkout. The frozen input is [selected.tsv](../selected.tsv) from [27ec432](https://github.com/isomorphisms/flexible-pipes/blob/27ec432d390ce0ec56562d651cf49703272fa656/scripts/philosophy/selected.tsv). No discovery step is needed. The commands below use this directory as the working directory. Set PHIL to the absolute Blackball education/philosophy directory and PRIVATE to a fresh private working directory. Use Python 3.12, curl and Poppler pdftotext. No model or Python package installation is required.

## Rehydrate and verify

```
python3 sources.py "$PHIL" "$PRIVATE/raw" "$PRIVATE/queue" --download
python3 annotate.py "$PHIL/readings" "$PRIVATE/raw" "$PRIVATE/rebuilt"
python3 review.py "$PHIL" "$PRIVATE/raw"
python3 test_review.py
```

The first command resolves the 357 URL keys against the frozen search manifests, crawl captures, 349 retained permalinks and the original download checks. Eight aliases have identical original bytes. Ten additional MIT schedules must be linked by the corresponding syllabus. The run fetched about 83 MiB. Raw replies, extracted pages and private queue files stay outside Git. Omit --download to work offline. Asterisks mark possible reading cues in the queue. All nonempty lines remain available, including lists split across pages. Each local filename is the URL key.

Compare queue/inventory.tsv to Blackball readings/inventory.tsv before accepting new captures. The two hashes retain the originally selected bytes and the later inspected response. The 18 changed HTML responses were re-reviewed at their new hashes. Even a dynamic change unrelated to the text can stop a later replay. A fresh download cannot reconstruct unavailable historical bytes. Preserve any old local cache and review mismatches separately. Filenames, visible text or a live URL alone never establish the old version.

## Editorial stage

Use the public documents and readings tables as decision inputs. Review the heading, actual campus, course, section, term, instructor, assignment instructions, section headings, dates and any type distinctions such as italics in the PDF. Resolve abbreviated entries from the same document’s key. Preserve the words used for chapters, page numbers and dates. Separate recommended works, bibliography, ambiguous listings, samples, draft syllabi, master outlines and alternate versions. A philosopher’s name or a catalog description is insufficient. The decisions are selective. More works may remain on a partly reviewed schedule.

To add a decision, fill the existing columns with a short identifying span in anchor. Omit the derived reading id and locator values until annotation. Use the original document ID and, when applicable, the distinct linked source ID. The annotator assigns stable record IDs and reports PDF page plus layout or text line, or a visible HTML line. It normalizes punctuation, spacing, case, ligatures and accents for comparison. If an anchor recurs, a nearby date takes precedence, then the first occurrence. Check the locator against the original and refine ambiguous anchors. A locator verifies the occurrence of a span, not the interpretation, supplied bibliographical metadata, course status or completeness of the list.

Compare the new tables to the editorial inputs. After review, replace only the approved tables and run review.py with --update-coverage to recompute coverage. Plain review.py requires byte hashes, assignments, field relationships, links, locators and published totals to agree. The school catalog review is independent. The matches table records only manually checked course-code coincidences. The Reading Room imports the reviewed tables via its source/philosophy/build.mjs. This standalone job does not claim registered deployment.
