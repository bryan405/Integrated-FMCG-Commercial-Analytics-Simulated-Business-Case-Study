# Change log

> Simulated case with synthetic data and fictional brands. Not affiliated with or endorsed by Nestlé. [Full notice](../README.md)

Changes made on 29 December 2026 to the first published version (commit `7c8699b`), after a full review of its claims, data, code and report. The first version stays in the Git history.

| File | Original issue | Modification | Validation result |
|---|---|---|---|
| `data/product_master_conformed.csv` | Real brand names on products those brands do not make. One brand belongs to another company | 21 fictional brands; 29 product descriptions or pack types corrected | Codes, costs and prices unchanged; 4 new name checks passed |
| `data/brand_reference`, `market_competitor` and `shelf_audits` files | Own brands labelled "Nestlé"; competitor names looked real | Label "Own brand"; competitors named by category and letter | Only name columns changed. The other nine files are identical to the first version |
| `data/validation_results.csv` | 90 checks | Same 90 checks and 4 name checks | 94 of 94 passed |
| `data/generate_conformed_data.py` | One long script, hard to read | Replaced by `python/generate_data.py` and the `python/fmcg_data` package | With the old product list, it gives the same data as the old script |
| `data/validate_conformed_data.py` | Hard to read | Replaced by `python/validate_data.py` | Same results for the 90 checks; planted errors were found |
| `python/requirements.txt` | No package versions | Added | Clean export ran with these versions |
| `sql/business_analysis/` | No SQL answered a business question | 8 queries, 1 supporting list and saved results | All 9 ran; results match the report and Python |
| `sql/*.sql` | Mixed with new queries | Moved to `sql/data_cleaning/` | Content unchanged |
| `powerbi/` file names | "PREPARED" and the misspelling "Retal" | Renamed to `FMCG Commercial Analytics` | Opens and refreshes in Power BI Desktop |
| `powerbi/` measures | Six measures filtered on "Nestlé" | Same measures filter on "Own brand" | 17,860 comparisons, 0 differences |
| `powerbi/` Overview page | Small text, empty space; the report opened on another page | Larger text with four clear points; the report opens here | Checked in Power BI Desktop |
| `powerbi/` Distribution page | Crowded | One card and one table column removed; basis of the rates stated | Checked in Power BI Desktop |
| `powerbi/` Market page | A $27.6 billion market looked real | Market dollar values removed; the table now shows market share; scale explained | Uses the existing Market Share measure |
| `powerbi/` Store execution page | Crowded | One card and three table columns removed | Checked in Power BI Desktop |
| `powerbi/` Actions page | Small text; mixed periods; "country target" and "approved findings" did not exist | Larger text; Year 3 figures; wording corrected | Figures recalculated from the data files |
| `powerbi/` filter button | "Clear filters" also removed the starting year and product status | "Reset filters" returns to the opening view | Tested on all eight pages with filters |
| `powerbi/` project files | Missing schema lines | Added | 0 errors in the report validator |
| `images/` | Showed the old names and pages | Nine new pictures | Taken from the corrected report |
| `README.md` | 4,356 words | About 900 words | Links and figures checked |
| `docs/analytical-findings.md` | 91% growth effect misread; one-product risk missing; simulated patterns called "Confirmed"; "early warning" claim; "products grew 2.9%" | Rewritten with clear evidence labels. The early warning claim is withdrawn | Every figure recalculated |
| `docs/data-dictionary.md` | Named a table that does not exist | Corrected; three Power BI tables added | Compared with the model |
| `docs/` other guides | Repeated text; old names; 12 files described as 13 created | Reorganised, corrected and linked | 0 broken links |
| New guides | Missing | Executive summary, SQL analysis, recommendations, validation report and this log | Figures checked |

## Effect on results

No calculated result changed. Sales, profit, stock-outs, promotions, launches and market share are the same as before. What changed is how some results are explained, most of all growth, switching and market size.
