-- Question: Do unhappy shoppers switch more often?
-- Method:   Switching rate by satisfaction score, first for everyone and then only for shoppers who
--           prefer another brand. In this data only the second group can switch, so comparing both
--           rates shows whether satisfaction itself matters.
-- Period:   All three years.

SELECT
    brand_satisfaction_score                                              AS satisfaction_score,
    COUNT(*)                                                              AS answers,
    ROUND(100 * AVG(CASE WHEN competitor_switching THEN 1.0 ELSE 0 END), 1) AS switching_pct,
    ROUND(100 * AVG(CASE WHEN preferred_brand <> brand_id THEN 1.0 ELSE 0 END), 1)
                                                                          AS prefer_another_brand_pct,
    COUNT(*) FILTER (WHERE preferred_brand <> brand_id)                   AS prefer_another_brand,
    ROUND(100.0 * COUNT(*) FILTER (WHERE competitor_switching)
          / NULLIF(COUNT(*) FILTER (WHERE preferred_brand <> brand_id), 0), 1)
                                                                          AS switching_pct_in_that_group
FROM shoppers
GROUP BY brand_satisfaction_score
ORDER BY brand_satisfaction_score;
