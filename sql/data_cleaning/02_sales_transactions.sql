-- Sales transactions
-- Clean sales and confirm that the financial figures add up.
--
-- Reads:   sales_transactions, product_master_cleaned
-- Creates: sales_transactions_stag, sales_transactions_cleaned, sales_transactions_view, sales_transactions_cleaned2
--
-- Corrected copy of the project script. Not yet run in BigQuery; see README.md.
-- Replace your-project with your own Google Cloud project.

-- 1. Look at the source rows
SELECT * FROM `your-project.Retail.sales_transactions` LIMIT 1000;

-- 2. Set formats and data types
CREATE OR REPLACE TABLE `your-project.Retail.sales_transactions_stag`
AS
SELECT
    TRIM(CAST(transaction_id AS STRING)) AS transaction_id,
    SAFE_CAST(transaction_date AS DATE) AS transaction_date,
    UPPER(TRIM(country_id)) AS country_id,
    TRIM(CAST(store_id AS STRING)) AS store_id,
    TRIM(CAST(product_id AS STRING)) AS product_id,
    UPPER(TRIM(channel_id)) AS channel_id,
    SAFE_CAST(units_sold AS INT64) AS units_sold,
    SAFE_CAST(unit_price AS NUMERIC) AS unit_price,
    SAFE_CAST(gross_sales AS NUMERIC) AS gross_sales,
    SAFE_CAST(discount_amount AS NUMERIC) AS discount_amount,
    SAFE_CAST(net_sales AS NUMERIC) AS net_sales,
    SAFE_CAST(cost_of_goods_sold AS NUMERIC) AS cost_of_goods_sold,
    SAFE_CAST(gross_profit AS NUMERIC) AS gross_profit,
    UPPER(TRIM(currency_code)) AS currency_code,
    SAFE_CAST(exchange_rate_to_usd AS NUMERIC)
        AS exchange_rate_to_usd,
    SAFE_CAST(net_sales_usd AS NUMERIC) AS net_sales_usd
FROM `your-project.Retail.sales_transactions`;

-- 3. Count missing and invalid values
SELECT
    COUNT(*) AS total_records,
    COUNTIF(transaction_id IS NULL OR transaction_id = '')
        AS missing_transaction_id,
    COUNTIF(transaction_date IS NULL)
        AS missing_transaction_date,
    COUNTIF(product_id IS NULL OR product_id = '')
        AS missing_product_id,
    COUNTIF(store_id IS NULL OR store_id = '')
        AS missing_store_id,
    COUNTIF(units_sold IS NULL OR units_sold <= 0)
        AS invalid_units,
    COUNTIF(unit_price IS NULL OR unit_price < 0)
        AS invalid_unit_price,
    COUNTIF(gross_sales IS NULL OR gross_sales < 0)
        AS invalid_gross_sales,
    COUNTIF(discount_amount IS NULL OR discount_amount < 0)
        AS invalid_discount,
    COUNTIF(net_sales IS NULL OR net_sales < 0)
        AS invalid_net_sales,
    COUNTIF(cost_of_goods_sold IS NULL OR cost_of_goods_sold < 0)
        AS invalid_cogs,
    COUNTIF(gross_profit IS NULL)
        AS missing_gross_profit
FROM `your-project.Retail.sales_transactions_stag`;

-- 4. Find rows where sales, discount, cost and profit do not add up
SELECT
    transaction_id,
    units_sold,
    unit_price,
    gross_sales,
    discount_amount,
    net_sales,
    cost_of_goods_sold,
    gross_profit,
    gross_sales - (units_sold * unit_price)
        AS gross_sales_difference,
    net_sales - (gross_sales - discount_amount)
        AS net_sales_difference,
    gross_profit - (net_sales - cost_of_goods_sold)
        AS gross_profit_difference
FROM `your-project.Retail.sales_transactions_stag`
WHERE
    ABS(gross_sales - (units_sold * unit_price)) > 0.02
    OR ABS(net_sales - (gross_sales - discount_amount)) > 0.02
    OR ABS(gross_profit - (net_sales - cost_of_goods_sold)) > 0.02;

