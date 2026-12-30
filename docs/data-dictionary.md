# Data dictionary

> Simulated case with synthetic data and fictional brands. Not affiliated with or endorsed by Nestlé. [Full notice](../README.md)

The 13 files loaded by the finished Power BI report. Names, types, rows and blanks were read from the files. For the original eight files, see [data quality and validation](data-quality-and-validation.md).

**Reference rule:** every activity file uses the same product, store, country, channel, category and brand codes.

[Sales transactions](#sales-transactions) · [Distribution performance](#distribution-performance) · [Market and competitor intelligence](#market-and-competitor-intelligence) · [Shopper insights](#shopper-insights) · [Shelf audit and retail execution](#shelf-audit-and-retail-execution) · [Promotional performance](#promotional-performance) · [Product launch performance](#product-launch-performance) · [Product master](#product-master) · [Store list](#store-list) · [Brand list](#brand-list) · [Category list](#category-list) · [Channel list](#channel-list) · [Market list](#market-list) · [Tables created inside Power BI](#tables-created-inside-power-bi)

## Sales transactions

File: `sales_transactions_conformed.csv` · Power BI table: `sales_transactions_view` · Rows: 10,000 · One row is: one store, product and day

| Field | Type | Blanks | Meaning |
|---|---|---:|---|
| `transaction_id` | Text | 0 | Sales record code |
| `transaction_date` | Date | 0 | Date of sale |
| `country_id` | Text | 0 | Country code: PA, CRI, GTM, HN, SLV or NIC |
| `store_id` | Text | 0 | Store code. Links to the store list |
| `product_id` | Text | 0 | Product code. Links to the product list |
| `channel_id` | Text | 0 | Sales channel code |
| `units_sold` | Number | 0 | Units sold |
| `unit_price` | Number | 0 | Price per unit, local currency |
| `gross_sales` | Number | 0 | Sales before discount, local currency |
| `discount_amount` | Number | 0 | Discount given, local currency |
| `net_sales` | Number | 0 | Sales after discount, local currency. Do not add across countries |
| `cost_of_goods_sold` | Number | 0 | Product cost, local currency |
| `gross_profit` | Number | 0 | Net sales less product cost, local currency |
| `currency_code` | Text | 0 | Local currency |
| `exchange_rate_to_usd` | Number | 0 | Illustrative exchange rate to US dollars |
| `net_sales_usd` | Number | 0 | Net sales in US dollars. Use this for totals |
| `promotion_id` | Text | 7,051 | Promotion code. In sales, blank when the sale was not promoted |

## Distribution performance

File: `distribution_conformed.csv` · Power BI table: `distribution_cleaned` · Rows: 10,000 · One row is: one store, product and month

| Field | Type | Blanks | Meaning |
|---|---|---:|---|
| `distribution_id` | Text | 0 | Distribution record code |
| `reporting_month` | Date | 0 | First day of the month reported |
| `country_id` | Text | 0 | Country code: PA, CRI, GTM, HN, SLV or NIC |
| `store_id` | Text | 0 | Store code. Links to the store list |
| `product_id` | Text | 0 | Product code. Links to the product list |
| `channel_id` | Text | 0 | Sales channel code |
| `store_eligible` | Yes/No | 0 | Whether the store could sell the product |
| `product_listed` | Yes/No | 0 | Whether the store lists the product |
| `product_available` | Yes/No | 0 | Whether the product was in stock |
| `weighted_distribution` | Number | 0 | Percentage of eligible outlet sales covered by outlets that list the product. Never add |
| `numeric_distribution` | Number | 0 | Percentage of eligible outlets that list the product. Never add |
| `out_of_stock_days` | Number | 3,350 | Days out of stock in the month. Blank when not listed |
| `inventory_units` | Number | 0 | Units in stock |
| `distribution_status` | Text | 0 | Status label for the check |

## Market and competitor intelligence

File: `market_competitor_conformed.csv` · Power BI table: `market_competitor_cleaned` · Rows: 18,144 · One row is: one brand, category, country, channel and month

| Field | Type | Blanks | Meaning |
|---|---|---:|---|
| `competitor_record_id` | Text | 0 | Competitor record code |
| `reporting_month` | Date | 0 | First day of the month reported |
| `country_id` | Text | 0 | Country code: PA, CRI, GTM, HN, SLV or NIC |
| `channel_id` | Text | 0 | Sales channel code |
| `category_id` | Text | 0 | Category code |
| `brand_id` | Text | 0 | Brand code |
| `brand_name` | Text | 0 | Brand name |
| `brand_type` | Text | 0 | `Own brand` or `Competitor` |
| `estimated_sales_value` | Number | 0 | Estimated brand sales, US dollars |
| `estimated_sales_volume` | Number | 0 | Estimated units |
| `market_share_value` | Number | 0 | Share of value in the same market, channel, category and month |
| `market_share_volume` | Number | 0 | Share of units in the same group |
| `average_selling_price` | Number | 0 | Estimated price per unit, US dollars |
| `distribution_reach` | Number | 0 | Percentage of outlets reached |
| `competitor_promotion_rate` | Number | 0 | Promotion rate of the brand, percent. Filled for own and competitor brands |
| `market_source` | Text | 0 | Label for the simulated source |

## Shopper insights

File: `shopper_insights_conformed.csv` · Power BI table: `shopper_insights_cleaned` · Rows: 3,000 · One row is: one survey answer

| Field | Type | Blanks | Meaning |
|---|---|---:|---|
| `survey_response_id` | Text | 0 | Survey answer code |
| `survey_date` | Date | 0 | Date of the answer |
| `country_id` | Text | 0 | Country code: PA, CRI, GTM, HN, SLV or NIC |
| `store_id` | Text | 0 | Store code. Links to the store list |
| `channel_id` | Text | 0 | Sales channel code |
| `category_id` | Text | 0 | Category code |
| `brand_id` | Text | 0 | Brand code |
| `age_group` | Text | 0 | Age group |
| `shopper_gender` | Text | 0 | Gender |
| `income_segment` | Text | 0 | Income group |
| `purchase_frequency` | Text | 0 | How often the shopper buys |
| `preferred_brand` | Text | 0 | Code of the preferred brand |
| `purchase_driver` | Text | 0 | Main reason for buying |
| `price_sensitivity_score` | Number | 0 | Score from 1 to 5; 5 is most sensitive |
| `brand_satisfaction_score` | Number | 0 | Score from 1 to 5; 5 is most satisfied |
| `purchase_intent_score` | Number | 0 | Score from 1 to 5; 5 is most likely to buy |
| `competitor_switching` | Yes/No | 0 | Whether the shopper reports switching |
| `promotion_influence` | Yes/No | 0 | Whether promotions influence the purchase |

## Shelf audit and retail execution

File: `shelf_audits_conformed.csv` · Power BI table: `shelf_audits_cleaned` · Rows: 5,000 · One row is: one audited product or competitor brand

| Field | Type | Blanks | Meaning |
|---|---|---:|---|
| `audit_id` | Text | 0 | Shelf audit code |
| `audit_date` | Date | 0 | Date of the audit |
| `country_id` | Text | 0 | Country code: PA, CRI, GTM, HN, SLV or NIC |
| `store_id` | Text | 0 | Store code. Links to the store list |
| `channel_id` | Text | 0 | Sales channel code |
| `product_id` | Text | 1,772 | Product code. Blank for competitor audits |
| `brand_id` | Text | 0 | Brand code |
| `brand_name` | Text | 0 | Brand name |
| `brand_type` | Text | 0 | `Own brand` or `Competitor` |
| `category_id` | Text | 0 | Category code |
| `shelf_position` | Text | 0 | Position on the shelf |
| `shelf_level` | Text | 0 | Height on the shelf |
| `facings` | Number | 0 | Number of units facing the shopper |
| `shelf_share_percentage` | Number | 0 | Percentage of category facings held |
| `price_tag_present` | Yes/No | 0 | Whether a price tag was present |
| `promotional_display` | Yes/No | 0 | Whether a display was present |
| `product_on_shelf` | Yes/No | 0 | Whether the product was on the shelf |
| `out_of_stock` | Yes/No | 0 | Whether the product was missing |
| `planogram_compliance` | Number | 0 | Layout score from 0 to 100. No pass mark is agreed |
| `execution_score` | Number | 0 | Overall store execution score |

## Promotional performance

File: `promotions_conformed.csv` · Power BI table: `promotions_cleaned2` · Rows: 2,000 · One row is: one promotion of one product in one store

| Field | Type | Blanks | Meaning |
|---|---|---:|---|
| `promotion_id` | Text | 0 | Promotion code. In sales, blank when the sale was not promoted |
| `campaign_id` | Text | 0 | Campaign code |
| `product_id` | Text | 0 | Product code. Links to the product list |
| `country_id` | Text | 0 | Country code: PA, CRI, GTM, HN, SLV or NIC |
| `store_id` | Text | 0 | Store code. Links to the store list |
| `channel_id` | Text | 0 | Sales channel code |
| `campaign_name` | Text | 0 | Campaign name |
| `promotion_type` | Text | 0 | Type of promotion |
| `start_date` | Date | 0 | First day |
| `end_date` | Date | 0 | Last day |
| `discount_percentage` | Number | 0 | Recorded discount, percent |
| `promotional_price` | Number | 0 | Promotion price, US dollars |
| `baseline_units` | Number | 0 | Modelled units without the promotion. Not a real comparison group |
| `promotional_units` | Number | 0 | Units sold on promotion |
| `incremental_units` | Number | 0 | Promotional less baseline units |
| `promotional_sales` | Number | 0 | Sales on promotion, US dollars |
| `promotion_cost` | Number | 0 | Campaign cost, US dollars |
| `promotional_roi` | Number | 0 | (Incremental gross profit − cost) ÷ cost, percent |
| `promotion_duration_days` | Number | 0 | Length in days, including both ends |
| `calculated_incremental_units` | Number | 0 | Incremental units recalculated |
| `product_match_status` | Text | 0 | Whether the product is in the product list |
| `data_quality_status` | Text | 0 | Result of the row checks |
| `regular_price_usd` | Number | 0 | Normal price, US dollars |
| `incremental_gross_profit_usd` | Number | 0 | Extra gross profit against the baseline, before cost |
| `baseline_method` | Text | 0 | How the baseline was made |

## Product launch performance

File: `product_launches_conformed.csv` · Power BI table: `product_launches_cleaned2` · Rows: 210 · One row is: one product launch in one country

| Field | Type | Blanks | Meaning |
|---|---|---:|---|
| `launch_id` | Text | 0 | Launch code |
| `product_id` | Text | 0 | Product code. Links to the product list |
| `country_id` | Text | 0 | Country code: PA, CRI, GTM, HN, SLV or NIC |
| `launch_date` | Date | 0 | Launch date |
| `launch_type` | Text | 0 | Type of launch |
| `launch_category` | Text | 0 | Category name |
| `launch_channel` | Text | 0 | Main launch channel |
| `planned_distribution` | Number | 0 | Number of stores planned |
| `actual_distribution` | Number | 22 | Number of stores reached by day 90. Blank for launches under 90 days old |
| `launch_budget` | Number | 0 | Launch budget, US dollars |
| `first_30_day_sales` | Number | 42 | Sales in the first 30 days, US dollars |
| `first_90_day_sales` | Number | 59 | Sales in the first 90 days, US dollars |
| `first_90_day_units` | Number | 59 | Units in the first 90 days |
| `launch_target_achievement` | Number | 59 | **Unreliable. Do not use** |
| `launch_status` | Text | 0 | Launch status |
| `days_since_launch` | Number | 0 | Days from launch to 30 November 2026 |
| `distribution_achievement_percentage` | Number | 22 | Actual ÷ planned stores, percent |
| `eligible_for_90_day_evaluation` | Yes/No | 0 | Whether 90 days have passed |
| `validated_90_day_sales` | Number | 59 | 90-day sales that can be evaluated |
| `planned_launch_date` | Date | 0 | Planned launch date |
| `category_id` | Text | 0 | Category code |
| `first_90_day_sales_target` | Number | 0 | **Unreliable.** Partly calculated from actual sales |
| `days_to_60pct_of_planned_distribution` | Number | 15 | Days to reach 60% of planned stores |

## Product master

File: `product_master_conformed.csv` · Power BI table: `product_master_cleaned` · Rows: 120 · One row is: one product

| Field | Type | Blanks | Meaning |
|---|---|---:|---|
| `product_id` | Text | 0 | Product code. Unique |
| `sku_code` | Text | 0 | Stock keeping unit code |
| `product_name` | Text | 0 | Product name |
| `brand_id` | Text | 0 | Brand code |
| `brand_name` | Text | 0 | Brand name |
| `category_id` | Text | 0 | Category code |
| `category_name` | Text | 0 | Category name |
| `subcategory` | Text | 0 | Subcategory |
| `product_segment` | Text | 0 | Segment, such as Core or Premium |
| `package_size` | Number | 0 | Pack size |
| `package_unit` | Text | 0 | Pack unit |
| `pack_type` | Text | 0 | Pack type |
| `standard_cost` | Number | 0 | Standard cost per unit |
| `recommended_retail_price` | Number | 0 | Recommended retail price |
| `product_status` | Text | 0 | Active, New or Discontinued |
| `launch_date` | Date | 0 | First launch date of the product |
| `country_of_origin` | Text | 0 | Country of origin |
| `shelf_life_days` | Number | 0 | Shelf life in days |

## Store list

File: `store_reference_conformed.csv` · Power BI table: `Store` · Rows: 120 · One row is: one store

| Field | Type | Blanks | Meaning |
|---|---|---:|---|
| `store_id` | Text | 0 | Store code. Unique |
| `store_name` | Text | 0 | Store name |
| `country_id` | Text | 0 | Country code: PA, CRI, GTM, HN, SLV or NIC |
| `channel_id` | Text | 0 | Sales channel code |
| `annual_category_sales_index` | Number | 0 | Store size. The average store is 100 |

## Brand list

File: `brand_reference_conformed.csv` · Power BI table: `Brand` · Rows: 42 · One row is: one brand

| Field | Type | Blanks | Meaning |
|---|---|---:|---|
| `brand_id` | Text | 0 | Brand code |
| `brand_name` | Text | 0 | Brand name |
| `category_id` | Text | 0 | Category code |
| `brand_type` | Text | 0 | `Own brand` or `Competitor` |

## Category list

File: `category_reference_conformed.csv` · Power BI table: `Category` · Rows: 7 · One row is: one category

| Field | Type | Blanks | Meaning |
|---|---|---:|---|
| `category_id` | Text | 0 | Category code |
| `category_name` | Text | 0 | Category name |

## Channel list

File: `channel_reference_conformed.csv` · Power BI table: `Channel` · Rows: 6 · One row is: one channel

| Field | Type | Blanks | Meaning |
|---|---|---:|---|
| `channel_id` | Text | 0 | Sales channel code |
| `channel_name` | Text | 0 | Channel name |

## Market list

File: `market_reference_conformed.csv` · Power BI: merged into the `Store` table · Rows: 6 · One row is: one country

| Field | Type | Blanks | Meaning |
|---|---|---:|---|
| `country_id` | Text | 0 | Country code: PA, CRI, GTM, HN, SLV or NIC |
| `market_name` | Text | 0 | Country name |
| `currency_code` | Text | 0 | Local currency |

## Tables created inside Power BI

These tables have no file.

| Table | Content |
|---|---|
| `Market` | The six countries, with code and name. Created in DAX and used for all country filters |
| `Date` | One row per day from 2023 to 2026, with the December-to-November reporting year |
| `KPI Measures` | Holds the 95 measures. No data |
