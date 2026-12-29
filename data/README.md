# Data guide

> **Independent simulated case study.** All data is synthetic. This is not an official Nestlé project, and it is not affiliated with or endorsed by Nestlé. No figure describes a real company, brand, store or market. Brand names appear only as labels in the synthetic data.

| File (`_conformed.csv`) | Content | Rows | One row is |
|---|---|---|---|
| `sales_transactions` | Sales | 10,000 | One store, product and day |
| `distribution` | Distribution | 10,000 | One store, product and month |
| `market_competitor` | Competitors | 18,144 | One brand, market, channel and month |
| `shopper_insights` | Shopper survey | 3,000 | One survey answer |
| `shelf_audits` | Shelf audits | 5,000 | One audited product or competitor brand |
| `promotions` | Promotions | 2,000 | One promotion of one product in one store |
| `product_launches` | Launches | 210 | One product launch in one country |
| `product_master` | Product list | 120 | One product |
| `store_reference` | Store list | 120 | One store |
| `brand_reference` | Brand list | 42 | One brand: 21 own and 21 competitor |
| `category_reference` | Category list | 7 | One category |
| `channel_reference` | Channel list | 6 | One sales channel |
| `market_reference` | Market list | 6 | One country |

Other files:

- `generate_conformed_data.py` creates the 13 files with a fixed random seed.
- `validate_conformed_data.py` runs 90 checks; `validation_results.csv` holds the results.
- `power_bi_filter_test_results.csv` holds the filter tests made in Power BI.

## How the files connect

| Code | Used in |
|---|---|
| `product_id` | Product list, sales, distribution, shelf audits, promotions, launches |
| `store_id` | Store list, sales, distribution, shelf audits, promotions, shopper survey |
| `country_id` | Market list, store list and all activity files |
| `channel_id` | Channel list, store list and all activity files except launches, which use `launch_channel` |
| `category_id` | Category list, brand list, product list, competitors, shopper survey, shelf audits, launches |
| `brand_id` | Brand list, product list, competitors, shopper survey, shelf audits |
| `promotion_id` | Promotions, and the sales rows made on promotion |

## Columns that need explanation

| File | Column | Meaning |
|---|---|---|
| sales_transactions | net_sales_usd | Net sales in US dollars. Do not add `net_sales`, which mixes currencies |
| sales_transactions | promotion_id | The promotion the sale belongs to. Blank if none |
| distribution | store_eligible, product_listed, product_available | Whether the store could sell the product, lists it, and has it in stock |
| distribution | numeric_distribution, weighted_distribution | Percentages for a product, country and month. Never add them up |
| promotions | baseline_units | Modelled units without the promotion. Not a real comparison group |
| promotions | promotional_roi | (Extra gross profit − promotion cost) ÷ promotion cost, in percent |
| product_launches | planned_distribution, actual_distribution | Number of stores planned, and reached by day 90 |
| product_launches | first_90_day_sales_target | **Unreliable.** Partly calculated from actual sales. Do not use |
| store_reference | annual_category_sales_index | Store size. The average store is 100 |

## Limits

- Some patterns were built in. For example, stock-outs reduce sales and deep discounts lose money.
- Promotions make up 37% of sales value, more than in a normal business.
- Launch periods are over-represented, so that 90-day results can be measured.
- Exchange rates are illustrations.
- Competitor values are a separate estimate for supermarkets and hypermarkets. They do not add up to sales.
- 37 launches came before the sales data, and 22 were less than 90 days old. The other 151 have a 90-day result.
