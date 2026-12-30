"""Plans promotions, then completes their results from the sales rows."""
from dataclasses import dataclass

import numpy as np
import pandas as pd

from .settings import (CAMPAIGN_NAMES, DISCOUNT_RESPONSE, END, MARKETS, PROMOTION_COST_RATE,
                       PROMOTION_EFFECT, ROWS, month_number)

BASELINE_NOTE = ("Modelled expected units for the same store, product and dates without promotion")


@dataclass
class Promotion:
    """One promotion of one product in one store."""
    store: int
    product: int
    campaign_id: str
    campaign_name: str
    kind: str
    start: pd.Timestamp
    end: pd.Timestamp
    discount: float
    baseline_units: int
    planned_units: int
    month: int

    @property
    def days(self):
        return (self.end - self.start).days + 1


def _campaigns():
    starts = pd.date_range("2023-12-04", "2026-11-02", periods=26)
    return [(f"CMP-{start.year}-{i + 1:02d}", f"{CAMPAIGN_NAMES[i % 7]} {start.year}", start.normalize())
            for i, start in enumerate(starts)]


def plan_promotions(rng, ref, stock, demand):
    """Pick store and product pairs, and model units with and without the promotion."""
    campaigns = _campaigns()
    pairs = np.argwhere(stock.will_list)
    response = np.array([DISCOUNT_RESPONSE[s] for s in ref.segment])
    promotions = []
    for index in rng.permutation(len(pairs)):
        if len(promotions) == ROWS["promotions"]:
            break
        store, product = pairs[index]
        campaign_id, campaign_name, campaign_start = campaigns[rng.integers(26)]
        start = campaign_start + pd.Timedelta(days=int(rng.integers(0, 15)))
        end = min(start + pd.Timedelta(days=int(rng.integers(5, 21))), END)
        first_day, last_day = np.datetime64(start, "D"), np.datetime64(end, "D")
        end = pd.Timestamp(last_day)
        if (stock.first_listed[store, product] + 14 > first_day
                or stock.last_listed[store, product] <= last_day):
            continue

        month = int(month_number([start])[0])
        kind = str(rng.choice(list(PROMOTION_EFFECT)))
        discount = round(float(rng.triangular(5, 8, 30)), 1)
        days = (end - start).days + 1
        baseline = max(4, int(round(demand.unit_scale[product] * demand.demand[store, product, month]
                                    * days / 10 * rng.lognormal(0, .2))))
        reaction = response[product] * .62 * (1 - np.exp(-discount / 13)) + .10
        uplift = ((1 + reaction * PROMOTION_EFFECT[kind] * np.exp(.12 * ref.execution[store]))
                  * rng.lognormal(0, .14))
        promotions.append(Promotion(store, product, campaign_id, campaign_name, kind, start, end,
                                    discount, baseline, max(1, int(round(baseline * uplift))), month))
    if len(promotions) != ROWS["promotions"]:
        raise RuntimeError("Not enough store and product pairs for the planned promotions.")
    return promotions


def complete_promotions(rng, ref, promotions, demand, sales):
    """Add actual units, sales, cost and return, so both tables agree."""
    promoted = sales[sales.promotion_id != ""]
    totals = promoted.groupby("promotion_id").agg(units=("units_sold", "sum"),
                                                  value=("net_sales_usd", "sum"))
    cost_usd = (promoted.cost_of_goods_sold * promoted.exchange_rate_to_usd).groupby(
        promoted.promotion_id).sum()
    rows = []
    for number, promo in enumerate(promotions, 1):
        promotion_id = f"PRM-{number:06d}"
        units, value = int(totals.units[promotion_id]), float(totals.value[promotion_id])
        regular_price = demand.price[ref.store_market[promo.store], promo.product, promo.month]
        unit_cost = cost_usd[promotion_id] / units
        cost = round(.5 + value * .6 * PROMOTION_COST_RATE[promo.kind] * rng.uniform(.6, 1.4), 2)
        extra_profit = round((value - cost_usd[promotion_id])
                             - promo.baseline_units * (regular_price - unit_cost), 2)
        store = ref.stores.loc[promo.store]
        rows.append({
            "promotion_id": promotion_id,
            "campaign_id": promo.campaign_id,
            "product_id": ref.products.product_id[promo.product],
            "country_id": store.country_id,
            "store_id": store.store_id,
            "channel_id": store.channel_id,
            "campaign_name": promo.campaign_name,
            "promotion_type": promo.kind,
            "start_date": promo.start,
            "end_date": promo.end,
            "discount_percentage": promo.discount,
            "promotional_price": round(value / units, 4),
            "baseline_units": promo.baseline_units,
            "promotional_units": units,
            "incremental_units": units - promo.baseline_units,
            "promotional_sales": round(value, 2),
            "promotion_cost": cost,
            "promotional_roi": round((extra_profit - cost) / cost * 100, 2),
            "promotion_duration_days": promo.days,
            "calculated_incremental_units": units - promo.baseline_units,
            "product_match_status": "MATCHED",
            "data_quality_status": "VALID",
            "regular_price_usd": round(regular_price, 4),
            "incremental_gross_profit_usd": extra_profit,
            "baseline_method": BASELINE_NOTE,
        })
    return pd.DataFrame(rows)
