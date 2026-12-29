# KPI dictionary

> **Simulated FMCG business case.** All data is synthetic. Not an official Nestlé project; not affiliated with or endorsed by Nestlé.

The 17 KPIs in the business problem statement, and how each works in the finished Power BI model. Formulas for all 95 measures are in the [DAX documentation](dax-documentation.md).

| KPI | Business definition | Calculation approach | Dataset | Business purpose |
|---|---|---|---|---|
| Net sales | Gross sales less discounts | Sum of net sales in US dollars | Sales | Track revenue |
| Gross profit | Net sales less cost of goods sold | Gross profit × exchange rate, added row by row | Sales | Track earnings from products |
| Gross profit margin | Gross profit ÷ net sales | `[Gross Profit]` ÷ `[Net Sales]` | Sales | Show how much of each sales dollar is kept |
| Sales growth | Change versus the comparable prior period | Current less prior-year sales ÷ prior-year sales, for dates with data in both years | Sales | Show the direction of the business |
| Average selling price | Net sales ÷ units sold | `[Net Sales]` ÷ `[Total Units]` | Sales | Separate price from volume |
| Numeric distribution | Outlets carrying the product ÷ eligible outlets | Stored percentage for one product, country and latest month; blank for wider views | Distribution | Show how widely a product is sold |
| Weighted distribution | Share of eligible outlet sales from carrying outlets | Stored percentage, same rule | Distribution | Show whether a product is in the stores that matter |
| Out-of-stock rate | Out-of-stock ÷ eligible observations | `[Out-of-Stock Observations]` ÷ `[Eligible Observations]` | Distribution | Find lost availability |
| Market share | Brand sales ÷ relevant market sales | `[Own Brand Sales]` ÷ `[Total Market Sales]` | Competitors | Compare with competitors |
| Brand satisfaction | Average satisfaction score | Average score, 1 to 5 | Shoppers | Give early warning of switching |
| Price sensitivity | Average price sensitivity score | Average score, 1 to 5 | Shoppers | Guide price and promotion choices |
| Planogram compliance | Compliant ÷ audited observations | **Different:** average layout score, 0 to 100, for own products on the shelf | Shelf audits | Judge shelf quality |
| Shelf share | Brand facings ÷ category facings | **Different:** average of the stored shelf share in each audit | Shelf audits | Judge visibility |
| Incremental units | Promotional less baseline units | Sum of promotional units less modelled baseline units | Promotions | Estimate extra volume |
| Promotional ROI | Incremental profit after cost ÷ cost | (`[Incremental Gross Profit]` − `[Promotional Cost]`) ÷ `[Promotional Cost]` | Promotions | Judge whether promotions pay back |
| Distribution achievement | Actual ÷ planned distribution | Stores reached by day 90 ÷ planned stores, for launches with a result | Launches | Judge launch execution |
| Launch target achievement | Actual ÷ launch target | **Not reported.** Stored targets were partly calculated from actual sales | Launches | None until new targets are set |

## Where the model differs from the brief

- **Planogram compliance** needs a pass mark, which was not supplied. The report shows an average score, not a compliance rate.
- **Shelf share** averages single audits, so brands do not add up to 100%.
- **Launch target achievement** exists only as a hidden measure named “Unreliable”.

## Additional measures used in the report

| Measure | Meaning | Why it was added |
|---|---|---|
| Out-of-Stock Rate (Listed Only) % | Out-of-stock ÷ listed observations | The main rate falls when few products are listed, which can hide a stock problem |
| Listing Rate % | Listed ÷ eligible observations | Numeric distribution works for one product at a time |
| Relative Price Index | Own average price ÷ competitor average price × 100, by category | Answers how prices compare |
| Switching Rate % | Shoppers who report switching ÷ all answers | Answers what goes with switching |
| Net Promotional Profit | Incremental gross profit less promotion cost | Shows value in dollars, because ROI is extreme for small costs |

## Reading the KPIs

- Promotion results are estimates.
- Market share covers supermarkets and hypermarkets only. Do not compare panel sales with net sales.
- Average selling price also changes with product mix.
- Always check the number of observations before acting on a rate.
