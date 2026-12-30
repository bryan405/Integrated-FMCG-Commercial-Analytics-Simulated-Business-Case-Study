"""Sets expected demand and regular prices."""
from types import SimpleNamespace

import numpy as np

from .settings import (CATEGORY_YEARLY_TREND, DAYS_IN_MONTH, MARKET_PRICE_LEVEL, MARKET_YEARLY_TREND,
                       MARKETS, MONTHS, YEARLY_PRICE_INCREASE, YEARS_SINCE_START)


def build_demand(rng, ref, stock):
    """Return demand (store x product x month) and price (country x product x month)."""
    retail_price = ref.products.recommended_retail_price.to_numpy()
    category_trend = np.array([CATEGORY_YEARLY_TREND[c] for c in ref.category])
    base = np.exp(.35 * stock.quality) * rng.lognormal(0, .35, len(ref.products))
    inflation = 1 + YEARLY_PRICE_INCREASE * YEARS_SINCE_START
    category_level = rng.lognormal(0, .18, (len(MARKETS), len(ref.products)))

    size = ref.store_size[:, None, None]
    market = MARKETS.demand.to_numpy()[ref.store_market][:, None, None]
    trend = 1 + category_trend[None, :, None] + MARKET_YEARLY_TREND[ref.store_market][:, None, None]
    demand = (size * market * category_level[ref.store_market][..., None] * base[None, :, None]
              * _seasonality(ref)[None] * trend ** YEARS_SINCE_START
              * np.exp(.10 * ref.execution)[:, None, None]
              * (1 - stock.stock_out_days / DAYS_IN_MONTH))
    price = retail_price[None, :, None] * MARKET_PRICE_LEVEL[:, None, None] * inflation
    unit_scale = 46 * (retail_price / 2.5) ** -.55  # cheaper products sell more units
    return SimpleNamespace(demand=demand, price=price, unit_scale=unit_scale, base=base,
                           inflation=inflation, retail_price=retail_price,
                           cost=ref.products.standard_cost.to_numpy())


def _seasonality(ref):
    season = np.ones((len(ref.products), len(MONTHS)))
    december = MONTHS.month == 12
    season[np.ix_(ref.category == "CAT-04", december)] = 1.7
    season[np.ix_(ref.category == "CAT-01", december)] = 1.25
    season[np.ix_(ref.category == "CAT-06", np.isin(MONTHS.month, [1, 2, 3]))] = 1.15
    return season
