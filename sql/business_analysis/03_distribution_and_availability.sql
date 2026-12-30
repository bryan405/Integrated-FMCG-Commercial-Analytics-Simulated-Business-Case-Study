-- Question: Where are listed products most often out of stock in Year 3?
-- Method:   Divide out-of-stock checks by checks of listed products, for each country and channel.
--           Groups with fewer than 30 checks are left out because their rates are not reliable.
-- Basis:    All product statuses. The Power BI Distribution page opens on Active products only.

WITH listed_checks AS (
    SELECT
        country_id,
        channel_id,
        CASE WHEN distribution_status = 'Out of Stock' THEN 1 ELSE 0 END AS is_out,
        AVG(CASE WHEN distribution_status = 'Out of Stock' THEN 1.0 ELSE 0 END) OVER () AS overall_rate
    FROM distribution
    WHERE reporting_year = 3 AND product_listed
)
SELECT
    m.market_name                                               AS country,
    c.channel_name                                              AS channel,
    COUNT(*)                                                    AS listed_checks,
    CAST(SUM(l.is_out) AS INTEGER)                              AS out_of_stock,
    ROUND(100 * AVG(l.is_out), 1)                               AS out_of_stock_pct,
    ROUND(100 * (AVG(l.is_out) - ANY_VALUE(l.overall_rate)), 1) AS points_above_overall
FROM listed_checks AS l
JOIN markets  AS m USING (country_id)
JOIN channels AS c USING (channel_id)
GROUP BY m.market_name, c.channel_name
HAVING COUNT(*) >= 30
ORDER BY AVG(l.is_out) DESC
LIMIT 10;
