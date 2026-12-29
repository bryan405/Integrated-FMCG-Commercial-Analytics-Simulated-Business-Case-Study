# SQL guide

> **Simulated FMCG business case.** All data is synthetic. Not an official Nestlé project; not affiliated with or endorsed by Nestlé.

BigQuery SQL that cleaned and checked the **first version** of the data. The finished Power BI report uses rebuilt data that this SQL has not processed. The full story is in the [data quality assessment](../docs/data-quality-assessment.md).

## Status

These files are a corrected copy of the project script, arranged by table.

- **Not yet run in BigQuery.** No BigQuery results are quoted in this project.
- **Tested locally.** Files 01 to 09 ran on the original data files in DuckDB, a small local database, after an automatic translation of the BigQuery syntax. DuckDB cannot run the scripting in file 10, so its final query was built separately and run.
- **Same result.** The eight tables loaded into the first Power BI model had the same row counts.

## Files

Run them in this order.

| File | Purpose | Reads | Creates |
|---|---|---|---|
| [01_product_master.sql](01_product_master.sql) | Keep one complete row for each product | `product_master_cleaned` | `product_master_final` |
| [02_sales_transactions.sql](02_sales_transactions.sql) | Clean sales and check financial calculations | `sales_transactions`, `product_master_cleaned` | `sales_transactions_stag`, `sales_transactions_cleaned`, `sales_transactions_view`, `sales_transactions_cleaned2` |
| [03_distribution.sql](03_distribution.sql) | Clean checks and compare product codes | `distribution`, `product_master_cleaned` | `distribution_staging_table`, `distribution_cleaned`, `distribution_cleaned_1`, `map_distribution_product` |
| [04_market_competitor.sql](04_market_competitor.sql) | Clean and check that shares total 100% | `market_comptitor` | `market_competitor`, `market_competitor_cleaned` |
| [05_shopper_insights.sql](05_shopper_insights.sql) | Clean and check scores | `shopper_insights` | `shopper_insights_staging`, `shopper_insights_cleaned` |
| [06_shelf_audits.sql](06_shelf_audits.sql) | Clean and check shelf logic | `shelf_audits`, `product_master_cleaned` | `shelf_audits_staging`, `shelf_audits_cleaned` |
| [07_promotions.sql](07_promotions.sql) | Clean, recalculate and flag quality | `promotions`, `product_master_cleaned` | `promotions_staging`, `promotions_cleaned2` |
| [08_product_launches.sql](08_product_launches.sql) | Clean and mark launches ready for a 90-day review | `product_launches`, `product_master_cleaned` | `product_launches_stag`, `product_launches_cleaned2` |
| [09_cross_table_checks.sql](09_cross_table_checks.sql) | Compare product codes; count rows and columns | Final tables | None |
| [10_product_relationship_check.sql](10_product_relationship_check.sql) | Match every table with the product master in one query | Final tables | None |

## Before running

1. Load the original data files into a BigQuery dataset named `Retail`. They are not in this repository.
2. Load the product master file as `product_master_cleaned`. The step that created this table was not saved, but the original file already has one row for each of its 120 products.
3. Replace `your-project` with your own Google Cloud project.

## What was corrected

| Change | Reason |
|---|---|
| Added missing semicolons; removed stray full stops, a leftover sentence and one unfinished query | The script could not run from start to finish |
| Moved `DECLARE` to its own file | BigQuery requires it to be first |
| Used one name for the launch staging table and the final launch table | The script created one name and read another |
| Corrected `marke_competitor_cleaned` to `market_competitor_cleaned` | The final checks missed the competitor table |
| Removed the second sales cleaning step and its table `sales_transactions_clean` | Its country rule knew only four countries and would blank 9,483 of 10,000 rows |
| Changed the mapping status from “validated” to “format match, not confirmed” | A matching number does not prove that the product is the same |
| Corrected the store audit product check to look for `nestlé` in the product master | It looked for `nestle`, without the accent, so it could never find a problem |
| Added the missing filter to the repeated product number check | It listed every number, not only repeated ones |
| Made the sales view replaceable; removed repeated queries and table previews | The files can be run more than once |
| Arranged the files by table; rewrote comments; replaced the cloud project name | Easier to follow, and no private name |

Cleaning rules, limits and tolerances were not changed.

## Main lesson

`sales_transactions_cleaned2` and `distribution_cleaned_1` keep only rows with a matching product. Both are empty for the original files, because the product codes do not match. This is why the data was rebuilt.
