-- Question: In which categories do own brands gain share, and are they more expensive?
-- Method:   Own-brand share of panel value in Years 2 and 3, and own price as a percentage of the
--           competitor price (100 means equal).
-- Limits:   Supermarkets and hypermarkets only. The panel has an arbitrary scale, so values are not
--           shown. Prices are averages per unit and do not adjust for pack size.

WITH yearly AS (
    SELECT
        category_id,
        reporting_year,
        SUM(estimated_sales_value)                                             AS all_value,
        SUM(estimated_sales_value)  FILTER (WHERE brand_type = 'Own brand')    AS own_value,
        SUM(estimated_sales_volume) FILTER (WHERE brand_type = 'Own brand')    AS own_units,
        SUM(estimated_sales_value)  FILTER (WHERE brand_type = 'Competitor')   AS rival_value,
        SUM(estimated_sales_volume) FILTER (WHERE brand_type = 'Competitor')   AS rival_units
    FROM market_panel
    GROUP BY category_id, reporting_year
)
SELECT
    c.category_name                                                             AS category,
    ROUND(100 * y2.own_value / y2.all_value, 1)                                 AS year_2_share_pct,
    ROUND(100 * y3.own_value / y3.all_value, 1)                                 AS year_3_share_pct,
    ROUND(100 * (y3.own_value / y3.all_value - y2.own_value / y2.all_value), 1) AS share_change_pts,
    ROUND(100 * (y3.own_value / y3.own_units) / (y3.rival_value / y3.rival_units), 1) AS price_index
FROM yearly AS y3
JOIN yearly AS y2 ON y2.category_id = y3.category_id AND y2.reporting_year = 2
JOIN categories AS c ON c.category_id = y3.category_id
WHERE y3.reporting_year = 3
ORDER BY share_change_pts DESC, year_3_share_pct;
