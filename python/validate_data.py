"""Check the dataset files against each other.

Usage:
    python python/validate_data.py                      # checks the published data folder
    python python/validate_data.py --data my_folder

Each check counts the rows that break a rule. Zero rows means PASS.
Results are written to validation_results.csv in the same folder.
"""
import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
FIRST_DAY, LAST_DAY = "2023-12-01", "2026-11-30"
TABLES = {
    "product master": "product_master", "store": "store_reference", "market": "market_reference",
    "channel": "channel_reference", "brand": "brand_reference", "category": "category_reference",
    "sales": "sales_transactions", "distribution": "distribution", "competitor": "market_competitor",
    "shopper": "shopper_insights", "shelf": "shelf_audits", "promotions": "promotions",
    "launches": "product_launches",
}
ACTIVITY = ["sales", "distribution", "competitor", "shopper", "shelf", "promotions", "launches"]


class Checker:
    def __init__(self, folder):
        self.t = {name: pd.read_csv(folder / f"{file}_conformed.csv", keep_default_na=False,
                                    na_values=[""], encoding="utf-8")
                  for name, file in TABLES.items()}
        self.results = []

    def check(self, area, name, failing_rows, note=""):
        failing_rows = int(failing_rows)
        self.results.append((area, name, "FAIL" if failing_rows else "PASS", failing_rows, note))

    # ---- keys and links -------------------------------------------------------------------
    def check_keys(self):
        for name, table in self.t.items():
            key = table.iloc[:, 0]
            self.check("Primary key", f"{name}: {table.columns[0]} unique and not null",
                       key.duplicated().sum() + key.isna().sum())
        grains = {
            "sales": ["store_id", "product_id", "transaction_date"],
            "distribution": ["store_id", "product_id", "reporting_month"],
            "competitor": ["brand_id", "category_id", "country_id", "channel_id", "reporting_month"],
            "shelf": ["store_id", "brand_id", "product_id", "audit_date"],
            "promotions": ["store_id", "product_id", "campaign_id"],
            "launches": ["product_id", "country_id"],
        }
        for name, columns in grains.items():
            self.check("Grain", f"{name}: one row per {' + '.join(columns)}",
                       self.t[name].duplicated(columns).sum())

    def check_links(self):
        t = self.t
        for name in ACTIVITY:
            table = t[name]
            self.check("Foreign key", f"{name}: country in market list",
                       (~table.country_id.isin(t["market"].country_id)).sum())
            self.check("Coverage", f"{name}: all six markets present", 6 - table.country_id.nunique())
            if "channel_id" in table:
                self.check("Foreign key", f"{name}: channel in channel list",
                           (~table.channel_id.isin(t["channel"].channel_id)).sum())
            if "category_id" in table:
                self.check("Foreign key", f"{name}: category in category list",
                           (~table.category_id.isin(t["category"].category_id)).sum())
            if "brand_id" in table:
                joined = table.merge(t["brand"], on="brand_id", how="left", suffixes=("", "_list"))
                self.check("Foreign key", f"{name}: brand in brand list and in the same category",
                           (joined.category_id != joined.category_id_list).sum())
            if "product_id" in table:
                self.check("Foreign key", f"{name}: product in product master",
                           (~table.product_id.dropna().isin(t["product master"].product_id)).sum(),
                           f"{table.product_id.isna().sum()} null")
            if "store_id" in table:
                joined = table.merge(t["store"], on="store_id", how="left", suffixes=("", "_list"))
                self.check("Same meaning", f"{name}: store exists with the same country and channel",
                           ((joined.country_id != joined.country_id_list)
                            | (joined.channel_id != joined.channel_id_list)).sum())

    def check_product_details(self):
        products, shelf, launches = self.t["product master"], self.t["shelf"], self.t["launches"]
        joined = shelf.dropna(subset=["product_id"]).merge(products, on="product_id", suffixes=("", "_list"))
        self.check("Same meaning", "shelf: brand and category agree with product master",
                   ((joined.brand_id != joined.brand_id_list)
                    | (joined.category_id != joined.category_id_list)).sum(), f"{len(joined)} rows")
        self.check("Same meaning", "shelf: only competitor rows have no product",
                   (shelf.product_id.isna() != (shelf.brand_type == "Competitor")).sum())
        joined = launches.merge(products, on="product_id", suffixes=("", "_list"))
        self.check("Same meaning", "launches: category agrees with product master",
                   (joined.launch_category != joined.category_name).sum())
        self.check("Same meaning", "launches: new product date equals product master date",
                   ((joined.launch_type == "New Product") & (joined.launch_date != joined.launch_date_list)).sum())

    # ---- dates ----------------------------------------------------------------------------
    def check_dates(self):
        t = self.t
        first_sale = self._first_allowed_dates()
        activity = [("sales", t["sales"], "transaction_date"),
                    ("distribution listed", t["distribution"][t["distribution"].product_listed], "reporting_month"),
                    ("shelf", t["shelf"].dropna(subset=["product_id"]), "audit_date"),
                    ("promotions", t["promotions"], "start_date")]
        for name, table, column in activity:
            joined = table.merge(first_sale, on=["product_id", "country_id"])
            length = 7 if name == "distribution listed" else 10  # monthly rows compare months
            self.check("Timing", f"{name}: none before launch in that market",
                       (joined[column].str[:length] < joined["first_date"].str[:length]).sum())
        columns = [("sales", "transaction_date"), ("distribution", "reporting_month"),
                   ("competitor", "reporting_month"), ("shopper", "survey_date"), ("shelf", "audit_date"),
                   ("promotions", "start_date"), ("promotions", "end_date")]
        for name, column in columns:
            self.check("Timing", f"{name}: {column} inside Dec 2023 - Nov 2026",
                       (~t[name][column].between(FIRST_DAY, LAST_DAY)).sum())
        for name in ["distribution", "competitor"]:
            month = t[name].reporting_month
            self.check("Timing", f"{name}: month stored as first day", (pd.to_datetime(month).dt.day != 1).sum())
            self.check("Coverage", f"{name}: 36 months", 36 - month.nunique())

    def _first_allowed_dates(self):
        """First launch date of every product in every country. Year 2999 means never launched."""
        pairs = (self.t["product master"][["product_id", "launch_date"]]
                 .merge(self.t["market"][["country_id"]], how="cross")
                 .merge(self.t["launches"][["product_id", "country_id", "launch_date"]],
                        on=["product_id", "country_id"], how="left", suffixes=("_list", "")))
        old_product = pairs.launch_date_list < "2023-01-01"
        pairs["first_date"] = pairs.launch_date.fillna(pairs.launch_date_list.where(old_product)).fillna("2999-01-01")
        return pairs[["product_id", "country_id", "first_date"]]

    # ---- totals and formulas --------------------------------------------------------------
    def check_sales_and_promotions(self):
        sales, promotions = self.t["sales"], self.t["promotions"]
        errors = (((sales.units_sold * sales.unit_price - sales.gross_sales).abs() > .02)
                  | ((sales.gross_sales - sales.discount_amount - sales.net_sales).abs() > .02)
                  | ((sales.net_sales - sales.cost_of_goods_sold - sales.gross_profit).abs() > .02)
                  | ((sales.net_sales * sales.exchange_rate_to_usd - sales.net_sales_usd).abs() > .011))
        self.check("Arithmetic", "sales: gross, net, profit and USD reconcile", errors.sum())

        promoted = sales.dropna(subset=["promotion_id"]).merge(promotions, on="promotion_id", suffixes=("", "_promo"))
        wrong = ((promoted.store_id != promoted.store_id_promo) | (promoted.product_id != promoted.product_id_promo)
                 | (promoted.transaction_date < promoted.start_date) | (promoted.transaction_date > promoted.end_date))
        self.check("Reconcile", "sales rows in promotions: same store, product and inside dates", wrong.sum(),
                   f"{len(promoted)} rows")
        windows = promotions[["store_id", "product_id", "start_date", "end_date", "promotion_id"]]
        joined = sales.merge(windows, on=["store_id", "product_id"], suffixes=("", "_promo"))
        inside = joined[joined.transaction_date.between(joined.start_date, joined.end_date)]
        self.check("Reconcile", "every sale inside a promotion window carries its promotion_id",
                   (inside.promotion_id != inside.promotion_id_promo).sum())
        totals = promoted.groupby("promotion_id").agg(units=("units_sold", "sum"), value=("net_sales_usd", "sum"))
        indexed = promotions.set_index("promotion_id")
        totals = totals.reindex(indexed.index)
        self.check("Reconcile", "promotions: units and sales equal the sales table",
                   ((totals.units != indexed.promotional_units)
                    | ((totals.value - indexed.promotional_sales).abs() > .02)).sum())
        self.check("Arithmetic", "promotions: incremental units",
                   (promotions.promotional_units - promotions.baseline_units != promotions.incremental_units).sum())
        roi = (promotions.incremental_gross_profit_usd - promotions.promotion_cost) / promotions.promotion_cost * 100
        self.check("Arithmetic", "promotions: ROI = (incremental gross profit - cost) / cost",
                   ((roi - promotions.promotional_roi).abs() > .02).sum())

    def check_launches(self):
        launches = self.t["launches"]
        joined = launches.merge(self.t["sales"], on=["product_id", "country_id"])
        day = (pd.to_datetime(joined.transaction_date) - pd.to_datetime(joined.launch_date)).dt.days
        for days in (30, 90):
            total = joined[(day >= 0) & (day < days)].groupby("launch_id").net_sales_usd.sum()
            total = total.reindex(launches.launch_id).fillna(0).to_numpy()
            stored = launches[f"first_{days}_day_sales"]
            self.check("Reconcile", f"launches: first {days}-day sales equal the sales table",
                       ((stored - total).abs() > .02).sum(), f"{int(stored.notna().sum())} evaluable")
        achieved = launches.first_90_day_sales / launches.first_90_day_sales_target * 100
        self.check("Arithmetic", "launches: 90-day target achievement",
                   ((achieved - launches.launch_target_achievement).abs() > .02).sum())

    def check_market_and_distribution(self):
        panel, checks = self.t["competitor"], self.t["distribution"]
        groups = panel.groupby(["reporting_month", "country_id", "channel_id", "category_id"]).agg(
            share=("market_share_value", "sum"), brands=("brand_id", "size"))
        self.check("Arithmetic", "competitor: shares sum to 100% with six brands",
                   (((groups.share - 100).abs() > .05) | (groups.brands != 6)).sum(), f"{len(groups)} groups")
        by_product = checks.groupby(["product_id", "country_id", "reporting_month"])
        self.check("Conflicts", "distribution: one percentage per product, market and month",
                   (by_product.numeric_distribution.nunique() > 1).sum()
                   + (by_product.weighted_distribution.nunique() > 1).sum())
        self.check("Conflicts", "distribution: listed only if eligible, available only if listed",
                   ((checks.product_listed & ~checks.store_eligible)
                    | (checks.product_available & ~checks.product_listed)).sum())
        self.check("Conflicts", "distribution: out-of-stock days blank when unlisted, never above days in month",
                   ((checks.product_listed == checks.out_of_stock_days.isna())
                    | (checks.out_of_stock_days > pd.to_datetime(checks.reporting_month).dt.days_in_month)).sum())

    def check_answers_and_blanks(self):
        shopper = self.t["shopper"]
        self.check("Conflicts", "shopper: switching only when preferred brand differs",
                   (shopper.competitor_switching & (shopper.brand_id == shopper.preferred_brand)).sum())
        allowed = ("promotion_id", "product_id", "out_of_stock_days")
        blanks = {name: {column: int(count) for column, count in self.t[name].isna().sum().items()
                         if count and column not in allowed} for name in ACTIVITY}
        self.check("Nulls", "no unexpected nulls outside launches",
                   sum(sum(counts.values()) for name, counts in blanks.items() if name != "launches"),
                   str(blanks["launches"]))

    # ---- names ----------------------------------------------------------------------------
    def check_names(self):
        products, brands = self.t["product master"], self.t["brand"]
        pairs = list(zip(products.product_name, products.brand_name, products.pack_type))
        self.check("Names", "brand: only 'Own brand' and 'Competitor' labels",
                   (~brands.brand_type.isin(["Own brand", "Competitor"])).sum())
        self.check("Names", "brand: product master brands match own brands in the brand list",
                   len(set(products.brand_name) ^ set(brands[brands.brand_type == "Own brand"].brand_name)))
        self.check("Names", "product: name starts with its brand",
                   sum(not name.startswith(brand + " ") for name, brand, _ in pairs))
        self.check("Names", "product: name ends with its pack type",
                   sum(not name.endswith(" " + pack) for name, _, pack in pairs))

    def run(self):
        self.check_keys()
        self.check_links()
        self.check_product_details()
        self.check_dates()
        self.check_sales_and_promotions()
        self.check_launches()
        self.check_market_and_distribution()
        self.check_answers_and_blanks()
        self.check_names()
        return pd.DataFrame(self.results, columns=["Area", "Check", "Result", "Failing rows", "Note"])


def main():
    parser = argparse.ArgumentParser(description="Check the dataset files.")
    parser.add_argument("--data", type=Path, default=ROOT / "data")
    folder = parser.parse_args().data
    results = Checker(folder).run()
    results.to_csv(folder / "validation_results.csv", index=False, encoding="utf-8-sig")
    failed = results[results.Result == "FAIL"]
    print(failed.to_string() if len(failed) else "No failures")
    print(f"{len(results) - len(failed)} of {len(results)} checks passed")
    sys.exit(1 if len(failed) else 0)


if __name__ == "__main__":
    main()
