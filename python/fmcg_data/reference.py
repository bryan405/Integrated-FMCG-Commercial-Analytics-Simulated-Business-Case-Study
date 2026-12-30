"""Builds the store and brand lists that every other table uses."""
from types import SimpleNamespace

import numpy as np
import pandas as pd

from .settings import (CHANNELS, COMPETITOR, COMPETITORS_PER_CATEGORY, MARKETS, OWN_BRAND)


def build_reference(rng, products):
    """Return products, categories, stores and brands, plus arrays used in calculations."""
    categories = (products[["category_id", "category_name"]].drop_duplicates()
                  .sort_values("category_id").reset_index(drop=True))
    stores = _build_stores(rng)
    market_position = {code: i for i, code in enumerate(MARKETS.country_id)}
    channel_position = {code: i for i, code in enumerate(CHANNELS.channel_id)}
    store_market = stores.country_id.map(market_position).to_numpy()
    store_channel = stores.channel_id.map(channel_position).to_numpy()

    store_size = CHANNELS.store_size.to_numpy()[store_channel] * rng.lognormal(0, .30, len(stores))
    execution = np.clip(rng.normal(0, 1, len(stores)), -2, 2)
    stores["annual_category_sales_index"] = (store_size / store_size.mean() * 100).round(1)

    return SimpleNamespace(
        products=products, categories=categories, stores=stores,
        brands=_build_brands(products, categories),
        store_market=store_market, store_channel=store_channel,
        store_size=store_size, execution=execution,
        category=products.category_id.to_numpy(), segment=products.product_segment.to_numpy(),
    )


def _build_stores(rng):
    channel_names = CHANNELS.set_index("channel_id").channel_name
    rows = []
    for market in MARKETS.itertuples():
        channels = ["CHN-ECOM", "CHN-HYPER", "CHN-HYPER", "CHN-PHARM"]
        channels += list(rng.choice(["CHN-SUPER", "CHN-CONV", "CHN-TRAD"],
                                    market.store_count - 4, p=[.42, .30, .28]))
        for number, channel in enumerate(channels, 1):
            rows.append((f"STR-{market.country_id}-{number:03d}",
                         f"{market.market_name} {channel_names[channel]} {number:02d}",
                         market.country_id, channel))
    return pd.DataFrame(rows, columns=["store_id", "store_name", "country_id", "channel_id"])


def _build_brands(products, categories):
    own = (products[["brand_id", "brand_name", "category_id"]].drop_duplicates()
           .assign(brand_type=OWN_BRAND))
    names = [(category.category_id, f"{category.category_name} Competitor {letter}")
             for category in categories.itertuples() for letter in COMPETITORS_PER_CATEGORY]
    competitors = pd.DataFrame(
        [(f"BRD-C{number:02d}", name, category_id, COMPETITOR)
         for number, (category_id, name) in enumerate(names, 1)],
        columns=["brand_id", "brand_name", "category_id", "brand_type"])
    return pd.concat([own, competitors], ignore_index=True)
