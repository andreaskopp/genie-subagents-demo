"""Builds dimension tables and the SKU demand weights locally (small data, deterministic)."""

from datetime import date, timedelta

import numpy as np
import pandas as pd

from config import END_DATE, SEED, START_DATE
from datagen import reference_data as ref
from datagen import story

REGION_IDX = {r: i for i, r in enumerate(story.REGIONS)}

# Store traffic seasonality (month 1..12) and region / format adjustments.
TRAFFIC_MONTH = [0.78, 0.72, 0.88, 0.98, 1.08, 1.12, 1.12, 1.04, 0.92, 0.92, 1.10, 1.40]
TRAFFIC_REGION_ADJ = {
    "Pacific Northwest": [0.95, 0.95, 1.00, 1.00, 1.02, 1.05, 1.08, 1.08, 1.00, 0.98, 0.98, 1.00],
    "California": [1.0] * 12,
    "Mountain West": [1.25, 1.25, 1.12, 0.92, 0.92, 1.00, 1.02, 1.00, 0.95, 0.95, 1.00, 1.08],
    "Southwest": [1.05, 1.08, 1.10, 1.05, 1.00, 0.86, 0.84, 0.88, 1.00, 1.05, 1.05, 1.00],
    "Midwest": [0.92, 0.90, 0.98, 1.00, 1.05, 1.05, 1.05, 1.02, 1.00, 0.98, 1.02, 1.05],
    "Northeast": [1.08, 1.08, 0.98, 0.95, 1.00, 1.02, 1.02, 1.00, 1.00, 1.02, 1.00, 1.02],
    "Southeast": [0.98, 1.00, 1.08, 1.08, 1.05, 0.95, 0.92, 0.95, 1.00, 1.05, 1.00, 0.98],
}
SNOW_TOWN_ADJ = [1.45, 1.45, 1.25, 0.70, 0.60, 0.95, 1.15, 1.10, 0.85, 0.75, 0.95, 1.35]
BASE_VISITORS = {"Flagship": 280, "Standard": 110, "Mountain Town": 70}
STORE_LINES_PER_ORDER = 1.55
ONLINE_LINES_PER_ORDER = 1.60
UNITS_PER_LINE = 1.10
TARGET_ONLINE_ORDERS_PER_DAY = 1000


def months_in_window():
    out, d = [], date(START_DATE.year, START_DATE.month, 1)
    while d <= END_DATE:
        out.append(d)
        d = date(d.year + (d.month == 12), d.month % 12 + 1, 1)
    return out


def _rng(k):
    return np.random.default_rng(SEED + k)


def build_dcs():
    rows = []
    for dc_id, name, city, state, region, lat, lon, sqft, opened, wms, golive in ref.DCS:
        rows.append(dict(dc_id=dc_id, dc_name=name, city=city, state=state, region_served=region,
                         latitude=lat, longitude=lon, square_feet=sqft, opened_date=date.fromisoformat(opened),
                         wms_platform=wms, wms_go_live_date=date.fromisoformat(golive) if golive else None))
    return pd.DataFrame(rows)


def build_stores():
    rng = _rng(1)
    rows = []
    dcs = {d[0]: d for d in ref.DCS}
    for i, (name, city, state, region, lat, lon, fmt) in enumerate(ref.STORES, start=1):
        sqft = {"Flagship": rng.integers(36000, 46000), "Standard": rng.integers(14000, 24000),
                "Mountain Town": rng.integers(8000, 12500)}[fmt]
        dc_id = ref.REGION_DC[region]
        dc = dcs[dc_id]
        open_year = int(rng.integers(2006, 2024))
        rows.append(dict(
            store_id=f"ST-{i:03d}", store_name=name, store_format=fmt, region=region, state=state, city=city,
            latitude=lat, longitude=lon, open_date=date(open_year, int(rng.integers(1, 13)), 1),
            square_feet=int(round(sqft, -2)), serving_dc_id=dc_id,
            distance_to_dc_miles=round(ref.haversine_miles(lat, lon, dc[5], dc[6]), 1),
            has_bike_shop=bool(fmt == "Flagship" or rng.random() < 0.55),
            is_snow_town=bool(fmt == "Mountain Town" and name != "Asheville"),
        ))
    df = pd.DataFrame(rows)
    vis = []
    for r in df.itertuples():
        base = BASE_VISITORS[r.store_format]
        if r.store_format == "Standard":
            base *= (r.square_feet / 18000) ** 0.5
        vis.append(base * rng.uniform(0.9, 1.1))
    df["base_visitors"] = np.round(vis, 1)
    conv = rng.uniform(0.29, 0.33, len(df))
    df["base_conversion"] = np.where(df.store_id.isin(story.HIGH_TURNOVER_STORES), story.HIGH_TURNOVER_CONVERSION, conv)
    return df


