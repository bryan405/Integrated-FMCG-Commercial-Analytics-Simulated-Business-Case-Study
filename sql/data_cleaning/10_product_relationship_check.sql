-- Automated product relationship check
-- Build one query that matches every table with the product master.
-- Run this file by itself, because DECLARE must be the first statement.
--
-- Reads:   All final tables with a product code
-- Creates: None
--
-- Corrected copy of the project script. Not yet run in BigQuery; see README.md.
-- Replace your-project with your own Google Cloud project.

-- 1. Declare the query text
DECLARE source_union STRING;

-- 2. Collect each table with a product code
-- STEP 1: Identify available product identifier columns
SET source_union = (
    SELECT STRING_AGG(
        FORMAT(
            """
            SELECT
                '%s' AS source_table,
                TRIM(CAST(`%s` AS STRING)) AS product_id
            FROM `your-project.Retail.%s`
            """,
            t.table_name,
            t.key_column,
            t.table_name
        ),
        '\nUNION ALL\n'
    )
    FROM (
        SELECT
            table_name,
            CASE
                WHEN table_name = 'map_distribution_product'
                    THEN 'master_product_id'
                ELSE 'product_id'
            END AS key_column
        FROM UNNEST([
            'sales_transactions_view',
            'map_distribution_product',
            'market_competitor_cleaned',
            'shopper_insights_cleaned',
            'shelf_audits_cleaned',
            'promotions_cleaned2',
            'product_launches_cleaned2'
        ]) AS table_name
    ) t
    INNER JOIN `your-project.Retail.INFORMATION_SCHEMA.COLUMNS` c
    ON t.table_name = c.table_name
       AND t.key_column = c.column_name
);

-- 3. Stop if no table was found
ASSERT source_union IS NOT NULL
AS 'No compatible product identifier columns were found.';

-- 4. Match every product code with the product master
-- STEP 2: Compare source identifiers with Product Master
EXECUTE IMMEDIATE FORMAT("""
WITH master_products AS (
    SELECT
        UPPER(TRIM(CAST(product_id AS STRING))) AS product_id
    FROM `your-project.Retail.product_master_final`
    WHERE product_id IS NOT NULL
      AND TRIM(CAST(product_id AS STRING)) != ''
    GROUP BY product_id
),
source_records AS (
    %s
),
checked AS (
    SELECT
        s.source_table,
        s.product_id,
        m.product_id AS matched_product_id
    FROM source_records s
    LEFT JOIN master_products m
        ON UPPER(s.product_id) = m.product_id
)
SELECT
    source_table,
    COUNT(*) AS total_records,
    COUNTIF(
        product_id IS NULL OR product_id = ''
    ) AS missing_product_ids,
    COUNTIF(
        matched_product_id IS NOT NULL
    ) AS matched_records,
    COUNTIF(
        product_id IS NOT NULL
        AND product_id != ''
        AND matched_product_id IS NULL
    ) AS unmatched_records,
    ROUND(
        SAFE_DIVIDE(
            COUNTIF(matched_product_id IS NOT NULL),
            COUNT(*)
        ) * 100,
        2
    ) AS match_percentage,
    COUNT(DISTINCT product_id)
        AS distinct_source_product_ids
FROM checked
GROUP BY source_table
ORDER BY source_table
""", source_union);
