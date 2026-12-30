"""Create the synthetic FMCG datasets.

Usage:
    python python/generate_data.py                      # writes to a new folder, data_generated
    python python/generate_data.py --output my_folder

The product list is an input and is copied without changes. The other 12 files are created.
The same seed and package versions give the same files every time.
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from fmcg_data.availability import build_availability
from fmcg_data.competitors import build_competitor_panel
from fmcg_data.demand import build_demand
from fmcg_data.distribution import build_distribution
from fmcg_data.launches import measure_launches, plan_launches
from fmcg_data.promotions import complete_promotions, plan_promotions
from fmcg_data.reference import build_reference
from fmcg_data.sales import build_sales
from fmcg_data.settings import CHANNELS, MARKETS, SEED
from fmcg_data.shelf_audits import build_shelf_audits
from fmcg_data.shoppers import build_shopper_survey

ROOT = Path(__file__).resolve().parents[1]


def build_tables(product_file):
    """Build every table. The order matters, because all steps share one random sequence."""
    rng = np.random.default_rng(SEED)
    products = (pd.read_csv(product_file, encoding="utf-8")
                .sort_values("product_id").reset_index(drop=True))
    ref = build_reference(rng, products)
    launches, launch_dates = plan_launches(rng, products)
    stock = build_availability(rng, ref, launch_dates)
    demand = build_demand(rng, ref, stock)
    planned = plan_promotions(rng, ref, stock, demand)
    sales = build_sales(rng, ref, stock, demand, planned)
    promotions = complete_promotions(rng, ref, planned, demand, sales)
    distribution = build_distribution(rng, ref, stock, demand)
    competitors = build_competitor_panel(rng, ref, stock, demand)
    audits = build_shelf_audits(rng, ref, stock)
    shoppers = build_shopper_survey(rng, ref, stock)
    launch_results = measure_launches(rng, ref, launches, stock, demand, sales)
    return {
        "product_master": pd.read_csv(product_file, encoding="utf-8", dtype=str, keep_default_na=False),
        "sales_transactions": sales,
        "distribution": distribution,
        "market_competitor": competitors,
        "shopper_insights": shoppers,
        "shelf_audits": audits,
        "promotions": promotions,
        "product_launches": launch_results,
        "store_reference": ref.stores,
        "market_reference": MARKETS[["country_id", "market_name", "currency_code"]],
        "channel_reference": CHANNELS[["channel_id", "channel_name"]],
        "brand_reference": ref.brands,
        "category_reference": ref.categories,
    }


def write_tables(tables, output):
    output.mkdir(parents=True, exist_ok=True)
    for name, table in tables.items():
        table = table.copy()
        for column in table.columns:
            if str(table[column].dtype).startswith("datetime"):
                table[column] = table[column].dt.strftime("%Y-%m-%d")
        table.to_csv(output / f"{name}_conformed.csv", index=False, encoding="utf-8")
        print(f"{name}: {len(table):,} rows")


def main():
    parser = argparse.ArgumentParser(description="Create the synthetic FMCG datasets.")
    parser.add_argument("--products", type=Path, default=ROOT / "data" / "product_master_conformed.csv")
    parser.add_argument("--output", type=Path, default=ROOT / "data_generated")
    options = parser.parse_args()
    if options.output.resolve() == options.products.resolve().parent:
        parser.error("Choose an output folder that does not hold the product list.")
    write_tables(build_tables(options.products), options.output)


if __name__ == "__main__":
    main()
