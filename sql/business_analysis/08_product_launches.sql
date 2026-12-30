-- Question: Do launches reach their planned stores, and how much Year 3 growth came from them?
-- Method:   Stores reached by day 90 divided by planned stores, for launches at least 90 days old
--           (all years). Year 3 sales of products launched in that country in Year 3 are split into
--           new products and existing products entering another country.

WITH reach AS (
    SELECT
        country_id,
        COUNT(*)                   AS launches_measured,
        SUM(planned_distribution)  AS planned_stores,
        SUM(actual_distribution)   AS actual_stores
    FROM launches
    WHERE actual_distribution IS NOT NULL
    GROUP BY country_id
),
launch_sales AS (
    SELECT
        s.country_id,
        SUM(s.net_sales_usd) FILTER (WHERE l.launch_type = 'New Product')      AS new_products,
        SUM(s.net_sales_usd) FILTER (WHERE l.launch_type = 'Market Expansion') AS new_country
    FROM sales AS s
    JOIN launches AS l USING (product_id, country_id)
    WHERE s.reporting_year = 3 AND l.launch_date BETWEEN DATE '2025-12-01' AND DATE '2026-11-30'
    GROUP BY s.country_id
),
growth AS (
    SELECT
        country_id,
        SUM(CASE WHEN reporting_year = 3 THEN net_sales_usd ELSE -net_sales_usd END) AS sales_increase
    FROM sales
    WHERE reporting_year IN (2, 3)
    GROUP BY country_id
)
SELECT
    COALESCE(m.market_name, 'All countries')                               AS country,
    CAST(SUM(r.launches_measured) AS INTEGER)                                               AS launches_measured,
    CAST(SUM(r.planned_stores) AS INTEGER)                                                  AS planned_stores,
    CAST(SUM(r.actual_stores) AS INTEGER)                                                   AS actual_stores,
    ROUND(100.0 * SUM(r.actual_stores) / SUM(r.planned_stores), 1)         AS reach_pct,
    ROUND(SUM(g.sales_increase))                                           AS year_3_sales_increase_usd,
    ROUND(SUM(COALESCE(v.new_products, 0)))                                AS from_new_products_usd,
    ROUND(SUM(COALESCE(v.new_country, 0)))                                 AS from_new_country_usd
FROM reach AS r
JOIN growth AS g USING (country_id)
JOIN markets AS m USING (country_id)
LEFT JOIN launch_sales AS v USING (country_id)
GROUP BY ROLLUP (m.market_name)
ORDER BY m.market_name IS NULL, reach_pct;