def build_suppliers():
    rows = []
    rng = _rng(2)
    for (sid, name, country, city, lat, lon, tier, cat, lead, mode, otp, qc, rating) in ref.SUPPLIERS:
        rows.append(dict(supplier_id=sid, supplier_name=name, country=country, city=city, latitude=lat,
                         longitude=lon, supplier_tier=tier, primary_category=cat, contract_lead_time_days=lead,
                         default_transport_mode=mode, payment_terms_days=int(rng.choice([30, 45, 60, 60, 90])),
                         active_since=date(int(rng.integers(2008, 2022)), int(rng.integers(1, 13)), 1),
                         sustainability_rating=rating, x_on_time_prob=otp, x_qc_reject_rate=qc))
    return pd.DataFrame(rows)


def build_metros(stores: pd.DataFrame, dcs: pd.DataFrame):
    rng = _rng(3)
    rows = []
    for i, (name, state, lat, lon, pop_k) in enumerate(ref.METROS, start=1):
        region = ref.METRO_REGION_OVERRIDE.get((name, state), ref.STATE_REGION[state])
        d_store = [ref.haversine_miles(lat, lon, s.latitude, s.longitude) for s in stores.itertuples()]
        j = int(np.argmin(d_store))
        d_dc = [ref.haversine_miles(lat, lon, d.latitude, d.longitude) for d in dcs.itertuples()]
        k = int(np.argmin(d_dc))
        serving = dcs[dcs.region_served == region].iloc[0]
        affinity = ref.METRO_AFFINITY.get(name, float(np.round(rng.uniform(0.75, 1.15), 2)))
        rows.append(dict(
            metro_id=f"MK-{i:03d}", metro_name=f"{name}, {state}", state=state, region=region,
            latitude=lat, longitude=lon, population=int(pop_k * 1000),
            households=int(pop_k * 1000 / rng.uniform(2.45, 2.65)),
            median_household_income=int(round(rng.normal(76000, 11000) * (1.12 if pop_k > 3000 else 1.0), -2)),
            nearest_store_id=stores.store_id.iloc[j], nearest_store_name=stores.store_name.iloc[j],
            nearest_store_distance_miles=round(d_store[j], 1),
            nearest_dc_id=dcs.dc_id.iloc[k], nearest_dc_distance_miles=round(d_dc[k], 1),
            serving_dc_id=serving.dc_id,
            serving_dc_distance_miles=round(ref.haversine_miles(lat, lon, serving.latitude, serving.longitude), 1),
            _affinity=affinity,
        ))
    return pd.DataFrame(rows)


def build_products():
    rng = _rng(4)
    rows = []
    for (sub, code, cat, models, gendered, color_grp, lo, hi, season_label, seas, aff, sups, brands, rr) in ref.CATALOG:
        n = 0
        ranks = rng.permutation(len(models)) + 1
        for mi, model in enumerate(models):
            line, detail = model.split("|")
            if line == "TrailPeak" or line == "Basecamp":
                brand = "Ridgeline"
            elif line == "Meadow":
                brand = "Alpenglow"
            else:
                brand = brands[int(rng.integers(0, len(brands)))]
            base_price = float(np.exp(rng.uniform(np.log(lo), np.log(hi))))
            if line == "TrailPeak":
                base_price = {"1P Ultralight": 329, "2P Ultralight": 429, "2P": 299, "3P": 379}[detail]
            supplier = sups[0] if line == "TrailPeak" else sups[int(rng.integers(0, len(sups)))]
            if sub == "Insulated Jackets" and line != "Thermal Ridge":
                supplier = "SUP-06"
            genders = ["Men's", "Women's"] if gendered else ["Unisex"]
            colors = ref.COLORS[color_grp][:2] if color_grp else [None]
            if color_grp:
                colors = list(rng.choice(ref.COLORS[color_grp], 2, replace=False))
            pop_model = 1.0 / ranks[mi] ** 0.8
            if line == "TrailPeak":
                pop_model = 1.3 if detail == "2P Ultralight" else 0.9
            for g in genders:
                for c in colors:
                    n += 1
                    noun = ref.NOUN.get(sub, "")
                    name = " ".join(p for p in [brand, line, detail, noun] if p)
                    if g != "Unisex":
                        name += f" - {g}"
                    if c:
                        name += f" - {c}"
                    price = round(base_price * (0.96 if g == "Women's" else 1.0)) - 0.05
                    price = max(price, 9.95)
                    private = brand == "Ridgeline"
                    if cat == "Cycling" and price > 1000:
                        margin = rng.uniform(0.28, 0.34)
                    elif cat == "Electronics":
                        margin = rng.uniform(0.26, 0.33)
                    else:
                        margin = rng.uniform(0.52, 0.58) if private else rng.uniform(0.38, 0.46)
                    rows.append(dict(
                        product_name=name, brand=brand,
                        product_line=line, is_private_label=private, category=cat, subcategory=sub,
                        gender=g, color=c, season=season_label, list_price=round(price, 2),
                        unit_cost=round(price * (1 - margin), 2), primary_supplier_id=supplier,
                        launch_date=date(int(rng.integers(2019, 2025)), int(rng.integers(1, 13)), 1),
                        product_status="Active", is_online_exclusive=bool(rng.random() < 0.06),
                        _seasonality=seas, _affinity=aff, _base_return_rate=rr,
                        _pop=pop_model * rng.uniform(0.7, 1.3), _code=code,
                    ))
    df = pd.DataFrame(rows)
    df.insert(0, "sku", [f"{c}-{1001 + i:04d}" for i, c in enumerate(df["_code"])])
    df.loc[df.product_line == "TrailPeak", "is_online_exclusive"] = False
    # A handful of styles were discontinued during 2026 (still sold through in early 2026).
    disc = rng.random(len(df)) < 0.04
    df.loc[disc & (df.product_line != "TrailPeak"), "product_status"] = "Discontinued"
    return df


