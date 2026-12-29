# Data modelling

> **Simulated FMCG business case.** All data is synthetic. Not an official Nestlé project; not affiliated with or endorsed by Nestlé.

The finished Power BI model has 15 tables, 95 measures and 40 relationships. It loads the rebuilt CSV files, not BigQuery.

> **About the names.** Tables such as `distribution_cleaned` keep the names of the first, BigQuery version. Their content is the rebuilt data.

## Tables

| Table | Content | Type | Rows | Columns |
|---|---|---|---:|---:|
| `sales_transactions_view` | Sales | Activity | 10,000 | 17 |
| `distribution_cleaned` | Distribution | Activity | 10,000 | 14 |
| `market_competitor_cleaned` | Competitors | Activity | 18,144 | 16 |
| `shopper_insights_cleaned` | Shopper survey | Activity | 3,000 | 18 |
| `shelf_audits_cleaned` | Shelf audits | Activity | 5,000 | 20 |
| `promotions_cleaned2` | Promotions | Activity | 2,000 | 25 |
| `product_launches_cleaned2` | Launches | Activity | 210 | 23 |
| `product_master_cleaned` | Products | List | 120 | 18 |
| `Store` | Stores | List | 120 | 7 |
| `Brand` | Brands | List | 42 | 3 |
| `Category` | Categories | List | 7 | 2 |
| `Channel` | Channels | List | 6 | 2 |
| `Market` | Countries | List | 6 | 3 |
| `Date` | Calendar | List | 1,461 | 13 |
| `KPI Measures` | Measures only | Measures | 1 placeholder | 1 |

## Structure

A star schema with small extensions: lists filter activity tables, and Brand and Category also filter the product list. Activity tables are never joined to each other, which prevents double counting.

All 40 relationships are one-to-many and filter in one direction. 36 are active and four are inactive.

| List | Sales | Distribution | Shelf audits | Promotions | Launches | Shoppers | Competitors |
|---|---|---|---|---|---|---|---|
| Date | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Market | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Store | ✓ | ✓ | ✓ | ✓ | – | ✓ | – |
| Channel | ✓ | ✓ | ✓ | ✓ | – | ✓ | ✓ |
| Product | ✓ | ✓ | ✓ | ✓ | ✓ | – | – |
| Brand | Product | Product | Product | Product | Product | ✓ | ✓ |
| Category | Product | Product | Product | Product | Product | ✓ | ✓ |

“Product” means that the filter arrives through the product list.

## Relationships

| From (many) | To (one) | Active |
|---|---|---|
| `sales_transactions_view.transaction_date` | `Date.Date` | Yes |
| `sales_transactions_view.country_id` | `Market.Market Code` | Yes |
| `distribution_cleaned.reporting_month` | `Date.Date` | Yes |
| `distribution_cleaned.country_id` | `Market.Market Code` | Yes |
| `market_competitor_cleaned.reporting_month` | `Date.Date` | Yes |
| `market_competitor_cleaned.country_id` | `Market.Market Code` | Yes |
| `shopper_insights_cleaned.survey_date` | `Date.Date` | Yes |
| `shopper_insights_cleaned.country_id` | `Market.Market Code` | Yes |
| `shelf_audits_cleaned.audit_date` | `Date.Date` | Yes |
| `shelf_audits_cleaned.country_id` | `Market.Market Code` | Yes |
| `product_launches_cleaned2.launch_date` | `Date.Date` | Yes |
| `product_launches_cleaned2.country_id` | `Market.Market Code` | Yes |
| `promotions_cleaned2.start_date` | `Date.Date` | Yes |
| `promotions_cleaned2.country_id` | `Market.Market Code` | Yes |
| `promotions_cleaned2.end_date` | `Date.Date` | No |
| `sales_transactions_view.product_id` | `product_master_cleaned.product_id` | Yes |
| `distribution_cleaned.product_id` | `product_master_cleaned.product_id` | Yes |
| `shelf_audits_cleaned.product_id` | `product_master_cleaned.product_id` | Yes |
| `promotions_cleaned2.product_id` | `product_master_cleaned.product_id` | Yes |
| `product_launches_cleaned2.product_id` | `product_master_cleaned.product_id` | Yes |
| `sales_transactions_view.store_id` | `Store.store_id` | Yes |
| `distribution_cleaned.store_id` | `Store.store_id` | Yes |
| `shelf_audits_cleaned.store_id` | `Store.store_id` | Yes |
| `promotions_cleaned2.store_id` | `Store.store_id` | Yes |
| `shopper_insights_cleaned.store_id` | `Store.store_id` | Yes |
| `product_master_cleaned.category_id` | `Category.category_id` | Yes |
| `market_competitor_cleaned.category_id` | `Category.category_id` | Yes |
| `shopper_insights_cleaned.category_id` | `Category.category_id` | Yes |
| `shelf_audits_cleaned.category_id` | `Category.category_id` | No |
| `sales_transactions_view.channel_id` | `Channel.channel_id` | Yes |
| `distribution_cleaned.channel_id` | `Channel.channel_id` | Yes |
| `shelf_audits_cleaned.channel_id` | `Channel.channel_id` | Yes |
| `promotions_cleaned2.channel_id` | `Channel.channel_id` | Yes |
| `shopper_insights_cleaned.channel_id` | `Channel.channel_id` | Yes |
| `market_competitor_cleaned.channel_id` | `Channel.channel_id` | Yes |
| `product_master_cleaned.brand_id` | `Brand.brand_id` | Yes |
| `market_competitor_cleaned.brand_id` | `Brand.brand_id` | Yes |
| `shopper_insights_cleaned.brand_id` | `Brand.brand_id` | Yes |
| `shopper_insights_cleaned.preferred_brand` | `Brand.brand_id` | No |
| `shelf_audits_cleaned.brand_id` | `Brand.brand_id` | No |

The inactive relationships are used only by measures that need them: promotion end date, the shopper's preferred brand, and the brand and category of competitor shelf audits.

## Date dimension

`Date` is created in DAX, with one row per day from 1 January 2023 to 31 December 2026.

- **Calendar hierarchy:** year, quarter, month, date.
- **Reporting Year:** December to November. Year 1 starts in December 2023, Year 2 in December 2024 and Year 3 in December 2025.
- **Other fields:** ISO week, month start and end, and a flag for the reporting period.

## Design choices

- **Shared lists.** A product, store or country means the same thing in every table.
- **One loading function.** The Power Query function `LoadConformedCsv` applies the same type rules to every file.
- **One currency.** Money measures use US dollars at illustrative rates.
- **Hidden columns.** Fields that are easy to misuse are hidden, such as local-currency sales and stored percentages.
- **Import mode.** Data is stored in the model.
- **No row-level security.** Access by country has not been agreed or built.
