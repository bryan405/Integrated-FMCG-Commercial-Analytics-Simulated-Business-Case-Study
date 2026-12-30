-- Question: At what discount do promotions stop paying back?
-- Method:   Group Year 3 promotions by discount. Net profit is the extra gross profit less the
--           promotion cost. Normal sales (the baseline) are modelled and could be too low, so the last
--           two columns repeat the result with a baseline 10% and 30% higher.

WITH unit_costs AS (
    SELECT
        promotion_id,
        SUM(cost_of_goods_sold * exchange_rate_to_usd) / SUM(units_sold) AS unit_cost_usd
    FROM sales
    WHERE promotion_id IS NOT NULL
    GROUP BY promotion_id
),
results AS (
    SELECT
        CASE
            WHEN p.discount_percentage < 10 THEN 'Under 10%'
            WHEN p.discount_percentage < 15 THEN '10% to under 15%'
            WHEN p.discount_percentage < 20 THEN '15% to under 20%'
            ELSE '20% or more'
        END                                                              AS discount_band,
        p.discount_percentage,
        p.promotional_sales,
        p.promotion_cost,
        p.incremental_gross_profit_usd - p.promotion_cost                AS net_profit,
        p.baseline_units * (p.regular_price_usd - c.unit_cost_usd)       AS baseline_profit
    FROM promotions AS p
    JOIN unit_costs AS c USING (promotion_id)
    WHERE p.start_date >= DATE '2025-12-01'
)
SELECT
    COALESCE(discount_band, 'All promotions')                            AS discount_band,
    COUNT(*)                                                             AS promotions,
    ROUND(SUM(promotional_sales))                                        AS promoted_sales_usd,
    ROUND(SUM(promotion_cost))                                           AS promotion_cost_usd,
    ROUND(SUM(net_profit))                                               AS net_profit_usd,
    ROUND(100.0 * AVG(CASE WHEN net_profit < 0 THEN 1 ELSE 0 END), 1)    AS lost_money_pct,
    ROUND(SUM(net_profit - 0.10 * baseline_profit))                      AS net_profit_baseline_10_higher,
    ROUND(SUM(net_profit - 0.30 * baseline_profit))                      AS net_profit_baseline_30_higher
FROM results
GROUP BY ROLLUP (discount_band)
ORDER BY discount_band IS NULL, MIN(discount_percentage);
