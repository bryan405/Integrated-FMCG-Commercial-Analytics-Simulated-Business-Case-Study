-- Question: Which countries grew in Year 3, and did profit grow with sales?
-- Method:   Add up US dollar sales and profit by country and year, then compare each year with the
--           one before. GROUPING SETS adds a total row.

WITH yearly AS (
    SELECT
        COALESCE(m.market_name, 'All countries')     AS country,
        s.reporting_year,
        SUM(CAST(s.net_sales_usd AS DECIMAL(18, 2))) AS net_sales,
        SUM(s.gross_profit_usd)                      AS gross_profit
    FROM sales AS s
    JOIN markets AS m USING (country_id)
    GROUP BY GROUPING SETS ((m.market_name, s.reporting_year), (s.reporting_year))
),
compared AS (
    SELECT
        *,
        LAG(net_sales)    OVER by_country AS previous_sales,
        LAG(gross_profit) OVER by_country AS previous_profit
    FROM yearly
    WINDOW by_country AS (PARTITION BY country ORDER BY reporting_year)
)
SELECT
    country,
    ROUND(net_sales)                                                    AS net_sales_usd,
    ROUND(100 * (net_sales / previous_sales - 1), 1)                    AS sales_growth_pct,
    ROUND(gross_profit)                                                 AS gross_profit_usd,
    ROUND(100 * (gross_profit / previous_profit - 1), 1)                AS profit_growth_pct,
    ROUND(100 * gross_profit / net_sales, 1)                            AS margin_pct,
    ROUND(100 * (gross_profit / net_sales - previous_profit / previous_sales), 1) AS margin_change_pts
FROM compared
WHERE reporting_year = 3
ORDER BY country = 'All countries', net_sales DESC;