def build_sku_weights(products: pd.DataFrame):
    """p(sku | region, month, channel_group). Returns long DataFrame with normalized probabilities."""
    rng = _rng(5)
    months = months_in_window()
    cat_share = pd.Series(ref.CATEGORY_SHARE)
    cat_share = cat_share / cat_share.sum()
    p = products.copy()
    # Units fall with price inside a category.
    p["w0"] = p["_pop"] * (p["list_price"] / 100.0) ** -0.55
    p["w0"] = p["w0"] / p.groupby("category")["w0"].transform("sum") * p["category"].map(cat_share)
    ranged = {}
    for region in story.REGIONS:
        ri = REGION_IDX[region]
        u = rng.random(len(p))
        prob = np.full(len(p), 0.93)
        water = p["subcategory"].isin(["Kayaks", "Paddleboards"]).to_numpy()
        prob[water] = 0.9 if ref.AFFINITY["water"][ri] >= 1.0 else 0.35
        snow_hard = p["subcategory"].isin(["Skis", "Snowboards", "Ski Boots", "Ski Helmets"]).to_numpy()
        prob[snow_hard] = 0.95 if ref.AFFINITY["snow"][ri] >= 0.75 else 0.0
        r = (u < prob) & (~p["is_online_exclusive"].to_numpy())
        r[(p["product_line"] == "TrailPeak").to_numpy()] = True
        ranged[region] = r
    out = []
    for m in months:
        mi = m.month - 1
        season = np.array([ref.SEASONALITY[s][mi] for s in p["_seasonality"]])
        for region in story.REGIONS:
            ri = REGION_IDX[region]
            aff = np.array([ref.AFFINITY[a][ri] for a in p["_affinity"]])
            for group in ("store", "online"):
                w = p["w0"].to_numpy() * season * aff
                if group == "store":
                    w = w * ranged[region]
                story_f = np.ones(len(p))
                tp = (p["product_line"] == "TrailPeak").to_numpy()
                if m >= date(2026, 6, 1):
                    story_f[tp] *= story.TRAILPEAK_SALES_FACTOR_AFTER
                if m.year == 2026:
                    story_f[(p["subcategory"] == "E-Bikes").to_numpy()] *= 1.35
                    story_f[p["is_private_label"].to_numpy()] *= 1.06
                if group == "store" and region == "Pacific Northwest" and m in (date(2026, 7, 1), date(2026, 8, 1)):
                    story_f[(p["_seasonality"] == "summer").to_numpy()] *= 0.80
                if (group == "store" and region == "Mountain West" and m in (date(2026, 11, 1), date(2026, 12, 1))):
                    story_f[p["subcategory"].isin(story.HOLIDAY_SUBCATEGORIES).to_numpy()] *= 0.82
                w = w * story_f
                w = w / w.sum()
                out.append(pd.DataFrame(dict(month_start=m, region=region, channel_group=group,
                                             sku=p["sku"].to_numpy(), prob=w)))
    weights = pd.concat(out, ignore_index=True)
    weights = weights[weights.prob > 0].reset_index(drop=True)
    ranged_df = pd.concat([pd.DataFrame(dict(region=r, sku=p["sku"][v].to_numpy())) for r, v in ranged.items()],
                          ignore_index=True)
    return weights, ranged_df


