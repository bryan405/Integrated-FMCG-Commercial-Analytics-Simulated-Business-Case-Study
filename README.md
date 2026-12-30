# Integrated FMCG Commercial Analytics: Simulated Business Case Study

SQL, Python and Power BI analysis of sales, distribution, competitors, shoppers, stores, promotions and launches in six Central American markets.

> **Simulated business case. All data is synthetic and all brands are fictional.** This is an independent portfolio project inspired by a Nestlé-style consumer goods business. It is not an official Nestlé project, and it is not affiliated with or endorsed by Nestlé. No figure describes a real company or market.

![Overview page of the Power BI report](images/01-overview.png)

**Start here:** [Executive summary](docs/executive-summary.md) · [SQL analysis](docs/sql-analysis.md) · [Validation report](docs/validation-report.md)

## 1. Project Overview

A fast-moving consumer goods (FMCG) company sells 120 products through 120 stores in Panama, Costa Rica, Guatemala, Honduras, El Salvador and Nicaragua. This project brings seven areas of its commercial data together and answers one question: **is growth healthy, and what should managers do next?**

| Year 3 (December 2025 to November 2026) | Result | Change from Year 2 |
|---|---:|---:|
| Net sales | $1,668,498 | +22.2% |
| Gross profit | $459,504 | +20.3% |
| Gross margin | 27.5% | −0.4 points |
| Own-brand market share | 43.4% | +0.5 points |

**Answer:** sales grew strongly, but growth depends on launches and on one product, while profit margin is slowly falling.

## 2. Business Problem

Sales, distribution, promotion and store data often sit with different teams. When results change, managers cannot tell whether the cause is demand, empty shelves, price, competitors or promotions. Full brief: [business problem](docs/business-problem.md).

## 3. Business Objectives

- Find what drives sales and profit.
- Find where products are missing or out of stock.
- Compare own brands with competitors.
- Check which promotions and launches work.
- Turn the results into clear actions.

## 4. Analytical Approach

1. **Clean and check** the first data version with BigQuery SQL.
2. **Audit** it. Product codes did not mean the same product in different tables.
3. **Rebuild** the synthetic data in Python with shared codes.
4. **Analyse** it with eight SQL business questions and a Power BI model.
5. **Test** the results outside Power BI, then write findings and actions.

## 5. Data and Methodology

The report uses 13 synthetic files with about 48,700 rows, covering December 2023 to November 2026. Money is in US dollars, at illustrative exchange rates. A reporting year runs from December to November.

- **Data checks:** 94 of 94 passed.
- **Power BI measures:** 95. The 94 with calculated values were recalculated in Python under 190 filter combinations, with no differences.

The cleaning SQL prepared the first version only. The report reads the rebuilt files. More: [data dictionary](docs/data-dictionary.md), [data quality and validation](docs/data-quality-and-validation.md), [methodology](docs/methodology-and-limitations.md).

## 6. Key Findings

| Finding | Evidence |
|---|---|
| **Growth depends on launches** | Products launched in a country during Year 3 gave 91% of the sales increase. Most were existing products entering another country |
| **One product carries a third of growth** | A 3 kg dog food bag added $102,699. Without it, growth is 14.7% |
| **Margin is falling** | From 28.7% to 27.5% over three years |
| **Two countries have more empty shelves** | 14.0% of listed products were out of stock in Honduras and Nicaragua, against 6.5% elsewhere |
| **Deep discounts lose money** | Promotions at 20% or more lost an estimated $4,883 in Year 3 |
| **Launches miss their store plans** | 76% of planned stores in Honduras and Nicaragua, against 90% elsewhere |

Some of these patterns were built into the data on purpose. They show that the analysis can find a problem, not how real markets behave. [All findings and their limits](docs/analytical-findings.md)

## 7. Business Recommendations

1. Require approval for discounts of 20% or more.
2. Secure stock in Honduras and Nicaragua before November.
3. Confirm store commitments before launching there.
4. Extend 21 proven product and country pairs to more stores.

Each action has an expected result, a suggested owner and a measure of success: [business recommendations](docs/business-recommendations.md).

## 8. Power BI Dashboard

Nine pages each answer one management question. Users can filter by year, country, channel, category, brand and product, and open details for one product or store.

| Distribution | Promotions |
|---|---|
| ![Distribution page](images/03-distribution.png) | ![Promotions page](images/07-promotions.png) |

All pages: [images](images). The report runs in Power BI Desktop and is **not published online**. Steps to open it: [Power BI guide](powerbi/README.md).

## 9. Tools and Technologies

| Tool | Use |
|---|---|
| SQL (BigQuery syntax, DuckDB) | Cleaning the first version; answering business questions |
| Python (pandas, NumPy) | Creating the data and checking results |
| Power BI (DAX, Power Query) | Data model, measures and report |
| Git and GitHub | Version control and documentation |

To repeat the analysis:

```text
pip install -r python/requirements.txt
python python/generate_data.py --output data_generated
python python/validate_data.py --data data_generated
python python/run_sql_analysis.py --output sql_results
```

## 10. Project Limitations

- Results describe a simulated case only.
- Promotion profit depends on modelled normal sales. If those are 30% higher, Year 3 profit falls from $26,366 to $559.
- Market data is a simulated panel. It shows shares and trends, not market size.
- The BigQuery scripts were tested locally, not in BigQuery.
- Stored launch sales targets are unreliable, so they are not reported.

Full list: [methodology and limitations](docs/methodology-and-limitations.md)

## 11. My Role and Learning

I acted as Commercial Data Analyst: I set the requirements, chose between options, and reviewed and approved each stage. **An AI assistant (Claude) wrote most of the code and drafted most of the text under my direction, and ran the tests.**

- **What I investigated:** whether growth in six markets was profitable and could last.
- **Main problem:** the cleaned tables looked ready, but none of the 10,000 sales rows matched the product list.
- **Main decision:** rebuild the data instead of joining codes that only looked alike.
- **What I learned:** a tidy table can still be wrong, a total can hide one product, and an estimate needs its limits beside it.
- **With real data, I would** test promotions against comparison stores, set launch targets before launch, and check results with sales teams.

## 12. Repository Structure

```text
data/      13 synthetic CSV files and check results
docs/      Business, technical and validation documents
images/    Pictures of the nine report pages
powerbi/   Power BI project and test results
python/    Data generator, checks and SQL runner
sql/       Data cleaning (first version) and business analysis
```

What changed and why: [change log](docs/change-log.md)

**Author:** Emeka Victor · [bryan405](https://github.com/bryan405) · Code licence: [MIT](LICENSE)
