-- Promotions
-- Clean promotions, recalculate results and flag data quality.
--
-- Reads:   promotions, product_master_cleaned
-- Creates: promotions_staging, promotions_cleaned2
--
-- Corrected copy of the project script. Not yet run in BigQuery; see README.md.
-- Replace your-project with your own Google Cloud project.

-- 1. Look at the source rows
SELECT * FROM `your-project.Retail.promotions` LIMIT 1000;

-- 2. Set formats and data types
CREATE OR REPLACE TABLE `your-project.Retail.promotions_staging`
AS
SELECT
    TRIM(CAST(promotion_id AS STRING)) AS promotion_id,
    TRIM(CAST(campaign_id AS STRING)) AS campaign_id,
    TRIM(CAST(product_id AS STRING)) AS product_id,
    UPPER(TRIM(country_id)) AS country_id,
    TRIM(CAST(store_id AS STRING)) AS store_id,
    UPPER(TRIM(channel_id)) AS channel_id,
    INITCAP(TRIM(campaign_name)) AS campaign_name,
    INITCAP(TRIM(promotion_type)) AS promotion_type,
    SAFE_CAST(start_date AS DATE) AS start_date,
    SAFE_CAST(end_date AS DATE) AS end_date,
    SAFE_CAST(discount_percentage AS NUMERIC)
        AS discount_percentage,
    SAFE_CAST(promotional_price AS NUMERIC)
        AS promotional_price,
    SAFE_CAST(baseline_units AS INT64) AS baseline_units,
    SAFE_CAST(promotional_units AS INT64) AS promotional_units,
    SAFE_CAST(incremental_units AS INT64) AS incremental_units,
    SAFE_CAST(promotional_sales AS NUMERIC) AS promotional_sales,
    SAFE_CAST(promotion_cost AS NUMERIC) AS promotion_cost,
    SAFE_CAST(promotional_roi AS NUMERIC) AS promotional_roi
FROM `your-project.Retail.promotions`;

-- 3. Find invalid dates and values
SELECT *
FROM `your-project.Retail.promotions_staging`
WHERE
    promotion_id IS NULL
    OR product_id IS NULL
    OR start_date IS NULL
    OR end_date IS NULL
    OR end_date < start_date
    OR discount_percentage NOT BETWEEN 0 AND 100
    OR promotional_price < 0
    OR baseline_units < 0
    OR promotional_units < 0
    OR promotion_cost < 0
    OR promotional_sales < 0;

-- 4. Find rows where incremental units do not equal promotional less baseline units
SELECT
    promotion_id,
    baseline_units,
    promotional_units,
    incremental_units,
    promotional_units - baseline_units
        AS recalculated_incremental_units
FROM `your-project.Retail.promotions_staging`
WHERE
    incremental_units != promotional_units - baseline_units;

-- 5. Count repeated promotions
WITH flagged_promotions AS (
    SELECT
        promotion_id,
        ROW_NUMBER() OVER (
            PARTITION BY promotion_id
            ORDER BY end_date
        ) AS duplicate_rank
    FROM `your-project.Retail.promotions_staging`
)
SELECT
    COUNT(*) AS total_records,
    COUNTIF(duplicate_rank = 1) AS unique_records,
    COUNTIF(duplicate_rank > 1) AS duplicate_records,
    COUNT(DISTINCT promotion_id) AS distinct_promotion_ids
FROM flagged_promotions;

-- 6. Recalculate return on investment from the product cost
SELECT
    pr.promotion_id,
    pr.product_id,
    pr.incremental_units,
    p.standard_cost,
    pr.promotion_cost,
    pr.incremental_units *
    (pr.promotional_price - p.standard_cost)
        AS estimated_incremental_gross_profit,
    SAFE_DIVIDE(
        (pr.incremental_units *
        (pr.promotional_price - p.standard_cost))
        - pr.promotion_cost,
        pr.promotion_cost
    ) * 100 AS recalculated_roi_percentage
FROM `your-project.Retail.promotions_staging` pr
LEFT JOIN `your-project.Retail.product_master_cleaned` p
ON pr.product_id = p.product_id;

