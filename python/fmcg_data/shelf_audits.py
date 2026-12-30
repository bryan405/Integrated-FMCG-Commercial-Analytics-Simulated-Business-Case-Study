"""Simulates store visits that check products on the shelf."""
import numpy as np
import pandas as pd

from .settings import COMPETITOR, DAYS_IN_MONTH, END, MARKETS, ROWS, START, month_number


def build_shelf_audits(rng, ref, stock):
    rows, seen = [], set()
    while len(rows) < ROWS["shelf_audits"]:
        row = _audit(rng, ref, stock, seen)
        if row:
            rows.append(row)
    result = pd.DataFrame(rows).sort_values(["audit_date", "store_id"]).reset_index(drop=True)
    result.insert(0, "audit_id", [f"AUD-{i:06d}" for i in range(1, len(result) + 1)])
    return result


def _audit(rng, ref, stock, seen):
    """Return one audit row, or None when the same item was already checked that day."""
    days = (END - START).days + 1
    store = int(rng.integers(len(ref.stores)))
    date = np.datetime64(START, "D") + int(rng.integers(days))
    month = int(month_number([date])[0])
    execution = ref.execution[store]
    position = str(rng.choice(["Main Shelf", "Secondary Display", "Endcap"], p=[.7, .18, .12]))
    level = str(rng.choice(["Eye-Level", "Middle", "Top", "Bottom"],
                           p=[.35 + .05 * execution, .3, .18, .17 - .05 * execution]))

    if rng.random() < .65:  # own product
        on_list = np.flatnonzero((stock.first_listed[store] <= date) & (stock.last_listed[store] > date))
        product = int(rng.choice(on_list))
        category = ref.category[product]
        brand = ref.brands[ref.brands.brand_id == ref.products.brand_id[product]].iloc[0]
        product_id = ref.products.product_id[product]
        missing = rng.random() < stock.stock_out_days[store, product, month] / DAYS_IN_MONTH[month]
        appeal = .15 * stock.quality[product]
    else:  # competitor brand
        sold_here = [c for c in ref.categories.category_id
                     if stock.eligible[store][ref.category == c].any()]
        category = str(rng.choice(sold_here))
        rivals = ref.brands[(ref.brands.category_id == category) & (ref.brands.brand_type == COMPETITOR)]
        brand = rivals.iloc[int(rng.integers(3))]
        product_id, appeal = None, 0
        missing = rng.random() < .07

    key = (store, brand.brand_id, product_id, date)
    if key in seen:
        return None
    seen.add(key)

    size = ref.store_size[store]
    facings = 0
    if not missing:
        facings = int(1 + rng.poisson(max(.5, 4 * size ** .5 * np.exp(.12 * execution + appeal))))
    category_facings = facings + int(rng.poisson(18 * size ** .5)) + 3
    planogram = 0.0
    if not missing:
        # Countries with low listing rates also get lower layout scores.
        country_effect = 100 * (.72 - MARKETS.listing[ref.store_market[store]]) * -.35
        planogram = float(np.clip(rng.normal(76 + 6 * execution + country_effect, 9), 5, 100))
    price_tag = bool(rng.random() < .88 + .03 * execution)
    display = bool(rng.random() < .25 + .04 * execution)
    return {
        "audit_date": pd.Timestamp(date),
        "country_id": ref.stores.country_id[store],
        "store_id": ref.stores.store_id[store],
        "channel_id": ref.stores.channel_id[store],
        "product_id": product_id,
        "brand_id": brand.brand_id,
        "brand_name": brand.brand_name,
        "brand_type": brand.brand_type,
        "category_id": category,
        "shelf_position": position,
        "shelf_level": level,
        "facings": facings,
        "shelf_share_percentage": round(facings / category_facings * 100, 2),
        "price_tag_present": price_tag,
        "promotional_display": display,
        "product_on_shelf": not missing,
        "out_of_stock": missing,
        "planogram_compliance": round(planogram, 2),
        "execution_score": round(.6 * planogram + 25 * price_tag + 15 * (not missing), 2),
    }
