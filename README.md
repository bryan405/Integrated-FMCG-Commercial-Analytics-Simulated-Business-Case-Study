# Integrated FMCG Commercial Analytics: Simulated Business Case Study

SQL, Python and Power BI analysis of sales, distribution, competitors, shoppers, stores, promotions and launches in six simulated Central American markets.

> **Simulated FMCG business case.** All data is synthetic. This is not an official Nestlé project, and it is not affiliated with or endorsed by Nestlé. No figure describes a real company, brand, store or market.

![Overview page of the Power BI report](images/01-overview.png)

**Quick links:** [Key findings](#16-key-findings--business-insights) · [Dashboard](#15-power-bi-dashboard--report-pages) · [SQL](#9-data-preparation--transformation) · [Data model](#11-data-modelling--relationships) · [DAX](#12-kpi-framework--dax-measures) · [Testing](#19-data-validation--quality-assurance)

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Business Problem & Context](#2-business-problem--context)
3. [Business Objectives](#3-business-objectives)
4. [Business Questions](#4-business-questions)
5. [Project Scope](#5-project-scope)
6. [Dataset Overview](#6-dataset-overview)
7. [Technology Stack](#7-technology-stack)
8. [Project Architecture & Workflow](#8-project-architecture--workflow)
9. [Data Preparation & Transformation](#9-data-preparation--transformation)
10. [Data Quality Assessment](#10-data-quality-assessment)
11. [Data Modelling & Relationships](#11-data-modelling--relationships)
12. [KPI Framework & DAX Measures](#12-kpi-framework--dax-measures)
13. [Exploratory Data Analysis](#13-exploratory-data-analysis)
14. [Commercial Performance Analysis](#14-commercial-performance-analysis)
    - [Sales & Profitability Analysis](#sales--profitability-analysis)
    - [Distribution & Product Availability](#distribution--product-availability)
    - [Market & Competitor Intelligence](#market--competitor-intelligence)
    - [Shopper Insights](#shopper-insights)
    - [Retail Execution Analysis](#retail-execution-analysis)
    - [Promotional Effectiveness](#promotional-effectiveness)
    - [Product Launch Performance](#product-launch-performance)
15. [Power BI Dashboard & Report Pages](#15-power-bi-dashboard--report-pages)
16. [Key Findings & Business Insights](#16-key-findings--business-insights)
17. [Business Recommendations](#17-business-recommendations)
18. [Management Action Plan](#18-management-action-plan)
19. [Data Validation & Quality Assurance](#19-data-validation--quality-assurance)
20. [Project Limitations & Assumptions](#20-project-limitations--assumptions)
21. [Project Structure](#21-project-structure)
22. [How to Access & Reproduce the Project](#22-how-to-access--reproduce-the-project)
23. [Skills Demonstrated](#23-skills-demonstrated)
24. [Future Improvements](#24-future-improvements)
25. [Author](#25-author)
26. [Disclaimer](#26-disclaimer)

## 1. Project Overview

This project turns seven areas of commercial data and a product list into one Power BI report for commercial managers.

| Year 3 result (December 2025 to November 2026) | Value | Change from the year before |
|---|---:|---:|
| Net sales | $1,668,498 | +22.2% |
| Gross profit | $459,504 | +20.3% |
| Gross margin | 27.5% | −0.4 points |
| Own-brand market share | 43.4% | +0.5 points |
| Listed products out of stock | 8.4% | +1.5 points |

**Main message:** sales grew 22.2%, but new launches brought almost all of the growth, and profit grew more slowly.

**Main technical lesson:** clean tables are not enough. The SQL-cleaned data looked ready, but an audit showed that its product codes did not identify the same products across tables. The synthetic data was rebuilt before the final report was made.

**Status:** a completed portfolio case study. The calculations passed their tests. The report has known display issues and is not published to the Power BI service.

## 2. Business Problem & Context

Shopper expectations, price sensitivity, competitors and retailer requirements shape the FMCG market in Central America. Results depend on more than sales targets. Products must also be available, visible, fairly priced and well promoted.

**The challenge:** commercial information sits in separate functions. When sales fall, managers cannot tell whether the cause is demand, distribution, empty shelves, price, competitors or promotions. A product can be listed in a store and still not be on the shelf.

The project builds one view that shows what is happening, helps explain why, and guides action.

**Expected value:** clearer profit drivers, better product availability, stronger shelf execution, better use of promotion money, and earlier warning of weak launches.

Full brief: [business requirements](docs/business-requirements.md)

## 3. Business Objectives

| Area | Objective |
|---|---|
| Sales and profitability | Find what drives revenue, volume and gross profit |
| Distribution effectiveness | Check that products reach eligible outlets and stay available |
| Competitive positioning | Find where competitors gain ground |
| Shopper understanding | Understand preferences, purchase drivers and price sensitivity |
| Retail execution | Check visibility, availability and planogram (shelf layout) compliance |
| Promotional effectiveness | Find campaigns that earn more than they cost |
| Product launches | Check whether new products reach stores and sell |

## 4. Business Questions

| Area | Main questions for commercial leaders |
|---|---|
| Sales | Which markets and categories contribute most? Is change driven by volume, price or discounts? |
| Distribution | Where are the largest gaps and the highest out-of-stock rates? |
| Competition | Who is gaining share, and how do our prices compare? |
| Shoppers | What goes with brand switching? Who is most price-sensitive? |
| Retail execution | Which countries and stores have weak shelves? |
| Promotions | Which promotions pay back? Do deep discounts justify their cost? |
| Launches | Which launches reach their planned stores? Where is early action needed? |

All 21 questions, and how far each area could be answered: [business requirements](docs/business-requirements.md#objectives-and-management-questions)

## 5. Project Scope

| Included | Details |
|---|---|
| Markets | Panama, Costa Rica, Guatemala, Honduras, El Salvador and Nicaragua, all simulated |
| Period | December 2023 to November 2026 |
| Data | Eight primary datasets and a supporting store list |
| Products | 120 own products in seven categories |
| Stores | 120 stores in six channels |
| Reporting years | December to November: Year 1, Year 2 and Year 3 |

**Not included:** real company data, budgets, supplier records, customer purchases, and forecasts.

## 6. Dataset Overview

“Expected” is the number in the business brief. “Actual” is the number loaded in the finished Power BI model.

| Dataset | Business purpose | Key analytical fields | Expected records | Actual records | Status |
|---|---|---|---:|---:|---|
| Sales transactions | Revenue, volume and profit | Net sales, units, discount, cost, gross profit | 10,000 | 10,000 | Matches |
| Distribution performance | Reach and availability | Eligible, listed, available, out-of-stock days | 10,000 | 10,000 | Matches |
| Market & competitor intelligence | Share and price position | Estimated sales, share, price, outlet reach | 3,000 | 18,144 | Expanded to cover all six markets and seven categories |
| Shopper insights | Preference and switching | Satisfaction, price sensitivity, switching | 3,000 | 3,000 | Matches |
| Shelf audit & retail execution | Shelf quality | Facings, planogram score, price tag, on shelf | 5,000 | 5,000 | Matches |
| Promotional performance | Return on promotions | Baseline and promotional units, cost, ROI | 2,000 | 2,000 | Matches |
| Product master | Product, brand and category list | SKU, brand, category, cost, status | Not stated | 120 | Loaded |
| Product launch performance | Launch reach and early sales | Planned and actual stores, 30- and 90-day sales | Not stated | 210 | Loaded |
| *Store reference (supporting)* | Outlet, country and channel | Store, country, channel, size | Not stated | 120 | Loaded; not one of the eight |

Four small lists of markets, channels, categories and brands complete the 13 files. All fields: [data dictionary](docs/data-dictionary.md)

## 7. Technology Stack

| Tool | Use in this project |
|---|---|
| Google BigQuery and SQL | Cleaning and checking the first data version |
| Python (pandas, NumPy) | Creating the rebuilt data, 90 data checks, and recalculating results outside Power BI |
| Power Query | Loading files and setting field types |
| Power BI and DAX | Data model, 95 measures and the report |
| PBIP, TMDL and PBIR | Text-based Power BI files that suit version control |
| Git and GitHub | Version control and documentation |

## 8. Project Architecture & Workflow

```mermaid
flowchart TD
  A["Version 1<br/>Eight original synthetic datasets"] --> B["BigQuery SQL<br/>clean and check"]
  B --> C["First Power BI model"]
  C --> D["Audit<br/>codes do not mean the same product"]
  D --> E["Version 2<br/>Python rebuilds data from shared lists"]
  E --> F["13 CSV files<br/>90 checks passed"]
  F --> G["Power BI model<br/>15 tables, 40 relationships, 95 measures"]
  G --> H["Report, findings<br/>and recommendations"]
```

The report does **not** read the SQL output. The SQL is part of the project because it cleaned the first version and led to the audit that improved it.

Steps, methods and evidence rules: [analytical methodology](docs/analytical-methodology.md)

## 9. Data Preparation & Transformation

### Step 1: clean and check in BigQuery

The SQL follows the same path for each dataset: **raw table → staging table → checks → cleaned table or view**.

- **Set formats:** trim codes, use capitals, and convert dates and numbers safely.
- **Handle bad rows:** find missing key fields, impossible dates and values outside their range, then remove or flag them.
- **Recalculate:** compare stored sales, profit and incremental units with calculated values.
- **Find duplicates:** by record ID, and by store, product and month for distribution.
- **Add flags:** promotion quality, product match, and launches ready for a 90-day review.

These examples come from the project script. They are shortened, and the Google Cloud project name is replaced.

**Do the financial figures add up?** A wrong sales or profit figure would affect every later result.

```sql
SELECT
    transaction_id,
    gross_sales - (units_sold * unit_price)            AS gross_sales_difference,
    net_sales - (gross_sales - discount_amount)        AS net_sales_difference,
    gross_profit - (net_sales - cost_of_goods_sold)    AS gross_profit_difference
FROM `your-project.Retail.sales_transactions_stag`
WHERE ABS(gross_sales - (units_sold * unit_price)) > 0.02
   OR ABS(net_sales - (gross_sales - discount_amount)) > 0.02
   OR ABS(gross_profit - (net_sales - cost_of_goods_sold)) > 0.02;
```

**Is distribution counted once per store, product and month?** Repeated rows would distort availability rates.

```sql
SELECT reporting_month, store_id, product_id, COUNT(*) AS record_count
FROM `your-project.Retail.distribution_staging_table`
GROUP BY reporting_month, store_id, product_id
HAVING COUNT(*) > 1;
```

**Which sales have no matching product?** This check pointed to the main problem in the data.

```sql
SELECT s.product_id, COUNT(*) AS affected_sales_records
FROM `your-project.Retail.sales_transactions_stag` s
LEFT JOIN `your-project.Retail.product_master_cleaned` p
       ON s.product_id = p.product_id
WHERE p.product_id IS NULL
GROUP BY s.product_id;
```

All files, in order: [SQL guide](sql/README.md)

### Step 2: audit

None of the 10,000 sales rows matched the product list. Shelf audit codes did match, but only 69 of 3,249 rows had the same brand. Joining by number would have produced a convincing but wrong report.

### Step 3: rebuild in Python

A Python script created 13 new synthetic files from shared lists of products, stores, markets, channels, categories and brands. The random seed is fixed, so running it again gives identical files.

### Step 4: load into Power BI

One Power Query function loads every file with the same type rules. Business rules stay in DAX measures.

## 10. Data Quality Assessment

| Test | Version 1: SQL-cleaned | Version 2: rebuilt |
|---|---|---|
| Sales rows matching a product | 0 of 10,000 | 10,000 of 10,000 |
| Distribution rows matching a product | 0 of 10,000 | 10,000 of 10,000 |
| Promotion rows matching a product | 979 of 2,000 | 2,000 of 2,000 |
| Launch rows matching a product | 0 of 210 | 210 of 210 |
| Own-product shelf audits with the same brand | 69 of 3,249 | 3,228 of 3,228 |
| 90 checks on keys, codes, dates, sums and blanks | Not run on this version | 90 of 90 passed |

Version 1 matches were tested outside BigQuery, on the original files. BigQuery query results were not saved, so none are quoted.

The original script had errors, so this repository holds a corrected copy. It was tested in a local database, where it gave the same row counts as the first Power BI model. It has not yet been run in BigQuery, or on version 2.

Details: [data quality assessment](docs/data-quality-assessment.md)

## 11. Data Modelling & Relationships

The model is a star schema with small extensions: shared lists filter the activity tables, and activity tables never join each other. This prevents double counting.

| Item | Result |
|---|---|
| Tables | 15: seven activity tables, seven lists and one measures table |
| Relationships | 40: 36 active and four inactive |
| Direction | All one-to-many, filtering one way |
| Date table | Daily, 2023 to 2026, with a December-to-November reporting year |
| Currency | US dollars, at illustrative rates |

```mermaid
flowchart LR
  L1["Date · Market"] --> ALL["All seven<br/>activity tables"]
  L2["Product"] --> P["Sales · Distribution · Shelf audits<br/>Promotions · Launches"]
  L3["Store"] --> S["Sales · Distribution · Shelf audits<br/>Promotions · Shoppers"]
  L4["Channel"] --> C["All except Launches"]
  L5["Brand · Category"] --> L2
  L5 --> M["Competitors · Shoppers"]
```

Some model tables, such as `distribution_cleaned`, keep their names from the BigQuery version but contain the rebuilt data.

All 40 relationships: [data modelling](docs/data-modelling.md)

## 12. KPI Framework & DAX Measures

| KPI | Business definition | Calculation approach | Dataset | Business purpose |
|---|---|---|---|---|
| Net sales | Gross sales less discounts | Sum of net sales in US dollars | Sales | Track revenue |
| Gross profit margin | Gross profit ÷ net sales | `[Gross Profit]` ÷ `[Net Sales]` | Sales | Show how much of each dollar is kept |
| Sales growth | Change versus the comparable prior period | Only dates with data in both years | Sales | Show direction |
| Out-of-stock rate | Out-of-stock ÷ eligible observations | Counts of checks; a listed-only version is also shown | Distribution | Find lost availability |
| Market share | Brand sales ÷ relevant market sales | Own-brand ÷ total panel sales | Competitors | Compare with competitors |
| Brand satisfaction | Average satisfaction score | Average, 1 to 5 | Shoppers | Give early warning of switching |
| Planogram score | Average layout score | Average, 0 to 100; no pass mark exists | Shelf audits | Judge shelf quality |
| Promotional ROI | Incremental profit after cost ÷ cost | Uses a modelled baseline | Promotions | Judge whether promotions pay back |
| Distribution achievement | Actual ÷ planned distribution | Stores reached by day 90 ÷ plan | Launches | Judge launch execution |

**Not reported:** launch target achievement, because the stored targets were partly calculated from actual sales.

Examples from the model:

```dax
Gross Profit Margin % =
DIVIDE ( [Gross Profit], [Net Sales] )

Out-of-Stock Rate % =
DIVIDE ( [Out-of-Stock Observations], [Eligible Observations] )

Promotional ROI % =
DIVIDE ( [Incremental Gross Profit] - [Promotional Cost], [Promotional Cost] )
```

All 17 KPIs in the brief: [KPI dictionary](docs/kpi-dictionary.md) · All 95 measures: [DAX documentation](docs/dax-documentation.md)

## 13. Exploratory Data Analysis

Early analysis showed where to look more closely.

| What was explored | What it showed | What it led to |
|---|---|---|
| Product and store codes | Similar codes, different items | The data rebuild |
| Sales by year | $1.15M, $1.37M and $1.67M | Study of what drives growth |
| New and continuing products | Continuing products grew only 2.9% in Year 3 | [Finding 1](docs/findings-and-recommendations.md#1-growth-depends-on-new-launches) |
| Volume and price | Units rose 23.2% and average price fell 0.8% in Year 3 | Growth comes from volume and product mix, not price |
| Discount size and profit | Losses become common above about 20% discount | [Finding 5](docs/findings-and-recommendations.md#5-deep-discounts-lose-money) |
| Satisfaction and switching | Low scores go with more switching | [Finding 9](docs/findings-and-recommendations.md#9-unhappy-shoppers-say-they-switch) |

## 14. Commercial Performance Analysis

Results are for Year 3 unless stated.

### Sales & Profitability Analysis

- **Largest markets:** Guatemala (28.3% of sales) and Panama (24.3%).
- **Largest categories:** PetCare ($493,504, up 33.7%) and Beverages ($366,134, up 33.9%).
- **Slowest category:** Dairy, up 3.5%.
- **Margin:** 27.5%, down from 28.7% in Year 1. Nicaragua is lowest at 21.5%.

![Sales and profit page](images/02-sales-and-profit.png)

### Distribution & Product Availability

- **Listing:** 71.3% of checked, active products were listed.
- **Stock-outs:** 14.0% of listed products in Honduras and Nicaragua, against 6.5% elsewhere.
- **Weakest cells:** convenience stores in Nicaragua and traditional trade in El Salvador, both 24.1%.

Some groups have few checks, so read single cells with care.

![Distribution page](images/03-distribution.png)

### Market & Competitor Intelligence

- **Share:** own brands hold 43.4%, up 0.5 points.
- **Gains and losses:** Nutrition gained 1.9 points; Culinary lost 0.4.
- **Price:** own brands cost 2.8% to 9.8% more than competitors, depending on the category.

The panel is simulated and covers supermarkets and hypermarkets only.

![Market page](images/04-market.png)

### Shopper Insights

- **Switching:** 21.9% of shoppers say they switch. The rate is 43.0% at satisfaction score 2 and 13.8% at score 4.
- **Price sensitivity:** 3.96 of 5 in the low-income group, against 2.25 in the high-income group.
- **Promotions:** 53.1% say promotions influence them.

These are survey answers, not purchases.

![Shoppers page](images/05-shoppers.png)

### Retail Execution Analysis

- **Planogram score:** 76.3 overall. Honduras is lowest at 70.5.
- **On-shelf availability:** 90.8% overall and 86.4% in Honduras.

No pass mark was supplied, so scores are compared, not judged as pass or fail.

![Store execution page](images/06-store-execution.png)

### Promotional Effectiveness

> **Estimated results.** Normal sales are modelled, with no comparison group.

- **All years:** promotions earned an estimated $65,216 after cost, an ROI of 176.1%.
- **Deep discounts:** in Year 3, 138 promotions at 20% or more lost an estimated $4,883.
- **Specialty products:** ROI of −47.9% over all years.
- **Sensitivity:** if normal sales are 30% higher than modelled, total ROI falls to 6%.

![Promotions page](images/07-promotions.png)

### Product Launch Performance

Results for all years:

- **Reach:** launches reached 85.9% of planned stores by day 90.
- **Weakest countries:** Honduras (74%) and Nicaragua (79%).
- **Early sales:** $609,785 in the first 90 days, from the 151 launches with a full result.

![Launches page](images/08-launches.png)

## 15. Power BI Dashboard & Report Pages

| Page | Question answered |
|---|---|
| Overview | How is the business performing across the six countries? |
| Sales and profit | What drives sales and profit? |
| Distribution | Where are products missing or out of stock? |
| Market | Where are we winning or losing against competitors? |
| Shoppers | What do shoppers prefer, and why do they switch? |
| Store execution | Are products visible, priced and on the shelf? |
| Promotions | Which promotions earn more than they cost? |
| Launches | Are new products reaching stores and selling? |
| Actions | What should management do next? |

There are also two drill-through pages, for one product and one store, and two tooltip pages.

**Filters and interactions:** year, country, channel, category, brand and product filters where they apply; choices carried between pages; click-to-filter; drill-through; tooltips; and a line showing the period in use.

![Actions page](images/09-actions.png)

The pictures show the saved report with its starting filters. The Actions page shows six of the nine recommended actions.

## 16. Key Findings & Business Insights

| No. | Finding | Main evidence | Commercial implication | Status |
|---|---|---|---|---|
| 1 | Growth depends on new launches | Launches added 91% of the Year 3 increase | A weak launch year would remove most growth | Partially confirmed |
| 2 | Profit grows more slowly than sales | Margin fell from 28.7% to 27.5% in two years | Each extra dollar of sales earns less | Confirmed |
| 3 | Launches fall short in Honduras and Nicaragua | 76.3% of planned stores, against 89.9% elsewhere | Confirm stores before launch | Confirmed |
| 4 | Stock-outs concentrate in the same two countries | 14.0% against 6.5% elsewhere | Secure stock before the year-end peak | Confirmed |
| 5 | Deep discounts lose money | Estimated loss of $4,883 at 20% or more | Control deep discounts | Partially confirmed |
| 6 | Good products can reach more stores | 21 product and country pairs reach 65.3% of stores, against 82.8% | Extend proven products | Partially confirmed |
| 7 | Store execution is weakest in Honduras | Planogram score of 70.5, against 76.3 | Start field visits there | Confirmed |
| 8 | Own brands gain share, but Dairy and Culinary lag | +0.5 points overall; Culinary −0.4 | Watch before spending | Partially confirmed |
| 9 | Unhappy shoppers say they switch | 39% against 14% of satisfied shoppers | Ask why scores are low | Partially confirmed |

“Partially confirmed” means that the finding relies on an estimate, a small sample, or analysis that no report page shows. Findings show patterns. They do not prove causes.

KPI, segment, interpretation and limitation for each: [findings and recommendations](docs/findings-and-recommendations.md)

## 17. Business Recommendations

| Priority | Recommendation | Finding |
|---|---|---|
| High | Require approval for discounts of 20% or more | 2, 5 |
| High | Secure stock in Honduras and Nicaragua before November | 4 |
| High | Confirm store commitments before launching in those countries | 1, 3 |
| Medium | Extend distribution of 21 stronger candidates | 6 |
| Medium | Improve store execution in Honduras and five key stores | 7 |
| Medium | Review the promotion plan in Nicaragua | 2, 5 |
| Medium | Test promotions with a comparison group and set launch targets in advance | 1, 3, 5 |
| Low | Review Dairy and Culinary plans | 8 |
| Low | Ask shoppers why they are unhappy | 9 |

## 18. Management Action Plan

The three high-priority actions are shown below. No person, date or target has been approved in this simulated case.

| Action | Suggested function | Success measure | Assigned person | Status |
|---|---|---|---|---|
| Control deep discounts | Revenue growth management | Profit after cost at 20% discount or more | Not assigned | Not started |
| Secure stock in two countries | Supply chain | Out-of-stock rate, listed products | Not assigned | Not started |
| Confirm launch stores | Product launch | Planned stores reached by day 90 | Not assigned | Not started |

All nine actions: [action plan](docs/findings-and-recommendations.md#action-plan)

## 19. Data Validation & Quality Assurance

| Test of the finished version | Result |
|---|---|
| Checks on the data files | 90 of 90 passed |
| Filter totals compared with the files | 5,736 comparisons, 0 differences |
| Measures recalculated in Python, without DAX | 17,860 comparisons, 0 differences |
| Report queries under different filters | 493 run, 0 errors |
| Final quality review | 140 tests: 127 passed, 5 failed, 6 raised an issue, 2 not done |

The five failures concern report behaviour and online refresh, not calculations. Because of them, the report is not cleared for online publishing.

How the tests were done: [analytical methodology](docs/analytical-methodology.md#validation)

## 20. Project Limitations & Assumptions

- **Synthetic data:** some patterns were built in. The results say nothing about real markets.
- **SQL and report differ:** the SQL prepared the first version, not the data in the report.
- **Promotions:** results depend on modelled normal sales.
- **Launches and promotions:** both are over-represented in the data.
- **Market share:** a simulated panel of supermarkets and hypermarkets only.
- **Missing standards:** no planogram pass mark and no reliable launch sales targets.
- **Report:** detail pages need a selection, Clear filters also removes the starting Year 3 setting, and there is no online refresh, row-level security or phone layout.

Full list: [limitations and assumptions](docs/limitations-and-assumptions.md)

## 21. Project Structure

```text
├── README.md
├── LICENSE
├── docs/
│   ├── business-requirements.md
│   ├── data-dictionary.md
│   ├── data-quality-assessment.md
│   ├── data-modelling.md
│   ├── kpi-dictionary.md
│   ├── dax-documentation.md
│   ├── analytical-methodology.md
│   ├── findings-and-recommendations.md
│   └── limitations-and-assumptions.md
├── sql/          Ten corrected BigQuery files for the first data version, with a guide
├── data/         13 synthetic CSV files, the Python script and its checks
├── powerbi/      Power BI project (PBIP)
└── images/       Report page pictures
```

## 22. How to Access & Reproduce the Project

**To read the project:** start with the [key findings](#16-key-findings--business-insights) and the pictures in [section 14](#14-commercial-performance-analysis). No software is needed.

**To open the report,** you need Windows and a recent version of Power BI Desktop:

1. Download the repository to a short folder path.
2. Open `powerbi/PREPARED - New Data Model.pbip`. Pages are empty until the first refresh.
3. Select **Transform data**, choose the **LoadConformedCsv** query, then **Advanced Editor**.
4. In the line that starts with `Folder =`, enter the path of your `data` folder. Keep the final backslash.
5. Select **Done**, then **Close & Apply**.
6. On the Overview page with Year 3 selected, check that net sales show **$1.67M** and growth **+22.2%**.

**To create the data again,** with Python, pandas and NumPy, run this from the `data` folder. The output folder must be new:

```text
python generate_conformed_data.py product_master_conformed.csv <new empty folder>
python validate_conformed_data.py <that folder>
```

**The BigQuery SQL** works with the original data files, which are not in this repository. The [SQL guide](sql/README.md) gives the order, preparation and corrections.

## 23. Skills Demonstrated

| Skill | Evidence in this project |
|---|---|
| Business analysis | Turning a commercial brief into questions, KPIs and actions |
| SQL and BigQuery | Staging, type conversion, checks, duplicate detection and key matching |
| Data quality | Finding that matching codes did not mean matching products, and correcting the cause |
| Python | Creating repeatable synthetic data and testing results independently |
| Data modelling | A model with 15 tables and 40 one-way relationships |
| DAX | 95 documented measures, including time comparisons and growth |
| Power BI | Nine main report pages with filters, drill-through and tooltips |
| Communication | Separating confirmed findings from estimates and stating limits clearly |

## 24. Future Improvements

These are ideas, not completed work.

1. Run the corrected SQL in BigQuery, adapt it to the rebuilt data and load that data from BigQuery.
2. Fix the known report issues and repeat the tests.
3. Make the data folder a parameter, then test online refresh.
4. Agree access by country and add row-level security.
5. Run a promotion trial with a comparison group.
6. Set launch targets before launch, and agree a planogram pass mark.

## 25. Author

**Emeka Victor** · GitHub: [bryan405](https://github.com/bryan405)

Role in the simulated case: Commercial Data Analyst. The author set the requirements, chose the approach, and reviewed and approved each stage. An AI assistant (Claude) supported the data work, coding, testing and writing.

## 26. Disclaimer

This is an independently developed, simulated FMCG business case for a portfolio. All data is synthetic. It is not an official Nestlé project, and it is not affiliated with or endorsed by Nestlé. No actual Nestlé performance data is shown. Brand names appear only as labels in the synthetic data.

The results must not be used for real business, investment or market decisions. The code is available under the [MIT License](LICENSE).
