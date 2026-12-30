-- Supporting list: the 21 product and country pairs behind the wider-distribution action.
-- Rules:    Not discontinued, launched before September 2026, sold in at least 4 stores, at least
--           $3,000 of Year 3 sales, margin above 25%, and at least 10 points below the benchmark.
-- Benchmark: the upper quartile of numeric distribution in the same country, June to November 2026.
-- Scenario: new stores sell half as much as current ones. Listing costs are not included.

WITH recent AS (
    SELECT product_id, country_id, AVG(numeric_distribution) AS reach
    FROM (SELECT DISTINCT product_id, country_id, reporting_month, numeric_distribution
          FROM distribution WHERE reporting_month >= DATE '2026-06-01')
    GROUP BY product_id, country_id
),
year_3 AS (
    SELECT
        product_id, country_id,
        SUM(net_sales_usd)       AS net_sales,
        SUM(gross_profit_usd)    AS gross_profit,
        COUNT(DISTINCT store_id) AS selling_stores
    FROM sales
    WHERE reporting_year = 3
    GROUP BY product_id, country_id
),
compared AS (
    SELECT
        r.*, y.net_sales, y.gross_profit, y.selling_stores,
        QUANTILE_CONT(r.reach, 0.75) OVER (PARTITION BY r.country_id) AS benchmark
    FROM recent AS r
    JOIN products AS p USING (product_id)
    JOIN year_3 AS y USING (product_id, country_id)
    LEFT JOIN launches AS l USING (product_id, country_id)
    WHERE p.product_status <> 'Discontinued'
      AND (l.launch_date IS NULL OR l.launch_date < DATE '2026-09-01')
      AND r.reach >= 10
)
SELECT
    p.product_name,
    m.market_name                                                          AS country,
    ROUND(c.reach, 1)                                                      AS stores_listing_pct,
    ROUND(c.benchmark, 1)                                                  AS country_benchmark_pct,
    ROUND(c.net_sales)                                                     AS year_3_sales_usd,
    ROUND(100 * c.gross_profit / c.net_sales, 1)                           AS margin_pct,
    ROUND(0.5 * (c.benchmark - c.reach) / c.reach * c.gross_profit)        AS scenario_profit_usd
FROM compared AS c
JOIN products AS p USING (product_id)
JOIN markets AS m USING (country_id)
WHERE c.gross_profit / c.net_sales > 0.25
  AND c.selling_stores >= 4
  AND c.benchmark - c.reach >= 10
  AND c.net_sales >= 3000
ORDER BY scenario_profit_usd DESC;
