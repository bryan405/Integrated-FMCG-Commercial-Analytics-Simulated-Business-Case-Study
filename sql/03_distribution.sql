-- Distribution
-- Clean distribution checks and compare product codes with the product master.
--
-- Reads:   distribution, product_master_cleaned
-- Creates: distribution_staging_table, distribution_cleaned, distribution_cleaned_1, map_distribution_product
--
-- Corrected copy of the project script. Not yet run in BigQuery; see README.md.
-- Replace your-project with your own Google Cloud project.

-- 1. Look at the source rows
SELECT * FROM `your-project.Retail.distribution` LIMIT 1000;

-- 2. Set formats and data types
CREATE OR REPLACE TABLE `your-project.Retail.distribution_staging_table`
AS
SELECT
    TRIM(CAST(distribution_id AS STRING)) AS distribution_id,
    SAFE_CAST(reporting_month AS DATE) AS reporting_month,
    UPPER(TRIM(country_id)) AS country_id,
    TRIM(CAST(store_id AS STRING)) AS store_id,
    TRIM(CAST(product_id AS STRING)) AS product_id,
    UPPER(TRIM(channel_id)) AS channel_id,
    SAFE_CAST(store_eligible AS BOOL) AS store_eligible,
    SAFE_CAST(product_listed AS BOOL) AS product_listed,
    SAFE_CAST(product_available AS BOOL) AS product_available,
    SAFE_CAST(weighted_distribution AS NUMERIC)
        AS weighted_distribution,
    SAFE_CAST(numeric_distribution AS NUMERIC)
        AS numeric_distribution,
    SAFE_CAST(out_of_stock_days AS INT64) AS out_of_stock_days,
    SAFE_CAST(inventory_units AS INT64) AS inventory_units,
    INITCAP(TRIM(distribution_status)) AS distribution_status
FROM `your-project.Retail.distribution`;

-- 3. Find missing values and impossible percentages or days
SELECT *
FROM `your-project.Retail.distribution_staging_table`
WHERE
    reporting_month IS NULL
    OR product_id IS NULL
    OR store_id IS NULL
    OR numeric_distribution NOT BETWEEN 0 AND 100
    OR weighted_distribution NOT BETWEEN 0 AND 100
    OR out_of_stock_days < 0
    OR inventory_units < 0
    OR out_of_stock_days >
       EXTRACT(DAY FROM LAST_DAY(reporting_month));

-- 4. Find repeated distribution IDs
SELECT
    distribution_id,
    COUNT(*) AS duplicate_count
FROM `your-project.Retail.distribution_staging_table`
GROUP BY distribution_id
HAVING COUNT(*) > 1;

-- 5. Find more than one row for a store, product and month
SELECT
    reporting_month,
    store_id,
    product_id,
    COUNT(*) AS record_count
FROM `your-project.Retail.distribution_staging_table`
GROUP BY
    reporting_month, store_id, product_id
HAVING COUNT(*) > 1;

-- 6. Keep valid rows dated on the first day of a month
CREATE OR REPLACE TABLE `your-project.Retail.distribution_cleaned`
AS
SELECT
    *
FROM `your-project.Retail.distribution_staging_table`
WHERE distribution_id IS NOT NULL
  AND reporting_month IS NOT NULL
  AND EXTRACT(DAY FROM reporting_month) = 1
  AND store_eligible IS NOT NULL
  AND product_listed IS NOT NULL
  AND product_available IS NOT NULL
  AND numeric_distribution BETWEEN 0 AND 100
  AND weighted_distribution BETWEEN 0 AND 100
  AND out_of_stock_days BETWEEN 0 AND EXTRACT(DAY FROM LAST_DAY(reporting_month))
  AND inventory_units >= 0;

-- 7. Keep only rows with a matching product.
-- With the original files this table is empty, because the code formats differ
CREATE OR REPLACE TABLE `your-project.Retail.distribution_cleaned_1`
AS
SELECT
  d.*
FROM `your-project.Retail.distribution_cleaned` AS d
INNER JOIN `your-project.Retail.product_master_cleaned` AS p
ON
  d.product_id = p.product_id
WHERE
  d.distribution_id IS NOT NULL
  AND d.reporting_month IS NOT NULL
  AND EXTRACT(DAY FROM d.reporting_month) = 1
  AND d.store_eligible IS NOT NULL
  AND d.product_listed IS NOT NULL
  AND d.product_available IS NOT NULL
  AND d.numeric_distribution BETWEEN 0 AND 100
  AND d.weighted_distribution BETWEEN 0 AND 100
  AND d.out_of_stock_days BETWEEN 0
      AND EXTRACT(DAY FROM LAST_DAY(d.reporting_month))
  AND d.inventory_units >= 0;

