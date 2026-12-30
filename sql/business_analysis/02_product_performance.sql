-- Question: Which products drove growth in Year 3? Does growth depend on a few of them?
-- Method:   Compare each product's sales in Years 2 and 3, rank the change, and measure how much of
--           the total increase each product explains. The last column removes one product at a time.

WITH product_sales AS (
    SELECT
        product_id,
        SUM(net_sales_usd) FILTER (WHERE reporting_year = 2) AS year_2,
        SUM(net_sales_usd) FILTER (WHERE reporting_year = 3) AS year_3,
        SUM(gross_profit_usd) FILTER (WHERE reporting_year = 3) AS profit_3
    FROM sales
    GROUP BY product_id
),
changes AS (
    SELECT
        product_id,
        COALESCE(year_2, 0)                        AS year_2,
        COALESCE(year_3, 0)                        AS year_3,
        COALESCE(year_3, 0) - COALESCE(year_2, 0)  AS change,
        profit_3
    FROM product_sales
),
with_totals AS (
    SELECT
        *,
        SUM(year_2) OVER ()                  AS total_2,
        SUM(year_3) OVER ()                  AS total_3,
        SUM(change) OVER ()                  AS total_change,
        RANK() OVER (ORDER BY change DESC)   AS growth_rank
    FROM changes
)
SELECT
    t.growth_rank,
    p.product_name,
    p.category_name,
    ROUND(t.year_2)                                                          AS year_2_sales_usd,
    ROUND(t.year_3)                                                          AS year_3_sales_usd,
    ROUND(t.change)                                                          AS change_usd,
    ROUND(100 * t.change / t.total_change, 1)                                AS share_of_growth_pct,
    ROUND(100 * t.profit_3 / NULLIF(t.year_3, 0), 1)                         AS margin_pct,
    ROUND(100 * ((t.total_3 - t.year_3) / (t.total_2 - t.year_2) - 1), 1)    AS company_growth_without_it_pct
FROM with_totals AS t
JOIN products AS p USING (product_id)
WHERE t.growth_rank <= 10
ORDER BY t.growth_rank;
