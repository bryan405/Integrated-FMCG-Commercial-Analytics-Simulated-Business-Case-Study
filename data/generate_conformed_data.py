"""Generates the conformed Nestle commercial analytics datasets (synthetic data, fixed seed).

Usage: python generate_conformed_data.py "<path to original product_master.csv>" "<output folder>"
The original product master is read and copied unchanged. No original file is written to.
Every fact draws its product, store, channel, market, brand and category from the same reference lists.
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2])
if (OUT / "product_master.csv").resolve() == SRC.resolve():
    sys.exit("Output folder must not be the folder that holds the original files.")
OUT.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(20261227)
START, END = pd.Timestamp("2023-12-01"), pd.Timestamp("2026-11-30")
MONTHS = pd.date_range(START, END, freq="MS"); M = len(MONTHS); DIM = MONTHS.days_in_month.to_numpy()

# ---------------------------------------------------------------- reference lists
master = pd.read_csv(SRC, encoding="utf-8"); master = master.sort_values("product_id").reset_index(drop=True); P = len(master)
CATS = master[["category_id", "category_name"]].drop_duplicates().sort_values("category_id").reset_index(drop=True)
MK = pd.DataFrame([("PA", "Panama", "PAB", 1.0, 22, 1.10, .82, .06), ("CRI", "Costa Rica", "CRC", .00195, 22, 1.05, .84, .06),
    ("GTM", "Guatemala", "GTQ", .1295, 28, 1.25, .76, .09), ("HN", "Honduras", "HNL", .0385, 18, .80, .66, .15),
    ("SLV", "El Salvador", "USD", 1.0, 16, .85, .74, .09), ("NIC", "Nicaragua", "NIO", .0272, 14, .60, .62, .14)],
    columns=["country_id", "market_name", "currency_code", "fx", "n_stores", "demand", "listing", "oos"])
CH = pd.DataFrame([("CHN-SUPER", "Supermarket", 1.5, .10, -.01), ("CHN-HYPER", "Hypermarket", 2.2, .12, -.02), ("CHN-CONV", "Convenience", .6, -.08, .03),
    ("CHN-TRAD", "Traditional trade", .45, -.14, .05), ("CHN-PHARM", "Pharmacy", .5, .0, .0), ("CHN-ECOM", "E-commerce", 1.0, .08, .01)],
    columns=["channel_id", "channel_name", "size", "listing", "oos"])
rows = []
for k in MK.itertuples():
    fixed = ["CHN-ECOM", "CHN-HYPER", "CHN-HYPER", "CHN-PHARM"]
    chans = fixed + list(rng.choice(["CHN-SUPER", "CHN-CONV", "CHN-TRAD"], k.n_stores - 4, p=[.42, .30, .28]))
    for i, c in enumerate(chans, 1):
        rows.append((f"STR-{k.country_id}-{i:03d}", f"{k.market_name} {CH.set_index('channel_id').channel_name[c]} {i:02d}", k.country_id, c))
store = pd.DataFrame(rows, columns=["store_id", "store_name", "country_id", "channel_id"]); S = len(store)
ci = store.country_id.map({v: i for i, v in enumerate(MK.country_id)}).to_numpy(); hi = store.channel_id.map({v: i for i, v in enumerate(CH.channel_id)}).to_numpy()
size = CH["size"].to_numpy()[hi] * rng.lognormal(0, .30, S); execq = np.clip(rng.normal(0, 1, S), -2, 2)
store["annual_category_sales_index"] = (size / size.mean() * 100).round(1)
COMP = {"CAT-01": ["Jacobs", "Lavazza", "Folgers"], "CAT-02": ["Danone", "Lactalis", "Fairlife"], "CAT-03": ["Similac", "Enfamil", "Aptamil"], "CAT-04": ["Cadbury", "Mars", "Ferrero"],
        "CAT-05": ["Knorr", "Heinz", "Campbell"], "CAT-06": ["Breakfast Competitor A", "Breakfast Competitor B", "Breakfast Competitor C"], "CAT-07": ["Pedigree", "Whiskas", "Royal Canin"]}
nb = master[["brand_id", "brand_name", "category_id"]].drop_duplicates().assign(brand_type="Nestlé")
cb = pd.DataFrame([(f"BRD-C{n:02d}", b, c, "Competitor") for n, (c, b) in enumerate([(c, b) for c, v in COMP.items() for b in v], 1)], columns=["brand_id", "brand_name", "category_id", "brand_type"])
brand = pd.concat([nb, cb], ignore_index=True)

# ---------------------------------------------------------------- product launches by market (NaT = not launched there)
ml = pd.to_datetime(master.launch_date); old = ml < "2023-01-01"
LD = pd.DataFrame({k: ml for k in MK.country_id}); planned = LD.copy(); launches = []
NEXP = 210 - int((~old).sum())
def add(p, k, actual, kind):
    late = int(rng.integers(31, 100)) if rng.random() < .13 else int(rng.integers(0, 8))
    launches.append((p, k, actual, actual - pd.Timedelta(days=late), kind)); LD.loc[p, MK.country_id[k]] = actual
new = list(np.flatnonzero(~old)); cand = []
for p in new:
    first = int(rng.choice(6, p=MK.n_stores / MK.n_stores.sum())); LD.loc[p] = pd.NaT; add(p, first, ml[p], "New Product")
    t = ml[p]
    for k in rng.permutation([x for x in range(6) if x != first]):
        t = t + pd.Timedelta(days=int(rng.integers(30, 160))); cand.append((p, int(k), t))
cand = [c for c in cand if c[2] <= pd.Timestamp("2026-10-31")]
take = [cand[i] for i in sorted(rng.permutation(len(cand))[:NEXP - 25])]
for p, k, t in take: add(p, k, t, "Market Expansion")
pairs = [(p, k) for p in np.flatnonzero(old) for k in range(6)]
for i in rng.permutation(len(pairs))[:NEXP - len(take)]:
    p, k = pairs[i]; add(p, k, pd.Timestamp("2023-06-01") + pd.Timedelta(days=int(rng.integers(0, 1130))), "Market Expansion")
LDs = LD.to_numpy(dtype="datetime64[D]")[:, ci].T            # store x product launch date

# ---------------------------------------------------------------- eligibility, listing, stock
cat = master.category_id.to_numpy(); seg = master.product_segment.to_numpy(); chn = store.channel_id.to_numpy()
elig = np.ones((S, P), bool)
elig[np.ix_(chn == "CHN-CONV", np.isin(cat, ["CAT-07", "CAT-03"]))] = False
elig[np.ix_(chn == "CHN-TRAD", (cat == "CAT-07") | (seg == "Premium"))] = False
elig[np.ix_(chn == "CHN-PHARM", ~np.isin(cat, ["CAT-03", "CAT-02"]) & (seg != "Health & Wellness"))] = False
quality = rng.normal(0, 1, P); launched = ~np.isnat(LDs)
plist = np.clip(MK.listing.to_numpy()[ci][:, None] + CH.listing.to_numpy()[hi][:, None] + .06 * quality[None] + .03 * execq[:, None], .15, .97)
will = elig & launched & (rng.random((S, P)) < plist)
recent = LDs >= np.datetime64("2023-01-01")
lag = np.where(recent, rng.exponential(45, (S, P)) * (1.6 - plist), 0).astype(int)
L0 = np.where(launched, LDs, np.datetime64("2100-01-01")) + lag; L0 = np.where(will, L0, np.datetime64("2100-01-01"))
L1 = np.full((S, P), np.datetime64("2100-01-01"))
late_list = will & ~recent & (rng.random((S, P)) < .12); L0[late_list] = np.datetime64("2024-01-01") + rng.integers(0, 900, late_list.sum())
drop = will & (rng.random((S, P)) < .06); L1[drop] = np.datetime64("2025-01-01") + rng.integers(0, 690, drop.sum())
disc = (master.product_status == "Discontinued").to_numpy(); dd = np.datetime64("2025-06-01") + rng.integers(0, 480, P); L1[:, disc] = np.minimum(L1[:, disc], dd[disc])
L1 = np.maximum(L1, L0 + 30)
ms = MONTHS.to_numpy(dtype="datetime64[D]"); me = ms + DIM - 1
listed = (L0[..., None] <= me) & (L1[..., None] > me)          # on the assortment at month end
poos = np.clip(MK.oos.to_numpy()[ci][:, None] + CH.oos.to_numpy()[hi][:, None] - .015 * execq[:, None] + .012 * rng.normal(0, 1, P)[None], .01, .4)
season_oos = 1 + .35 * np.isin(MONTHS.month, [11, 12])
event = rng.random((S, P, M)) < np.clip(poos[..., None] * 2.6 * season_oos, 0, .8)
oosd = np.where(event & listed, np.minimum(1 + rng.geometric(.11, (S, P, M)), DIM), 0)

# ---------------------------------------------------------------- demand
cat_trend = {"CAT-01": .06, "CAT-02": .01, "CAT-03": .05, "CAT-04": .03, "CAT-05": -.02, "CAT-06": -.05, "CAT-07": .12}
trend = np.array([cat_trend[c] for c in cat]); mk_tr = np.array([.05, .03, .06, -.03, .02, -.05])
rrp = master.recommended_retail_price.to_numpy(); cost = master.standard_cost.to_numpy()
base = np.exp(.35 * quality) * rng.lognormal(0, .35, P)
yr = np.arange(M) / 12; infl = 1 + .03 * yr
seas = np.ones((P, M)); dec = MONTHS.month == 12; seas[np.ix_(cat == "CAT-04", dec)] = 1.7; seas[np.ix_(cat == "CAT-01", dec)] = 1.25; seas[np.ix_(cat == "CAT-06", np.isin(MONTHS.month, [1, 2, 3]))] = 1.15
mkcat = rng.lognormal(0, .18, (6, P))
D = (size[:, None, None] * MK.demand.to_numpy()[ci][:, None, None] * mkcat[ci][..., None] * base[None, :, None] * seas[None] * (1 + trend[None, :, None] + mk_tr[ci][:, None, None]) ** yr
     * np.exp(.10 * execq)[:, None, None] * (1 - oosd / DIM))
price = rrp[None, :, None] * np.array([1.06, 1.08, 1.0, .98, 1.02, .97])[:, None, None] * infl  # market x product x month, USD regular price
unit_scale = 46 * (rrp / 2.5) ** -.55
mon = lambda d: (pd.DatetimeIndex(d).year - 2023) * 12 + pd.DatetimeIndex(d).month - 12

# ---------------------------------------------------------------- promotions
camp = []
names = ["Holiday Celebration", "Back to School", "Summer Refresh", "Family Breakfast", "Mother's Day", "Independence Month", "Year-End Clearance"]
for i, st in enumerate(pd.date_range("2023-12-04", "2026-11-02", periods=26)): camp.append((f"CMP-{st.year}-{i+1:02d}", f"{names[i % 7]} {st.year}", st.normalize()))
TYPES = {"Price Discount": 1.0, "Multi-Buy Offer": 1.10, "Bundle Offer": .95, "In-Store Display": 1.25, "Seasonal Promotion": 1.05, "Buy One Get One": .85}
sp = [(s, p) for s, p in np.argwhere(will)]; order = rng.permutation(len(sp)); promos, used, nprom = [], set(), 2000
elast = np.array([{"Value": 5.5, "Core": 4.6, "Health & Wellness": 3.4, "Premium": 3.0, "Specialty": 2.6}[x] for x in seg])
for i in order:
    if len(promos) == nprom: break
    s, p = sp[i]; c = camp[rng.integers(26)]; st = c[2] + pd.Timedelta(days=int(rng.integers(0, 15))); en = st + pd.Timedelta(days=int(rng.integers(5, 21)))
    a, b = np.datetime64(st, "D"), np.datetime64(min(en, END), "D"); en = pd.Timestamp(b)
    if L0[s, p] + 14 > a or L1[s, p] <= b: continue
    m = int(mon([st])[0]); ty = str(rng.choice(list(TYPES))); disc_ = round(float(rng.triangular(5, 8, 30)), 1); days = (en - st).days + 1
    bl = max(4, int(round(unit_scale[p] * D[s, p, m] * days / 10 * rng.lognormal(0, .2))))
    up = (1 + (elast[p] * .62 * (1 - np.exp(-disc_ / 13)) + .10) * TYPES[ty] * np.exp(.12 * execq[s])) * rng.lognormal(0, .14); promos.append((s, p, c, ty, st, en, disc_, bl, max(1, int(round(bl * up))), m)); used.add((s, p))
assert len(promos) == nprom
promo_window = {(x[0], x[1]): (np.datetime64(x[4], "D"), np.datetime64(x[5], "D")) for x in promos}

# ---------------------------------------------------------------- sales: promotion rows, then launch-period rows, then the rest
sales, seen = [], set()
def put(s, p, day, units, disc_, pid):
    if (s, p, day) in seen: return False
    seen.add((s, p, day)); sales.append((s, p, day, int(units), disc_, pid)); return True
for i, x in enumerate(promos, 1):
    s, p, c, ty, st, en, disc_, bl, un, m = x; days = (en - st).days + 1; n = 2 if (un > 12 and rng.random() < .5) else 1
    dd_ = rng.choice(days, n, replace=False); parts = [un] if n == 1 else [un // 2, un - un // 2]
    for q, z in zip(parts, dd_): put(s, p, np.datetime64(st, "D") + int(z), q, disc_ / 100, f"PRM-{i:06d}")
def draw(target, weight, daywin=None):
    w = weight.ravel(); cs = np.cumsum(w); cs /= cs[-1]
    while len(sales) < target:
        s, p, m = np.unravel_index(np.searchsorted(cs, rng.random()), weight.shape); day = ms[m] + int(rng.integers(DIM[m]))
        if day < L0[s, p] or day >= L1[s, p] or day > np.datetime64(END, "D"): continue
        if daywin is not None and not (LDs[s, p] <= day <= LDs[s, p] + 89): continue
        if (s, p) in promo_window and promo_window[s, p][0] <= day <= promo_window[s, p][1]: continue
        u = max(1, int(round(unit_scale[p] * D[s, p, m] / max(size[s], .1) ** .5 * rng.lognormal(0, .55)))); put(s, p, day, u, rng.choice([0, .02, .03, .05], p=[.8, .08, .07, .05]), "")
act = (L0[..., None] <= me) & (L1[..., None] > ms)
age = (ms[None, None] - LDs[..., None].astype("datetime64[D]")).astype(float); inwin = recent[..., None] & (age > -31) & (age < 90)
draw(len(sales) + 1500, np.where(act & inwin, D, 0) / np.maximum(np.where(act & inwin, D, 0).sum(axis=(1, 2), keepdims=True), 1e-9) * size[:, None, None], daywin=True)
draw(10000, np.where(act, D, 0) ** .8)
sf = pd.DataFrame(sales, columns=["s", "p", "day", "units_sold", "dr", "promotion_id"]).sort_values(["day", "s", "p"]).reset_index(drop=True)
k = ci[sf.s]; m = mon(sf.day); fx = np.round(MK.fx.to_numpy()[k] * np.where(np.isin(MK.currency_code.to_numpy()[k], ["USD", "PAB"]), 1, 1 + .015 * np.sin(m / 4)), 6)
lp = np.round(price[k, sf.p, m] / fx, 2); g = np.round(lp * sf.units_sold, 2); di = np.round(g * sf.dr, 2); net = np.round(g - di, 2)
cg = np.round(cost[sf.p] * infl[m] / fx * sf.units_sold * rng.normal(1, .012, len(sf)), 2)
sf["ctry"] = MK.country_id.to_numpy()[k]
tx = pd.DataFrame({"transaction_id": [f"TXN-{i:06d}" for i in range(1, len(sf) + 1)], "transaction_date": pd.DatetimeIndex(sf.day), "country_id": sf.ctry, "store_id": store.store_id.to_numpy()[sf.s], "product_id": master.product_id.to_numpy()[sf.p],
    "channel_id": chn[sf.s], "units_sold": sf.units_sold, "unit_price": lp, "gross_sales": g, "discount_amount": di, "net_sales": net, "cost_of_goods_sold": cg, "gross_profit": np.round(net - cg, 2),
    "currency_code": MK.currency_code.to_numpy()[k], "exchange_rate_to_usd": fx, "net_sales_usd": np.round(net * fx, 2), "promotion_id": sf.promotion_id})

# promotions are completed from the sales rows, so both tables agree
agg = tx[tx.promotion_id != ""].groupby("promotion_id").agg(u=("units_sold", "sum"), v=("net_sales_usd", "sum")); tx["cu"] = tx.cost_of_goods_sold * tx.exchange_rate_to_usd; cu = tx[tx.promotion_id != ""].groupby("promotion_id").cu.sum(); tx = tx.drop(columns="cu"); r = []
for i, x in enumerate(promos, 1):
    s, p, c, ty, st, en, disc_, bl, un, m = x; pid = f"PRM-{i:06d}"; u, v = int(agg.u[pid]), float(agg.v[pid]); reg = price[ci[s], p, m]; uc = cu[pid] / u
    cst = round(.5 + v * .6 * {"Price Discount": .02, "Multi-Buy Offer": .03, "Bundle Offer": .04, "In-Store Display": .07, "Seasonal Promotion": .04, "Buy One Get One": .03}[ty] * rng.uniform(.6, 1.4), 2)
    igp = round((v - cu[pid]) - bl * (reg - uc), 2)
    r.append((pid, c[0], master.product_id[p], store.country_id[s], store.store_id[s], chn[s], c[1], ty, st, en, disc_, round(v / u, 4), bl, u, u - bl, round(v, 2), cst, round((igp - cst) / cst * 100, 2), (en - st).days + 1, u - bl, "MATCHED", "VALID", round(reg, 4), igp, "Modelled expected units for the same store, product and dates without promotion"))
promo = pd.DataFrame(r, columns=["promotion_id", "campaign_id", "product_id", "country_id", "store_id", "channel_id", "campaign_name", "promotion_type", "start_date", "end_date", "discount_percentage", "promotional_price", "baseline_units", "promotional_units", "incremental_units", "promotional_sales", "promotion_cost", "promotional_roi",
    "promotion_duration_days", "calculated_incremental_units", "product_match_status", "data_quality_status", "regular_price_usd", "incremental_gross_profit_usd", "baseline_method"])

# ---------------------------------------------------------------- distribution: 10,000 observations; percentages come from the full market picture
okm = launched[..., None] & (LDs[..., None] <= me)
def share(weight):
    out = np.zeros((6, P, M))
    for q in range(6):
        i = ci == q; e = (elig[i][..., None] & okm[i]) * weight[i][:, None, None]; n = (listed[i] & elig[i][..., None]) * weight[i][:, None, None]; t = e.sum(0); out[q] = np.divide(n.sum(0) * 100, t, out=np.zeros_like(t, float), where=t > 0)
    return out.round(2)
ND, WD = share(np.ones(S)), share(size); w = np.where(elig, 1.0, .20)[..., None] * okm; per = np.full(M, 10000 // M); per[:10000 - per.sum()] += 1; rr = []
for m in range(M):
    q = w[..., m].ravel(); ix = rng.choice(len(q), per[m], replace=False, p=q / q.sum())
    for s, p in zip(*np.unravel_index(np.sort(ix), (S, P))):
        L, o = bool(listed[s, p, m]), int(oosd[s, p, m]); av = L and rng.random() >= o / DIM[m]
        inv = int(rng.poisson(max(2, unit_scale[p] * D[s, p, m] * .8 * (.4 if o >= 6 else 1)))) if av else 0
        if av: inv = max(inv, 1)
        stt = "Not Eligible" if not elig[s, p] else "Distribution Gap" if not L else "Out of Stock" if not av else "Low Stock" if o >= 6 else "Active"
        rr.append((MONTHS[m], store.country_id[s], store.store_id[s], master.product_id[p], chn[s], bool(elig[s, p]), L, av, WD[ci[s], p, m], ND[ci[s], p, m], o if L else None, inv, stt))
dist = pd.DataFrame(rr, columns=["reporting_month", "country_id", "store_id", "product_id", "channel_id", "store_eligible", "product_listed", "product_available", "weighted_distribution", "numeric_distribution", "out_of_stock_days", "inventory_units", "distribution_status"])
dist["out_of_stock_days"] = dist.out_of_stock_days.astype("Int64"); dist.insert(0, "distribution_id", [f"DIST-{i:06d}" for i in range(1, len(dist) + 1)])

# ---------------------------------------------------------------- competitor panel: full grid, 6 markets x 7 categories x 6 brands x 2 channels x 36 months
rr = []; PN = [0, 1]  # supermarket and hypermarket sell every category
for q, a in enumerate(MK.itertuples()):
    for h in PN:
        inx = (ci == q) & (hi == h)
        for c in CATS.category_id:
            b = brand[brand.category_id == c]; tr = np.where(b.brand_type == "Competitor", rng.normal(.025, .05, len(b)), 0); bs = rng.lognormal(0, .3, len(b)); pr = np.median(rrp[cat == c]) * np.where(b.brand_type == "Competitor", rng.normal(.96, .10, len(b)), rng.normal(1.02, .06, len(b)))
            pb = np.where(b.brand_type == "Competitor", rng.uniform(12, 28, len(b)), rng.uniform(12, 22, len(b))); pt = rng.normal(0, 1.5, len(b)); val = np.zeros((len(b), M)); reach = np.zeros((len(b), M))
            for j, x in enumerate(b.itertuples()):
                if x.brand_type == "Nestlé":
                    pp = (master.brand_id == x.brand_id).to_numpy(); act_ = listed[np.ix_(inx, pp)]; val[j] = (D[np.ix_(inx, pp)] * act_ * (rrp[pp] * unit_scale[pp])[None, :, None]).sum((0, 1)); reach[j] = act_.any(1).mean(0) * 100 if inx.any() else 0
            nest = val.sum(0); ref = nest.mean() * 1.25 / 3
            for j in np.flatnonzero(b.brand_type == "Competitor"): val[j] = ref * bs[j] * (1 + tr[j]) ** yr * (nest / nest.mean()) ** .5; reach[j] = np.clip(rng.normal(78, 6) + rng.normal(0, 2, M), 30, 100)
            val = val * rng.lognormal(0, .05, val.shape) * 900; asp = pr[:, None] * infl * rng.lognormal(0, .015, val.shape); vol = val / asp; pro = np.clip(pb[:, None] + pt[:, None] * yr + rng.normal(0, 2, val.shape), 2, 45)
            sv, su = val / val.sum(0) * 100, vol / vol.sum(0) * 100
            for m in range(M):
                for j, x in enumerate(b.itertuples()): rr.append((MONTHS[m], a.country_id, CH.channel_id[h], c, x.brand_id, x.brand_name, x.brand_type, round(val[j, m], 2), round(vol[j, m], 2), round(sv[j, m], 2), round(su[j, m], 2), round(asp[j, m], 4), round(reach[j, m], 2), round(pro[j, m], 2), "Simulated retail panel"))
comp = pd.DataFrame(rr, columns=["reporting_month", "country_id", "channel_id", "category_id", "brand_id", "brand_name", "brand_type", "estimated_sales_value", "estimated_sales_volume", "market_share_value", "market_share_volume", "average_selling_price", "distribution_reach", "competitor_promotion_rate", "market_source"])
comp = comp.sort_values(["reporting_month", "country_id", "channel_id", "category_id", "brand_id"]).reset_index(drop=True); comp.insert(0, "competitor_record_id", [f"CMP-REC-{i:05d}" for i in range(1, len(comp) + 1)])

# ---------------------------------------------------------------- shelf audits
rr = []; days = (END - START).days + 1; seen = set()
while len(rr) < 5000:
    s = int(rng.integers(S)); dt = np.datetime64(START, "D") + int(rng.integers(days)); m = int(mon([dt])[0]); pos = str(rng.choice(["Main Shelf", "Secondary Display", "Endcap"], p=[.7, .18, .12])); lev = str(rng.choice(["Eye-Level", "Middle", "Top", "Bottom"], p=[.35 + .05 * execq[s], .3, .18, .17 - .05 * execq[s]]))
    if rng.random() < .65:
        ps = np.flatnonzero((L0[s] <= dt) & (L1[s] > dt)); p = int(rng.choice(ps)); c = cat[p]; b = brand[brand.brand_id == master.brand_id[p]].iloc[0]; pid = master.product_id[p]; out = rng.random() < oosd[s, p, m] / DIM[m]; pull = .15 * quality[p]
    else:
        oc = [x for x in CATS.category_id if elig[s][cat == x].any()]; c = str(rng.choice(oc)); b = brand[(brand.category_id == c) & (brand.brand_type == "Competitor")].iloc[int(rng.integers(3))]; pid = None; out = rng.random() < .07; pull = 0
    if (s, b.brand_id, pid, dt) in seen: continue
    seen.add((s, b.brand_id, pid, dt)); f = 0 if out else int(1 + rng.poisson(max(.5, 4 * size[s] ** .5 * np.exp(.12 * execq[s] + pull)))); tot = f + int(rng.poisson(18 * size[s] ** .5)) + 3; pl = 0.0 if out else float(np.clip(rng.normal(76 + 6 * execq[s] + 100 * (.72 - MK.listing[ci[s]]) * -.35, 9), 5, 100)); tag = bool(rng.random() < .88 + .03 * execq[s])
    rr.append((pd.Timestamp(dt), store.country_id[s], store.store_id[s], chn[s], pid, b.brand_id, b.brand_name, b.brand_type, c, pos, lev, f, round(f / tot * 100, 2), tag, bool(rng.random() < .25 + .04 * execq[s]), not out, out, round(pl, 2), round(.6 * pl + 25 * tag + 15 * (not out), 2)))
shelf = pd.DataFrame(rr, columns=["audit_date", "country_id", "store_id", "channel_id", "product_id", "brand_id", "brand_name", "brand_type", "category_id", "shelf_position", "shelf_level", "facings", "shelf_share_percentage", "price_tag_present", "promotional_display", "product_on_shelf", "out_of_stock", "planogram_compliance", "execution_score"])
shelf = shelf.sort_values(["audit_date", "store_id"]).reset_index(drop=True); shelf.insert(0, "audit_id", [f"AUD-{i:06d}" for i in range(1, len(shelf) + 1)])

# ---------------------------------------------------------------- shopper survey
bq = dict(zip(brand.brand_id, rng.normal(0, .35, len(brand)))); ages, inc = ["18–24", "25–34", "35–44", "45–54", "55+"], ["Low", "Middle", "Upper-Middle", "High"]; rr = []
sc = lambda v: int(np.clip(round(v), 1, 5))
for _ in range(3000):
    s = int(rng.choice(S, p=size / size.sum())); c = str(rng.choice([x for x in CATS.category_id if elig[s][cat == x].any()])); bb = brand[brand.category_id == c]; pw = np.exp([bq[x] * 1.5 + (.25 if t == "Nestlé" else 0) for x, t in zip(bb.brand_id, bb.brand_type)]); pw /= pw.sum()
    b = str(rng.choice(bb.brand_id, p=pw)); pf = b if rng.random() < .58 else str(rng.choice(bb.brand_id, p=pw)); ic = str(rng.choice(inc, p=[.28, .42, .2, .1])); ag = str(rng.choice(ages, p=[.17, .27, .24, .18, .14]))
    ps = sc(rng.normal({"Low": 4.0, "Middle": 3.4, "Upper-Middle": 2.7, "High": 2.1}[ic], .85)); sat = sc(rng.normal(3.6 + bq[b] - (.5 if pf != b else 0), .85)); infl_ = bool(rng.random() < .15 + .11 * ps + (.06 if ag in ages[:2] else 0)); z = np.array([.10 + .06 * ps, .08 + .05 * ps, .24, .18, .16, .10]); drv = str(rng.choice(["Price / Value", "Promotions / Discounts", "Product Quality", "Brand Trust", "Availability / Convenience", "Sustainability / Ingredients"], p=z / z.sum()))
    rr.append((START + pd.Timedelta(days=int(rng.integers(days))), store.country_id[s], store.store_id[s], chn[s], c, b, ag, str(rng.choice(["Female", "Male", "Non-Binary", "Prefer Not To Say"], p=[.52, .44, .02, .02])), ic, str(rng.choice(["Weekly", "Monthly", "Occasionally", "Daily"], p=[.38, .34, .17, .11])), pf, drv, ps, sat, sc(rng.normal(1.2 + .65 * sat + (.3 if infl_ else 0), .75)), bool(pf != b and rng.random() < .6), infl_))
shop = pd.DataFrame(rr, columns=["survey_date", "country_id", "store_id", "channel_id", "category_id", "brand_id", "age_group", "shopper_gender", "income_segment", "purchase_frequency", "preferred_brand", "purchase_driver", "price_sensitivity_score", "brand_satisfaction_score", "purchase_intent_score", "competitor_switching", "promotion_influence"])
shop = shop.sort_values(["survey_date", "store_id"]).reset_index(drop=True); shop.insert(0, "survey_response_id", [f"SR-{i:05d}" for i in range(1, 3001)])

# ---------------------------------------------------------------- launches: results are summed from the sales rows
rr = []
for p, q, ad, pdte, kind in launches:
    i = ci == q; e = elig[i][:, p]; days_ = np.sort((L0[i][:, p][will[i][:, p]] - np.datetime64(ad, "D")).astype(int)); plan = max(1, int(np.ceil(e.sum() * rng.uniform(.62, .92)))); actual = int((days_ <= 90).sum()); since = (END - ad).days
    t = tx[(tx.product_id == master.product_id[p]) & (tx.country_id == MK.country_id[q])]; g = (t.transaction_date - ad).dt.days; ok90 = since >= 90; pre = ad < START
    def win(n): return None if (pre or since < n) else round(float(t.net_sales_usd[(g >= 0) & (g < n)].sum()), 2)
    n60 = int(np.ceil(.6 * plan)); reach_ = int(days_[n60 - 1]) if len(days_) >= n60 and days_[n60 - 1] <= since else None
    u90 = None if (pre or not ok90) else int(t.units_sold[(g >= 0) & (g < 90)].sum()); exp = price[q, p, max(0, min(M - 1, int(mon([ad])[0])))] * unit_scale[p] * base[p] ** .5 * MK.demand[q] * 5.5; s90 = win(90); tgt = round(float((exp if s90 is None else exp ** .35 * max(s90, .2 * exp) ** .65 * 1.05) * rng.lognormal(0, .32)), 2)
    rr.append((ad, master.product_id[p], MK.country_id[q], ad, kind, master.category_name[p], str(rng.choice(["CHN-SUPER", "CHN-HYPER", "CHN-CONV", "CHN-ECOM"])), plan, actual if ok90 else None, round(tgt * rng.uniform(.10, .25), 2), win(30), s90, u90, None if s90 is None else round(s90 / tgt * 100, 2), "Delayed" if (ad - pdte).days > 30 else "Launched", since, round(actual / plan * 100, 4) if ok90 else None, bool(ok90 and not pre), s90, pdte, master.category_id[p], tgt, reach_))
launch = pd.DataFrame(rr, columns=["o", "product_id", "country_id", "launch_date", "launch_type", "launch_category", "launch_channel", "planned_distribution", "actual_distribution", "launch_budget", "first_30_day_sales", "first_90_day_sales", "first_90_day_units", "launch_target_achievement", "launch_status", "days_since_launch", "distribution_achievement_percentage", "eligible_for_90_day_evaluation", "validated_90_day_sales",
    "planned_launch_date", "category_id", "first_90_day_sales_target", "days_to_60pct_of_planned_distribution"]).sort_values(["o", "product_id", "country_id"]).drop(columns="o").reset_index(drop=True)
for c in ["actual_distribution", "first_90_day_units", "days_to_60pct_of_planned_distribution"]: launch[c] = launch[c].astype("Int64")
launch.insert(0, "launch_id", [f"LCH-{i:05d}" for i in range(1, len(launch) + 1)])

# ---------------------------------------------------------------- write
files = {"product_master": pd.read_csv(SRC, encoding="utf-8", dtype=str, keep_default_na=False), "sales_transactions": tx, "distribution": dist, "market_competitor": comp, "shopper_insights": shop, "shelf_audits": shelf, "promotions": promo, "product_launches": launch,
    "store_reference": store, "market_reference": MK[["country_id", "market_name", "currency_code"]], "channel_reference": CH[["channel_id", "channel_name"]], "brand_reference": brand, "category_reference": CATS}
for n, df in files.items():
    df = df.copy()
    for c in df.columns:
        if str(df[c].dtype).startswith("datetime"): df[c] = df[c].dt.strftime("%Y-%m-%d")
    df.to_csv(OUT / f"{n}_conformed.csv", index=False, encoding="utf-8"); print(n, df.shape)