-- 5. Find repeated transactions
SELECT
    transaction_id,
    COUNT(*) AS duplicate_count
FROM `your-project.Retail.sales_transactions_stag`
GROUP BY transaction_id
HAVING COUNT(*) > 1;

-- 6. Find sales without a matching product
SELECT
    s.product_id,
    COUNT(*) AS affected_sales_records
FROM `your-project.Retail.sales_transactions_stag` s
LEFT JOIN `your-project.Retail.product_master_cleaned` p
ON s.product_id = p.product_id
WHERE p.product_id IS NULL
GROUP BY s.product_id;

-- 7. Keep valid sales in the reporting period
CREATE OR REPLACE TABLE `your-project.Retail.sales_transactions_cleaned`
AS
SELECT
    s.*
FROM `your-project.Retail.sales_transactions_stag` AS s
WHERE
    s.transaction_id IS NOT NULL
    AND s.transaction_date IS NOT NULL
    AND s.units_sold > 0
    AND s.unit_price >= 0
    AND s.gross_sales >= 0
    AND s.discount_amount >= 0
    AND s.net_sales >= 0
    AND s.cost_of_goods_sold >= 0
    AND s.gross_profit IS NOT NULL
    AND ABS(s.net_sales - (s.gross_sales - s.discount_amount)) <= 0.02
    AND ABS(s.gross_profit - (s.net_sales - s.cost_of_goods_sold)) <= 0.02
    AND s.transaction_date BETWEEN DATE '2023-12-01'
                               AND DATE '2026-11-30';

-- 8. Check totals and dates
SELECT
    COUNT(*) AS total_cleaned_records,
    COUNT(DISTINCT transaction_id) AS unique_transactions,
    MIN(transaction_date) AS earliest_transaction,
    MAX(transaction_date) AS latest_transaction,
    SUM(gross_sales) AS total_gross_sales,
    SUM(discount_amount) AS total_discounts,
    SUM(net_sales) AS total_net_sales,
    SUM(gross_profit) AS total_gross_profit
FROM `your-project.Retail.sales_transactions_cleaned`;

-- 9. The same rules as a view. The first Power BI model read this view
CREATE OR REPLACE VIEW `your-project.Retail.sales_transactions_view`
AS
SELECT
    s.*
FROM `your-project.Retail.sales_transactions_stag` AS s
WHERE
    s.transaction_id IS NOT NULL
    AND s.transaction_date IS NOT NULL
    AND s.units_sold > 0
    AND s.unit_price >= 0
    AND s.gross_sales >= 0
    AND s.discount_amount >= 0
    AND s.net_sales >= 0
    AND s.cost_of_goods_sold >= 0
    AND s.gross_profit IS NOT NULL
    AND ABS(s.net_sales - (s.gross_sales - s.discount_amount)) <= 0.02
    AND ABS(s.gross_profit - (s.net_sales - s.cost_of_goods_sold)) <= 0.02
    AND s.transaction_date BETWEEN DATE '2023-12-01'
                               AND DATE '2026-11-30';

-- 10. Keep only sales with a matching product.
-- With the original files this table is empty, because no sales code matches the product master
CREATE OR REPLACE TABLE `your-project.Retail.sales_transactions_cleaned2`
AS
SELECT
    s.*
FROM `your-project.Retail.sales_transactions_stag` s
INNER JOIN `your-project.Retail.product_master_cleaned` p
ON
    s.product_id = p.product_id
WHERE
    s.transaction_id IS NOT NULL
    AND s.transaction_date IS NOT NULL
    AND s.units_sold > 0
    AND s.unit_price >= 0
    AND s.gross_sales >= 0
    AND s.discount_amount >= 0
    AND s.net_sales >= 0
    AND s.cost_of_goods_sold >= 0
    AND s.gross_profit IS NOT NULL
    AND ABS(
        s.net_sales - (s.gross_sales - s.discount_amount)
    ) <= 0.02
    AND ABS(
        s.gross_profit - (s.net_sales - s.cost_of_goods_sold)
    ) <= 0.02
    AND s.transaction_date BETWEEN DATE '2023-12-01'
                               AND DATE '2026-11-30';
