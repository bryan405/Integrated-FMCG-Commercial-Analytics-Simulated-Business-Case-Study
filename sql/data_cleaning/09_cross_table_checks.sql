-- Checks across tables
-- Compare product codes across tables, and check tables, columns and row counts.
--
-- Reads:   All cleaned tables
-- Creates: None
--
-- Corrected copy of the project script. Not yet run in BigQuery; see README.md.
-- Replace your-project with your own Google Cloud project.

-- 1. Compare product code formats
WITH all_product_ids AS (
    SELECT
        'SALES' AS source_table,
        TRIM(CAST(product_id AS STRING)) AS product_id
    FROM `your-project.Retail.sales_transactions_view`
    UNION ALL
    SELECT
        'PROMOTIONS',
        TRIM(CAST(product_id AS STRING))
    FROM `your-project.Retail.promotions_cleaned2`
    UNION ALL
    SELECT
        'PRODUCT_LAUNCH',
        TRIM(CAST(product_id AS STRING))
    FROM `your-project.Retail.product_launches_cleaned2`
),
distinct_ids AS (
    SELECT DISTINCT
        source_table,
        product_id,
        REGEXP_EXTRACT(product_id, r'^([A-Za-z]+)') AS id_prefix,
        REGEXP_EXTRACT(product_id, r'(\d+)$') AS numeric_suffix
    FROM all_product_ids
    WHERE product_id IS NOT NULL
      AND product_id != ''
)
SELECT
    source_table,
    COUNT(*) AS unique_product_ids,
    COUNTIF(id_prefix IS NOT NULL) AS ids_with_prefix,
    COUNT(DISTINCT id_prefix) AS different_prefixes,
    COUNT(DISTINCT numeric_suffix) AS different_numeric_suffixes,
    COUNTIF(numeric_suffix IS NULL) AS invalid_numeric_suffixes,
    MIN(LENGTH(product_id)) AS shortest_id_length,
    MAX(LENGTH(product_id)) AS longest_id_length,
    ARRAY_AGG(DISTINCT id_prefix IGNORE NULLS) AS prefixes,
    ARRAY_AGG(DISTINCT product_id IGNORE NULLS LIMIT 10) AS example_ids
FROM distinct_ids
GROUP BY source_table
ORDER BY source_table;

-- 2. Match product codes with the product master, by row
WITH master_products AS (
    SELECT DISTINCT
        UPPER(TRIM(CAST(product_id AS STRING))) AS normalized_product_id
    FROM `your-project.Retail.product_master_final`
),
source_records AS (
    SELECT
        'PROMOTIONS' AS source_table,
        UPPER(TRIM(CAST(product_id AS STRING))) AS product_id
    FROM `your-project.Retail.promotions_cleaned2`
    UNION ALL
    SELECT
        'SALES',
        UPPER(TRIM(CAST(product_id AS STRING)))
    FROM `your-project.Retail.sales_transactions_view`
    UNION ALL
    SELECT
        'DISTRIBUTION',
        UPPER(TRIM(CAST(master_product_id AS STRING)))
    FROM `your-project.Retail.map_distribution_product`
    UNION ALL
    SELECT
        'PRODUCT_LAUNCH',
        UPPER(TRIM(CAST(product_id AS STRING)))
    FROM `your-project.Retail.product_launches_cleaned2`
),
checked AS (
    SELECT
        s.source_table,
        s.product_id,
        m.normalized_product_id AS master_product_id
    FROM source_records s
    LEFT JOIN master_products m
        ON s.product_id = m.normalized_product_id
)
SELECT
    source_table,
    COUNT(*) AS total_records,
    COUNTIF(master_product_id IS NOT NULL)
        AS matched_records,
    COUNTIF(master_product_id IS NULL)
        AS unmatched_records,
    ROUND(
        SAFE_DIVIDE(
            COUNTIF(master_product_id IS NOT NULL),
            COUNT(*)
        ) * 100,
        2
    ) AS match_percentage
FROM checked
GROUP BY source_table
ORDER BY source_table;

-- 3. Match product codes with the product master, by unique code
WITH product_keys AS (
    SELECT DISTINCT
        'PRODUCT_MASTER' AS source_table,
        product_id
    FROM `your-project.Retail.product_master_cleaned`
    WHERE product_id IS NOT NULL
    UNION ALL
    SELECT DISTINCT
        'SALES' AS source_table,
        product_id
    FROM `your-project.Retail.sales_transactions_view`
    WHERE product_id IS NOT NULL
    UNION ALL
    SELECT DISTINCT
        'DISTRIBUTION' AS source_table,
        product_id
    FROM `your-project.Retail.distribution_cleaned`
    WHERE product_id IS NOT NULL
    UNION ALL
    SELECT DISTINCT
        'PROMOTIONS' AS source_table,
        product_id
    FROM `your-project.Retail.promotions_cleaned2`
    WHERE product_id IS NOT NULL
    UNION ALL
    SELECT DISTINCT
        'PRODUCT_LAUNCH' AS source_table,
        product_id
    FROM `your-project.Retail.product_launches_cleaned2`
    WHERE product_id IS NOT NULL
    UNION ALL
    SELECT DISTINCT
        'SHELF_AUDIT' AS source_table,
        product_id
    FROM `your-project.Retail.shelf_audits_cleaned`
    WHERE product_id IS NOT NULL
),
master_products AS (
    SELECT DISTINCT product_id
    FROM product_keys
    WHERE source_table = 'PRODUCT_MASTER'
)
SELECT
    p.source_table,
    COUNT(DISTINCT p.product_id) AS total_unique_products,
    COUNT(DISTINCT m.product_id) AS matching_products,
    COUNT(DISTINCT p.product_id)
      - COUNT(DISTINCT m.product_id) AS unmatched_products,
    ROUND(
        SAFE_DIVIDE(
            COUNT(DISTINCT m.product_id),
            COUNT(DISTINCT p.product_id)
        ) * 100,
        2
    ) AS matching_percentage
