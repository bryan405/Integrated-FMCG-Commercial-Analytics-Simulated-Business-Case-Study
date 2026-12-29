# Limitations and assumptions

> **Simulated FMCG business case.** All data is synthetic. Not an official Nestlé project; not affiliated with or endorsed by Nestlé.

## Assumptions

- Year 1 to Year 3 each run from December to November.
- Exchange rates are illustrative, not official.
- Promotion baselines are modelled units for the same store, product and dates.
- The scenario for wider distribution assumes that new stores sell half as much as current ones.
- Own brands are labelled `Nestlé` in the synthetic data. The label describes no real performance.

## Data limits

- Some patterns were built into the data, such as stock-outs reducing sales and deep discounts losing money. Finding them shows that the analysis works, not how real markets behave.
- Launches and promotions are over-represented. Promoted sales are 37% of sales value.
- Market data is a simulated panel for supermarkets and hypermarkets only.
- Stored launch sales targets are unreliable, so target achievement is not reported.
- 151 of 210 launches have a 90-day result.
- Not in the data: budgets, supplier records, listing costs, customer purchases, returns, and a planogram pass mark.

## SQL limits

- The BigQuery SQL prepared the first data version only. It has not been run on the data in the report.
- The original script had errors. The `sql` folder holds a corrected copy that was tested locally but not yet run in BigQuery.
- No BigQuery query results were saved.
- The step that created the product master table was not saved.

Details: [data quality assessment](data-quality-assessment.md#known-problems-in-the-sql).

## Report limits

The calculations passed their tests. The final review advised against publishing the report online until its main issues are fixed.

| Issue | What to do meanwhile |
|---|---|
| The two detail pages show whole-company figures until a product or store is selected | Open them by right-clicking a product or store and choosing Drill through |
| **Clear filters** also removes the starting Year 3 and Active settings | Choose Year 3 again |
| Data loads from a local folder, so online refresh is not possible | Set the folder path after downloading |
| No row-level security, and no decision on who may see each country | Do not share widely |
| The Launches period line leaves out 37 launches made before sales data starts | Keep this in mind when reading the launch count |
| A listing rate can rest on a single check | Look at the number of checks |
| One stock-out sentence on the Actions page does not say that it covers three years | Use the Distribution page for Year 3 |
| The Actions page lists six of the nine actions | Use [findings and recommendations](findings-and-recommendations.md) |
| The report opens on Sales and profit, not Overview | Choose Overview in the menu |
| No phone layout | Use a computer |
