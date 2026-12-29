# Analytical methodology

> **Simulated FMCG business case.** All data is synthetic. Not an official Nestlé project; not affiliated with or endorsed by Nestlé.

## Workflow

| Step | Work done | Output |
|---|---|---|
| 1. Understand the data | Review eight synthetic datasets and their business meaning | Table and field review |
| 2. Clean and check in SQL | Set formats, check ranges, dates, sums and duplicates in BigQuery | First cleaned tables |
| 3. Audit | Test whether codes mean the same product and store across tables | Decision to rebuild |
| 4. Rebuild | Create 13 files from shared lists in Python and run 90 checks | Current data |
| 5. Model | Build the Power BI model, 40 relationships and 95 measures | Finished model |
| 6. Test | Recalculate results in Python, without DAX | [Validation results](#validation) |
| 7. Analyse | Study seven commercial areas | [Findings](findings-and-recommendations.md) |
| 8. Report | Build nine main report pages and written recommendations | Power BI report |

## Periods

| Name | Dates |
|---|---|
| Year 1 | December 2023 to November 2024 |
| Year 2 | December 2024 to November 2025 |
| Year 3 | December 2025 to November 2026 |

Growth compares only dates that have data in both years. Year 1 has no growth rate.

## Methods by area

| Area | Method | Main caution |
|---|---|---|
| Sales and profit | Compare years; separate new, continuing and lost product and country pairs; separate the effect of promoted sales from other margin change | Launches are over-represented |
| Distribution | Count listed and out-of-stock products among checked, eligible products | Some groups have few checks |
| Market | Own-brand sales divided by total panel sales; price index against competitors | Supermarkets and hypermarkets only; estimated values |
| Shoppers | Compare answers by satisfaction, income, reason and category | Stated answers, not purchases |
| Retail execution | Compare audit scores and on-shelf rates by country and store | No pass mark; links are not causes |
| Promotions | Compare promotional units with modelled baseline units; subtract campaign cost | No real comparison group |
| Launches | Compare stores reached with plan at day 90; read 30- and 90-day sales | 151 of 210 launches have a 90-day result |

## Evidence rules

- **Confirmed:** measured directly in the data.
- **Partially confirmed:** relies on an estimate, a small sample, or analysis that no report page shows.
- Links are described as patterns, not causes.
- Money values linked to actions are scenarios, not forecasts. They overlap and must not be added together.

## Validation

| Test | How it was done | Result |
|---|---|---|
| Data files | 90 checks in Python | 90 passed |
| Loading | Rows, blanks and totals of 163 columns compared with the files | 0 differences |
| Filters | Totals by filter value compared with the files | 5,736 comparisons, 0 differences |
| Measures | Recalculated in Python, without DAX | 17,860 comparisons, 0 differences |
| Report queries | 97 cards and charts in up to six filter situations | 493 queries, 0 errors |
| Final review | Data, measures, rules, visuals, speed and deployment | 140 tests: 127 passed, 5 failed, 6 raised an issue, 2 not done |

The five failures concern report behaviour and online refresh, not calculations.

**Control totals**

| Measure | All years | Year 3 |
|---|---:|---:|
| Net sales | $4,183,418.33 | $1,668,497.50 |
| Gross profit | $1,171,553.59 | $459,503.71 |
| Units sold | 1,433,034 | 568,639 |
| Gross margin | 28.0% | 27.5% |
