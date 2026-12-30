-- Loads the CSV files that the analysis queries use.
-- {data} is replaced by the data folder when python/run_sql_analysis.py runs.
-- A reporting year runs from December to November. Year 3 is December 2025 to November 2026.

CREATE OR REPLACE VIEW products    AS SELECT * FROM read_csv('{data}/product_master_conformed.csv');
CREATE OR REPLACE VIEW stores      AS SELECT * FROM read_csv('{data}/store_reference_conformed.csv');
CREATE OR REPLACE VIEW markets     AS SELECT * FROM read_csv('{data}/market_reference_conformed.csv');
CREATE OR REPLACE VIEW channels    AS SELECT * FROM read_csv('{data}/channel_reference_conformed.csv');
CREATE OR REPLACE VIEW categories  AS SELECT * FROM read_csv('{data}/category_reference_conformed.csv');
CREATE OR REPLACE VIEW promotions  AS SELECT * FROM read_csv('{data}/promotions_conformed.csv');
CREATE OR REPLACE VIEW launches    AS SELECT * FROM read_csv('{data}/product_launches_conformed.csv');
CREATE OR REPLACE VIEW shoppers    AS SELECT * FROM read_csv('{data}/shopper_insights_conformed.csv');

CREATE OR REPLACE VIEW sales AS
SELECT
    *,
    gross_profit * exchange_rate_to_usd                              AS gross_profit_usd,
    EXTRACT(YEAR FROM transaction_date + INTERVAL 1 MONTH) - 2023    AS reporting_year
FROM read_csv('{data}/sales_transactions_conformed.csv');

CREATE OR REPLACE VIEW distribution AS
SELECT *, EXTRACT(YEAR FROM reporting_month + INTERVAL 1 MONTH) - 2023 AS reporting_year
FROM read_csv('{data}/distribution_conformed.csv');

CREATE OR REPLACE VIEW market_panel AS
SELECT *, EXTRACT(YEAR FROM reporting_month + INTERVAL 1 MONTH) - 2023 AS reporting_year
FROM read_csv('{data}/market_competitor_conformed.csv');

CREATE OR REPLACE VIEW shelf_audits AS
SELECT *, EXTRACT(YEAR FROM audit_date + INTERVAL 1 MONTH) - 2023 AS reporting_year
FROM read_csv('{data}/shelf_audits_conformed.csv');
