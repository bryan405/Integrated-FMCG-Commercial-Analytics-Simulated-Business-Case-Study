-- Shelf audits
-- Clean store audits and find results that contradict each other.
--
-- Reads:   shelf_audits, product_master_cleaned
-- Creates: shelf_audits_staging, shelf_audits_cleaned
--
-- Corrected copy of the project script. Not yet run in BigQuery; see README.md.
-- Replace your-project with your own Google Cloud project.

-- 1. Look at the source rows
SELECT * FROM `your-project.Retail.shelf_audits` LIMIT 1000;

-- 2. Set formats and data types
CREATE OR REPLACE TABLE `your-project.Retail.shelf_audits_staging`
AS
SELECT
    TRIM(CAST(audit_id AS STRING)) AS audit_id,
    SAFE_CAST(audit_date AS DATE) AS audit_date,
    UPPER(TRIM(country_id)) AS country_id,
    TRIM(CAST(store_id AS STRING)) AS store_id,
    UPPER(TRIM(channel_id)) AS channel_id,
    TRIM(CAST(product_id AS STRING)) AS product_id,
    UPPER(TRIM(brand_id)) AS brand_id,
    INITCAP(TRIM(brand_type)) AS brand_type,
    UPPER(TRIM(category_id)) AS category_id,
    INITCAP(TRIM(shelf_position)) AS shelf_position,
    INITCAP(TRIM(shelf_level)) AS shelf_level,
    SAFE_CAST(facings AS INT64) AS facings,
    SAFE_CAST(shelf_share_percentage AS NUMERIC)
        AS shelf_share_percentage,
    SAFE_CAST(price_tag_present AS BOOL) AS price_tag_present,
    SAFE_CAST(promotional_display AS BOOL) AS promotional_display,
    SAFE_CAST(product_on_shelf AS BOOL) AS product_on_shelf,
    SAFE_CAST(out_of_stock AS BOOL) AS out_of_stock,
    SAFE_CAST(planogram_compliance AS NUMERIC)
        AS planogram_compliance,
    SAFE_CAST(execution_score AS NUMERIC) AS execution_score
FROM `your-project.Retail.shelf_audits`;

-- 3. Find missing and out-of-range values
SELECT *
FROM `your-project.Retail.shelf_audits_staging`
WHERE
    audit_id IS NULL
    OR audit_date IS NULL
    OR store_id IS NULL
    OR brand_id IS NULL
    OR facings < 0
    OR shelf_share_percentage NOT BETWEEN 0 AND 100
    OR planogram_compliance NOT BETWEEN 0 AND 100
    OR execution_score NOT BETWEEN 0 AND 100;

-- 4. Find contradictions, such as a missing product that has facings
SELECT *
FROM `your-project.Retail.shelf_audits_staging`
WHERE
    (product_on_shelf = FALSE AND facings > 0)
    OR (product_on_shelf = TRUE AND facings = 0)
    OR (out_of_stock = TRUE AND product_on_shelf = TRUE);

-- 5. Find own-brand audits without a matching product
SELECT
    s.audit_id,
    s.product_id,
    s.brand_id,
    s.brand_type
FROM `your-project.Retail.shelf_audits_staging` s
LEFT JOIN `your-project.Retail.product_master_cleaned` p
ON s.product_id = p.product_id
WHERE
    LOWER(s.brand_type) = 'nestlé'
    AND p.product_id IS NULL;

-- 6. Keep valid audits
CREATE OR REPLACE TABLE `your-project.Retail.shelf_audits_cleaned`
AS
SELECT *
FROM `your-project.Retail.shelf_audits_staging`
WHERE
    audit_id IS NOT NULL
    AND audit_date IS NOT NULL
    AND store_id IS NOT NULL
    AND brand_id IS NOT NULL
    AND facings >= 0
    AND shelf_share_percentage BETWEEN 0 AND 100
    AND planogram_compliance BETWEEN 0 AND 100
    AND execution_score BETWEEN 0 AND 100;
