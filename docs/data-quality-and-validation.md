# Data quality and validation

> Simulated case with synthetic data and fictional brands. Not affiliated with or endorsed by Nestlé. [Full notice](../README.md)

The project has two data versions. This page explains how SQL prepared the first, why an audit rejected it for cross-area analysis, and how the rebuilt version was checked.

| | Version 1 | Version 2, used in the report |
|---|---|---|
| Data | Eight original synthetic files | 13 synthetic files with shared codes |
| Prepared with | Google BigQuery SQL | Python |
| Loaded into Power BI from | BigQuery | CSV files |
| Result | Not suitable for product or store analysis | Passed 94 of 94 checks |

## Version 1: cleaning in BigQuery

### Source and output tables

| Dataset | Source table | Staging table | Table or view loaded into Power BI | Rows in file | Rows loaded |
|---|---|---|---|---:|---:|
| Sales | `sales_transactions` | `sales_transactions_stag` | `sales_transactions_view` | 10,000 | 10,000 |
| Distribution | `distribution` | `distribution_staging_table` | `distribution_cleaned` | 10,000 | 8,129 |
| Competitors | `market_comptitor` | `market_competitor` | `market_competitor_cleaned` | 3,000 | 3,000 |
| Shoppers | `shopper_insights` | `shopper_insights_staging` | `shopper_insights_cleaned` | 3,000 | 3,000 |
| Shelf audits | `shelf_audits` | `shelf_audits_staging` | `shelf_audits_cleaned` | 5,000 | 5,000 |
| Promotions | `promotions` | `promotions_staging` | `promotions_cleaned2` | 2,000 | 2,000 |
| Launches | `product_launches` | `product_launches_staging` | `product_launches_cleaned2` | 210 | 210 |
| Product master | `product_master_cleaned` | – | `product_master_cleaned` | 120 | 120 |

“Rows loaded” was read from the first Power BI model. The corrected SQL names the launch staging table `product_launches_stag`. The table name `market_comptitor` is spelled as in the project.

### Cleaning steps

- **Format:** trim spaces, set codes to capitals, and convert dates, numbers and yes/no fields with `SAFE_CAST`.
- **Missing values:** count or remove rows without key fields. Nothing was filled in.
- **Ranges:** find negative amounts, percentages outside 0–100 and scores outside 1–5.
- **Dates:** find promotions that end before they start, and keep only sales in the reporting period.
- **Problem rows:** removed in most tables. Promotions keep every row and carry a quality flag instead.
- **Calculations:** compare gross sales, net sales, gross profit and incremental units with recalculated values.
- **Duplicates:** check record IDs in sales, distribution, promotions, shoppers and the product master. Distribution is also checked by store, product and month. Launches compare total and unique counts. Competitors and shelf audits had no duplicate check in SQL.
- **Flags:** mark promotions as valid or matched, and launches as ready or not ready for a 90-day evaluation.

**Distribution lost 1,871 rows.** 255 were dated 31 December 2023 instead of the first of a month. The other 1,616 had more out-of-stock days than days in the month. This split comes from applying the SQL rules to the source file outside BigQuery.

### Key reconciliation

The SQL compared product codes across tables. The audit then tested whether matching codes meant the same product.

| Table | Code style | Rows matching the product master | What the audit found |
|---|---|---:|---|
| Sales | `SKU-0060` | 0 of 10,000 | Matching by number gives prices about 32 times the list price |
| Distribution | `PRD-014` | 0 of 10,000 | The mapping only adds a zero. Nothing confirms the product |
| Launches | `PROD-0042` | 0 of 210 | By number, categories conflict |
| Promotions | `PRD-0029` | 979 of 2,000 | Matched rows are priced about 33 times the list price |
| Shelf audits | `PRD-0085` | 3,249 of 3,249 own-product rows | Only 69 have the same brand |

Stores had the same problem. Distribution and shelf audits shared 400 store codes, but only 40 were in the same country.

The original files also used country codes such as US, UK, DE and JP, with a small group from Panama. The first Power BI model renamed them to Central American markets.

**Decision:** joining by number would have produced a convincing but wrong report. The synthetic data was rebuilt from shared lists of products, stores, markets, channels, categories and brands.

### Known problems in the SQL

The original script could not run from start to finish. It had punctuation errors, an unfinished query and table names that did not match. A later sales step recognised only four countries. One check could never find a problem, and one label called product matches “validated” without proof.

The [`sql`](../sql/README.md) folder holds a corrected copy, with every change listed.

| Question | Answer |
|---|---|
| Was the corrected copy run in BigQuery? | Not yet |
| Was it tested? | Yes, in a local database with the original files, after translating the BigQuery syntax. See the [SQL guide](../sql/README.md#cleaning-scripts) |
| Did it give the same result as before? | Yes. The eight tables loaded into the first Power BI model had the same row counts |
| Were BigQuery results saved? | No, so none are quoted |
| What is still missing? | The step that created `product_master_cleaned` |

## Version 2: rebuilt data

[`generate_data.py`](../python/generate_data.py) creates 12 files with a fixed random seed and prepares the product list, 13 files in total. [`validate_data.py`](../python/validate_data.py) then runs 94 checks. [Saved results](../data/validation_results.csv)

| Check | Number | Result | What it confirms |
|---|---:|---|---|
| Primary key | 13 | Passed | Each file has a unique, filled identifier |
| Grain | 6 | Passed | No repeated rows at the stated level |
| Foreign key | 25 | Passed | Every code exists in its list |
| Coverage | 9 | Passed | All countries and categories are present |
| Same meaning | 9 | Passed | A store or product has the same details everywhere |
| Timing | 13 | Passed | No sale, audit or promotion comes before a launch |
| Arithmetic | 5 | Passed | Sales, discounts, cost and profit add up |
| Reconcile | 5 | Passed | Promotion and launch results equal the sales rows |
| Conflicts | 4 | Passed | No row contradicts itself |
| Blanks | 1 | Passed | Blanks appear only where intended |
| Names | 4 | Passed | Brand labels, brand names and pack types agree |
| **Total** | **94** | **94 passed** | |

**Intended blanks**

- 1,772 competitor shelf audits have no product code, because the product list holds own products only.
- 3,350 distribution rows have no out-of-stock days, because the product was not listed.
- 59 launches have no 90-day result: 37 came before sales data starts and 22 are less than 90 days old.

The cleaning SQL has not been run on version 2. It would need changes first, because it removes rows with these intended blanks.

## Report validation

| Test | How it was done | Result |
|---|---|---|
| Measures | 94 measures under 190 filter combinations, recalculated in Python without DAX | 17,860 comparisons, 0 differences. [Result per measure](../powerbi/test_results/measure_test_results.csv) |
| Report queries | Card and chart queries in up to six filter situations | 493 queries, 0 errors |
| Filter totals | Totals by filter value compared with the files, 27 December 2026 | 5,736 comparisons, 0 differences. Not repeated after the names changed, because no number changed. [Results](../data/power_bi_filter_test_results.csv) |

**How to read the 17,860 comparisons:** in 11,441 of them both sides have a value. In the other 6,419 both sides are blank, which is also a correct result. The 95th measure returns only the text of the selected period.

The scripts that made these comparisons are kept privately, because they were written for one computer. Their results are published here.

**Control totals**

| Measure | All years | Year 3 |
|---|---:|---:|
| Net sales | $4,183,418.33 | $1,668,497.50 |
| Gross profit | $1,171,553.59 | $459,503.71 |
| Units sold | 1,433,034 | 568,639 |
| Gross margin | 28.0% | 27.5% |

Latest checks: [validation report](validation-report.md)
