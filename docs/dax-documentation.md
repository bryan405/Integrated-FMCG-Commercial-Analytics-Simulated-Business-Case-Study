# DAX documentation

> Simulated case with synthetic data and fictional brands. Not affiliated with or endorsed by Nestlé. [Full notice](../README.md)

All 95 measures in the finished model, taken from the project files. They sit in one table, `KPI Measures`. Six are hidden: helpers and two unreliable launch target measures. For business definitions, start with the [KPI dictionary](kpi-dictionary.md).

**Rules followed**

- Percentages divide totals. They never average row percentages, except where only a stored percentage exists. Each such measure says so.
- `DIVIDE` prevents division errors.
- Measures reuse other measures, so each rule is written once.
- Growth compares only dates that have data in both years.
- Main availability rates show 0% when items were checked and none qualified, and stay blank when nothing was checked.

**Folders:** [Sales Performance](#sales-performance) · [Profitability](#profitability) · [Time Intelligence](#time-intelligence) · [Growth Analysis](#growth-analysis) · [Distribution](#distribution) · [Availability](#availability) · [Competitive Intelligence](#competitive-intelligence) · [Shopper Insights](#shopper-insights) · [Retail Execution](#retail-execution) · [Promotional Effectiveness](#promotional-effectiveness) · [Product Launches](#product-launches) · [Report Labels](#report-labels)

## Sales Performance

### Gross Sales

Sales value before discounts, in US dollars. Note: Exchange rates are illustrative.

```dax
Gross Sales =
SUMX (
    'sales_transactions_view',
    'sales_transactions_view'[gross_sales] * 'sales_transactions_view'[exchange_rate_to_usd]
)
```

### Total Discounts

Value of discounts given, in US dollars. Note: Exchange rates are illustrative.

```dax
Total Discounts =
SUMX (
    'sales_transactions_view',
    'sales_transactions_view'[discount_amount] * 'sales_transactions_view'[exchange_rate_to_usd]
)
```

### Net Sales

Gross sales less discounts, in US dollars. Note: Exchange rates are illustrative. Returns and rebates are not in the data. **Executive KPI.**

```dax
Net Sales =
SUM ( 'sales_transactions_view'[net_sales_usd] )
```

### Total Units

Number of units sold. Note: Pack sizes differ between products. **Executive KPI.**

```dax
Total Units =
SUM ( 'sales_transactions_view'[units_sold] )
```

### Average Selling Price

Average net price of one unit, in US dollars. Note: Product mix changes the result. Compare within one category.

```dax
Average Selling Price =
DIVIDE ( [Net Sales], [Total Units] )
```

### Sales Discount %

Share of gross sales given as discounts, on all sales.

```dax
Sales Discount % =
DIVIDE ( [Total Discounts], [Gross Sales] )
```

### Sales Contribution %

Share of total company net sales in the same period. Note: Always compares with the whole company, not with the visible selection.

```dax
Sales Contribution % =
DIVIDE (
    [Net Sales],
    CALCULATE (
        [Net Sales],
        REMOVEFILTERS ( 'Market' ),
        REMOVEFILTERS ( 'Channel' ),
        REMOVEFILTERS ( 'Store' ),
        REMOVEFILTERS ( 'Category' ),
        REMOVEFILTERS ( 'Brand' ),
        REMOVEFILTERS ( 'product_master_cleaned' )
    )
)
```

## Profitability

### Gross Profit

Net sales less cost of goods sold, in US dollars, before campaign cost. Note: Not net profit: campaign cost, returns and trade terms are excluded. **Executive KPI.**

```dax
Gross Profit =
SUMX (
    'sales_transactions_view',
    'sales_transactions_view'[gross_profit] * 'sales_transactions_view'[exchange_rate_to_usd]
)
```

### Cost of Goods Sold

Cost of the units sold, in US dollars. Note: Exchange rates are illustrative.

```dax
Cost of Goods Sold =
SUMX (
    'sales_transactions_view',
    'sales_transactions_view'[cost_of_goods_sold] * 'sales_transactions_view'[exchange_rate_to_usd]
)
```

### Gross Profit Margin %

Gross profit as a share of net sales. Note: Before campaign cost. **Executive KPI.**

```dax
Gross Profit Margin % =
DIVIDE ( [Gross Profit], [Net Sales] )
```

### Gross Profit Contribution %

Share of total company gross profit in the same period. Note: Always compares with the whole company, not with the visible selection.

```dax
Gross Profit Contribution % =
DIVIDE (
    [Gross Profit],
    CALCULATE (
        [Gross Profit],
        REMOVEFILTERS ( 'Market' ),
        REMOVEFILTERS ( 'Channel' ),
        REMOVEFILTERS ( 'Store' ),
        REMOVEFILTERS ( 'Category' ),
        REMOVEFILTERS ( 'Brand' ),
        REMOVEFILTERS ( 'product_master_cleaned' )
    )
)
```

## Time Intelligence

### First Sales Date

First date in the sales data. **Hidden in the report.**

```dax
First Sales Date =
CALCULATE ( MIN ( 'sales_transactions_view'[transaction_date] ), REMOVEFILTERS () )
```

### Last Sales Date

Last date in the sales data. **Hidden in the report.**

```dax
Last Sales Date =
CALCULATE ( MAX ( 'sales_transactions_view'[transaction_date] ), REMOVEFILTERS () )
```

### Previous Month Sales

Net sales in the month before the selected month. Note: Blank for December 2023, the first month.

```dax
Previous Month Sales =
VAR _lastDate = [Last Sales Date]
RETURN
    IF (
        HASONEVALUE ( 'Date'[Year Month Key] ) && MIN ( 'Date'[Date] ) <= _lastDate,
        CALCULATE ( [Net Sales], DATEADD ( 'Date'[Date], -1, MONTH ) )
    )
```

### Current Comparable Sales

Net sales on dates that have sales data one year earlier. Note: Dates before December 2024 have no earlier year, so they are left out of both sides. **Hidden in the report.**

```dax
Current Comparable Sales =
VAR _firstComparable = EDATE ( [First Sales Date], 12 )
VAR _lastDate = [Last Sales Date]
VAR _dates =
    CALCULATETABLE (
        VALUES ( 'Date'[Date] ),
        KEEPFILTERS ( 'Date'[Date] >= _firstComparable && 'Date'[Date] <= _lastDate )
    )
RETURN
    CALCULATE ( [Net Sales], _dates )
```

### Previous Year Comparable Sales

Net sales on the same dates one year earlier, only where both years have data. Note: Dates before December 2024 have no earlier year, so they are left out of both sides.

```dax
Previous Year Comparable Sales =
VAR _firstComparable = EDATE ( [First Sales Date], 12 )
VAR _lastDate = [Last Sales Date]
VAR _dates =
    CALCULATETABLE (
        VALUES ( 'Date'[Date] ),
        KEEPFILTERS ( 'Date'[Date] >= _firstComparable && 'Date'[Date] <= _lastDate )
    )
RETURN
    CALCULATE ( [Net Sales], SAMEPERIODLASTYEAR ( _dates ) )
```

### Year-to-Date Sales

Net sales from 1 January to the end of the selected period. Note: Calendar year, as no financial calendar was supplied. 2023 holds December only and 2026 ends in November. **Executive KPI.**

```dax
Year-to-Date Sales =
VAR _lastDate = [Last Sales Date]
RETURN
    IF (
        MIN ( 'Date'[Date] ) <= _lastDate,
        TOTALYTD ( [Net Sales], 'Date'[Date] )
    )
```

### Rolling 3-Month Sales

Net sales in the 3 calendar months ending with the selected period. Note: Blank until 3 full months exist: first shown for February 2024. With no date filter, shows the latest 3 months.

```dax
Rolling 3-Month Sales =
VAR _firstDate = [First Sales Date]
VAR _lastDate = [Last Sales Date]
VAR _end = MIN ( MAX ( 'Date'[Date] ), _lastDate )
VAR _start = EOMONTH ( _end, -3 ) + 1
RETURN
    IF (
        MIN ( 'Date'[Date] ) <= _lastDate && _start >= _firstDate,
        CALCULATE ( [Net Sales], DATESBETWEEN ( 'Date'[Date], _start, _end ) )
    )
```

### Rolling 12-Month Sales

Net sales in the 12 calendar months ending with the selected period. Note: Blank until 12 full months exist: first shown for November 2024. With no date filter, shows the latest 12 months.

```dax
Rolling 12-Month Sales =
VAR _firstDate = [First Sales Date]
VAR _lastDate = [Last Sales Date]
VAR _end = MIN ( MAX ( 'Date'[Date] ), _lastDate )
VAR _start = EOMONTH ( _end, -12 ) + 1
RETURN
    IF (
        MIN ( 'Date'[Date] ) <= _lastDate && _start >= _firstDate,
        CALCULATE ( [Net Sales], DATESBETWEEN ( 'Date'[Date], _start, _end ) )
    )
```

### Previous Period Sales

Net sales in the period of the same number of days just before the selected period. Note: Best with a date-range filter. For whole months use Previous Month Sales. Assumes one unbroken range of dates.

```dax
Previous Period Sales =
VAR _firstDate = [First Sales Date]
VAR _start = MAX ( MIN ( 'Date'[Date] ), _firstDate )
VAR _end = MIN ( MAX ( 'Date'[Date] ), [Last Sales Date] )
VAR _days = INT ( _end - _start ) + 1
RETURN
    IF (
        _days > 0 && _start - _days >= _firstDate,
        CALCULATE ( [Net Sales], DATESBETWEEN ( 'Date'[Date], _start - _days, _start - 1 ) )
    )
```

## Growth Analysis

### Month-over-Month Growth %

Change in net sales from the previous month. Note: Seasonality is not removed. Single products sell too rarely for a reliable monthly rate.

```dax
Month-over-Month Growth % =
VAR _previous = [Previous Month Sales]
RETURN
    DIVIDE ( [Net Sales] - _previous, _previous )
```

### Year-over-Year Growth %

Change in net sales against the same dates one year earlier. Note: 2024 compares December only, and 2026 compares January to November. New launches raise growth. **Executive KPI.**

```dax
Year-over-Year Growth % =
VAR _previous = [Previous Year Comparable Sales]
RETURN
    DIVIDE ( [Current Comparable Sales] - _previous, _previous )
```

### Previous Period Growth %

Change in net sales against the period of equal length just before. Note: Best with a date-range filter. Seasonality is not removed.

```dax
Previous Period Growth % =
VAR _previous = [Previous Period Sales]
RETURN
    DIVIDE ( [Net Sales] - _previous, _previous )
```

### Gross Profit YoY Growth %

Change in gross profit against the same dates one year earlier. Note: Dates before December 2024 have no earlier year, so they are left out of both sides.

```dax
Gross Profit YoY Growth % =
VAR _firstComparable = EDATE ( [First Sales Date], 12 )
VAR _lastDate = [Last Sales Date]
VAR _dates = CALCULATETABLE ( VALUES ( 'Date'[Date] ), KEEPFILTERS ( 'Date'[Date] >= _firstComparable && 'Date'[Date] <= _lastDate ) )
VAR _c = CALCULATE ( [Gross Profit], _dates )
VAR _p = CALCULATE ( [Gross Profit], SAMEPERIODLASTYEAR ( _dates ) )
RETURN
    IF ( NOT ISBLANK ( _c ) && NOT ISBLANK ( _p ), DIVIDE ( _c - _p, _p ) )
```

### Gross Margin Change (pts)

Change in gross margin against the same dates one year earlier, in percentage points. Note: Dates before December 2024 have no earlier year, so they are left out of both sides.

```dax
Gross Margin Change (pts) =
VAR _firstComparable = EDATE ( [First Sales Date], 12 )
VAR _lastDate = [Last Sales Date]
VAR _dates = CALCULATETABLE ( VALUES ( 'Date'[Date] ), KEEPFILTERS ( 'Date'[Date] >= _firstComparable && 'Date'[Date] <= _lastDate ) )
VAR _c = CALCULATE ( [Gross Profit Margin %], _dates )
VAR _p = CALCULATE ( [Gross Profit Margin %], SAMEPERIODLASTYEAR ( _dates ) )
RETURN
    IF ( NOT ISBLANK ( _c ) && NOT ISBLANK ( _p ), ( _c - _p ) * 100 )
```

### Units YoY Growth %

Change in units sold against the same dates one year earlier. Note: Dates before December 2024 have no earlier year, so they are left out of both sides.

```dax
Units YoY Growth % =
VAR _firstComparable = EDATE ( [First Sales Date], 12 )
VAR _lastDate = [Last Sales Date]
VAR _dates = CALCULATETABLE ( VALUES ( 'Date'[Date] ), KEEPFILTERS ( 'Date'[Date] >= _firstComparable && 'Date'[Date] <= _lastDate ) )
VAR _c = CALCULATE ( [Total Units], _dates )
VAR _p = CALCULATE ( [Total Units], SAMEPERIODLASTYEAR ( _dates ) )
RETURN
    IF ( NOT ISBLANK ( _c ) && NOT ISBLANK ( _p ), DIVIDE ( _c - _p, _p ) )
```

### Average Selling Price YoY %

Change in average selling price against the same dates one year earlier. Note: Includes product mix, not only price. Dates before December 2024 have no earlier year, so they are left out of both sides.

```dax
Average Selling Price YoY % =
VAR _firstComparable = EDATE ( [First Sales Date], 12 )
VAR _lastDate = [Last Sales Date]
VAR _dates = CALCULATETABLE ( VALUES ( 'Date'[Date] ), KEEPFILTERS ( 'Date'[Date] >= _firstComparable && 'Date'[Date] <= _lastDate ) )
VAR _c = CALCULATE ( [Average Selling Price], _dates )
VAR _p = CALCULATE ( [Average Selling Price], SAMEPERIODLASTYEAR ( _dates ) )
RETURN
    IF ( NOT ISBLANK ( _c ) && NOT ISBLANK ( _p ), DIVIDE ( _c - _p, _p ) )
```

## Distribution

### Numeric Distribution %

Share of eligible outlets that list the product. Note: Use Listing Rate % for wider views.

```dax
Numeric Distribution % =
VAR _lastMonth = MAX ( 'distribution_cleaned'[reporting_month] )
VAR _isValid =
    HASONEVALUE ( 'product_master_cleaned'[product_id] )
        && HASONEVALUE ( 'Market'[Market Code] )
        && NOT ISFILTERED ( 'Channel' )
        && NOT ISFILTERED ( 'Store' )
RETURN
    IF (
        _isValid,
        DIVIDE (
            CALCULATE ( MAX ( 'distribution_cleaned'[numeric_distribution] ), 'distribution_cleaned'[reporting_month] = _lastMonth ),
            100
        )
    )
```

### Weighted Distribution %

Share of eligible outlets that list the product, weighted by store size. Note: Uses one store size index for all categories.

```dax
Weighted Distribution % =
VAR _lastMonth = MAX ( 'distribution_cleaned'[reporting_month] )
VAR _isValid =
    HASONEVALUE ( 'product_master_cleaned'[product_id] )
        && HASONEVALUE ( 'Market'[Market Code] )
        && NOT ISFILTERED ( 'Channel' )
        && NOT ISFILTERED ( 'Store' )
RETURN
    IF (
        _isValid,
        DIVIDE (
            CALCULATE ( MAX ( 'distribution_cleaned'[weighted_distribution] ), 'distribution_cleaned'[reporting_month] = _lastMonth ),
            100
        )
    )
```

### Eligible Outlets

Number of different outlets eligible to sell at least one selected product. Note: Counts outlets in the sample. Most useful for one product.

```dax
Eligible Outlets =
CALCULATE (
    DISTINCTCOUNT ( 'distribution_cleaned'[store_id] ),
    KEEPFILTERS ( 'distribution_cleaned'[store_eligible] = TRUE () )
)
```

### Listed Outlets

Number of different outlets listing at least one selected product. Note: Counts outlets in the sample. Most useful for one product.

```dax
Listed Outlets =
CALCULATE (
    DISTINCTCOUNT ( 'distribution_cleaned'[store_id] ),
    KEEPFILTERS ( 'distribution_cleaned'[product_listed] = TRUE () )
)
```

### Eligible Observations

Monthly store-product checks where the outlet is eligible to sell the product. Note: Counts monthly store-product checks, not different outlets.

```dax
Eligible Observations =
CALCULATE (
    COUNTROWS ( 'distribution_cleaned' ),
    KEEPFILTERS ( 'distribution_cleaned'[store_eligible] = TRUE () )
)
```

### Listed Observations

Monthly store-product checks where the product is listed. Note: Counts monthly store-product checks, not different outlets.

```dax
Listed Observations =
CALCULATE (
    COUNTROWS ( 'distribution_cleaned' ),
    KEEPFILTERS ( 'distribution_cleaned'[product_listed] = TRUE () )
)
```

### Listing Rate %

Share of eligible store-product checks where the product is listed. Note: Based on the sample, so it will not exactly match Numeric Distribution %. Shows 0% when products were checked but none were listed, and blank when there were no checks. **Executive KPI.**

```dax
Listing Rate % =
VAR _eligible = [Eligible Observations]
RETURN
    IF ( NOT ISBLANK ( _eligible ), DIVIDE ( [Listed Observations] + 0, _eligible ) )
```

### Distribution Gap

Number of checks where an eligible outlet does not list the product. Note: Counts monthly store-product checks, not different outlets.

```dax
Distribution Gap =
CALCULATE (
    COUNTROWS ( 'distribution_cleaned' ),
    KEEPFILTERS ( 'distribution_cleaned'[store_eligible] = TRUE () ),
    KEEPFILTERS ( 'distribution_cleaned'[product_listed] = FALSE () )
)
```

### Distribution Gap %

Share of eligible store-product checks without a listing. Note: Equals 100% less Listing Rate %.

```dax
Distribution Gap % =
DIVIDE ( [Distribution Gap], [Eligible Observations] )
```

### Listing Rate Change (pts)

Change in listing rate against the same dates one year earlier, in percentage points. Note: Dates before December 2024 have no earlier year, so they are left out of both sides.

```dax
Listing Rate Change (pts) =
VAR _firstComparable = EDATE ( [First Sales Date], 12 )
VAR _lastDate = [Last Sales Date]
VAR _dates = CALCULATETABLE ( VALUES ( 'Date'[Date] ), KEEPFILTERS ( 'Date'[Date] >= _firstComparable && 'Date'[Date] <= _lastDate ) )
VAR _c = CALCULATE ( [Listing Rate %], _dates )
VAR _p = CALCULATE ( [Listing Rate %], SAMEPERIODLASTYEAR ( _dates ) )
RETURN
    IF ( NOT ISBLANK ( _c ) && NOT ISBLANK ( _p ), ( _c - _p ) * 100 )
```

### Listing Rate, Active Products %

Listing rate for products with Active status only.

```dax
Listing Rate, Active Products % =
CALCULATE ( [Listing Rate %], KEEPFILTERS ( 'product_master_cleaned'[product_status] = "Active" ) )
```

## Availability

### Out-of-Stock Observations

Checks where a listed product is not available. Note: Counts monthly store-product checks, not different outlets.

```dax
Out-of-Stock Observations =
CALCULATE (
    COUNTROWS ( 'distribution_cleaned' ),
    KEEPFILTERS ( 'distribution_cleaned'[product_listed] = TRUE () ),
    KEEPFILTERS ( 'distribution_cleaned'[product_available] = FALSE () )
)
```

### Available Observations

Checks where the product is listed and in stock. Note: Counts monthly store-product checks, not different outlets.

```dax
Available Observations =
CALCULATE (
    COUNTROWS ( 'distribution_cleaned' ),
    KEEPFILTERS ( 'distribution_cleaned'[product_available] = TRUE () )
)
```

### Out-of-Stock Rate %

Share of eligible checks where a listed product is out of stock. The approved main definition. Note: Falls when listings are poor. Read with Out-of-Stock Rate (Listed Only) %. **Executive KPI.**

```dax
Out-of-Stock Rate % =
DIVIDE ( [Out-of-Stock Observations], [Eligible Observations] )
```

### Out-of-Stock Rate (Listed Only) %

Share of listed checks where the product is out of stock. Note: Show beside the main rate. Shows 0% when no stock-outs were found, and blank when no product was listed.

```dax
Out-of-Stock Rate (Listed Only) % =
VAR _listed = [Listed Observations]
RETURN
    IF ( NOT ISBLANK ( _listed ), DIVIDE ( [Out-of-Stock Observations] + 0, _listed ) )
```

### Product Availability Rate %

Share of listed checks where the product is in stock. Note: Equals 100% less the listed-only stock-out rate. Uses listed checks, because a product cannot be stocked where it is not listed.

```dax
Product Availability Rate % =
DIVIDE ( [Available Observations], [Listed Observations] )
```

### Out-of-Stock Rate (Listed Only) Change (pts)

Change in out-of-stock rate for listed products against the same dates one year earlier, in percentage points. Note: Dates before December 2024 have no earlier year, so they are left out of both sides.

```dax
Out-of-Stock Rate (Listed Only) Change (pts) =
VAR _firstComparable = EDATE ( [First Sales Date], 12 )
VAR _lastDate = [Last Sales Date]
VAR _dates = CALCULATETABLE ( VALUES ( 'Date'[Date] ), KEEPFILTERS ( 'Date'[Date] >= _firstComparable && 'Date'[Date] <= _lastDate ) )
VAR _c = CALCULATE ( [Out-of-Stock Rate (Listed Only) %], _dates )
VAR _p = CALCULATE ( [Out-of-Stock Rate (Listed Only) %], SAMEPERIODLASTYEAR ( _dates ) )
RETURN
    IF ( NOT ISBLANK ( _c ) && NOT ISBLANK ( _p ), ( _c - _p ) * 100 )
```

## Competitive Intelligence

### Panel Sales

Estimated market sales of the selected brands, in US dollars. Note: Estimated panel data for supermarkets and hypermarkets only. Do not compare with Net Sales.

```dax
Panel Sales =
IF (
    NOT ISFILTERED ( 'Store' ) && NOT ISFILTERED ( 'product_master_cleaned' ),
    SUM ( 'market_competitor_cleaned'[estimated_sales_value] )
)
```

### Panel Units

Estimated market units of the selected brands. Note: Estimated panel data for supermarkets and hypermarkets only. Do not compare with Net Sales. **Hidden in the report.**

```dax
Panel Units =
IF (
    NOT ISFILTERED ( 'Store' ) && NOT ISFILTERED ( 'product_master_cleaned' ),
    SUM ( 'market_competitor_cleaned'[estimated_sales_volume] )
)
```

### Total Market Sales

Estimated sales of all six brands in each selected market, channel, category and month. Note: Estimated panel data for supermarkets and hypermarkets only. Do not compare with Net Sales.

```dax
Total Market Sales =
CALCULATE ( [Panel Sales], REMOVEFILTERS ( 'Brand' ) )
```

### Own Brand Sales

Estimated market sales of own brands. Note: Estimated panel data for supermarkets and hypermarkets only. Do not compare with Net Sales.

```dax
Own Brand Sales =
CALCULATE ( [Panel Sales], KEEPFILTERS ( 'Brand'[brand_type] = "Own brand" ) )
```

### Competitor Sales

Estimated market sales of competitor brands. Note: Estimated panel data for supermarkets and hypermarkets only. Do not compare with Net Sales.

```dax
Competitor Sales =
CALCULATE ( [Panel Sales], KEEPFILTERS ( 'Brand'[brand_type] = "Competitor" ) )
```

### Market Share %

Own brands' share of the total market in the same market, channel, category and month. Note: State the category, channel and period. Estimated panel data for supermarkets and hypermarkets only. Do not compare with Net Sales. **Executive KPI.**

```dax
Market Share % =
DIVIDE ( [Own Brand Sales], [Total Market Sales] )
```

### Brand Share %

Share of the total market held by any selected brand, own or competitor. Note: Shows 100% when no brand is selected. Estimated panel data for supermarkets and hypermarkets only. Do not compare with Net Sales.

```dax
Brand Share % =
DIVIDE ( [Panel Sales], [Total Market Sales] )
```

### Relative Price Index

Own average price compared with competitors in the same category. 100 means equal prices. Note: Units are not adjusted for pack size, so treat small differences with care.

```dax
Relative Price Index =
VAR _ownPrice = DIVIDE ( [Own Brand Sales], CALCULATE ( [Panel Units], KEEPFILTERS ( 'Brand'[brand_type] = "Own brand" ) ) )
VAR _competitorPrice =
    CALCULATE (
        DIVIDE ( [Panel Sales], [Panel Units] ),
        REMOVEFILTERS ( 'Brand' ),
        'Brand'[brand_type] = "Competitor"
    )
RETURN
    IF (
        HASONEVALUE ( 'Category'[category_id] ),
        DIVIDE ( _ownPrice, _competitorPrice ) * 100
    )
```

### Competitor Distribution %

Average share of outlets reached by competitor brands. Note: An average of stored percentages, because outlet counts are not in the panel.

```dax
Competitor Distribution % =
IF (
    NOT ISFILTERED ( 'Store' ) && NOT ISFILTERED ( 'product_master_cleaned' ),
    DIVIDE (
        CALCULATE (
            AVERAGE ( 'market_competitor_cleaned'[distribution_reach] ),
            KEEPFILTERS ( 'Brand'[brand_type] = "Competitor" )
        ),
        100
    )
)
```

### Promotional Intensity %

Promotion rate of the selected brands, weighted by their sales. Note: Includes own and competitor brands unless Brand is filtered. Estimated panel data for supermarkets and hypermarkets only. Do not compare with Net Sales.

```dax
Promotional Intensity % =
DIVIDE (
    SUMX (
        'market_competitor_cleaned',
        'market_competitor_cleaned'[competitor_promotion_rate] * 'market_competitor_cleaned'[estimated_sales_value]
    ),
    [Panel Sales] * 100
)
```

### Brand Share Change (pts)

Change in brand share against the same dates one year earlier, in percentage points. Note: Dates before December 2024 have no earlier year, so they are left out of both sides.

```dax
Brand Share Change (pts) =
VAR _firstComparable = EDATE ( [First Sales Date], 12 )
VAR _lastDate = [Last Sales Date]
VAR _dates = CALCULATETABLE ( VALUES ( 'Date'[Date] ), KEEPFILTERS ( 'Date'[Date] >= _firstComparable && 'Date'[Date] <= _lastDate ) )
VAR _c = CALCULATE ( [Brand Share %], _dates )
VAR _p = CALCULATE ( [Brand Share %], SAMEPERIODLASTYEAR ( _dates ) )
RETURN
    IF ( NOT ISBLANK ( _c ) && NOT ISBLANK ( _p ), ( _c - _p ) * 100 )
```

### Market Share Change (pts)

Change in market share against the same dates one year earlier, in percentage points. Note: Supermarkets and hypermarkets only. Dates before December 2024 have no earlier year, so they are left out of both sides.

```dax
Market Share Change (pts) =
VAR _firstComparable = EDATE ( [First Sales Date], 12 )
VAR _lastDate = [Last Sales Date]
VAR _dates = CALCULATETABLE ( VALUES ( 'Date'[Date] ), KEEPFILTERS ( 'Date'[Date] >= _firstComparable && 'Date'[Date] <= _lastDate ) )
VAR _c = CALCULATE ( [Market Share %], _dates )
VAR _p = CALCULATE ( [Market Share %], SAMEPERIODLASTYEAR ( _dates ) )
RETURN
    IF ( NOT ISBLANK ( _c ) && NOT ISBLANK ( _p ), ( _c - _p ) * 100 )
```

## Shopper Insights

### Total Survey Responses

Number of survey responses. Note: Always show beside shopper scores. Samples are small: use quarters or longer.

```dax
Total Survey Responses =
IF (
    NOT ISFILTERED ( 'product_master_cleaned' ),
    COUNTROWS ( 'shopper_insights_cleaned' )
)
```

### Average Brand Satisfaction

Average satisfaction with the surveyed brand, from 1 to 5. Note: Small samples: use quarters or longer and show Total Survey Responses. **Executive KPI.**

```dax
Average Brand Satisfaction =
DIVIDE ( SUM ( 'shopper_insights_cleaned'[brand_satisfaction_score] ), [Total Survey Responses] )
```

### Average Price Sensitivity

Average price sensitivity, from 1 to 5. Higher means more sensitive. Note: Small samples: use quarters or longer and show Total Survey Responses.

```dax
Average Price Sensitivity =
DIVIDE ( SUM ( 'shopper_insights_cleaned'[price_sensitivity_score] ), [Total Survey Responses] )
```

### Average Purchase Intent

Average intention to buy, from 1 to 5. Note: Small samples: use quarters or longer and show Total Survey Responses.

```dax
Average Purchase Intent =
DIVIDE ( SUM ( 'shopper_insights_cleaned'[purchase_intent_score] ), [Total Survey Responses] )
```

### Brand Preference %

Share of shoppers who prefer the selected brand. Note: Compare brands within one category. Shows 100% when no brand is selected.

```dax
Brand Preference % =
DIVIDE (
    CALCULATE (
        [Total Survey Responses],
        USERELATIONSHIP ( 'shopper_insights_cleaned'[preferred_brand], 'Brand'[brand_id] )
    ),
    CALCULATE ( [Total Survey Responses], REMOVEFILTERS ( 'Brand' ) )
)
```

### Switching Rate %

Share of shoppers who report switching to a competitor. Note: Stated behaviour, not purchases. Small samples: use quarters or longer and show Total Survey Responses.

```dax
Switching Rate % =
DIVIDE (
    CALCULATE ( [Total Survey Responses], KEEPFILTERS ( 'shopper_insights_cleaned'[competitor_switching] = TRUE () ) ),
    [Total Survey Responses]
)
```

### Promotion Response %

Share of shoppers who say promotions influence their purchase. Note: Stated influence, not measured sales. Small samples: use quarters or longer and show Total Survey Responses.

```dax
Promotion Response % =
DIVIDE (
    CALCULATE ( [Total Survey Responses], KEEPFILTERS ( 'shopper_insights_cleaned'[promotion_influence] = TRUE () ) ),
    [Total Survey Responses]
)
```

## Retail Execution

### Shelf Audits

Number of audits of own products. Note: Own products only. One audit covers one placement, not the whole shelf.

```dax
Shelf Audits =
CALCULATE ( COUNTROWS ( 'shelf_audits_cleaned' ), KEEPFILTERS ( 'shelf_audits_cleaned'[brand_type] = "Own brand" ) )
```

### Average Planogram Score

Average layout score from 0 to 100, for own products on the shelf. Note: Not a compliance rate, because no pass mark has been agreed. Own products only. One audit covers one placement, not the whole shelf. **Executive KPI.**

```dax
Average Planogram Score =
CALCULATE (
    AVERAGE ( 'shelf_audits_cleaned'[planogram_compliance] ),
    KEEPFILTERS ( 'shelf_audits_cleaned'[brand_type] = "Own brand" ),
    KEEPFILTERS ( 'shelf_audits_cleaned'[product_on_shelf] = TRUE () )
)
```

### Shelf Share %

Average share of category facings held by the audited own product. Note: Brands do not add up to 100%. Own products only. One audit covers one placement, not the whole shelf.

```dax
Shelf Share % =
DIVIDE (
    CALCULATE ( AVERAGE ( 'shelf_audits_cleaned'[shelf_share_percentage] ), KEEPFILTERS ( 'shelf_audits_cleaned'[brand_type] = "Own brand" ) ),
    100
)
```

### Average Facings

Average number of visible units on the shelf front for an audited own product. Note: Own products only. One audit covers one placement, not the whole shelf.

```dax
Average Facings =
CALCULATE ( AVERAGE ( 'shelf_audits_cleaned'[facings] ), KEEPFILTERS ( 'shelf_audits_cleaned'[brand_type] = "Own brand" ) )
```

### Competitor Shelf Share %

Average share of category facings held by an audited competitor brand. Note: Brands do not add up to 100%.

```dax
Competitor Shelf Share % =
IF (
    NOT ISFILTERED ( 'product_master_cleaned' ),
    DIVIDE (
        CALCULATE (
            AVERAGE ( 'shelf_audits_cleaned'[shelf_share_percentage] ),
            KEEPFILTERS ( 'shelf_audits_cleaned'[brand_type] = "Competitor" ),
            USERELATIONSHIP ( 'shelf_audits_cleaned'[brand_id], 'Brand'[brand_id] ),
            USERELATIONSHIP ( 'shelf_audits_cleaned'[category_id], 'Category'[category_id] )
        ),
        100
    )
)
```

### Competitor Average Facings

Average facings for an audited competitor brand. Note: One audit covers one placement.

```dax
Competitor Average Facings =
IF (
    NOT ISFILTERED ( 'product_master_cleaned' ),
    CALCULATE (
        AVERAGE ( 'shelf_audits_cleaned'[facings] ),
        KEEPFILTERS ( 'shelf_audits_cleaned'[brand_type] = "Competitor" ),
        USERELATIONSHIP ( 'shelf_audits_cleaned'[brand_id], 'Brand'[brand_id] ),
        USERELATIONSHIP ( 'shelf_audits_cleaned'[category_id], 'Category'[category_id] )
    )
)
```

### Price Tag Compliance %

Share of own-product audits with a price tag. Note: Own products only. One audit covers one placement, not the whole shelf.

```dax
Price Tag Compliance % =
DIVIDE (
    CALCULATE ( [Shelf Audits], KEEPFILTERS ( 'shelf_audits_cleaned'[price_tag_present] = TRUE () ) ),
    [Shelf Audits]
)
```

### Display Presence %

Share of own-product audits with a promotional display. Note: Shows presence, not compliance, because the data does not say where a display was required. Own products only. One audit covers one placement, not the whole shelf.

```dax
Display Presence % =
DIVIDE (
    CALCULATE ( [Shelf Audits], KEEPFILTERS ( 'shelf_audits_cleaned'[promotional_display] = TRUE () ) ),
    [Shelf Audits]
)
```

### Retail Availability %

Share of own-product audits where the product was on the shelf. Note: A separate source from Product Availability Rate %. Do not combine them.

```dax
Retail Availability % =
DIVIDE (
    CALCULATE ( [Shelf Audits], KEEPFILTERS ( 'shelf_audits_cleaned'[product_on_shelf] = TRUE () ) ),
    [Shelf Audits]
)
```

## Promotional Effectiveness

### Baseline Units

Estimated units that would have sold without the promotion. Note: The baseline is modelled, with no control group. Results are estimates, not proof of cause.

```dax
Baseline Units =
SUM ( 'promotions_cleaned2'[baseline_units] )
```

### Promotional Units

Units sold on promotion.

```dax
Promotional Units =
SUM ( 'promotions_cleaned2'[promotional_units] )
```

### Incremental Units

Promotional units less baseline units. Note: The baseline is modelled, with no control group. Results are estimates, not proof of cause.

```dax
Incremental Units =
SUM ( 'promotions_cleaned2'[incremental_units] )
```

### Promotional Sales

Net sales made on promotion, in US dollars. Not the same as incremental sales. Note: Includes sales that would have happened anyway.

```dax
Promotional Sales =
SUM ( 'promotions_cleaned2'[promotional_sales] )
```

### Baseline Sales

Estimated sales without the promotion, at the regular price. Note: The baseline is modelled, with no control group. Results are estimates, not proof of cause.

```dax
Baseline Sales =
SUMX (
    'promotions_cleaned2',
    'promotions_cleaned2'[baseline_units] * 'promotions_cleaned2'[regular_price_usd]
)
```

### Incremental Sales

Extra net sales compared with the estimated baseline. Note: The baseline is modelled, with no control group. Results are estimates, not proof of cause.

```dax
Incremental Sales =
[Promotional Sales] - [Baseline Sales]
```

### Incremental Gross Profit

Extra gross profit compared with the estimated baseline, before promotion cost. Note: The baseline is modelled, with no control group. Results are estimates, not proof of cause.

```dax
Incremental Gross Profit =
SUM ( 'promotions_cleaned2'[incremental_gross_profit_usd] )
```

### Promotional Cost

Cost of the promotions, in US dollars. Note: Many costs are very small: half are $8.61 or less.

```dax
Promotional Cost =
SUM ( 'promotions_cleaned2'[promotion_cost] )
```

### Promotional ROI %

Estimated profit returned for each dollar of promotion cost. Note: Extreme for single promotions, because costs are very small. The baseline is modelled, with no control group. Results are estimates, not proof of cause. **Executive KPI.**

```dax
Promotional ROI % =
DIVIDE ( [Incremental Gross Profit] - [Promotional Cost], [Promotional Cost] )
```

### Discount Rate %

Average discount on promoted sales, weighted by value. Note: Covers promotions only. Use Sales Discount % for all sales.

```dax
Discount Rate % =
VAR _regularValue =
    SUMX (
        'promotions_cleaned2',
        'promotions_cleaned2'[promotional_units] * 'promotions_cleaned2'[regular_price_usd]
    )
RETURN
    DIVIDE ( _regularValue - [Promotional Sales], _regularValue )
```

### Net Promotional Profit

Incremental gross profit less promotion cost, in US dollars. Note: An estimate from a modelled baseline, not proof of cause.

```dax
Net Promotional Profit =
[Incremental Gross Profit] - [Promotional Cost]
```

## Product Launches

### Launches

Number of product launches. One product in two markets counts as two.

```dax
Launches =
IF (
    NOT ISFILTERED ( 'Channel' ) && NOT ISFILTERED ( 'Store' ),
    COUNTROWS ( 'product_launches_cleaned2' )
)
```

### Launches Evaluated at 90 Days

Launches with a full 90 days of sales data. Note: 151 of 210 launches. 37 are too old and 22 too recent.

```dax
Launches Evaluated at 90 Days =
IF (
    NOT ISFILTERED ( 'Channel' ) && NOT ISFILTERED ( 'Store' ),
    COUNT ( 'product_launches_cleaned2'[first_90_day_sales] )
)
```

### Planned Distribution

Number of outlets planned for the launches.

```dax
Planned Distribution =
IF (
    NOT ISFILTERED ( 'Channel' ) && NOT ISFILTERED ( 'Store' ),
    SUM ( 'product_launches_cleaned2'[planned_distribution] )
)
```

### Actual Distribution

Number of outlets stocking the launches by day 90. Note: Blank for 22 launches less than 90 days old.

```dax
Actual Distribution =
IF (
    NOT ISFILTERED ( 'Channel' ) && NOT ISFILTERED ( 'Store' ),
    SUM ( 'product_launches_cleaned2'[actual_distribution] )
)
```

### Distribution Achievement %

Outlets reached by day 90 as a share of plan. Note: Can exceed 100%. Covers 188 of 210 launches. **Executive KPI.**

```dax
Distribution Achievement % =
DIVIDE (
    [Actual Distribution],
    CALCULATE (
        [Planned Distribution],
        KEEPFILTERS ( NOT ISBLANK ( 'product_launches_cleaned2'[actual_distribution] ) )
    )
)
```

### 30-Day Sales

Net sales in the first 30 days after launch, in US dollars. Note: 168 launches have a result and 53 of them are zero. Read with 90-Day Sales.

```dax
30-Day Sales =
IF (
    NOT ISFILTERED ( 'Channel' ) && NOT ISFILTERED ( 'Store' ),
    SUM ( 'product_launches_cleaned2'[first_30_day_sales] )
)
```

### 90-Day Sales

Net sales in the first 90 days after launch, in US dollars. This is the actual launch sales figure. Note: 151 launches have a result. The rest stay blank.

```dax
90-Day Sales =
IF (
    NOT ISFILTERED ( 'Channel' ) && NOT ISFILTERED ( 'Store' ),
    SUM ( 'product_launches_cleaned2'[first_90_day_sales] )
)
```

### Average 90-Day Sales per Launch

Average 90-day sales of evaluated launches.

```dax
Average 90-Day Sales per Launch =
DIVIDE ( [90-Day Sales], [Launches Evaluated at 90 Days] )
```

### Launch Performance Status

Whether one launch reached its planned number of outlets by day 90. Note: Judges distribution only, because the sales target is unreliable.

```dax
Launch Performance Status =
VAR _achievement = [Distribution Achievement %]
RETURN
    IF (
        [Launches] = 1,
        SWITCH (
            TRUE (),
            ISBLANK ( _achievement ), "Too recent to judge",
            _achievement >= 1, "At or above plan",
            "Below plan"
        )
    )
```

### Launch Target (Unreliable)

UNRELIABLE. Stored 90-day sales target. **Hidden in the report.**

```dax
Launch Target (Unreliable) =
IF (
    NOT ISFILTERED ( 'Channel' ) && NOT ISFILTERED ( 'Store' ),
    SUM ( 'product_launches_cleaned2'[first_90_day_sales_target] )
)
```

### Launch Target Achievement % (Unreliable)

UNRELIABLE. 90-day sales as a share of the stored target. **Hidden in the report.**

```dax
Launch Target Achievement % (Unreliable) =
DIVIDE (
    [90-Day Sales],
    CALCULATE (
        [Launch Target (Unreliable)],
        KEEPFILTERS ( NOT ISBLANK ( 'product_launches_cleaned2'[first_90_day_sales] ) )
    )
)
```

## Report Labels

### Selected Period

Text for the page header: the selected months and the active filters.

```dax
Selected Period =
VAR _first = MAX ( MIN ( 'Date'[Date] ), [First Sales Date] )
VAR _last = MIN ( MAX ( 'Date'[Date] ), [Last Sales Date] )
VAR _period =
    IF (
        _first > _last,
        "No data in this period",
        FORMAT ( _first, "mmmm yyyy", "en-US" ) & " to " & FORMAT ( _last, "mmmm yyyy", "en-US" )
    )
VAR _country = COUNTROWS ( VALUES ( 'Market'[Market] ) )
VAR _channel = COUNTROWS ( VALUES ( 'Channel'[channel_name] ) )
VAR _category = COUNTROWS ( VALUES ( 'Category'[category_name] ) )
VAR _brand = COUNTROWS ( VALUES ( 'Brand'[brand_name] ) )
VAR _product = COUNTROWS ( VALUES ( 'product_master_cleaned'[product_name] ) )
VAR _store = COUNTROWS ( VALUES ( 'Store'[store_name] ) )
RETURN
    _period
        & IF ( ISFILTERED ( 'Market'[Market] ), "  |  Country: " & IF ( _country <= 2, CONCATENATEX ( VALUES ( 'Market'[Market] ), 'Market'[Market], ", ", 'Market'[Market] ), _country & " selected" ) )
        & IF ( ISFILTERED ( 'Channel'[channel_name] ), "  |  Channel: " & IF ( _channel <= 2, CONCATENATEX ( VALUES ( 'Channel'[channel_name] ), 'Channel'[channel_name], ", ", 'Channel'[channel_name] ), _channel & " selected" ) )
        & IF ( ISFILTERED ( 'Category'[category_name] ), "  |  Category: " & IF ( _category <= 2, CONCATENATEX ( VALUES ( 'Category'[category_name] ), 'Category'[category_name], ", ", 'Category'[category_name] ), _category & " selected" ) )
        & IF ( ISFILTERED ( 'Brand'[brand_name] ), "  |  Brand: " & IF ( _brand <= 2, CONCATENATEX ( VALUES ( 'Brand'[brand_name] ), 'Brand'[brand_name], ", ", 'Brand'[brand_name] ), _brand & " selected" ) )
        & IF ( ISFILTERED ( 'product_master_cleaned'[product_name] ), "  |  Product: " & IF ( _product = 1, SELECTEDVALUE ( 'product_master_cleaned'[product_name] ), _product & " selected" ) )
        & IF ( ISFILTERED ( 'Store'[store_name] ), "  |  Store: " & IF ( _store = 1, SELECTEDVALUE ( 'Store'[store_name] ), _store & " selected" ) )
```
