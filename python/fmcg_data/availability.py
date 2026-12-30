"""Decides which stores can sell, list and stock each product."""
from types import SimpleNamespace

import numpy as np

from .settings import (CHANNELS, DAYS_IN_MONTH, MARKETS, MONTH_END, MONTHS, NEVER,
                       YEAR_END_STOCK_OUT_UPLIFT)


def build_availability(rng, ref, launch_dates):
    """Return store-by-product arrays for eligibility, listing dates and stock-out days."""
    shape = (len(ref.stores), len(ref.products))
    launch = launch_dates.to_numpy(dtype="datetime64[D]")[:, ref.store_market].T
    launched = ~np.isnat(launch)
    eligible = _eligibility(ref, shape)

    # Chance that a store lists a product
    quality = rng.normal(0, 1, shape[1])
    list_chance = np.clip(
        MARKETS.listing.to_numpy()[ref.store_market][:, None]
        + CHANNELS.listing.to_numpy()[ref.store_channel][:, None]
        + .06 * quality[None] + .03 * ref.execution[:, None], .15, .97)
    will_list = eligible & launched & (rng.random(shape) < list_chance)

    # First and last day on the store's product list
    recent = launch >= np.datetime64("2023-01-01")
    delay = np.where(recent, rng.exponential(45, shape) * (1.6 - list_chance), 0).astype(int)
    first_listed = np.where(launched, launch, NEVER) + delay
    first_listed = np.where(will_list, first_listed, NEVER)
    listed_late = will_list & ~recent & (rng.random(shape) < .12)
    first_listed[listed_late] = np.datetime64("2024-01-01") + rng.integers(0, 900, listed_late.sum())

    last_listed = np.full(shape, NEVER)
    dropped = will_list & (rng.random(shape) < .06)
    last_listed[dropped] = np.datetime64("2025-01-01") + rng.integers(0, 690, dropped.sum())
    discontinued = (ref.products.product_status == "Discontinued").to_numpy()
    end_dates = np.datetime64("2025-06-01") + rng.integers(0, 480, shape[1])
    last_listed[:, discontinued] = np.minimum(last_listed[:, discontinued], end_dates[discontinued])
    last_listed = np.maximum(last_listed, first_listed + 30)
    listed = (first_listed[..., None] <= MONTH_END) & (last_listed[..., None] > MONTH_END)

    # Days out of stock in each month
    stock_out_chance = np.clip(
        MARKETS.stock_out.to_numpy()[ref.store_market][:, None]
        + CHANNELS.stock_out.to_numpy()[ref.store_channel][:, None]
        - .015 * ref.execution[:, None] + .012 * rng.normal(0, 1, shape[1])[None], .01, .4)
    year_end = 1 + YEAR_END_STOCK_OUT_UPLIFT * np.isin(MONTHS.month, [11, 12])
    cube = (*shape, len(MONTHS))
    has_stock_out = rng.random(cube) < np.clip(stock_out_chance[..., None] * 2.6 * year_end, 0, .8)
    stock_out_days = np.where(has_stock_out & listed,
                              np.minimum(1 + rng.geometric(.11, cube), DAYS_IN_MONTH), 0)

    return SimpleNamespace(launch=launch, launched=launched, eligible=eligible, quality=quality,
                           will_list=will_list, recent=recent, first_listed=first_listed,
                           last_listed=last_listed, listed=listed, stock_out_days=stock_out_days)


def _eligibility(ref, shape):
    """Some channels do not sell some categories or segments."""
    channel = ref.stores.channel_id.to_numpy()
    eligible = np.ones(shape, bool)
    eligible[np.ix_(channel == "CHN-CONV", np.isin(ref.category, ["CAT-07", "CAT-03"]))] = False
    eligible[np.ix_(channel == "CHN-TRAD",
                    (ref.category == "CAT-07") | (ref.segment == "Premium"))] = False
    eligible[np.ix_(channel == "CHN-PHARM",
                    ~np.isin(ref.category, ["CAT-03", "CAT-02"])
                    & (ref.segment != "Health & Wellness"))] = False
    return eligible
