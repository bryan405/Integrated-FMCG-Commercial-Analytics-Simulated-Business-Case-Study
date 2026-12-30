"""Plans product launches by country and measures their results from the sales rows."""
import numpy as np
import pandas as pd

from .settings import END, MARKETS, MONTHS, ROWS, START, month_number

NEW_PRODUCT = "New Product"
EXPANSION = "Market Expansion"


def plan_launches(rng, products):
    """Choose when each product starts in each country.

    Returns the launch list and a product-by-country table of launch dates.
    A blank date means that the product was not launched in that country.
    """
    first_launch = pd.to_datetime(products.launch_date)
    is_old = first_launch < "2023-01-01"
    dates = pd.DataFrame({country: first_launch for country in MARKETS.country_id})
    launches = []

    def add(product, market, actual, kind):
        delay = int(rng.integers(31, 100)) if rng.random() < .13 else int(rng.integers(0, 8))
        launches.append((product, market, actual, actual - pd.Timedelta(days=delay), kind))
        dates.loc[product, MARKETS.country_id[market]] = actual

    # New products start in one country and may expand later.
    candidates = []
    for product in np.flatnonzero(~is_old):
        first = int(rng.choice(6, p=MARKETS.store_count / MARKETS.store_count.sum()))
        dates.loc[product] = pd.NaT
        add(product, first, first_launch[product], NEW_PRODUCT)
        next_date = first_launch[product]
        for market in rng.permutation([m for m in range(6) if m != first]):
            next_date = next_date + pd.Timedelta(days=int(rng.integers(30, 160)))
            candidates.append((product, int(market), next_date))
    candidates = [c for c in candidates if c[2] <= pd.Timestamp("2026-10-31")]

    expansions_needed = ROWS["launches"] - int((~is_old).sum())
    chosen = sorted(rng.permutation(len(candidates))[:expansions_needed - 25])
    for index in chosen:
        product, market, date = candidates[index]
        add(product, market, date, EXPANSION)

    # A few older products also enter a new country.
    pairs = [(product, market) for product in np.flatnonzero(is_old) for market in range(6)]
    for index in rng.permutation(len(pairs))[:expansions_needed - len(chosen)]:
        product, market = pairs[index]
        date = pd.Timestamp("2023-06-01") + pd.Timedelta(days=int(rng.integers(0, 1130)))
        add(product, market, date, EXPANSION)
    return launches, dates


def measure_launches(rng, ref, launches, stock, demand, sales):
    """Compare planned and actual stores, and add up early sales for each launch."""
    products = ref.products
    rows = []
    for product, market, launch_date, planned_date, kind in launches:
        in_market = ref.store_market == market
        eligible = stock.eligible[in_market][:, product]
        listing_dates = stock.first_listed[in_market][:, product][stock.will_list[in_market][:, product]]
        days_to_list = np.sort((listing_dates - np.datetime64(launch_date, "D")).astype(int))
        planned_stores = max(1, int(np.ceil(eligible.sum() * rng.uniform(.62, .92))))
        actual_stores = int((days_to_list <= 90).sum())
        age = (END - launch_date).days

        launch_sales = sales[(sales.product_id == products.product_id[product])
                             & (sales.country_id == MARKETS.country_id[market])]
        sale_age = (launch_sales.transaction_date - launch_date).dt.days
        has_90_days = age >= 90
        before_data = launch_date < START

        def sales_in_first(days):
            if before_data or age < days:
                return None
            in_window = (sale_age >= 0) & (sale_age < days)
            return round(float(launch_sales.net_sales_usd[in_window].sum()), 2)

        stores_for_60pct = int(np.ceil(.6 * planned_stores))
        days_to_60pct = None
        if len(days_to_list) >= stores_for_60pct and days_to_list[stores_for_60pct - 1] <= age:
            days_to_60pct = int(days_to_list[stores_for_60pct - 1])

        units_90 = None
        if has_90_days and not before_data:
            units_90 = int(launch_sales.units_sold[(sale_age >= 0) & (sale_age < 90)].sum())
        month = max(0, min(len(MONTHS) - 1, int(month_number([launch_date])[0])))
        expected = (demand.price[market, product, month] * demand.unit_scale[product]
                    * demand.base[product] ** .5 * MARKETS.demand[market] * 5.5)
        sales_90 = sales_in_first(90)
        # This target partly uses actual sales, so target achievement is unreliable.
        blended = expected if sales_90 is None else (
            expected ** .35 * max(sales_90, .2 * expected) ** .65 * 1.05)
        target = round(float(blended * rng.lognormal(0, .32)), 2)
        channel = str(rng.choice(["CHN-SUPER", "CHN-HYPER", "CHN-CONV", "CHN-ECOM"]))
        budget = round(target * rng.uniform(.10, .25), 2)

        rows.append({
            "product_id": products.product_id[product],
            "country_id": MARKETS.country_id[market],
            "launch_date": launch_date,
            "launch_type": kind,
            "launch_category": products.category_name[product],
            "launch_channel": channel,
            "planned_distribution": planned_stores,
            "actual_distribution": actual_stores if has_90_days else None,
            "launch_budget": budget,
            "first_30_day_sales": sales_in_first(30),
            "first_90_day_sales": sales_90,
            "first_90_day_units": units_90,
            "launch_target_achievement": None if sales_90 is None else round(sales_90 / target * 100, 2),
            "launch_status": "Delayed" if (launch_date - planned_date).days > 30 else "Launched",
            "days_since_launch": age,
            "distribution_achievement_percentage":
                round(actual_stores / planned_stores * 100, 4) if has_90_days else None,
            "eligible_for_90_day_evaluation": bool(has_90_days and not before_data),
            "validated_90_day_sales": sales_90,
            "planned_launch_date": planned_date,
            "category_id": products.category_id[product],
            "first_90_day_sales_target": target,
            "days_to_60pct_of_planned_distribution": days_to_60pct,
        })
    result = (pd.DataFrame(rows).sort_values(["launch_date", "product_id", "country_id"])
              .reset_index(drop=True))
    for column in ["actual_distribution", "first_90_day_units", "days_to_60pct_of_planned_distribution"]:
        result[column] = result[column].astype("Int64")
    result.insert(0, "launch_id", [f"LCH-{i:05d}" for i in range(1, len(result) + 1)])
    return result
