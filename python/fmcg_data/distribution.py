"""Draws monthly distribution checks. Percentages come from the full market picture."""
import numpy as np
import pandas as pd

from .settings import DAYS_IN_MONTH, MARKETS, MONTH_END, MONTHS, ROWS


def build_distribution(rng, ref, stock, demand):
    launched_by_month = stock.launched[..., None] & (stock.launch[..., None] <= MONTH_END)
    numeric = _reach(ref, stock, launched_by_month, np.ones(len(ref.stores)))
    weighted = _reach(ref, stock, launched_by_month, ref.store_size)
    # Stores that cannot sell a product are checked less often.
    weight = np.where(stock.eligible, 1.0, .20)[..., None] * launched_by_month

    month_count = len(MONTHS)
    checks = np.full(month_count, ROWS["distribution"] // month_count)
    checks[:ROWS["distribution"] - checks.sum()] += 1
    rows = []
    for month in range(month_count):
        chance = weight[..., month].ravel()
        picked = np.sort(rng.choice(len(chance), checks[month], replace=False, p=chance / chance.sum()))
        for store, product in zip(*np.unravel_index(picked, stock.eligible.shape)):
            rows.append(_check(rng, ref, stock, demand, store, product, month, numeric, weighted))
    result = pd.DataFrame(rows)
    result["out_of_stock_days"] = result.out_of_stock_days.astype("Int64")
    result.insert(0, "distribution_id", [f"DIST-{i:06d}" for i in range(1, len(result) + 1)])
    return result


def _reach(ref, stock, launched_by_month, store_weight):
    """Percentage of eligible stores (or eligible store size) that list each product."""
    result = np.zeros((len(MARKETS), len(ref.products), len(MONTHS)))
    for market in range(len(MARKETS)):
        rows = ref.store_market == market
        weight = store_weight[rows][:, None, None]
        eligible = ((stock.eligible[rows][..., None] & launched_by_month[rows]) * weight).sum(0)
        listed = ((stock.listed[rows] & stock.eligible[rows][..., None]) * weight).sum(0)
        result[market] = np.divide(listed * 100, eligible, out=np.zeros_like(eligible, float),
                                   where=eligible > 0)
    return result.round(2)


def _check(rng, ref, stock, demand, store, product, month, numeric, weighted):
    listed = bool(stock.listed[store, product, month])
    days_out = int(stock.stock_out_days[store, product, month])
    available = listed and rng.random() >= days_out / DAYS_IN_MONTH[month]
    inventory = 0
    if available:
        low_stock = .4 if days_out >= 6 else 1
        expected = demand.unit_scale[product] * demand.demand[store, product, month] * .8 * low_stock
        inventory = max(1, int(rng.poisson(max(2, expected))))
    eligible = bool(stock.eligible[store, product])
    if not eligible:
        status = "Not Eligible"
    elif not listed:
        status = "Distribution Gap"
    elif not available:
        status = "Out of Stock"
    else:
        status = "Low Stock" if days_out >= 6 else "Active"
    market = ref.store_market[store]
    return {
        "reporting_month": MONTHS[month],
        "country_id": ref.stores.country_id[store],
        "store_id": ref.stores.store_id[store],
        "product_id": ref.products.product_id[product],
        "channel_id": ref.stores.channel_id[store],
        "store_eligible": eligible,
        "product_listed": listed,
        "product_available": available,
        "weighted_distribution": weighted[market, product, month],
        "numeric_distribution": numeric[market, product, month],
        "out_of_stock_days": days_out if listed else None,
        "inventory_units": inventory,
        "distribution_status": status,
    }
