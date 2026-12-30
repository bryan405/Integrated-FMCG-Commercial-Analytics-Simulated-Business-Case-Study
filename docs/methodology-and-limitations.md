# Methodology and limitations

> Simulated case with synthetic data and fictional brands. Not affiliated with or endorsed by Nestlé. [Full notice](../README.md)

## How the project was built

The project was built in stages from 27 to 29 December 2026. The author approved each stage. An AI assistant (Claude) wrote most of the code and drafted most of the text.

| Step | Work done | Output |
|---|---|---|
| 1. Clean | Set formats and check ranges, dates, sums and duplicates in BigQuery SQL | First data version |
| 2. Audit | Test whether codes mean the same product and store in every table | Decision to rebuild |
| 3. Rebuild | Create the data in Python from shared lists | 13 files |
| 4. Model | Connect the tables and write the measures in Power BI | 15 tables, 40 relationships, 95 measures |
| 5. Analyse | Study seven commercial areas in Python, Power BI and SQL | [Findings](analytical-findings.md) |
| 6. Test | Recalculate the results outside Power BI | [Validation](data-quality-and-validation.md) |
| 7. Review and correct | Audit the published version, then correct names, claims, code and pages | [Change log](change-log.md) |

## Periods and currency

| Name | Dates |
|---|---|
| Year 1 | December 2023 to November 2024 |
| Year 2 | December 2024 to November 2025 |
| Year 3 | December 2025 to November 2026 |

Growth compares only dates that have data in both years, so Year 1 has no growth rate. Money is in US dollars at fixed, illustrative rates.

## Methods and cautions

| Area | Method | Main caution |
|---|---|---|
| Sales and profit | Compare years; separate new and continuing products | Launches are over-represented |
| Distribution | Count listed and out-of-stock products among checks of eligible products | Some groups have few checks |
| Market | Own-brand share of panel value; price index against competitors | Simulated panel; no pack-size adjustment |
| Shoppers | Compare answers by satisfaction, income and category | Stated answers, not purchases |
| Store execution | Compare audit scores by country and store | No pass mark; links are not causes |
| Promotions | Compare promoted units with modelled normal units; subtract campaign cost | No comparison group |
| Launches | Compare stores reached with the plan at day 90 | 151 of 210 launches have full 90-day sales; 188 have a store result |

## Patterns built into the data

The generator sets these patterns on purpose. All are visible in [`settings.py`](../python/fmcg_data/settings.py) and the related files.

- Honduras and Nicaragua have lower listing rates and more stock-outs.
- Stock-outs rise in November and December, and reduce sales.
- Convenience stores and traditional trade have more stock-outs and fewer listings.
- Countries with low listing rates also get lower shelf layout scores.
- Shoppers react less to discounts on Premium and Specialty products, so deep discounts lose money.
- Demand has set yearly trends by country and category, and prices rise 3% a year.
- Own brands have slightly higher starting prices than competitors.
- Low-income shoppers are more sensitive to price.
- Only shoppers who prefer another brand can switch.
- Launch periods and promotions get extra sales rows. Promoted sales are 37% of sales value.

## Two scales that must not be compared

Net sales come from a synthetic sample of 10,000 sales rows. Market figures come from a separate synthetic panel with an arbitrary scale. Use the panel for share, price and trend only. The two do not add up to each other.

## Outstanding limitations

**Data**

- Everything is synthetic. The results cannot support real business decisions.
- Brand names were invented and searched online on 29 December 2026. This was not a legal trademark check.
- Product names are plausible, not verified with manufacturers. Some pet food prices per kilogram are high.
- Stored launch sales targets were partly calculated from actual sales, so target achievement is not reported.
- Not in the data: budgets, supplier records, listing costs, customer purchases, returns and a pass mark for shelf layout.

**SQL**

- The cleaning scripts prepared the first data version. They have not been run in BigQuery in their corrected form.
- The step that created the first product table was not saved.
- The original eight files are not in this repository, so the cleaning scripts cannot be run from it.

**Report**

- It is not published online. Data loads from a local folder, so online refresh is not possible.
- There is no row-level security, and no decision on who may see each country.
- The two detail pages show whole-company figures until a product or store is chosen. Right-click one and choose Drill through.
- A product with no Year 3 sales shows growth of −100%. This is correct, but easy to misread.
- The period line on Launches does not count 37 launches made before sales data starts.
- A rate can rest on very few checks. Look at the number of checks before acting.
- The Actions page shows six of the nine recommended actions.
- There is no phone layout.
