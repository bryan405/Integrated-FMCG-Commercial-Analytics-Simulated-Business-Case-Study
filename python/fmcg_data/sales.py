"""Draws the sales sample: promoted sales, launch-period sales, then other sales."""
import numpy as np
import pandas as pd

from .settings import DAYS_IN_MONTH, END, MARKETS, MONTH_END, MONTH_START, ROWS, month_number


class SalesSample:
    """Collects sales rows, with at most one per store, product and day."""

    def __init__(self, rng, ref, stock, demand, promotions):
        self.rng, self.ref, self.stock, self.demand = rng, ref, stock, demand
        self.promotions = promotions
        self.promo_window = {
            (p.store, p.product): (np.datetime64(p.start, "D"), np.datetime64(p.end, "D"))
            for p in promotions}
        self.rows, self.used = [], set()

    def add(self, store, product, day, units, discount, promotion_id):
        key = (store, product, day)
        if key not in self.used:
            self.used.add(key)
            self.rows.append((store, product, day, int(units), discount, promotion_id))

    def add_promoted_sales(self):
        """Split each promotion into one or two sales inside its dates."""
        for number, promo in enumerate(self.promotions, 1):
            units = promo.planned_units
            count = 2 if (units > 12 and self.rng.random() < .5) else 1
            offsets = self.rng.choice(promo.days, count, replace=False)
            parts = [units] if count == 1 else [units // 2, units - units // 2]
            for part, offset in zip(parts, offsets):
                self.add(promo.store, promo.product, np.datetime64(promo.start, "D") + int(offset),
                         part, promo.discount / 100, f"PRM-{number:06d}")

    def draw_until(self, target, weight, launch_period_only=False):
        """Add random sales until there are `target` rows. Higher weight means more sales."""
        rng, stock = self.rng, self.stock
        cumulative = np.cumsum(weight.ravel())
        cumulative /= cumulative[-1]
        last_day = np.datetime64(END, "D")
        while len(self.rows) < target:
            store, product, month = np.unravel_index(
                np.searchsorted(cumulative, rng.random()), weight.shape)
            day = MONTH_START[month] + int(rng.integers(DAYS_IN_MONTH[month]))
            if not stock.first_listed[store, product] <= day < stock.last_listed[store, product]:
                continue
            if day > last_day:
                continue
            launch = stock.launch[store, product]
            if launch_period_only and not launch <= day <= launch + 89:
                continue
            window = self.promo_window.get((store, product))
            if window and window[0] <= day <= window[1]:
                continue
            expected = (self.demand.unit_scale[product] * self.demand.demand[store, product, month]
                        / max(self.ref.store_size[store], .1) ** .5)
            units = max(1, int(round(expected * rng.lognormal(0, .55))))
            discount = rng.choice([0, .02, .03, .05], p=[.8, .08, .07, .05])
            self.add(store, product, day, units, discount, "")


def build_sales(rng, ref, stock, demand, promotions):
    sample = SalesSample(rng, ref, stock, demand, promotions)
    sample.add_promoted_sales()

    active = (stock.first_listed[..., None] <= MONTH_END) & (stock.last_listed[..., None] > MONTH_START)
    age = (MONTH_START[None, None] - stock.launch[..., None]).astype(float)
    in_launch = active & stock.recent[..., None] & (age > -31) & (age < 90)
    launch_weight = np.where(in_launch, demand.demand, 0)
    store_total = np.maximum(launch_weight.sum(axis=(1, 2), keepdims=True), 1e-9)
    # Launch periods get extra rows on purpose, so launches are over-represented.
    sample.draw_until(len(sample.rows) + ROWS["launch_sales"],
                      launch_weight / store_total * ref.store_size[:, None, None],
                      launch_period_only=True)
    sample.draw_until(ROWS["sales"], np.where(active, demand.demand, 0) ** .8)
    return _price_sales(rng, ref, demand, sample.rows)


def _price_sales(rng, ref, demand, rows):
    """Turn units into local-currency and US dollar values."""
    draft = (pd.DataFrame(rows, columns=["store", "product", "day", "units", "discount", "promotion_id"])
             .sort_values(["day", "store", "product"]).reset_index(drop=True))
    market = ref.store_market[draft.store]
    month = month_number(draft.day)
    currency = MARKETS.currency_code.to_numpy()[market]
    fixed_rate = np.isin(currency, ["USD", "PAB"])
    usd_rate = np.round(MARKETS.usd_rate.to_numpy()[market]
                        * np.where(fixed_rate, 1, 1 + .015 * np.sin(month / 4)), 6)
    unit_price = np.round(demand.price[market, draft["product"], month] / usd_rate, 2)
    gross = np.round(unit_price * draft.units, 2)
    discount = np.round(gross * draft.discount, 2)
    net = np.round(gross - discount, 2)
    cost = np.round(demand.cost[draft["product"]] * demand.inflation[month] / usd_rate * draft.units
                    * rng.normal(1, .012, len(draft)), 2)
    return pd.DataFrame({
        "transaction_id": [f"TXN-{i:06d}" for i in range(1, len(draft) + 1)],
        "transaction_date": pd.DatetimeIndex(draft.day),
        "country_id": MARKETS.country_id.to_numpy()[market],
        "store_id": ref.stores.store_id.to_numpy()[draft.store],
        "product_id": ref.products.product_id.to_numpy()[draft["product"]],
        "channel_id": ref.stores.channel_id.to_numpy()[draft.store],
        "units_sold": draft.units,
        "unit_price": unit_price,
        "gross_sales": gross,
        "discount_amount": discount,
        "net_sales": net,
        "cost_of_goods_sold": cost,
        "gross_profit": np.round(net - cost, 2),
        "currency_code": currency,
        "exchange_rate_to_usd": usd_rate,
        "net_sales_usd": np.round(net * usd_rate, 2),
        "promotion_id": draft.promotion_id,
    })
