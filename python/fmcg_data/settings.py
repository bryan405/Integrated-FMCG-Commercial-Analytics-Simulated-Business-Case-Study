"""Fixed assumptions behind the synthetic data.

Every pattern that was built into the data on purpose is set in this file.
"""
import numpy as np
import pandas as pd

SEED = 20261227
START = pd.Timestamp("2023-12-01")
END = pd.Timestamp("2026-11-30")
MONTHS = pd.date_range(START, END, freq="MS")
DAYS_IN_MONTH = MONTHS.days_in_month.to_numpy()
MONTH_START = MONTHS.to_numpy(dtype="datetime64[D]")
MONTH_END = MONTH_START + DAYS_IN_MONTH - 1
YEARS_SINCE_START = np.arange(len(MONTHS)) / 12
NEVER = np.datetime64("2100-01-01")

OWN_BRAND = "Own brand"
COMPETITOR = "Competitor"

# listing = usual share of stores that list a product; stock_out = base stock-out rate.
# Honduras and Nicaragua get lower listing and higher stock-outs on purpose.
MARKETS = pd.DataFrame(
    [
        ("PA", "Panama", "PAB", 1.0, 22, 1.10, .82, .06),
        ("CRI", "Costa Rica", "CRC", .00195, 22, 1.05, .84, .06),
        ("GTM", "Guatemala", "GTQ", .1295, 28, 1.25, .76, .09),
        ("HN", "Honduras", "HNL", .0385, 18, .80, .66, .15),
        ("SLV", "El Salvador", "USD", 1.0, 16, .85, .74, .09),
        ("NIC", "Nicaragua", "NIO", .0272, 14, .60, .62, .14),
    ],
    columns=["country_id", "market_name", "currency_code", "usd_rate", "store_count",
             "demand", "listing", "stock_out"],
)
MARKET_YEARLY_TREND = np.array([.05, .03, .06, -.03, .02, -.05])
MARKET_PRICE_LEVEL = np.array([1.06, 1.08, 1.0, .98, 1.02, .97])

CHANNELS = pd.DataFrame(
    [
        ("CHN-SUPER", "Supermarket", 1.5, .10, -.01),
        ("CHN-HYPER", "Hypermarket", 2.2, .12, -.02),
        ("CHN-CONV", "Convenience", .6, -.08, .03),
        ("CHN-TRAD", "Traditional trade", .45, -.14, .05),
        ("CHN-PHARM", "Pharmacy", .5, .0, .0),
        ("CHN-ECOM", "E-commerce", 1.0, .08, .01),
    ],
    columns=["channel_id", "channel_name", "store_size", "listing", "stock_out"],
)

CATEGORY_YEARLY_TREND = {
    "CAT-01": .06, "CAT-02": .01, "CAT-03": .05, "CAT-04": .03,
    "CAT-05": -.02, "CAT-06": -.05, "CAT-07": .12,
}
YEARLY_PRICE_INCREASE = .03
YEAR_END_STOCK_OUT_UPLIFT = .35  # November and December

COMPETITORS_PER_CATEGORY = ["A", "B", "C"]

# The panel has an arbitrary scale. It supports shares and trends, not market size.
PANEL_SCALE = 900

ROWS = {"promotions": 2000, "sales": 10000, "launch_sales": 1500, "distribution": 10000,
        "shelf_audits": 5000, "shoppers": 3000, "launches": 210}

PROMOTION_EFFECT = {
    "Price Discount": 1.0, "Multi-Buy Offer": 1.10, "Bundle Offer": .95,
    "In-Store Display": 1.25, "Seasonal Promotion": 1.05, "Buy One Get One": .85,
}
PROMOTION_COST_RATE = {
    "Price Discount": .02, "Multi-Buy Offer": .03, "Bundle Offer": .04,
    "In-Store Display": .07, "Seasonal Promotion": .04, "Buy One Get One": .03,
}
# How strongly shoppers react to a discount. Lower values make deep discounts lose money.
DISCOUNT_RESPONSE = {
    "Value": 5.5, "Core": 4.6, "Health & Wellness": 3.4, "Premium": 3.0, "Specialty": 2.6,
}
CAMPAIGN_NAMES = ["Holiday Celebration", "Back to School", "Summer Refresh", "Family Breakfast",
                  "Mother's Day", "Independence Month", "Year-End Clearance"]


def month_number(dates):
    """Return the position of each date in MONTHS. December 2023 is 0."""
    index = pd.DatetimeIndex(dates)
    return (index.year - 2023) * 12 + index.month - 12