-- 8. Compare distribution codes with SKU codes
SELECT
    d.product_id AS distribution_product_id,
    p.product_id AS master_product_id,
    p.sku_code,
    p.product_name,
    CASE
        WHEN p.sku_code IS NOT NULL
        THEN 'SKU_MATCH'
        ELSE 'NO_MATCH'
    END AS match_status
FROM `your-project.Retail.distribution_cleaned` d
LEFT JOIN `your-project.Retail.product_master_cleaned` p
ON TRIM(UPPER(d.product_id)) =
   TRIM(UPPER(p.sku_code))
GROUP BY
    d.product_id,
    p.product_id,
    p.sku_code,
    p.product_name,
    match_status
ORDER BY d.product_id;

-- 9. Compare codes by number only
WITH distribution_ids AS (
    SELECT DISTINCT
        product_id AS distribution_product_id,
        SAFE_CAST(
            REGEXP_EXTRACT(product_id, r'PRD-(\d+)')
            AS INT64
        ) AS product_number
    FROM `your-project.Retail.distribution_cleaned`
),
master_ids AS (
    SELECT DISTINCT
        product_id AS master_product_id,
        sku_code,
        product_name,
        brand_name,
        category_name,
        SAFE_CAST(
            REGEXP_EXTRACT(product_id, r'PRD-(\d+)')
            AS INT64
        ) AS product_number
    FROM `your-project.Retail.product_master_cleaned`
)
SELECT
    d.distribution_product_id,
    m.master_product_id,
    m.sku_code,
    m.product_name,
    m.brand_name,
    m.category_name,
    CASE
        WHEN m.master_product_id IS NOT NULL
            THEN 'POTENTIAL_FORMAT_MATCH'
        ELSE 'NO_MATCH'
    END AS match_status
FROM distribution_ids d
LEFT JOIN master_ids m
    ON d.product_number = m.product_number
ORDER BY d.distribution_product_id;

-- 10. Record the possible matches.
-- A matching number does not prove that it is the same product
CREATE OR REPLACE TABLE `your-project.Retail.map_distribution_product` AS
SELECT DISTINCT
    d.product_id AS source_product_id,
    m.product_id AS master_product_id,
    m.sku_code,
    'NUMERIC_ID_NORMALIZATION' AS mapping_method,
    CASE
        WHEN m.product_id IS NULL THEN 'NO_MATCH'
        ELSE 'FORMAT_MATCH_NOT_CONFIRMED'
    END AS mapping_status,
    CURRENT_TIMESTAMP() AS mapping_date
FROM `your-project.Retail.distribution_cleaned` d
LEFT JOIN `your-project.Retail.product_master_cleaned` m
    ON SAFE_CAST(
        REGEXP_EXTRACT(d.product_id, r'PRD-(\d+)')
        AS INT64
    ) =
    SAFE_CAST(
        REGEXP_EXTRACT(m.product_id, r'PRD-(\d+)')
        AS INT64
    );

-- 11. Count mapped products
SELECT
    mapping_status,
    COUNT(*) AS total_records,
    COUNT(DISTINCT source_product_id) AS unique_source_products,
    COUNT(DISTINCT master_product_id) AS unique_master_products
FROM `your-project.Retail.map_distribution_product`
GROUP BY mapping_status;

-- 12. Check that the mapping is one to one
SELECT
    COUNT(*) AS total_mapping_records,
    COUNT(DISTINCT source_product_id)
        AS unique_source_products,
    COUNT(DISTINCT master_product_id)
        AS unique_master_products,
    COUNT(*) - COUNT(DISTINCT source_product_id)
        AS duplicate_source_mappings,
    COUNT(*) - COUNT(DISTINCT master_product_id)
        AS duplicate_master_mappings,
    COUNTIF(mapping_status IS NULL)
        AS missing_mapping_status
FROM `your-project.Retail.map_distribution_product`;

-- 13. Find source products with more than one master product
SELECT
    source_product_id,
    COUNT(DISTINCT master_product_id)
        AS mapped_master_products,
    STRING_AGG(
        DISTINCT master_product_id,
        ', '
    ) AS master_product_ids
FROM `your-project.Retail.map_distribution_product`
GROUP BY source_product_id
HAVING COUNT(DISTINCT master_product_id) > 1;

-- 14. Find master products with more than one source product
SELECT
    master_product_id,
    COUNT(DISTINCT source_product_id)
        AS source_products,
    STRING_AGG(
        DISTINCT source_product_id,
        ', '
    ) AS source_product_ids
FROM `your-project.Retail.map_distribution_product`
GROUP BY master_product_id
HAVING COUNT(DISTINCT source_product_id) > 1;
