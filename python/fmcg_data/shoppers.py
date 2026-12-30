"""Simulates shopper survey answers."""
import numpy as np
import pandas as pd

from .settings import END, OWN_BRAND, ROWS, START

AGES = ["18–24", "25–34", "35–44", "45–54", "55+"]
INCOMES = ["Low", "Middle", "Upper-Middle", "High"]
PRICE_SENSITIVITY = {"Low": 4.0, "Middle": 3.4, "Upper-Middle": 2.7, "High": 2.1}
DRIVERS = ["Price / Value", "Promotions / Discounts", "Product Quality", "Brand Trust",
           "Availability / Convenience", "Sustainability / Ingredients"]


def build_shopper_survey(rng, ref, stock):
    appeal = dict(zip(ref.brands.brand_id, rng.normal(0, .35, len(ref.brands))))
    rows = [_answer(rng, ref, stock, appeal) for _ in range(ROWS["shoppers"])]
    result = pd.DataFrame(rows).sort_values(["survey_date", "store_id"]).reset_index(drop=True)
    result.insert(0, "survey_response_id", [f"SR-{i:05d}" for i in range(1, len(result) + 1)])
    return result


def _score(value):
    """Round to a whole score from 1 to 5."""
    return int(np.clip(round(value), 1, 5))


def _answer(rng, ref, stock, appeal):
    store = int(rng.choice(len(ref.stores), p=ref.store_size / ref.store_size.sum()))
    sold_here = [c for c in ref.categories.category_id if stock.eligible[store][ref.category == c].any()]
    category = str(rng.choice(sold_here))
    brands = ref.brands[ref.brands.category_id == category]
    chance = np.exp([appeal[brand] * 1.5 + (.25 if kind == OWN_BRAND else 0)
                     for brand, kind in zip(brands.brand_id, brands.brand_type)])
    chance /= chance.sum()

    brand = str(rng.choice(brands.brand_id, p=chance))
    prefers_this = rng.random() < .58
    preferred = brand if prefers_this else str(rng.choice(brands.brand_id, p=chance))
    income = str(rng.choice(INCOMES, p=[.28, .42, .2, .1]))
    age = str(rng.choice(AGES, p=[.17, .27, .24, .18, .14]))
    price_sensitivity = _score(rng.normal(PRICE_SENSITIVITY[income], .85))
    satisfaction = _score(rng.normal(3.6 + appeal[brand] - (.5 if preferred != brand else 0), .85))
    young = .06 if age in AGES[:2] else 0
    likes_promotions = bool(rng.random() < .15 + .11 * price_sensitivity + young)
    driver_chance = np.array([.10 + .06 * price_sensitivity, .08 + .05 * price_sensitivity,
                              .24, .18, .16, .10])
    driver = str(rng.choice(DRIVERS, p=driver_chance / driver_chance.sum()))
    date = START + pd.Timedelta(days=int(rng.integers((END - START).days + 1)))
    gender = str(rng.choice(["Female", "Male", "Non-Binary", "Prefer Not To Say"],
                            p=[.52, .44, .02, .02]))
    frequency = str(rng.choice(["Weekly", "Monthly", "Occasionally", "Daily"], p=[.38, .34, .17, .11]))
    intent = _score(rng.normal(1.2 + .65 * satisfaction + (.3 if likes_promotions else 0), .75))
    # Only shoppers who prefer another brand can switch. Satisfaction does not affect this step.
    switches = bool(preferred != brand and rng.random() < .6)
    return {
        "survey_date": date,
        "country_id": ref.stores.country_id[store],
        "store_id": ref.stores.store_id[store],
        "channel_id": ref.stores.channel_id[store],
        "category_id": category,
        "brand_id": brand,
        "age_group": age,
        "shopper_gender": gender,
        "income_segment": income,
        "purchase_frequency": frequency,
        "preferred_brand": preferred,
        "purchase_driver": driver,
        "price_sensitivity_score": price_sensitivity,
        "brand_satisfaction_score": satisfaction,
        "purchase_intent_score": intent,
        "competitor_switching": switches,
        "promotion_influence": likes_promotions,
    }
