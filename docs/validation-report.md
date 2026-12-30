# Validation report

> Simulated case with synthetic data and fictional brands. Not affiliated with or endorsed by Nestlé. [Full notice](../README.md)

**Date:** 29 December 2026
**Result:** the calculations, code and documents passed. The report works in Power BI Desktop, but it is not published online and is not ready for real business use.

**Who did the checks:** the AI assistant (Claude) that also helped build the project. The checks recalculate results by a separate route, but no outside person has reviewed them.

## Results

| Area | Check | Result |
|---|---|---|
| Data creation | Ran the README command from a clean export of the repository | 13 of 13 files identical to the published data |
| Data quality | 94 checks on the new files | 94 passed |
| Data compared with the first version | Every column of the 13 files | Only brand names, product names, brand labels and pack types changed |
| Business SQL | Ran all nine queries from the clean export | 9 of 9 results identical to the saved files |
| SQL guide | Compared the numbers in its tables with the result files | 170 compared, 0 differences |
| Findings | Recalculated the main figures from the data files in Python | One wording error found and corrected: the 14.0% stock-out rate covers products of every status, not only active ones |
| Power BI structure | Report validator | 0 errors, 47 warnings about layout and schema files |
| Power BI measures | 94 measures under 190 filter combinations, compared with Python | 17,860 comparisons, 0 differences |
| Power BI queries | 493 queries behind cards and charts | 0 errors |
| Power BI use | Page buttons, Reset filters on eight pages, combined filters, both detail pages and Back | All worked |
| Documents | Internal links, headings and pictures | 0 broken |
| Privacy | Search for passwords, keys, personal paths and email addresses | None found |
| First version | Compared the original draft with the published commit | Identical |

In 6,419 of the 17,860 measure comparisons, both sides are blank. The other 11,441 have a value on both sides.

## Headline figures

| Figure, Year 3 | Data files, Python | Power BI | SQL |
|---|---:|---:|---:|
| Net sales | $1,668,498 | $1,668,498 | $1,668,498 |
| Growth | 22.2% | 22.2% | 22.2% |
| Gross profit | $459,504 | $459,504 | $459,504 |
| Gross margin | 27.5% | 27.5% | 27.5% |

## Not tested

- The corrected cleaning scripts have not been run in BigQuery.
- The two tooltip pages were not tested separately.
- The click tests ran before the last text-only edits to the model. The measure and query tests were repeated after them.
- The 5,736 filter totals of 27 December were not repeated.
- The report was tested on one computer with one version of Power BI Desktop. It was not tested online or on a phone.
- Brand names were searched online, not checked by a trademark specialist.

Remaining limits: [methodology and limitations](methodology-and-limitations.md#outstanding-limitations) · What changed: [change log](change-log.md)
