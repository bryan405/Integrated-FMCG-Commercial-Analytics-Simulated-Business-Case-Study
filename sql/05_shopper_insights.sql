-- Shopper insights
-- Clean survey answers and check that scores are from 1 to 5.
--
-- Reads:   shopper_insights
-- Creates: shopper_insights_staging, shopper_insights_cleaned
--
-- Corrected copy of the project script. Not yet run in BigQuery; see README.md.
-- Replace your-project with your own Google Cloud project.

-- 1. Look at the source rows
SELECT * FROM `your-project.Retail.shopper_insights` LIMIT 1000;

-- 2. Set formats and data types
CREATE OR REPLACE TABLE `your-project.Retail.shopper_insights_staging`
AS
SELECT
    TRIM(CAST(survey_response_id AS STRING))
        AS survey_response_id,
    SAFE_CAST(survey_date AS DATE) AS survey_date,
    UPPER(TRIM(country_id)) AS country_id,
    TRIM(CAST(store_id AS STRING)) AS store_id,
    UPPER(TRIM(channel_id)) AS channel_id,
    UPPER(TRIM(category_id)) AS category_id,
    UPPER(TRIM(brand_id)) AS brand_id,
    INITCAP(TRIM(age_group)) AS age_group,
    INITCAP(TRIM(shopper_gender)) AS shopper_gender,
    INITCAP(TRIM(income_segment)) AS income_segment,
    INITCAP(TRIM(purchase_frequency)) AS purchase_frequency,
    INITCAP(TRIM(preferred_brand)) AS preferred_brand,
    INITCAP(TRIM(purchase_driver)) AS purchase_driver,
    SAFE_CAST(price_sensitivity_score AS NUMERIC)
        AS price_sensitivity_score,
    SAFE_CAST(brand_satisfaction_score AS NUMERIC)
        AS brand_satisfaction_score,
    SAFE_CAST(purchase_intent_score AS NUMERIC)
        AS purchase_intent_score,
    SAFE_CAST(competitor_switching AS BOOL)
        AS competitor_switching,
    SAFE_CAST(promotion_influence AS BOOL)
        AS promotion_influence
FROM `your-project.Retail.shopper_insights`;

-- 3. Find missing values and scores outside 1 to 5
SELECT *
FROM `your-project.Retail.shopper_insights_staging`
WHERE
    survey_response_id IS NULL
    OR survey_date IS NULL
    OR price_sensitivity_score NOT BETWEEN 1 AND 5
    OR brand_satisfaction_score NOT BETWEEN 1 AND 5
    OR purchase_intent_score NOT BETWEEN 1 AND 5;

-- 4. Check the purchase frequency labels
SELECT
    purchase_frequency,
    COUNT(*) AS responses
FROM `your-project.Retail.shopper_insights_staging`
GROUP BY purchase_frequency
ORDER BY responses DESC;

-- 5. Find repeated survey answers
SELECT
    survey_response_id,
    COUNT(*) AS duplicate_count
FROM `your-project.Retail.shopper_insights_staging`
GROUP BY survey_response_id
HAVING COUNT(*) > 1;

-- 6. Keep valid answers
CREATE OR REPLACE TABLE `your-project.Retail.shopper_insights_cleaned`
AS
SELECT *
FROM `your-project.Retail.shopper_insights_staging`
WHERE
    survey_response_id IS NOT NULL
    AND survey_date IS NOT NULL
    AND country_id IS NOT NULL
    AND category_id IS NOT NULL
    AND price_sensitivity_score BETWEEN 1 AND 5
    AND brand_satisfaction_score BETWEEN 1 AND 5
    AND purchase_intent_score BETWEEN 1 AND 5;
