# SQL analysis

> Simulated case with synthetic data and fictional brands. Not affiliated with or endorsed by Nestlé. [Full notice](../README.md)

Eight SQL queries answer one business question each, using the same files as the Power BI report. They ran in DuckDB 2.0.1, a small local database, on 29 December 2026. Every result below comes from the saved [result files](../sql/business_analysis/results).

To run them: `python python/run_sql_analysis.py --output sql_results`

| No. | Question | SQL techniques |
|---|---|---|
| [1](#1-which-countries-grew-and-did-profit-follow) | Which countries grew, and did profit follow? | Totals with `GROUPING SETS`, year comparison with `LAG` |
| [2](#2-does-growth-depend-on-a-few-products) | Does growth depend on a few products? | `FILTER`, window totals, `RANK` |
| [3](#3-where-are-listed-products-out-of-stock) | Where are listed products out of stock? | Window average, `HAVING` for small groups |
| [4](#4-are-own-brands-gaining-share) | Are own brands gaining share? | Conditional totals, price index |
| [5](#5-do-unhappy-shoppers-switch-more) | Do unhappy shoppers switch more? | Rates for all shoppers and for a control group |
| [6](#6-which-important-stores-have-weak-shelves) | Which important stores have weak shelves? | Quartile limit, join of audits and sales |
| [7](#7-when-do-discounts-stop-paying-back) | When do discounts stop paying back? | `CASE` bands, `ROLLUP`, sensitivity test |
| [8](#8-do-launches-reach-their-stores) | Do launches reach their stores? | Several summaries joined after grouping |

## 1. Which countries grew, and did profit follow?

**Method:** add up US dollar sales and profit by country and year, then compare each year with the one before. [Query](../sql/business_analysis/01_sales_and_profitability.sql)

| Country | Net sales | Growth | Gross profit | Profit growth | Margin | Change, points |
|---|---:|---:|---:|---:|---:|---:|
| Guatemala | $472,796 | 11.4% | $122,142 | 9.1% | 25.8% | −0.5 |
| Panama | $405,374 | 15.6% | $116,108 | 7.4% | 28.6% | −2.2 |
| El Salvador | $273,847 | 45.9% | $77,887 | 60.5% | 28.4% | +2.6 |
| Costa Rica | $259,502 | 7.4% | $80,115 | 8.4% | 30.9% | +0.3 |
| Honduras | $179,867 | 83.7% | $46,654 | 92.1% | 25.9% | +1.1 |
| Nicaragua | $77,111 | 23.1% | $16,598 | 9.2% | 21.5% | −2.7 |
| **All** | **$1,668,498** | **22.2%** | **$459,504** | **20.3%** | **27.5%** | **−0.4** |

**Interpretation:** all six countries grew. In Panama, Guatemala and Nicaragua, profit grew more slowly than sales, so their prices, discounts and product mix need review first.

## 2. Does growth depend on a few products?

**Method:** compare each product's Year 2 and Year 3 sales, rank the change, then recalculate company growth without that product. [Query](../sql/business_analysis/02_product_performance.sql)

| Rank | Product | Added sales | Share of growth | Company growth without it |
|---:|---|---:|---:|---:|
| 1 | Patuvia Adult Salmon & Rice Dry Dog Food 3kg Bag | $102,699 | 33.9% | 14.7% |
| 2 | Huellara Small Breed Chicken Kibble 7.5kg Bag | $47,653 | 15.7% | 20.0% |
| 3 | Brisuela Morning House Blend Ground 500g Bag | $27,480 | 9.1% | 21.7% |

**Interpretation:** two dog food products gave almost half of the growth. The total of 22.2% hides this risk. Supply and price of the first product should be watched closely.

## 3. Where are listed products out of stock?

**Method:** out-of-stock checks divided by checks of listed products in Year 3. Groups with fewer than 30 checks are left out. [Query](../sql/business_analysis/03_distribution_and_availability.sql)

| Country and channel | Checks | Out of stock | Rate |
|---|---:|---:|---:|
| Nicaragua, convenience | 31 | 7 | 22.6% |
| El Salvador, traditional trade | 32 | 7 | 21.9% |
| Honduras, traditional trade | 38 | 7 | 18.4% |
| Honduras, hypermarket | 55 | 9 | 16.4% |
| Honduras, convenience | 51 | 8 | 15.7% |

**Interpretation:** the overall rate is 8.4%. Honduras appears in several channels, which points to a country problem rather than one type of store.

**Limits:** the groups are small, so one or two checks change the rate. The query counts products of every status. The report page opens on active products only, so its rates are slightly different.

## 4. Are own brands gaining share?

**Method:** own-brand share of panel value in Years 2 and 3, and own price as a percentage of the competitor price. [Query](../sql/business_analysis/04_market_and_competitors.sql)

| Category | Year 3 share | Change, points | Price index (100 = same) |
|---|---:|---:|---:|
| Nutrition | 45.8% | +1.9 | 108.1 |
| Confectionery | 44.5% | +1.2 | 102.8 |
| Beverages | 42.2% | +0.9 | 109.8 |
| PetCare | 42.8% | +0.3 | 108.0 |
| Dairy | 41.5% | −0.1 | 107.4 |
| Breakfast | 45.2% | −0.1 | 108.2 |
| Culinary | 43.3% | −0.4 | 106.8 |

**Interpretation:** own brands gained share in four of seven categories while costing more. Culinary needs attention first.

**Limits:** simulated panel of supermarkets and hypermarkets. Prices are not adjusted for pack size.

## 5. Do unhappy shoppers switch more?

**Method:** switching rate by satisfaction score, first for everyone, then only for shoppers who prefer another brand. All three years. [Query](../sql/business_analysis/05_shopper_insights.sql)

| Score | Answers | Say they switch | Of those who prefer another brand, say they switch |
|---:|---:|---:|---:|
| 1 | 44 | 52.3% | 67.6% |
| 2 | 399 | 37.6% | 62.0% |
| 3 | 1,023 | 23.4% | 58.2% |
| 4 | 1,051 | 15.8% | 65.9% |
| 5 | 483 | 10.6% | 75.0% |

**Interpretation:** the first rate suggests that low satisfaction causes switching. The second shows no such pattern. Unhappy shoppers simply prefer another brand more often. Satisfaction should not be used as an early warning.

## 6. Which important stores have weak shelves?

**Method:** find stores with at least 15 audits and a shelf layout score in the lowest quarter, then rank them by three-year sales. [Query](../sql/business_analysis/06_retail_execution.sql)

| Store | Audits | Layout score | On shelf | Three-year sales |
|---|---:|---:|---:|---:|
| Guatemala Supermarket 05 | 33 | 70.6 | 97.0% | $118,009 |
| Panama Hypermarket 02 | 25 | 71.0 | 96.0% | $107,951 |
| Panama Supermarket 12 | 29 | 67.4 | 93.1% | $89,538 |
| Honduras Hypermarket 03 | 25 | 69.3 | 84.0% | $89,302 |
| Costa Rica Hypermarket 02 | 21 | 69.5 | 95.2% | $87,956 |

**Interpretation:** these five visits would cover the most sales. Honduras Hypermarket 03 also has low on-shelf availability, so it comes first.

**Limit:** the data does not prove that a better layout raises sales.

## 7. When do discounts stop paying back?

**Method:** group Year 3 promotions by discount. Net profit is extra gross profit less promotion cost. Repeat with normal sales 10% and 30% higher. [Query](../sql/business_analysis/07_promotional_effectiveness.sql)

| Discount | Promotions | Net profit | Lost money | Net profit if normal sales are 30% higher |
|---|---:|---:|---:|---:|
| Under 10% | 192 | $8,504 | 6.3% | $3,794 |
| 10% to under 15% | 267 | $16,792 | 15.0% | $6,324 |
| 15% to under 20% | 178 | $5,952 | 37.1% | −$269 |
| 20% or more | 138 | −$4,883 | 80.4% | −$9,290 |
| **All** | **775** | **$26,366** | **29.5%** | **$559** |

**Interpretation:** discounts of 10% to 15% earned the most. At 20% or more, four in five promotions lost money, and this holds in every version tested.

**Limit:** all profits are estimates, because normal sales are modelled.

## 8. Do launches reach their stores?

**Method:** stores reached by day 90 divided by planned stores, for all years. Then split Year 3 sales of products launched that year into new products and existing products entering another country. [Query](../sql/business_analysis/08_product_launches.sql)

| Country | Launches | Planned stores | Reached | Reach |
|---|---:|---:|---:|---:|
| Honduras | 33 | 398 | 295 | 74.1% |
| Nicaragua | 35 | 344 | 271 | 78.8% |
| El Salvador | 33 | 379 | 319 | 84.2% |
| Panama | 35 | 521 | 465 | 89.3% |
| Guatemala | 29 | 532 | 482 | 90.6% |
| Costa Rica | 23 | 339 | 326 | 96.2% |
| **All** | **188** | **2,513** | **2,158** | **85.9%** |

Year 3 launches sold $276,625, or 91% of the $303,306 sales increase: $98,322 from new products and $178,303 from existing products entering another country.

**Interpretation:** growth comes mainly from taking existing products to more countries. That makes store commitments in Honduras and Nicaragua more important.

**Limit:** launch periods have extra sales rows on purpose, so the 91% is overstated.

## Supporting list: products to extend

A ninth query lists the 21 product and country pairs behind the wider-distribution action. [Query](../sql/business_analysis/09_distribution_candidates.sql) · [Full list](../sql/business_analysis/results/09_distribution_candidates.csv)

- **Rules:** not discontinued, launched before September 2026, sold in at least four stores, at least $3,000 of Year 3 sales, margin above 25%, and at least 10 points below the country benchmark.
- **Country benchmark:** the store reach that the best quarter of products achieve in that country, June to November 2026.
- **Scenario:** new stores sell half as much as current ones. This adds $9,691 of gross profit a year, before listing costs.
