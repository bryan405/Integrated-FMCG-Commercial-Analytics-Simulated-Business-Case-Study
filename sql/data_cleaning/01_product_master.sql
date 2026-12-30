-- Product master
-- Keep one complete row for each product.
--
-- Reads:   product_master_cleaned
-- Creates: product_master_final
--
-- Corrected copy of the project script. Not yet run in BigQuery; see README.md.
-- Replace your-project with your own Google Cloud project.

-- 1. Look at product codes, brands and categories
SELECT
    product_id,
    sku_code,
    product_name,
    brand_id,
    brand_name,
    category_id,
    category_name
FROM `your-project.Retail.product_master_cleaned`
ORDER BY product_id
LIMIT 30;

-- 2. Find repeated product codes
SELECT
    product_id,
    COUNT(*) AS record_count
FROM `your-project.Retail.product_master_cleaned`
GROUP BY product_id
HAVING COUNT(*) > 1;

-- 3. Keep the most complete row for each product code
CREATE OR REPLACE TABLE `your-project.Retail.product_master_final` AS
WITH standardized AS (
    SELECT
        *,
        NULLIF(TRIM(product_id), '') AS standardized_product_id
    FROM `your-project.Retail.product_master_cleaned`
),
ranked AS (
    SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY standardized_product_id
            ORDER BY
                (
                    IF(product_name IS NOT NULL, 1, 0) +
                    IF(sku_code IS NOT NULL, 1, 0) +
                    IF(brand_id IS NOT NULL, 1, 0) +
                    IF(brand_name IS NOT NULL, 1, 0) +
                    IF(category_id IS NOT NULL, 1, 0) +
                    IF(category_name IS NOT NULL, 1, 0)
                ) DESC
        ) AS duplicate_rank
    FROM standardized
)
SELECT
    * EXCEPT (
        standardized_product_id,
        duplicate_rank
    )
    REPLACE (
        standardized_product_id AS product_id
    )
FROM ranked
WHERE standardized_product_id IS NOT NULL
  AND duplicate_rank = 1;

-- 4. Check the result
SELECT
    COUNT(*) AS total_records,
    COUNT(DISTINCT product_id) AS unique_products,
    COUNTIF(product_id IS NULL) AS null_product_ids
FROM `your-project.Retail.product_master_final`;

-- 5. Find product numbers used more than once
SELECT
    SAFE_CAST(
        REGEXP_EXTRACT(TRIM(product_id), r'(\d+)$')
        AS INT64
    ) AS numeric_suffix,
    COUNT(*) AS master_records,
    STRING_AGG(
        DISTINCT product_id,
        ', '
    ) AS product_ids
FROM `your-project.Retail.product_master_final`
GROUP BY numeric_suffix
HAVING COUNT(*) > 1;
