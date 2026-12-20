# Philosophy major requirements

Use the [Blackball evidence directory](https://github.com/bl4ckb4ll/blackball/tree/blackball/education/philosophy/curricula) alongside its sibling `readings`. Keep the two directories at the same revision. No new Common Crawl selection is involved.

## Repeat the comparison

From this directory with Python 3.12, curl and Poppler. Set DATA to the absolute path of the curricula directory above and WORK to an empty private directory.

```
python3 test_curricula.py
python3 frame.py "$WORK/ipeds" "$WORK/frame.tsv"
cmp "$WORK/frame.tsv" "$DATA/frame.tsv"
python3 coverage.py "$DATA"
python3 sources.py "$DATA" "$WORK/catalogs" "$WORK/revisit.tsv"
diff -u "$DATA/sources.tsv" "$WORK/revisit.tsv"
```

The last comparison includes the check date. Expect changes on live pages. Archive and member checksums in [ipeds-sources.tsv](ipeds-sources.tsv) come from the [History data release manifest](https://github.com/bl4ckb4ll/syllabus/blob/315bda4f46410e3fbddbc13336b7038d68a33611/planning/2026-12-18-history/frame/ipeds-sources.tsv). The revised 2024 and provisional 2025 files cover successive July–June years. Join by same-year UNITID. Keep only reported bachelor’s rows (AWLEVEL 5, [CIP 38.0101](https://nces.ed.gov/ipeds/cipcode/cipdetail.aspx?cipid=90745&y=56), XCTOTALT R). Preserve the difference between zero and a missing row. Take the latest directory identity and keep the 50 states and DC. The first positive category wins across both years, first major before second. Counts identify reporting units to investigate. They cannot establish a current curriculum.

## Review a campus

1. Check the institution, campus and routes against an official department, catalog, bulletin or major worksheet. Prefer a standard undergraduate philosophy major. Record one route per campus. Mark concentrations, program changes, limits and conflicting totals in the program or notes. Leave an unestablished year or subtotal blank. Count no standalone rule from a sample path, minor, general education or marketing page alone.
2. In `majors.tsv`, give the URL including PDF page if known and the heading or locator. Distinguish required items from distributions and alternatives. Keep credits, units, hours and course counts in their original units. A subtotal can come from adding listed groups. Record double-counting and capstone options separately. Use direct for a reviewed page, even if accessed in a cached edition, and indexed only for official indexed excerpts. These are editorial transcriptions. A keyword match cannot upgrade a source.
3. In `campuses.tsv`, record the actual reporting unit, independent of domain. Leave UNITID empty for no match in the comparison. Use a vertical bar for a genuinely shared curriculum. Check that aliases and other campuses are not counted again. The 167 original schools take their rules and reading counts from the reviewed sibling tables.
4. `sources.py` revisits the distinct catalog URLs without fragments. It caches flattened text and receipts under SHA-256 of the request URL. Keep the cache private. Use a new cache or --refresh to repeat requests. A 200 response with “philosoph” anywhere can still be a redirect to a department page. The hash covers the returned body, which can differ from the reviewed edition. Recheck the actual table, role and year before making edits. Retain access failures.
5. After reviewing the new receipts, replace the working copy of sources.tsv, then run `python3 coverage.py "$DATA" --write` to rebuild index.tsv and gaps.tsv. Run again without --write to check them. Review file differences before committing. Record course assignments only through the [reading evidence pipeline](../readings/README.md), never by inference from a program.
