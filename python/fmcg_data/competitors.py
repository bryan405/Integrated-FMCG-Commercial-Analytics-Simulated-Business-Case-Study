"""Simulates a retail panel for supermarkets and hypermarkets.

The values have an arbitrary scale (settings.PANEL_SCALE). Use them for shares and trends only.
"""
import numpy as np
import pandas as pd

from .settings import (CHANNELS, COMPETITOR, MARKETS, MONTHS, OWN_BRAND, PANEL_SCALE,
                       YEARS_SINCE_START)

PANEL_CHANNELS = [0, 1]  # supermarket and hypermarket


def build_competitor_panel(rng, ref, stock, demand):
    rows = []
    for market in range(len(MARKETS)):
        for channel in PANEL_CHANNELS:
            in_group = (ref.store_market == market) & (ref.store_channel == channel)
            for category in ref.categories.category_id:
                rows += _category_rows(rng, ref, stock, demand, market, channel, category, in_group)
    result = (pd.DataFrame(rows)
              .sort_values(["reporting_month", "country_id", "channel_id", "category_id", "brand_id"])
              .reset_index(drop=True))
    result.insert(0, "competitor_record_id", [f"CMP-REC-{i:05d}" for i in range(1, len(result) + 1)])
    return result


def _category_rows(rng, ref, stock, demand, market, channel, category, in_group):
    brands = ref.brands[ref.brands.category_id == category]
    count = len(brands)
    is_competitor = (brands.brand_type == COMPETITOR).to_numpy()

    trend = np.where(is_competitor, rng.normal(.025, .05, count), 0)
    brand_size = rng.lognormal(0, .3, count)
    typical_price = np.median(demand.retail_price[ref.category == category])
    price = typical_price * np.where(is_competitor, rng.normal(.96, .10, count),
                                     rng.normal(1.02, .06, count))
    promo_level = np.where(is_competitor, rng.uniform(12, 28, count), rng.uniform(12, 22, count))
    promo_trend = rng.normal(0, 1.5, count)

    value = np.zeros((count, len(MONTHS)))
    reach = np.zeros((count, len(MONTHS)))
    for i, brand in enumerate(brands.itertuples()):
        if brand.brand_type == OWN_BRAND:
            value[i], reach[i] = _own_brand(ref, stock, demand, brand.brand_id, in_group)
    own_total = value.sum(0)
    reference_size = own_total.mean() * 1.25 / 3
    for i in np.flatnonzero(is_competitor):
        value[i] = (reference_size * brand_size[i] * (1 + trend[i]) ** YEARS_SINCE_START
                    * (own_total / own_total.mean()) ** .5)
        reach[i] = np.clip(rng.normal(78, 6) + rng.normal(0, 2, len(MONTHS)), 30, 100)

    value = value * rng.lognormal(0, .05, value.shape) * PANEL_SCALE
    selling_price = price[:, None] * demand.inflation * rng.lognormal(0, .015, value.shape)
    volume = value / selling_price
    promotion_rate = np.clip(promo_level[:, None] + promo_trend[:, None] * YEARS_SINCE_START
                             + rng.normal(0, 2, value.shape), 2, 45)
    value_share = value / value.sum(0) * 100
    volume_share = volume / volume.sum(0) * 100

    return [{
        "reporting_month": MONTHS[month],
        "country_id": MARKETS.country_id[market],
        "channel_id": CHANNELS.channel_id[channel],
        "category_id": category,
        "brand_id": brand.brand_id,
        "brand_name": brand.brand_name,
        "brand_type": brand.brand_type,
        "estimated_sales_value": round(value[i, month], 2),
        "estimated_sales_volume": round(volume[i, month], 2),
        "market_share_value": round(value_share[i, month], 2),
        "market_share_volume": round(volume_share[i, month], 2),
        "average_selling_price": round(selling_price[i, month], 4),
        "distribution_reach": round(reach[i, month], 2),
        "competitor_promotion_rate": round(promotion_rate[i, month], 2),
        "market_source": "Simulated retail panel",
    } for month in range(len(MONTHS)) for i, brand in enumerate(brands.itertuples())]


def _own_brand(ref, stock, demand, brand_id, in_group):
    """Own-brand value and reach follow demand and listings in the same stores."""
    products = (ref.products.brand_id == brand_id).to_numpy()
    listed = stock.listed[np.ix_(in_group, products)]
    unit_value = (demand.retail_price[products] * demand.unit_scale[products])[None, :, None]
    value = (demand.demand[np.ix_(in_group, products)] * listed * unit_value).sum((0, 1))
    reach = listed.any(1).mean(0) * 100 if in_group.any() else 0
    return value, reach