FROM product_keys p
LEFT JOIN master_products m
    ON p.product_id = m.product_id
WHERE p.source_table != 'PRODUCT_MASTER'
GROUP BY p.source_table
ORDER BY matching_percentage DESC;

-- 4. Compare code lengths and examples
WITH all_ids AS (
    SELECT 'PRODUCT_MASTER' AS source_table, product_id
    FROM `your-project.Retail.product_master_cleaned`
    UNION ALL
    SELECT 'SALES', product_id
    FROM `your-project.Retail.sales_transactions_view`
    UNION ALL
    SELECT 'DISTRIBUTION', product_id
    FROM `your-project.Retail.distribution_cleaned`
    UNION ALL
    SELECT 'PROMOTIONS', product_id
    FROM `your-project.Retail.promotions_cleaned2`
    UNION ALL
    SELECT 'PRODUCT_LAUNCH', product_id
    FROM `your-project.Retail.product_launches_cleaned2`
    UNION ALL
    SELECT 'SHELF_AUDIT', product_id
    FROM `your-project.Retail.shelf_audits_cleaned`
)
SELECT
    source_table,
    COUNT(DISTINCT product_id) AS unique_ids,
    MIN(LENGTH(product_id)) AS shortest_id,
    MAX(LENGTH(product_id)) AS longest_id,
    COUNTIF(REGEXP_CONTAINS(product_id, r'^[0-9]+$'))
        AS numeric_ids,
    COUNTIF(REGEXP_CONTAINS(product_id, r'^[A-Za-z]+'))
        AS alphabetic_prefix_ids,
    ARRAY_AGG(
        DISTINCT product_id IGNORE NULLS
        LIMIT 15
    ) AS sample_ids
FROM all_ids
GROUP BY source_table
ORDER BY source_table;

-- 5. Count mapped distribution products
SELECT
    mapping_status,
    mapping_method,
    COUNT(*) AS total_records,
    COUNTIF(master_product_id IS NOT NULL)
        AS mapped_records,
    COUNTIF(master_product_id IS NULL)
        AS unmapped_records
FROM `your-project.Retail.map_distribution_product`
GROUP BY
    mapping_status,
    mapping_method
ORDER BY total_records DESC;

-- 6. List columns and data types
SELECT
    table_name,
    column_name,
    data_type
FROM `your-project.Retail.INFORMATION_SCHEMA.COLUMNS`
WHERE table_name IN (
    'product_master_final',
    'promotions_cleaned2',
    'sales_transactions_view',
    'product_launches_cleaned2'
)
ORDER BY
    table_name,
    ordinal_position;

-- 7. Check the columns of the eight final tables
SELECT
    table_name,
    COUNT(*) AS total_columns,
    STRING_AGG(
        CONCAT(
            column_name,
            ' (',
            data_type,
            ')'
        ),
        ', '
        ORDER BY ordinal_position
    ) AS column_details
FROM `your-project.Retail.INFORMATION_SCHEMA.COLUMNS`
WHERE table_name IN (
    'sales_transactions_view',
    'product_master_final',
    'map_distribution_product',
    'market_competitor_cleaned',
    'shopper_insights_cleaned',
    'shelf_audits_cleaned',
    'promotions_cleaned2',
    'product_launches_cleaned2'
)
GROUP BY table_name
ORDER BY table_name;

-- 8. Check that the eight final tables exist
SELECT
    table_name,
    table_type,
    creation_time
FROM `your-project.Retail.INFORMATION_SCHEMA.TABLES`
WHERE table_name IN (
    'sales_transactions_view',
    'product_master_final',
    'map_distribution_product',
    'market_competitor_cleaned',
    'shopper_insights_cleaned',
    'shelf_audits_cleaned',
    'promotions_cleaned2',
    'product_launches_cleaned2'
)
ORDER BY table_name;

-- 9. Count rows in each final table
SELECT 'SALES' AS table_name, COUNT(*) AS total_records
FROM `your-project.Retail.sales_transactions_view`
UNION ALL
SELECT 'PRODUCT_MASTER', COUNT(*)
FROM `your-project.Retail.product_master_final`
UNION ALL
SELECT 'DISTRIBUTION_MAPPING', COUNT(*)
FROM `your-project.Retail.map_distribution_product`
UNION ALL
SELECT 'MARKET_COMPETITOR', COUNT(*)
FROM `your-project.Retail.market_competitor_cleaned`
UNION ALL
SELECT 'SHOPPER_INSIGHTS', COUNT(*)
FROM `your-project.Retail.shopper_insights_cleaned`
UNION ALL
SELECT 'SHELF_AUDITS', COUNT(*)
FROM `your-project.Retail.shelf_audits_cleaned`
UNION ALL
SELECT 'PROMOTIONS', COUNT(*)
FROM `your-project.Retail.promotions_cleaned2`
UNION ALL
SELECT 'PRODUCT_LAUNCHES', COUNT(*)
FROM `your-project.Retail.product_launches_cleaned2`;

-- 10. Check the product master key
SELECT
    COUNT(*) AS total_records,
    COUNT(DISTINCT product_id) AS unique_product_ids,
    COUNTIF(product_id IS NULL) AS null_product_ids,
    COUNT(*) - COUNT(DISTINCT product_id)
        AS potential_duplicate_records,
    ROUND(
        SAFE_DIVIDE(
            COUNT(DISTINCT product_id),
            COUNT(*)
        ) * 100,
        2
    ) AS uniqueness_percentage
FROM `your-project.Retail.product_master_final`;
