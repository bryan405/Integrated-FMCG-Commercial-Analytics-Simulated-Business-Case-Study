-- Question: Which stores combine high sales with weak shelf layout?
-- Method:   Average planogram (shelf layout) score of own products found on the shelf, by store.
--           Keep stores with at least 15 audits and a score in the lowest quarter, then rank by sales.
-- Period:   All three years, because one year has too few audits for each store.

WITH audits AS (
    SELECT
        store_id,
        COUNT(*)                                                       AS audits,
        AVG(planogram_compliance) FILTER (WHERE product_on_shelf)      AS layout_score,
        100 * AVG(CASE WHEN product_on_shelf THEN 1.0 ELSE 0 END)      AS on_shelf_pct
    FROM shelf_audits
    WHERE brand_type = 'Own brand'
    GROUP BY store_id
),
store_sales AS (
    SELECT store_id, SUM(net_sales_usd) AS net_sales
    FROM sales
    GROUP BY store_id
),
limits AS (
    SELECT QUANTILE_CONT(layout_score, 0.25) AS low_score FROM audits
)
SELECT
    RANK() OVER (ORDER BY v.net_sales DESC) AS priority,
    s.store_name,
    a.audits,
    ROUND(a.layout_score, 1)                AS layout_score,
    ROUND(a.on_shelf_pct, 1)                AS on_shelf_pct,
    ROUND(v.net_sales)                      AS three_year_sales_usd
FROM audits AS a
CROSS JOIN limits
JOIN store_sales AS v USING (store_id)
JOIN stores AS s USING (store_id)
WHERE a.audits >= 15 AND a.layout_score < limits.low_score
ORDER BY priority
LIMIT 5;
