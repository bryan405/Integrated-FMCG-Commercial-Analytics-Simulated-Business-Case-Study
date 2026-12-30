# Power BI guide

> Simulated case with synthetic data and fictional brands. Not affiliated with or endorsed by Nestlé. [Full notice](../README.md)

| Item | Content |
|---|---|
| `FMCG Commercial Analytics.pbip` | Open this file in Power BI Desktop |
| `FMCG Commercial Analytics.Report` | Report pages |
| `FMCG Commercial Analytics.SemanticModel` | Tables, relationships and measures |
| `test_results` | Results of the measure tests |

Keep the first three together. The project is saved as text files (PBIP), so changes can be followed in Git.

## Open the report

You need Windows and a recent version of Power BI Desktop.

1. Download the repository to a short folder path.
2. Open `FMCG Commercial Analytics.pbip`. Pages are empty until the first refresh.
3. Select **Transform data**, choose the **LoadConformedCsv** query, then **Advanced Editor**.
4. In the line that starts with `Folder =`, enter the path of your `data` folder. Keep the final backslash.
5. Select **Done**, then **Close & Apply**.
6. On the Overview page, check that net sales show **$1.67M** and growth **+22.2%**.

## Pages

| Page | Question |
|---|---|
| Overview | How is the business performing across the six countries? |
| Sales and profit | What drives sales and profit: volume, price or discounts? |
| Distribution | Where are products missing or out of stock? |
| Market | Where are we winning or losing against competitors? |
| Shoppers | What do shoppers prefer, and why do they switch? |
| Store execution | Are products visible, priced and on the shelf? |
| Promotions | Which promotions earn more than they cost? |
| Launches | Are new products reaching stores and selling? |
| Actions | What should management do next? |

There are also two detail pages and two tooltip pages.

- **Filters** carry between pages. **Reset filters** returns a page to its opening view.
- **Details:** right-click a product or store, then choose **Drill through**.
- In Power BI Desktop, hold **Ctrl** when you click a page button.

The report is not published online. See the [limits](../docs/methodology-and-limitations.md#outstanding-limitations).
