-- Product launches
-- Clean launches and mark those ready for a 90-day review.
--
-- Reads:   product_launches, product_master_cleaned
-- Creates: product_launches_stag, product_launches_cleaned2
--
-- Corrected copy of the project script. Not yet run in BigQuery; see README.md.
-- Replace your-project with your own Google Cloud project.

-- 1. Look at the source rows
SELECT * FROM `your-project.Retail.product_launches` LIMIT 1000;

-- 2. Set formats and data types
CREATE OR REPLACE TABLE `your-project.Retail.product_launches_stag`
AS
SELECT
    TRIM(CAST(launch_id AS STRING)) AS launch_id,
    TRIM(CAST(product_id AS STRING)) AS product_id,
    UPPER(TRIM(CAST(country_id AS STRING))) AS country_id,
    SAFE_CAST(launch_date AS DATE) AS launch_date,
    INITCAP(TRIM(launch_type)) AS launch_type,
    INITCAP(TRIM(launch_category)) AS launch_category,
    UPPER(TRIM(launch_channel)) AS launch_channel,
    SAFE_CAST(planned_distribution AS NUMERIC)
        AS planned_distribution,
    SAFE_CAST(actual_distribution AS NUMERIC)
        AS actual_distribution,
    SAFE_CAST(launch_budget AS NUMERIC)
        AS launch_budget,
    SAFE_CAST(first_30_day_sales AS NUMERIC)
        AS first_30_day_sales,
    SAFE_CAST(first_90_day_sales AS NUMERIC)
        AS first_90_day_sales,
    SAFE_CAST(first_90_day_units AS INT64)
        AS first_90_day_units,
    SAFE_CAST(launch_target_achievement AS NUMERIC)
        AS launch_target_achievement,
    INITCAP(TRIM(launch_status)) AS launch_status
FROM `your-project.Retail.product_launches`;

-- 3. Find missing and negative values
SELECT *
FROM `your-project.Retail.product_launches_stag`
WHERE
    launch_id IS NULL
    OR launch_id = ''
    OR product_id IS NULL
    OR product_id = ''
    OR launch_date IS NULL
    OR planned_distribution < 0
    OR actual_distribution < 0
    OR launch_budget < 0
    OR first_30_day_sales < 0
    OR first_90_day_sales < 0
    OR first_90_day_units < 0
    OR launch_target_achievement < 0;

-- 4. Find launches without a matching product or category
SELECT
    l.launch_id,
    l.product_id,
    l.launch_category,
    p.category_name
FROM `your-project.Retail.product_launches_stag` AS l
LEFT JOIN `your-project.Retail.product_master_cleaned` AS p
ON
    TRIM(l.product_id) = TRIM(p.product_id)
WHERE
    p.product_id IS NULL
    OR LOWER(TRIM(l.launch_category))
       != LOWER(TRIM(p.category_name));

-- 5. Separate launches with and without 90 days of history
SELECT
    launch_id,
    product_id,
    launch_date,
    DATE_DIFF(
        DATE '2026-11-30',
        launch_date,
        DAY
    ) AS days_since_launch,
    CASE
        WHEN DATE_DIFF(
            DATE '2026-11-30',
            launch_date,
            DAY
        ) >= 90
        THEN 'Mature - 90 day evaluation available'
        ELSE 'Immature - 90 day evaluation pending'
    END AS launch_maturity
FROM `your-project.Retail.product_launches_stag`;

-- 6. Add launch results and keep valid launches
CREATE OR REPLACE TABLE `your-project.Retail.product_launches_cleaned2`
AS
SELECT
    l.*,
    DATE_DIFF(
        DATE '2026-11-30',
        l.launch_date,
        DAY
    ) AS days_since_launch,
    SAFE_DIVIDE(
        l.actual_distribution,
        l.planned_distribution
    ) * 100 AS distribution_achievement_percentage,
    CASE
        WHEN DATE_DIFF(
            DATE '2026-11-30',
            l.launch_date,
            DAY
        ) >= 90
        THEN TRUE
        ELSE FALSE
    END AS eligible_for_90_day_evaluation,
    CASE
        WHEN DATE_DIFF(
            DATE '2026-11-30',
            l.launch_date,
            DAY
        ) >= 90
        THEN l.first_90_day_sales
        ELSE NULL
    END AS validated_90_day_sales
FROM `your-project.Retail.product_launches_stag` AS l
WHERE
    l.launch_id IS NOT NULL
    AND l.launch_id != ''
    AND l.product_id IS NOT NULL
    AND l.product_id != ''
    AND l.launch_date IS NOT NULL
    AND l.launch_date <= DATE '2026-11-30'
    AND l.planned_distribution >= 0
    AND l.actual_distribution >= 0
    AND l.launch_budget >= 0;

-- 7. Check the result
SELECT
    COUNT(*) AS total_launch_records,
    COUNT(DISTINCT launch_id) AS unique_launches,
    COUNT(DISTINCT product_id) AS unique_products,
    COUNTIF(eligible_for_90_day_evaluation) AS mature_launches,
    COUNTIF(NOT eligible_for_90_day_evaluation) AS immature_launches
FROM `your-project.Retail.product_launches_cleaned2`;