-- 7. Count each type of problem
WITH validation AS (
    SELECT
        pr.*,
        EXISTS (
            SELECT 1
            FROM `your-project.Retail.product_master_cleaned` p
            WHERE p.product_id = pr.product_id
        ) AS product_exists,
        (
            pr.promotion_id IS NULL
            OR pr.start_date IS NULL
            OR pr.end_date IS NULL
            OR pr.end_date < pr.start_date
            OR pr.discount_percentage IS NULL
            OR pr.discount_percentage NOT BETWEEN 0 AND 100
            OR pr.baseline_units IS NULL
            OR pr.baseline_units < 0
            OR pr.promotional_units IS NULL
            OR pr.promotional_units < 0
            OR pr.promotional_sales IS NULL
            OR pr.promotional_sales < 0
            OR pr.promotion_cost IS NULL
            OR pr.promotion_cost < 0
        ) AS has_validation_error
    FROM `your-project.Retail.promotions_staging` pr
)
SELECT
    COUNT(*) AS total_staging_records,
    COUNTIF(NOT product_exists) AS unmatched_products,
    COUNTIF(promotion_id IS NULL) AS missing_promotion_id,
    COUNTIF(start_date IS NULL) AS missing_start_date,
    COUNTIF(end_date IS NULL) AS missing_end_date,
    COUNTIF(end_date < start_date) AS invalid_date_range,
    COUNTIF(
        discount_percentage IS NULL
        OR discount_percentage NOT BETWEEN 0 AND 100
    ) AS invalid_discount,
    COUNTIF(
        baseline_units IS NULL OR baseline_units < 0
    ) AS invalid_baseline_units,
    COUNTIF(
        promotional_units IS NULL OR promotional_units < 0
    ) AS invalid_promotional_units,
    COUNTIF(
        promotional_sales IS NULL OR promotional_sales < 0
    ) AS invalid_promotional_sales,
    COUNTIF(
        promotion_cost IS NULL OR promotion_cost < 0
    ) AS invalid_promotion_cost,
    COUNTIF(has_validation_error) AS records_with_validation_errors,
    COUNTIF(
        product_exists AND NOT has_validation_error
    ) AS records_passing_all_checks
FROM validation;

-- 8. Keep every row and flag its quality and product match
CREATE OR REPLACE TABLE `your-project.Retail.promotions_cleaned2`
AS
SELECT
    pr.*,
    DATE_DIFF(
        pr.end_date,
        pr.start_date,
        DAY
    ) + 1 AS promotion_duration_days,
    pr.promotional_units - pr.baseline_units
        AS calculated_incremental_units,
    CASE
        WHEN EXISTS (
            SELECT 1
            FROM `your-project.Retail.product_master_cleaned` p
            WHERE p.product_id = pr.product_id
        )
        THEN 'MATCHED'
        ELSE 'UNMATCHED'
    END AS product_match_status,
    CASE
        WHEN pr.promotion_id IS NULL
            THEN 'INVALID_PROMOTION_ID'
        WHEN pr.start_date IS NULL
            OR pr.end_date IS NULL
            THEN 'INVALID_PROMOTION_DATES'
        WHEN pr.end_date < pr.start_date
            THEN 'INVALID_DATE_RANGE'
        WHEN pr.discount_percentage IS NULL
            OR pr.discount_percentage NOT BETWEEN 0 AND 100
            THEN 'INVALID_DISCOUNT'
        WHEN pr.baseline_units IS NULL
            OR pr.baseline_units < 0
            THEN 'INVALID_BASELINE_UNITS'
        WHEN pr.promotional_units IS NULL
            OR pr.promotional_units < 0
            THEN 'INVALID_PROMOTIONAL_UNITS'
        WHEN pr.promotional_sales IS NULL
            OR pr.promotional_sales < 0
            THEN 'INVALID_PROMOTIONAL_SALES'
        WHEN pr.promotion_cost IS NULL
            OR pr.promotion_cost < 0
            THEN 'INVALID_PROMOTION_COST'
        ELSE 'VALID'
    END AS data_quality_status
FROM `your-project.Retail.promotions_staging` pr;

-- 9. Check the result
SELECT
    COUNT(*) AS total_records,
    COUNT(DISTINCT promotion_id) AS unique_promotion_ids,
    COUNTIF(data_quality_status = 'VALID')
        AS valid_records,
    COUNTIF(data_quality_status != 'VALID')
        AS invalid_records,
    COUNTIF(product_match_status = 'MATCHED')
        AS matched_products,
    COUNTIF(product_match_status = 'UNMATCHED')
        AS unmatched_products
FROM `your-project.Retail.promotions_cleaned2`;

-- 10. Find repeated promotions in the result
SELECT
    promotion_id,
    COUNT(*) AS occurrence_count
FROM `your-project.Retail.promotions_cleaned2`
GROUP BY
    promotion_id
HAVING COUNT(*) > 1;
