-- Market and competitors
-- Clean competitor estimates and check that market shares total 100%.
--
-- Reads:   market_comptitor (spelled this way in the project)
-- Creates: market_competitor, market_competitor_cleaned
--
-- Corrected copy of the project script. Not yet run in BigQuery; see README.md.
-- Replace your-project with your own Google Cloud project.

-- 1. Look at the source rows
SELECT * FROM `your-project.Retail.market_comptitor` LIMIT 1000;

-- 2. Set formats and data types
CREATE OR REPLACE TABLE `your-project.Retail.market_competitor`
AS
SELECT
    TRIM(CAST(competitor_record_id AS STRING))
        AS competitor_record_id,
    SAFE_CAST(reporting_month AS DATE) AS reporting_month,
    UPPER(TRIM(country_id)) AS country_id,
    UPPER(TRIM(channel_id)) AS channel_id,
    UPPER(TRIM(category_id)) AS category_id,
    UPPER(TRIM(brand_id)) AS brand_id,
    INITCAP(TRIM(brand_name)) AS brand_name,
    INITCAP(TRIM(brand_type)) AS brand_type,
    SAFE_CAST(estimated_sales_value AS NUMERIC)
        AS estimated_sales_value,
    SAFE_CAST(estimated_sales_volume AS NUMERIC)
        AS estimated_sales_volume,
    SAFE_CAST(market_share_value AS NUMERIC)
        AS market_share_value,
    SAFE_CAST(market_share_volume AS NUMERIC)
        AS market_share_volume,
    SAFE_CAST(average_selling_price AS NUMERIC)
        AS average_selling_price,
    SAFE_CAST(distribution_reach AS NUMERIC)
        AS distribution_reach,
    SAFE_CAST(competitor_promotion_rate AS NUMERIC)
        AS competitor_promotion_rate,
    INITCAP(TRIM(market_source)) AS market_source
FROM `your-project.Retail.market_comptitor`;

-- 3. Find missing and out-of-range values
SELECT *
FROM `your-project.Retail.market_competitor`
WHERE
    competitor_record_id IS NULL
    OR reporting_month IS NULL
    OR country_id IS NULL
    OR category_id IS NULL
    OR brand_id IS NULL
    OR estimated_sales_value < 0
    OR estimated_sales_volume < 0
    OR market_share_value NOT BETWEEN 0 AND 100
    OR market_share_volume NOT BETWEEN 0 AND 100
    OR average_selling_price < 0
    OR distribution_reach NOT BETWEEN 0 AND 100
    OR competitor_promotion_rate NOT BETWEEN 0 AND 100;

-- 4. Find groups where market shares do not total 100, with a tolerance of 1
SELECT
    reporting_month,
    country_id,
    channel_id,
    category_id,
    SUM(market_share_value) AS total_value_share,
    SUM(market_share_volume) AS total_volume_share
FROM `your-project.Retail.market_competitor`
GROUP BY
    reporting_month,
    country_id,
    channel_id,
    category_id
HAVING
    ABS(SUM(market_share_value) - 100) > 1
    OR ABS(SUM(market_share_volume) - 100) > 1;

-- 5. Keep valid rows
CREATE OR REPLACE TABLE `your-project.Retail.market_competitor_cleaned`
AS
SELECT *
FROM `your-project.Retail.market_competitor`
WHERE
    competitor_record_id IS NOT NULL
    AND reporting_month IS NOT NULL
    AND country_id IS NOT NULL
    AND category_id IS NOT NULL
    AND brand_id IS NOT NULL
    AND estimated_sales_value >= 0
    AND estimated_sales_volume >= 0
    AND market_share_value BETWEEN 0 AND 100
    AND market_share_volume BETWEEN 0 AND 100
    AND average_selling_price >= 0
    AND distribution_reach BETWEEN 0 AND 100
    AND competitor_promotion_rate BETWEEN 0 AND 100;