def build_customers(metros: pd.DataFrame, stores: pd.DataFrame, n=300_000):
    rng = _rng(6)
    near = metros["nearest_store_distance_miles"].to_numpy()
    w = metros["households"].to_numpy() * metros["_affinity"].to_numpy() * np.where(near <= 25, 1.6, 1.0)
    w = w / w.sum()
    counts = np.maximum(rng.multinomial(n, w), 40)
    midx = np.repeat(np.arange(len(metros)), counts)
    n = len(midx)
    m = metros.iloc[midx].reset_index(drop=True)
    lat = m["latitude"].to_numpy() + rng.normal(0, 0.11, n)
    lon = m["longitude"].to_numpy() + rng.normal(0, 0.14, n)
    s_lat = stores["latitude"].to_numpy()[None, :]
    s_lon = stores["longitude"].to_numpy()[None, :]
    la1, lo1 = np.radians(lat)[:, None], np.radians(lon)[:, None]
    la2, lo2 = np.radians(s_lat), np.radians(s_lon)
    a = np.sin((la2 - la1) / 2) ** 2 + np.cos(la1) * np.cos(la2) * np.sin((lo2 - lo1) / 2) ** 2
    dist = 2 * 3958.8 * np.arcsin(np.sqrt(a))
    j = dist.argmin(axis=1)
    tier = rng.choice(["Basecamp", "Summit", "Peak"], n, p=[0.72, 0.21, 0.07])
    start = date(2012, 1, 1)
    span_old = (date(2024, 12, 31) - start).days
    span_new = (END_DATE - date(2025, 1, 1)).days
    old = rng.random(n) < 0.68
    signup = np.where(old, (rng.random(n) ** 0.6 * span_old).astype(int), span_old + 1 + (rng.random(n) * span_new).astype(int))
    df = pd.DataFrame(dict(
        customer_id=[f"C{1000001 + i:07d}" for i in range(n)],
        loyalty_tier=tier,
        signup_date=[start + timedelta(days=int(x)) for x in signup],
        age_band=rng.choice(["18-24", "25-34", "35-44", "45-54", "55-64", "65+"], n, p=[0.08, 0.24, 0.25, 0.20, 0.15, 0.08]),
        metro_id=m["metro_id"], metro_name=m["metro_name"], state=m["state"], region=m["region"],
        latitude=np.round(lat, 4), longitude=np.round(lon, 4),
        home_store_id=stores["store_id"].to_numpy()[j],
        nearest_store_distance_miles=np.round(dist[np.arange(n), j], 1),
        marketing_opt_in=rng.random(n) < 0.62,
    ))
    # Selection ranks: frequent shoppers first (Peak > Summit > Basecamp, then random).
    prop = df["loyalty_tier"].map({"Peak": 3.0, "Summit": 2.0, "Basecamp": 1.0}) + rng.random(n)
    df["_prop"] = prop
    df = df.sort_values(["metro_id", "_prop"], ascending=[True, False])
    df["metro_rank"] = df.groupby("metro_id").cumcount()
    local = df["nearest_store_distance_miles"] <= 50
    df["store_rank"] = -1
    loc = df[local].sort_values(["home_store_id", "_prop"], ascending=[True, False])
    df.loc[loc.index, "store_rank"] = loc.groupby("home_store_id").cumcount().to_numpy()
    return df.drop(columns="_prop").sort_values("customer_id").reset_index(drop=True)


def store_month_traffic_index(stores: pd.DataFrame):
    rows = []
    for s in stores.itertuples():
        for mi in range(12):
            idx = TRAFFIC_MONTH[mi] * TRAFFIC_REGION_ADJ[s.region][mi]
            if s.is_snow_town:
                idx *= SNOW_TOWN_ADJ[mi]
            rows.append(dict(store_id=s.store_id, month=mi + 1, traffic_index=idx))
    return pd.DataFrame(rows)


def online_rate_per_household(metros: pd.DataFrame):
    near = metros["nearest_store_distance_miles"].to_numpy()
    prox = np.where(near <= 30, 0.85, np.where(near <= 100, 1.0, 0.9))
    eff = metros["households"].to_numpy() * metros["_affinity"].to_numpy() * prox
    return TARGET_ONLINE_ORDERS_PER_DAY / eff.sum(), prox
