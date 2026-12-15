"""Builds all Ridgeline Outdoor Co. tables on serverless Spark (setup job, or locally with Databricks Connect).

Usage:  uv run python -m datagen.generate                 # everything
        uv run python -m datagen.generate --steps sales,returns
Randomness is hash-based (xxhash64 of business keys), so reruns produce identical data.
"""

import argparse
import math
import time
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from pyspark.sql import DataFrame, Window
from pyspark.sql import functions as F

import config
import schema_guard
from datagen import dims, local_facts, nps_text, story

META = yaml.safe_load(open(Path(__file__).parents[1] / "metadata" / "uc_metadata.yaml"))["tables"]
STG = config.STAGING_SCHEMA
BUCKETS = 20000
END_TS = f"{config.END_DATE.isoformat()} 23:59:59"
ONLINE_SEASON = [0.85, 0.75, 0.85, 0.95, 1.05, 1.05, 1.00, 0.95, 0.90, 0.95, 1.25, 1.60]

spark = None


# ------------------------------------------------------------------------------------------------
# helpers
# ------------------------------------------------------------------------------------------------
def U(salt: str, *cols):
    """Deterministic uniform [0, 1) from business keys."""
    return F.pmod(F.xxhash64(F.lit(salt), *cols), F.lit(2147483647)).cast("double") / F.lit(2147483647.0)


def N(salt: str, *cols):
    """Deterministic standard normal (Box-Muller)."""
    return F.sqrt(-2.0 * F.log(F.lit(1.0) - U(salt + "a", *cols))) * F.cos(F.lit(2 * math.pi) * U(salt + "b", *cols))


def d(x: date):
    return F.lit(x.isoformat()).cast("date")


def between(col, a: date, b: date):
    return (col >= d(a)) & (col <= d(b))


def hid(prefix: str, *cols):
    return F.concat(F.lit(prefix), F.upper(F.substring(F.sha2(F.concat_ws("|", *cols), 256), 1, 10)))


def pick(u, pairs):
    """Weighted categorical from a uniform column: pairs = [(value, prob), ...]."""
    expr, acc = None, 0.0
    for v, p in pairs[:-1]:
        acc += p
        expr = (F.when(u < acc, F.lit(v)) if expr is None else expr.when(u < acc, F.lit(v)))
    return expr.otherwise(F.lit(pairs[-1][0]))


def to_spark(pdf: pd.DataFrame, table: str | None = None) -> DataFrame:
    pdf = pdf.copy()
    if table:
        types = {c["name"]: c["type"] for c in META[table]["columns"]}
        for c, t in types.items():
            if c in pdf and t in ("INT", "BIGINT") and pdf[c].dtype.kind == "f":
                pdf[c] = pdf[c].astype("Int64")
    for c in pdf.columns:
        if pdf[c].dtype == object and pdf[c].map(lambda v: isinstance(v, (bool, np.bool_))).any():
            pdf[c] = pdf[c].astype("boolean")
    return spark.createDataFrame(pdf)


def conform(df: DataFrame, table: str) -> DataFrame:
    cols = META[table]["columns"]
    missing = [c["name"] for c in cols if c["name"] not in df.columns]
    if missing:
        raise ValueError(f"{table}: missing columns {missing}")
    return df.select([F.col(c["name"]).cast(c["type"]).alias(c["name"]) for c in cols])


def write(df: DataFrame, table: str):
    t0 = time.time()
    conform(df, table).write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(config.fqn(table))
    n = spark.table(config.fqn(table)).count()
    print(f"  wrote {table:32s} {n:>10,d} rows  ({time.time() - t0:.0f}s)")


def write_stg(df: DataFrame, name: str):
    df.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(config.fqn(name, STG))
    return spark.table(config.fqn(name, STG))


def stg(name: str) -> DataFrame:
    return spark.table(config.fqn(name, STG))


def T(table: str) -> DataFrame:
    return spark.table(config.fqn(table))


def drop_foreign_keys():
    """Overwriting a table that other tables reference by FK fails, so drop all FKs first."""
    existing = {r.tableName for r in spark.sql(f"SHOW TABLES IN {config.CATALOG}.{config.SCHEMA}").collect()}
    for table, m in META.items():
        if table not in existing:
            continue
        for fk in m.get("foreign_keys", []):
            name = f"fk_{table}_{'_'.join(fk['columns'])}"
            spark.sql(f"ALTER TABLE {config.fqn(table)} DROP CONSTRAINT IF EXISTS {name}")


# ------------------------------------------------------------------------------------------------
# step: dims (local) + staging parameters
# ------------------------------------------------------------------------------------------------
def build_calendar():
    rows = []
    day = config.START_DATE
    store_dow = [0.80, 0.74, 0.80, 0.90, 1.08, 1.50, 1.25]
    online_dow = [1.08, 1.05, 1.02, 1.00, 0.92, 0.92, 1.02]
    while day <= config.END_DATE:
        y = day.year
        tg = local_facts.THANKSGIVING[y]
        sf, of, conv, closed = store_dow[day.weekday()], online_dow[day.weekday()], 1.0, False
        if day == tg or (day.month == 12 and day.day == 25):
            closed, of = True, of * (1.3 if day == tg else 0.5)
        elif day == tg + timedelta(days=1):
            sf, of, conv = 2.4, of * 2.2, 1.12
        elif day in (tg + timedelta(days=2), tg + timedelta(days=3)):
            sf, of, conv = sf * 1.25, of * 1.4, 1.06
        elif day == tg + timedelta(days=4):
            sf, of = sf * 1.1, of * 2.8
        elif day.month == 12 and day.day == 24:
            sf *= 1.25
        elif day.month == 12 and day.day == 26:
            sf, of = sf * 1.4, of * 1.2
        elif day.month == 1 and day.day == 1:
            sf, of = sf * 0.6, of * 0.9
        elif day.month == 5 and 15 <= day.day <= 26:
            sf, of, conv = sf * 1.3, of * 1.35, 1.06
        elif day.month == 7 and day.day == 4:
            sf *= 0.8
        rows.append(dict(d=day, month_start=date(y, day.month, 1), month=day.month, store_day_factor=sf,
                         online_day_factor=of * ONLINE_SEASON[day.month - 1], conv_boost=conv, is_closed=closed,
                         year_frac=(day - config.START_DATE).days / 365.0))
        day += timedelta(days=1)
    cal = pd.DataFrame(rows)
    # Promotions by date x category x season (first match wins).
    cats = list(dims.ref.CATEGORY_SHARE)
    seasons = ["Spring/Summer", "Fall/Winter", "All-Season"]
    promo = []
    for r in cal.itertuples():
        day = r.d
        tg = local_facts.THANKSGIVING[day.year]
        for c in cats:
            for s in seasons:
                name = None
                if date(day.year, 1, 2) <= day <= date(day.year, 1, 25) and s == "Fall/Winter":
                    name, pct, part = "Winter Clearance", 0.30, 0.8
                elif date(day.year, 3, 20) <= day <= date(day.year, 3, 31) and c in ("Camping", "Packs"):
                    name, pct, part = "Spring Gear Up", 0.15, 0.7
                elif date(day.year, 5, 15) <= day <= date(day.year, 5, 26):
                    name, pct, part = "Anniversary Sale", 0.20, 0.6
                elif date(day.year, 7, 1) <= day <= date(day.year, 7, 6) and c in ("Water Sports", "Camping"):
                    name, pct, part = "Fourth of July", 0.15, 0.7
                elif date(day.year, 8, 15) <= day <= date(day.year, 9, 7) and s == "Spring/Summer":
                    name, pct, part = "Summer Clearance", 0.25, 0.75
                elif tg + timedelta(days=1) <= day <= tg + timedelta(days=3):
                    name, pct, part = "Black Friday", 0.25, 0.85
                elif day == tg + timedelta(days=4):
                    name, pct, part = "Cyber Monday", 0.25, 0.85
                elif date(day.year, 12, 10) <= day <= date(day.year, 12, 23) and c in ("Electronics", "Accessories & Nutrition", "Apparel"):
                    name, pct, part = "Holiday Gift Event", 0.15, 0.6
                if name:
                    promo.append(dict(d=day, category=c, season=s, promotion_name=name, promo_pct=pct, participation=part))
    return cal, pd.DataFrame(promo)


def step_dims():
    print("step dims")
    dcs = dims.build_dcs()
    stores = dims.build_stores()
    suppliers = dims.build_suppliers()
    metros = dims.build_metros(stores, dcs)
    products = dims.build_products()
    weights, ranged = dims.build_sku_weights(products)
    customers = dims.build_customers(metros, stores)

    write(to_spark(dcs, "distribution_centers"), "distribution_centers")
    write(to_spark(stores, "stores"), "stores")
    write(to_spark(suppliers, "suppliers"), "suppliers")
    write(to_spark(metros, "metro_markets"), "metro_markets")
    write(to_spark(products, "products"), "products")

    write_stg(to_spark(stores[["store_id", "store_name", "region", "base_visitors", "base_conversion", "is_snow_town",
                               "serving_dc_id"]]), "store_params")
    write_stg(to_spark(dims.store_month_traffic_index(stores)), "traffic_index")
    rate, prox = dims.online_rate_per_household(metros)
    sname = dict(zip(stores.store_id, stores.region))
    mp = metros.assign(affinity=metros._affinity, prox=prox, rate=rate,
                       nearest_store_region=metros.nearest_store_id.map(sname),
                       metro_num=metros.metro_id.str[3:])
    write_stg(to_spark(mp[["metro_id", "metro_num", "region", "households", "affinity", "prox", "rate",
                           "nearest_store_id", "nearest_store_region", "nearest_store_distance_miles",
                           "serving_dc_id", "serving_dc_distance_miles"]]), "metro_params")
    write_stg(to_spark(products[["sku", "category", "subcategory", "season", "product_line", "list_price",
                                 "unit_cost", "_base_return_rate"]].rename(columns={"_base_return_rate": "base_return_rate"})),
              "product_params")
    write_stg(to_spark(weights), "sku_weights")
    write_stg(to_spark(ranged), "ranged")
    look = customers[["customer_id", "metro_id", "metro_rank", "home_store_id", "store_rank", "region",
                      "loyalty_tier", "nearest_store_distance_miles"]].copy()
    look["region_rank"] = look.groupby("region").cumcount()
    write_stg(to_spark(look), "customer_lookup")
    write_stg(to_spark(customers.drop(columns=["metro_rank", "store_rank"])), "customers_raw")
    cal, promo = build_calendar()
    write_stg(to_spark(cal), "calendar")
    write_stg(to_spark(promo), "promo")
    write_stg(to_spark(pd.DataFrame(nps_text.rows())), "nps_templates")

    # SKU bucket map for weighted sampling: contiguous bucket ranges per (month, region, group).
    w = stg("sku_weights")
    win = Window.partitionBy("month_start", "region", "channel_group").orderBy("sku").rowsBetween(Window.unboundedPreceding, 0)
    m = (w.withColumn("cum_hi", F.sum("prob").over(win))
          .withColumn("b_lo", F.round((F.col("cum_hi") - F.col("prob")) * BUCKETS).cast("int"))
          .withColumn("b_hi", F.round(F.col("cum_hi") * BUCKETS).cast("int") - 1)
          .filter(F.col("b_hi") >= F.col("b_lo"))
          .select("month_start", "region", "channel_group", "sku",
                  F.explode(F.sequence("b_lo", "b_hi")).alias("bucket")))
    write_stg(m, "sku_map")


# ------------------------------------------------------------------------------------------------
# step: local facts (employees, purchase orders, replenishment, disruptions)
# ------------------------------------------------------------------------------------------------
def step_local_facts():
    print("step local facts")
    dcs = dims.build_dcs()
    stores = dims.build_stores()
    suppliers = dims.build_suppliers()
    metros = dims.build_metros(stores, dcs)
    products = dims.build_products()
    weights, _ = dims.build_sku_weights(products)
    wu = local_facts.region_weekly_units(stores, metros, weights, products)
    write(to_spark(local_facts.build_employees(stores), "employees"), "employees")
    write(to_spark(local_facts.build_purchase_orders(suppliers, dcs, products, wu), "purchase_orders"), "purchase_orders")
    write(to_spark(local_facts.build_replenishment(stores, dcs), "store_replenishment_shipments"), "store_replenishment_shipments")
    write(to_spark(local_facts.build_disruptions(), "supply_chain_disruptions"), "supply_chain_disruptions")


# ------------------------------------------------------------------------------------------------
# step: traffic + orders + sales lines + customers
# ------------------------------------------------------------------------------------------------
def step_sales():
    print("step sales")
    cal = stg("calendar")
    sp = stg("store_params")
    region = F.col("region")
    dt = F.col("d")
    pnw = region == "Pacific Northwest"
    cut = between(dt, story.TAC_CUTOVER_START, story.TAC_CUTOVER_END)
    rec = between(dt, story.TAC_CUTOVER_END + timedelta(days=1), story.TAC_RECOVERY_END)
    mw_hol = (region == "Mountain West") & between(dt, date(2026, 11, 15), config.END_DATE)

    sd = (sp.crossJoin(cal.filter(~F.col("is_closed")))
          .join(stg("traffic_index"), ["store_id", "month"])
          .withColumn("vis_story", F.when(pnw & cut, 0.92).when(pnw & rec, 0.96).otherwise(1.0))
          .withColumn("conv_story", F.when(pnw & cut, 0.76).when(pnw & rec, 0.92).when(mw_hol, 0.96).otherwise(1.0))
          .withColumn("visitors", F.round(F.col("base_visitors") * F.col("traffic_index") * F.col("store_day_factor")
                                          * (1 + 0.03 * F.col("year_frac")) * F.col("vis_story")
                                          * F.exp(0.10 * N("vis", "store_id", "d"))).cast("int"))
          .withColumn("conversion", F.col("base_conversion") * F.col("conv_boost") * F.col("conv_story")
                      * F.exp(0.05 * N("conv", "store_id", "d")))
          .withColumn("transactions", F.round(F.col("visitors") * F.col("conversion")).cast("int"))
          .select("store_id", "store_name", "region", "d", "month_start", "year_frac", "visitors", "transactions"))
    sd = write_stg(sd, "store_days")
    write(sd.select("store_id", "store_name", "region", F.col("d").alias("traffic_date"), "visitors", "transactions"),
          "store_daily_traffic")

    look = stg("customer_lookup")
    n_store = look.filter("store_rank >= 0").groupBy("home_store_id").agg(F.count("*").alias("n_local"))
    n_metro = look.groupBy("metro_id").agg(F.count("*").alias("n_metro"))

    # Store orders.
    so = (sd.filter("transactions > 0")
          .select("store_id", "store_name", "region", "d", "month_start", "year_frac",
                  F.explode(F.sequence(F.lit(1), F.col("transactions"))).alias("seq"))
          .withColumn("order_id", F.concat(F.lit("SO-"), F.date_format("d", "yyMMdd"), F.lit("-"),
                                           F.substring("store_id", 4, 3), F.lit("-"), F.lpad(F.col("seq").cast("string"), 4, "0")))
          .join(n_store.withColumnRenamed("home_store_id", "store_id"), "store_id", "left")
          .withColumn("c_rank", F.when(U("ident", "order_id") < 0.55,
                                       F.floor(F.col("n_local") * F.pow(U("cs", "order_id"), 1.8)))))
    so = (so.join(look.select(F.col("home_store_id").alias("store_id"), F.col("store_rank").alias("c_rank"),
                              "customer_id", F.col("metro_id"), "loyalty_tier"), ["store_id", "c_rank"], "left")
          .select("order_id", "d", "month_start", "year_frac", F.lit("Store").alias("channel"), "store_id", "store_name",
                  "region", F.col("region").alias("map_region"), F.lit("store").alias("channel_group"), "metro_id",
                  "customer_id", "loyalty_tier", F.lit(None).cast("string").alias("fulfillment_dc_id"),
                  F.lit(None).cast("int").alias("delivery_days")))

    # Digital orders per metro-day.
    mp = stg("metro_params")
    md = (mp.crossJoin(cal)
          .withColumn("story", F.when(pnw & cut, story.PNW_ONLINE_UPLIFT_CUTOVER).when(pnw & rec, 1.15).otherwise(1.0))
          .withColumn("lam", F.col("rate") * F.col("households") * F.col("affinity") * F.col("prox")
                      * F.col("online_day_factor") * (1 + 0.17 * F.col("year_frac")) * F.col("story")
                      * F.exp(0.15 * N("onl", "metro_id", "d")))
          .withColumn("n", F.floor(F.col("lam") + U("onl_n", "metro_id", "d")).cast("int"))
          .filter("n > 0"))
    oo = (md.select("metro_id", "metro_num", "region", "d", "month_start", "year_frac", "nearest_store_id",
                    "nearest_store_region", "nearest_store_distance_miles", "serving_dc_id", "serving_dc_distance_miles",
                    F.explode(F.sequence(F.lit(1), F.col("n"))).alias("seq"))
          .withColumn("order_id", F.concat(F.lit("WO-"), F.date_format("d", "yyMMdd"), F.lit("-"), F.col("metro_num"),
                                           F.lit("-"), F.lpad(F.col("seq").cast("string"), 4, "0")))
          .withColumn("a", F.when(F.col("nearest_store_distance_miles") <= 30, 0.14).otherwise(0.0))
          .withColumn("uch", U("ch", "order_id"))
          .withColumn("channel", F.when(F.col("uch") < F.col("a"), "BOPIS")
                      .when(F.col("uch") < F.col("a") + (0.30 + 0.10 * F.col("year_frac")) * (1 - F.col("a")), "Mobile App")
                      .otherwise("Online"))
          .join(n_metro, "metro_id", "left")
          .withColumn("c_rank", F.floor(F.col("n_metro") * F.pow(U("cm", "order_id"), 1.6))))
    oo = oo.join(look.select("metro_id", F.col("metro_rank").alias("c_rank"), "customer_id", "loyalty_tier"),
                 ["metro_id", "c_rank"], "left")
    shipped = F.col("channel") != "BOPIS"
    rerouted = pnw & cut & (U("rr", "order_id") < story.PNW_ONLINE_REROUTE_SHARE)
    base_days = 1 + F.when(F.col("serving_dc_distance_miles") <= 300, 2).when(F.col("serving_dc_distance_miles") <= 700, 3).otherwise(4)
    extra = (F.when(U("dv", "order_id") < 0.25, 1).otherwise(0)
             + F.when((between(dt, date(2025, 11, 24), date(2025, 12, 22)) | between(dt, date(2026, 11, 23), config.END_DATE))
                      & (U("cap", "order_id") < 0.5), 1).otherwise(0)
             + F.when(pnw & cut, 1 + F.floor(U("cut", "order_id") * 3)).when(pnw & rec, 1).otherwise(0))
    days = base_days + extra + F.when(rerouted, 1).otherwise(0)
    stores_dim = T("stores").select(F.col("store_id").alias("nearest_store_id"), F.col("store_name").alias("ns_name"))
    oo = (oo.join(stores_dim, "nearest_store_id", "left")
          .withColumn("delivery_days", F.when(shipped & (F.date_add("d", days.cast("int")) <= d(config.END_DATE)), days))
          .select("order_id", "d", "month_start", "year_frac", "channel",
                  F.when(~shipped, F.col("nearest_store_id")).alias("store_id"),
                  F.when(~shipped, F.col("ns_name")).alias("store_name"),
                  F.when(~shipped, F.col("nearest_store_region")).otherwise(F.col("region")).alias("region"),
                  F.when(~shipped, F.col("nearest_store_region")).otherwise(F.col("region")).alias("map_region"),
                  F.when(~shipped, "store").otherwise("online").alias("channel_group"), "metro_id", "customer_id",
                  "loyalty_tier",
                  F.when(shipped, F.when(rerouted, "DC-RNO").otherwise(F.col("serving_dc_id"))).alias("fulfillment_dc_id"),
                  F.col("delivery_days").cast("int")))
    orders = write_stg(so.unionByName(oo), "orders")

    # Lines.
    uk = U("k", "order_id")
    k = F.when(F.col("channel") == "Store",
               F.when(uk < 0.62, 1).when(uk < 0.87, 2).when(uk < 0.96, 3).otherwise(4)) \
        .otherwise(F.when(uk < 0.58, 1).when(uk < 0.85, 2).when(uk < 0.95, 3).otherwise(4))
    ln = (orders.withColumn("k", k)
          .withColumn("line_number", F.explode(F.sequence(F.lit(1), F.col("k"))))
          .withColumn("bucket", F.floor(U("b", "order_id", "line_number") * BUCKETS).cast("int"))
          .join(stg("sku_map").withColumnRenamed("region", "map_region"),
                ["month_start", "map_region", "channel_group", "bucket"])
          .join(stg("product_params"), "sku"))
    multi = F.col("subcategory").isin("Socks", "Energy Food", "Climbing Hardware", "Water Bottles", "Hats & Gloves")
    uq = U("q", "order_id", "line_number")
    qty = F.when(multi, 1 + F.when(uq < 0.35, 1).otherwise(0) + F.when(uq < 0.12, 1).otherwise(0)) \
        .otherwise(F.when(uq < 0.05, 2).otherwise(1))
    promo = stg("promo")
    ln = (ln.withColumn("quantity", qty)
          .join(promo, ["d", "category", "season"], "left")
          .withColumn("up", U("p", "order_id", "line_number"))
          .withColumn("promotion_name", F.when(F.col("promotion_name").isNotNull() & (F.col("up") < F.col("participation")),
                                               F.col("promotion_name"))
                      .when(F.col("customer_id").isNotNull() & (U("mc", "order_id") < 0.06), "Member Coupon"))
          .withColumn("pct", F.when(F.col("promotion_name") == "Member Coupon", 0.10)
                      .when(F.col("promotion_name").isNotNull(), F.col("promo_pct")).otherwise(0.0))
          .withColumn("gross", F.col("list_price") * F.col("quantity"))
          .withColumn("discount_amount", F.round(F.col("gross") * F.col("pct"), 2))
          .withColumn("net_sales_amount", F.round(F.col("gross") - F.col("discount_amount"), 2))
          .withColumn("cogs_amount", F.round(F.col("unit_cost") * F.col("quantity"), 2))
          .withColumn("gross_margin_amount", F.col("net_sales_amount") - F.col("cogs_amount"))
          .withColumn("order_line_id", F.concat("order_id", F.lit("-"), F.col("line_number").cast("string")))
          .withColumn("is_digital_channel", F.col("channel") != "Store")
          .withColumn("is_delivered_late", F.when(F.col("delivery_days").isNotNull(), F.col("delivery_days") > 5))
          .withColumn("customer_loyalty_tier", F.coalesce("loyalty_tier", F.lit("Non-member")))
          .withColumn("source_system", F.when(F.col("channel") == "Store", "POS").otherwise("Ecommerce"))
          .withColumn("ingested_ts", (F.unix_timestamp(F.date_add("d", 1)) + 7200 + F.floor(U("ing", "order_id") * 7200)).cast("timestamp"))
          .select("order_line_id", "order_id", "line_number", F.col("d").alias("order_date"),
                  F.col("month_start").alias("order_month"), "channel", "is_digital_channel", "store_id", "store_name",
                  "region", "metro_id", "customer_id", "customer_loyalty_tier", "fulfillment_dc_id", "delivery_days",
                  "is_delivered_late", "sku", "category", "subcategory", "promotion_name", "quantity",
                  F.col("list_price").alias("unit_list_price"), "discount_amount", "net_sales_amount", "cogs_amount",
                  "gross_margin_amount", "source_system", "ingested_ts"))
    write(ln, "sales_order_lines")

    first = T("sales_order_lines").filter("customer_id is not null").groupBy("customer_id").agg(F.min("order_date").alias("fo"))
    cust = (stg("customers_raw").join(first, "customer_id", "left")
            .withColumn("signup_date", F.when(F.col("fo").isNotNull(), F.least("signup_date", "fo")).otherwise(F.col("signup_date"))))
    write(cust, "customers")


# ------------------------------------------------------------------------------------------------
# step: inventory snapshots
# ------------------------------------------------------------------------------------------------
def step_inventory():
    print("step inventory")
    weeks = []
    w = config.FIRST_SNAPSHOT
    while w <= config.END_DATE:
        weeks.append(dict(snapshot_date=w, month_start=date(w.year, w.month, 1)))
        w += timedelta(days=7)
    wk = to_spark(pd.DataFrame(weeks))
    week_end = F.date_add("d", ((8 - F.dayofweek("d")) % 7).cast("int"))
    store_wk = (stg("store_days").withColumn("snapshot_date", week_end).groupBy("store_id", "snapshot_date")
                .agg((F.avg("transactions") * 7).alias("weekly_tx")))
    weights = stg("sku_weights")
    stores = T("stores").select("store_id", "store_name", "region")
    pp = stg("product_params").select("sku", "category", "subcategory", "product_line")

    s = (stores.join(stg("ranged"), "region").crossJoin(wk)
         .join(store_wk, ["store_id", "snapshot_date"])
         .join(weights.filter("channel_group = 'store'").select("month_start", "region", "sku", "prob"),
               ["month_start", "region", "sku"], "left")
         .withColumn("demand", F.col("weekly_tx") * dims.STORE_LINES_PER_ORDER * dims.UNITS_PER_LINE * F.coalesce("prob", F.lit(0.0)))
         .select(F.lit("Store").alias("location_type"), F.col("store_id").alias("location_id"),
                 F.col("store_name").alias("location_name"), "region", "sku", "snapshot_date", "month_start", "demand"))
    s = write_stg(s, "inv_store_base")

    online_wk = (stg("orders").filter("channel_group = 'online'").withColumn("snapshot_date", week_end)
                 .groupBy("map_region", "snapshot_date").agg(F.count("*").alias("orders"))
                 .withColumnRenamed("map_region", "region"))
    store_dem = s.groupBy("region", "sku", "snapshot_date").agg(F.sum("demand").alias("store_demand"))
    dcs = T("distribution_centers").select(F.col("dc_id").alias("location_id"), F.col("dc_name").alias("location_name"),
                                           F.col("region_served").alias("region"))
    dc = (dcs.crossJoin(pp.select("sku")).crossJoin(wk)
          .join(store_dem, ["region", "sku", "snapshot_date"], "left")
          .join(online_wk, ["region", "snapshot_date"], "left")
          .join(weights.filter("channel_group = 'online'").select("month_start", "region", "sku", F.col("prob").alias("p_on")),
                ["month_start", "region", "sku"], "left")
          .withColumn("demand", F.coalesce("store_demand", F.lit(0.0))
                      + F.coalesce("orders", F.lit(0)) * dims.ONLINE_LINES_PER_ORDER * dims.UNITS_PER_LINE * F.coalesce("p_on", F.lit(0.0)))
          .select(F.lit("DC").alias("location_type"), "location_id", "location_name", "region", "sku", "snapshot_date",
                  "month_start", "demand"))

    inv = s.unionByName(dc).join(pp, "sku")
    sd = F.col("snapshot_date")
    is_store = F.col("location_type") == "Store"
    pnw = F.col("region") == "Pacific Northwest"
    hol_sub = F.col("subcategory").isin(*story.HOLIDAY_SUBCATEGORIES)
    tp = F.col("product_line") == story.DEFECT_PRODUCT_LINE
    p_out = (F.when(is_store & pnw & between(sd, date(2026, 7, 12), story.TAC_CUTOVER_END), story.PNW_STORE_STOCKOUT_RATE_CUTOVER)
             .when(is_store & pnw & between(sd, story.TAC_CUTOVER_END + timedelta(days=1), story.TAC_RECOVERY_END), 0.09)
             .when(tp & between(sd, date(2026, 6, 7), date(2026, 6, 28)), F.when(is_store, 0.14).otherwise(0.10))
             .when(is_store & (F.col("region") == "Mountain West") & hol_sub & (sd >= d(date(2026, 11, 15))), 0.16)
             .when(~is_store & (F.col("location_id") == story.HOLIDAY_DC_ID) & hol_sub & (sd >= d(date(2026, 11, 15))), 0.30)
             .when(is_store, 0.032 + F.when(F.month(sd) == 12, 0.015).otherwise(0.0))
             .otherwise(0.012))
    wos_med = (F.when(~is_store & (F.col("location_id") == "DC-TAC") & between(sd, date(2026, 7, 12), story.TAC_CUTOVER_END), 7.0 * 1.9)
               .when(~is_store & (F.col("location_id") == story.HOLIDAY_DC_ID) & hol_sub & (sd >= d(date(2026, 10, 25))), 1.6)
               .when(is_store, 4.5).otherwise(7.0))
    key = ("location_id", "sku", "snapshot_date")
    stockout = U("so", *key) < p_out
    wos = wos_med * F.exp(0.35 * N("wos", *key))
    on_hand = F.when(stockout, 0).otherwise(F.greatest(F.lit(2), F.round(F.col("demand") * wos))).cast("int")
    on_order = (F.when(~is_store & (F.col("location_id") == story.HOLIDAY_DC_ID) & hol_sub & (sd >= d(date(2026, 10, 25))),
                       F.col("demand") * 7)
                .when(is_store, F.col("demand") * 2 * U("oo", *key))
                .otherwise(F.col("demand") * (2 + 4 * U("oo", *key))))
    safety = F.when(is_store, F.greatest(F.lit(1), F.ceil(F.col("demand") * 1.5))).otherwise(F.greatest(F.lit(2), F.ceil(F.col("demand") * 3)))
    inv = (inv.withColumn("on_hand_units", on_hand)
           .withColumn("on_order_units", F.round(on_order).cast("int"))
           .withColumn("safety_stock_units", safety.cast("int"))
           .withColumn("avg_weekly_demand_units", F.round("demand", 2))
           .withColumn("weeks_of_supply", F.round(F.least(F.lit(52.0), F.col("on_hand_units") / F.greatest(F.col("demand"), F.lit(0.1))), 1))
           .withColumn("is_stockout", F.col("on_hand_units") == 0)
           .withColumn("is_below_safety_stock", F.col("on_hand_units") < F.col("safety_stock_units")))
    write(inv, "inventory_snapshots")


# ------------------------------------------------------------------------------------------------
# step: returns
# ------------------------------------------------------------------------------------------------
def step_returns():
    print("step returns")
    sl = T("sales_order_lines")
    pp = stg("product_params").select("sku", "product_line", "base_return_rate")
    cl = stg("customer_lookup").select("customer_id", F.col("home_store_id"), F.col("nearest_store_distance_miles").alias("cust_dist"),
                                        F.col("region").alias("cust_region"))
    stores = T("stores").select("store_id", F.col("store_name").alias("st_name"), F.col("region").alias("st_region"))
    od = F.col("order_date")
    gift = ((F.month(od) == 12) & (F.dayofmonth(od) <= 24)) | ((F.month(od) == 11) & (F.dayofmonth(od) >= 15))
    shipped = F.col("is_digital_channel") & (F.col("channel") != "BOPIS")
    lid = "order_line_id"
    p_base = F.col("base_return_rate") * F.when(shipped, 1.4).otherwise(1.0) * F.when(gift, 1.35).otherwise(1.0)
    p_fit = F.when((F.col("category") == "Footwear") & F.col("store_id").isin(*story.HIGH_TURNOVER_STORES)
                   & F.col("channel").isin("Store", "BOPIS"), 0.08).otherwise(0.0)
    p_def = F.when((F.col("product_line") == story.DEFECT_PRODUCT_LINE)
                   & between(od, story.DEFECT_SALE_START, story.DEFECT_SALE_END), story.DEFECT_RETURN_RATE).otherwise(0.0)
    r = (sl.join(pp, "sku").withColumn("p_def", p_def).withColumn("p_fit", p_fit).withColumn("p_base", p_base)
         .withColumn("u", U("ret", lid))
         .filter(F.col("u") < F.col("p_def") + F.col("p_fit") + F.col("p_base")))
    soft = F.col("category").isin("Footwear", "Outerwear", "Apparel") | F.col("subcategory").isin("Climbing Shoes", "Ski Boots", "Harnesses")
    v = U("rr", lid)
    soft_reason = pick(v, [("Wrong Size/Fit", 0.46), ("Changed Mind", 0.20), ("Not as Described", 0.12),
                           ("Defective/Damaged", 0.08), ("Better Price Found", 0.06), ("Changed Mind", 0.08)])
    hard_reason = pick(v, [("Defective/Damaged", 0.24), ("Changed Mind", 0.30), ("Not as Described", 0.22),
                           ("Better Price Found", 0.10), ("Wrong Size/Fit", 0.06), ("Changed Mind", 0.08)])
    reason = (F.when(F.col("u") < F.col("p_def"), "Defective/Damaged")
              .when(F.col("u") < F.col("p_def") + F.col("p_fit"), "Wrong Size/Fit")
              .when(gift & (U("g", lid) < 0.35), "Unwanted Gift")
              .when(F.coalesce(F.col("is_delivered_late"), F.lit(False)) & (U("l", lid) < 0.30), "Arrived Late")
              .when(soft, soft_reason).otherwise(hard_reason))
    r = r.withColumn("return_reason", reason).withColumn("via_def", F.col("u") < F.col("p_def"))
    lag = (F.when(F.col("via_def"), 20 + F.floor(U("lg", lid) * 56))
           .when(F.col("return_reason") == "Defective/Damaged", F.least(F.lit(300), F.round(F.exp(F.log(F.lit(20.0)) + 0.9 * N("lgd", lid)))))
           .otherwise(F.least(F.lit(85), F.greatest(F.lit(1), F.round(F.exp(F.log(F.lit(12.0)) + 0.7 * N("lgn", lid)))))))
    gift_ret = gift & F.col("return_reason").isin("Unwanted Gift", "Changed Mind", "Wrong Size/Fit")
    ret_date = F.when(gift_ret, F.date_add(F.make_date(F.year(od) + 1, F.lit(1), F.lit(2)),
                                           F.floor(U("gd", lid) * 27).cast("int"))) \
        .otherwise(F.date_add(od, lag.cast("int")))
    r = (r.withColumn("return_date", ret_date)
         .filter((F.col("return_date") <= d(config.END_DATE)) & (F.col("return_date") >= d(config.START_DATE)))
         .join(cl, "customer_id", "left"))
    in_store_mail = F.col("channel").isin("Store", "BOPIS")
    to_store = in_store_mail | ((F.col("cust_dist") <= 30) & (U("rc", lid) < 0.45))
    ret_store = F.when(in_store_mail, F.col("store_id")).when(to_store, F.col("home_store_id"))
    r = (r.withColumn("ret_store_id", ret_store)
         .join(stores.withColumnRenamed("store_id", "ret_store_id"), "ret_store_id", "left")
         .withColumn("quantity_returned", F.when((F.col("quantity") > 1) & (U("qr", lid) < 0.3), 1).otherwise(F.col("quantity")))
         .withColumn("refund_amount", F.round(F.col("net_sales_amount") * F.col("quantity_returned") / F.col("quantity"), 2))
         .withColumn("days_since_purchase", F.datediff("return_date", "order_date"))
         .withColumn("disposition",
                     F.when(F.col("return_reason") == "Defective/Damaged",
                            F.when(U("dp", lid) < 0.7, "Return to Vendor").otherwise("Destroy"))
                     .when(F.col("return_reason") == "Not as Described",
                           F.when(U("dp", lid) < 0.6, "Restock").otherwise("Open Box Resale"))
                     .otherwise(F.when(U("dp", lid) < 0.85, "Restock").otherwise("Open Box Resale")))
         .select(hid("RT-", lid).alias("return_id"), "order_line_id", "order_id", "sku", "category", "subcategory",
                 "customer_id", F.col("channel").alias("original_channel"), F.col("ret_store_id").alias("store_id"),
                 F.col("st_name").alias("store_name"),
                 F.coalesce("st_region", "cust_region", "region").alias("region"),
                 F.col("order_date").alias("purchase_date"), "return_date", "days_since_purchase",
                 F.when(F.col("ret_store_id").isNotNull(), "In-Store").otherwise("Mail").alias("return_channel"),
                 "return_reason", "quantity_returned", "refund_amount", "disposition",
                 ((F.col("return_reason") == "Defective/Damaged") & (F.col("days_since_purchase") > 60)).alias("is_warranty_claim"),
                 F.lit("Returns Portal").alias("source_system"),
                 (F.unix_timestamp(F.date_add("return_date", 1)) + 10800).cast("timestamp").alias("ingested_ts")))
    write(r, "product_returns")


# ------------------------------------------------------------------------------------------------
# step: support cases
# ------------------------------------------------------------------------------------------------
def step_cases():
    print("step cases")
    orders = stg("orders")
    # Date-level flags reused below.
    a = (orders.withColumn("u", U("c", "order_id"))
         .withColumn("p", F.when(F.col("channel") == "Store", 0.012).when(F.col("channel") == "BOPIS", 0.02).otherwise(0.028))
         .filter(F.col("customer_id").isNotNull() & (F.col("u") < F.col("p"))))
    online_cat = pick(U("cc", "order_id"), [("Order Status / Late Delivery", 0.30), ("Return / Refund", 0.20),
                                             ("Billing / Payment", 0.15), ("Product Advice", 0.10), ("Loyalty Program", 0.10),
                                             ("Sizing & Fit", 0.08), ("Product Defect", 0.07)])
    store_cat = pick(U("cc", "order_id"), [("Return / Refund", 0.25), ("Billing / Payment", 0.12), ("Loyalty Program", 0.18),
                                            ("Product Advice", 0.20), ("Sizing & Fit", 0.12), ("Product Defect", 0.13)])
    a = a.select(F.lit("ord").alias("src"), "order_id", F.col("order_id").alias("key"), "customer_id", "store_id", "region",
                 F.lit(None).cast("string").alias("sku"),
                 F.when(F.col("channel") == "Store", store_cat).otherwise(online_cat).alias("case_category"),
                 F.date_add("d", (1 + F.floor(U("cd", "order_id") * 12)).cast("int")).alias("created_date"),
                 "delivery_days")
    b = (orders.filter(F.col("delivery_days") > 5).filter(U("cl", "order_id") < 0.32)
         .select(F.lit("late").alias("src"), "order_id", F.concat(F.col("order_id"), F.lit("L")).alias("key"), "customer_id",
                 F.lit(None).cast("string").alias("store_id"), "region", F.lit(None).cast("string").alias("sku"),
                 F.lit("Order Status / Late Delivery").alias("case_category"),
                 F.date_add("d", (6 + F.floor(U("cd", "order_id") * 4)).cast("int")).alias("created_date"), "delivery_days"))
    rt = T("product_returns")
    rid = "return_id"
    c = (rt.filter(F.col("customer_id").isNotNull())
         .withColumn("pc", F.when(F.col("return_reason") == "Defective/Damaged", 0.6)
                     .when(F.col("return_reason") == "Wrong Size/Fit", 0.08).otherwise(0.04))
         .filter(U("rc", rid) < F.col("pc"))
         .select(F.lit("ret").alias("src"), "order_id", F.col("return_id").alias("key"), "customer_id", "store_id", "region", "sku",
                 F.when(F.col("return_reason") == "Defective/Damaged",
                        F.when(F.col("days_since_purchase") > 60, "Warranty Claim").otherwise("Product Defect"))
                 .when(F.col("return_reason") == "Wrong Size/Fit", "Sizing & Fit").otherwise("Return / Refund").alias("case_category"),
                 F.date_sub("return_date", F.floor(U("cd", rid) * 4).cast("int")).alias("created_date"),
                 F.lit(None).cast("int").alias("delivery_days")))
    # Non-order contacts per region-day (availability questions, advice, loyalty, billing).
    cal = stg("calendar").select("d", "month_start")
    look = stg("customer_lookup")
    reg_n = look.groupBy("region").agg(F.count("*").alias("n_reg"))
    avg_n = reg_n.agg(F.avg("n_reg")).first()[0]
    dt = F.col("d")
    pnw = F.col("region") == "Pacific Northwest"
    oos_mult = (F.when(pnw & between(dt, story.TAC_CUTOVER_START, story.TAC_CUTOVER_END), 9.0)
                .when(pnw & between(dt, story.TAC_CUTOVER_END + timedelta(days=1), story.TAC_RECOVERY_END), 4.0)
                .when((F.col("region") == "Mountain West") & (dt >= d(date(2026, 11, 15))), 4.0).otherwise(1.0))
    types = spark.createDataFrame(pd.DataFrame(dict(case_category=["Out of Stock / Backorder", "Product Advice", "Loyalty Program", "Billing / Payment"],
                                                    base=[2.5, 6.0, 4.0, 2.0])))
    rd = (reg_n.crossJoin(cal).crossJoin(types)
          .withColumn("lam", F.col("base") * F.col("n_reg") / F.lit(avg_n)
                      * F.when(F.col("case_category") == "Out of Stock / Backorder", oos_mult).otherwise(1.0))
          .withColumn("n", F.floor(F.col("lam") + U("nn", "region", "d", "case_category")).cast("int"))
          .filter("n > 0")
          .select("region", "d", "month_start", "case_category", "n_reg",
                  F.explode(F.sequence(F.lit(1), F.col("n"))).alias("seq"))
          .withColumn("key", F.concat_ws("|", "region", F.col("d").cast("string"), "case_category", F.col("seq").cast("string")))
          .withColumn("region_rank", F.floor(F.col("n_reg") * U("rk", "key")).cast("int"))
          .join(look.select("region", "region_rank", "customer_id", "home_store_id"), ["region", "region_rank"])
          .withColumn("bucket", F.floor(U("bk", "key") * BUCKETS).cast("int"))
          .withColumn("channel_group", F.lit("store"))
          .join(stg("sku_map"), ["month_start", "region", "channel_group", "bucket"], "left"))
    dd = rd.select(F.lit("gen").alias("src"), F.lit(None).cast("string").alias("order_id"), "key", "customer_id",
                   F.lit(None).cast("string").alias("store_id"), "region",
                   F.when(F.col("case_category").isin("Out of Stock / Backorder", "Product Advice"), F.col("sku")).alias("sku"),
                   "case_category", F.col("d").alias("created_date"), F.lit(None).cast("int").alias("delivery_days"))
    cases = (a.unionByName(b).unionByName(c).unionByName(dd)
             .filter(F.col("created_date") <= d(config.END_DATE)))
    cases = write_stg(cases, "cases_base")

    pp = stg("product_params").select("sku", F.col("subcategory").alias("p_sub"))
    look_hs = look.select("customer_id", F.col("home_store_id"))
    stores = T("stores").select("store_id", F.col("store_name"), F.col("region").alias("st_region"))
    k = "key"
    safety_sub = ["E-Bikes", "Bike Helmets", "Climbing Hardware", "Ropes", "Climbing Helmets", "Ski Helmets", "Power & Solar"]
    cat = F.col("case_category")
    ch_store = F.col("store_id").isNotNull()
    channel = F.when(ch_store & (U("chs", k) < 0.35), "In-Store").otherwise(
        pick(U("ch", k), [("Phone", 0.32), ("Chat", 0.38), ("Email", 0.22), ("Social", 0.05), ("In-Store", 0.03)]))
    prio = (F.when(cat.isin("Product Defect", "Warranty Claim") & F.col("p_sub").isin(*safety_sub), "P1")
            .when((cat == "Billing / Payment") & (U("pr", k) < 0.03), "P1")
            .when(cat.isin("Product Defect", "Warranty Claim"), "P2")
            .when((cat == "Order Status / Late Delivery") & (F.col("delivery_days") >= 8), "P2")
            .when((cat == "Billing / Payment") & (U("pr", k) < 0.4), "P2")
            .when(cat.isin("Product Advice", "Loyalty Program"), "P4")
            .otherwise("P3"))
    target = F.when(F.col("priority") == "P1", 24).when(F.col("priority") == "P2", 48).when(F.col("priority") == "P3", 72).otherwise(120)
    fr_target = F.when(F.col("priority") == "P1", 60).when(F.col("priority") == "P2", 240).when(F.col("priority") == "P3", 480).otherwise(1440)
    cd = F.col("created_date")
    backlog = (F.when(between(cd, date(2026, 7, 1), date(2026, 8, 31)), F.when(F.col("priority") == "P1", 1.2).otherwise(1.55))
               .when(F.month(cd) == 12, 1.15)
               .when((F.month(cd) == 11) & (F.dayofmonth(cd) >= 24), 1.1).otherwise(1.0))
    med = F.when(F.col("priority") == "P1", 0.46).otherwise(0.45)
    sig = F.when(F.col("priority") == "P1", 0.5).otherwise(0.6)
    end_ts = F.lit(END_TS).cast("timestamp")
    cs = (cases.join(pp, "sku", "left").join(look_hs, "customer_id", "left")
          .withColumn("contact_channel", channel)
          .withColumn("store_id", F.when(F.col("store_id").isNotNull(), F.col("store_id"))
                      .when(F.col("contact_channel") == "In-Store", F.col("home_store_id")))
          .join(stores, "store_id", "left")
          .withColumn("region", F.coalesce("st_region", "region"))
          .withColumn("priority", prio)
          .withColumn("sla_target_hours", target)
          .withColumn("created_ts", (F.unix_timestamp(F.col("created_date").cast("timestamp")) + 8 * 3600
                                     + F.floor(U("ts", k) * 13 * 3600)).cast("timestamp"))
          .withColumn("res_h", F.round(F.col("sla_target_hours") * med * backlog * F.exp(sig * N("res", k)), 1))
          .withColumn("closed_cand", (F.unix_timestamp("created_ts") + F.col("res_h") * 3600).cast("timestamp"))
          .withColumn("is_open", F.col("closed_cand") > end_ts)
          .withColumn("closed_ts", F.when(~F.col("is_open"), F.col("closed_cand")))
          .withColumn("resolution_hours", F.when(~F.col("is_open"), F.col("res_h")))
          .withColumn("is_sla_breached", F.when(F.col("is_open"),
                                                (F.unix_timestamp(end_ts) - F.unix_timestamp("created_ts")) / 3600 > F.col("sla_target_hours"))
                      .otherwise(F.col("res_h") > F.col("sla_target_hours")))
          .withColumn("first_response_minutes", F.round(fr_target * 0.35 * backlog * F.exp(0.7 * N("fr", k))).cast("int"))
          .withColumn("was_escalated", U("esc", k) < F.when(F.col("priority") == "P1", 0.15).when(F.col("priority") == "P2", 0.05).otherwise(0.01))
          .withColumn("uc", U("csat", k))
          .withColumn("csat_score", F.when(~F.col("is_open") & (U("csr", k) < 0.42),
                                           F.when(F.col("is_sla_breached"),
                                                  F.when(F.col("uc") < 0.20, 5).when(F.col("uc") < 0.45, 4).when(F.col("uc") < 0.65, 3).when(F.col("uc") < 0.83, 2).otherwise(1))
                                           .otherwise(F.when(F.col("uc") < 0.55, 5).when(F.col("uc") < 0.83, 4).when(F.col("uc") < 0.92, 3).when(F.col("uc") < 0.97, 2).otherwise(1))))
          .select(hid("CS-", "src", k).alias("case_id"), "created_ts", "created_date", "closed_ts", "contact_channel",
                  "customer_id", "order_id", "sku", "store_id", "store_name", "region", "case_category", "priority",
                  "sla_target_hours", "first_response_minutes", "resolution_hours", "is_sla_breached",
                  F.when(F.col("is_open"), "Open").otherwise("Closed").alias("case_status"), "was_escalated", "csat_score",
                  F.lit("Care CRM").alias("source_system"),
                  (F.unix_timestamp("created_ts") + 86400).cast("timestamp").alias("ingested_ts")))
    write(cs, "customer_support_cases")


# ------------------------------------------------------------------------------------------------
# step: NPS
# ------------------------------------------------------------------------------------------------
def step_nps():
    print("step nps")
    orders = stg("orders").filter(F.col("customer_id").isNotNull())
    sl = T("sales_order_lines")
    tp_orders = (sl.join(stg("product_params").select("sku", "product_line"), "sku")
                 .filter((F.col("product_line") == story.DEFECT_PRODUCT_LINE)
                         & between(F.col("order_date"), story.DEFECT_SALE_START, story.DEFECT_SALE_END))
                 .select("order_id").distinct().withColumn("has_tp", F.lit(True)))
    first_item = sl.filter("line_number = 1").select("order_id", F.lower("subcategory").alias("item"))
    pu = (orders.filter(U("nps", "order_id") < 0.03)
          .join(tp_orders, "order_id", "left").join(first_item, "order_id", "left")
          .withColumn("touchpoint", F.when(F.col("channel").isin("Store", "BOPIS"), "Store Purchase").otherwise("Online Purchase"))
          .withColumn("response_date", F.date_add("d", (2 + F.floor(U("nd", "order_id") * 8)).cast("int")))
          .withColumn("driver", F.when(F.col("has_tp"), "trailpeak")
                      .when(F.col("delivery_days") > 5, "late")
                      .when((F.col("region") == "Pacific Northwest")
                            & between(F.col("d"), story.TAC_CUTOVER_START, story.TAC_RECOVERY_END), "pnw")
                      .when(F.col("store_id").isin(*story.HIGH_TURNOVER_STORES) & (F.col("channel") == "Store"), "turnover")
                      .otherwise("none"))
          .select(F.col("order_id").alias("key"), "order_id", F.lit(None).cast("string").alias("case_id"), "customer_id",
                  F.when(F.col("touchpoint") == "Store Purchase", F.col("store_id")).alias("store_id"),
                  "region", "touchpoint", "response_date", "driver", "item"))
    cs = T("customer_support_cases").filter((F.col("case_status") == "Closed") & F.col("customer_id").isNotNull())
    su = (cs.filter(U("npsc", "case_id") < 0.10)
          .join(stg("product_params").select("sku", F.lower("subcategory").alias("item")), "sku", "left")
          .select(F.col("case_id").alias("key"), F.lit(None).cast("string").alias("order_id"), "case_id", "customer_id",
                  F.lit(None).cast("string").alias("store_id"), "region", F.lit("Support Interaction").alias("touchpoint"),
                  F.date_add(F.to_date("closed_ts"), (1 + F.floor(U("nd", "case_id") * 3)).cast("int")).alias("response_date"),
                  F.when(F.col("is_sla_breached"), "breached").otherwise("none").alias("driver"), "item"))
    r = pu.unionByName(su).filter(F.col("response_date") <= d(config.END_DATE))
    drv = F.col("driver")
    tpnt = F.col("touchpoint")
    p_pro = (F.when(drv == "trailpeak", 0.33).when(drv == "late", 0.26).when(drv == "breached", 0.22).when(drv == "pnw", 0.44)
             .when(drv == "turnover", 0.37).when(tpnt == "Store Purchase", 0.60).when(tpnt == "Online Purchase", 0.56).otherwise(0.45))
    p_det = (F.when(drv == "trailpeak", 0.42).when(drv == "late", 0.48).when(drv == "breached", 0.52).when(drv == "pnw", 0.27)
             .when(drv == "turnover", 0.27).when(tpnt == "Store Purchase", 0.13).when(tpnt == "Online Purchase", 0.14).otherwise(0.22))
    k = "key"
    u = U("sc", k)
    cat = F.when(u < p_det, "Detractor").when(u < p_det + (1 - p_det - p_pro), "Passive").otherwise("Promoter")
    us = U("sv", k)
    score = (F.when(F.col("nps_category") == "Promoter", F.when(us < 0.45, 9).otherwise(10))
             .when(F.col("nps_category") == "Passive", F.when(us < 0.45, 7).otherwise(8))
             .otherwise(F.when(us < 0.04, 0).when(us < 0.07, 1).when(us < 0.12, 2).when(us < 0.20, 3).when(us < 0.32, 4)
                        .when(us < 0.57, 5).otherwise(6)))
    driver_theme = (F.when(drv == "trailpeak", "Product Quality|TrailPeak").when(drv == "late", "Delivery Speed")
                    .when(drv == "breached", "Support Experience").when(drv == "pnw", "Product Availability")
                    .when(drv == "turnover", "Staff Knowledge"))
    ut = U("th", k)
    base_pro = pick(ut, [("Staff Knowledge", 0.28), ("Product Quality", 0.24), ("Store Experience", 0.14), ("Price & Value", 0.10),
                         ("Delivery Speed", 0.10), ("Product Availability", 0.08), ("Checkout & App", 0.06)])
    base_neg = pick(ut, [("Price & Value", 0.24), ("Product Availability", 0.18), ("Product Quality", 0.15), ("Staff Knowledge", 0.13),
                         ("Checkout & App", 0.10), ("Returns Process", 0.10), ("Store Experience", 0.06), ("Delivery Speed", 0.04)])
    base_theme = (F.when(tpnt == "Support Interaction", "Support Experience")
                  .when(F.col("nps_category") == "Promoter", base_pro).otherwise(base_neg))
    online_fix = F.when((tpnt == "Online Purchase") & F.col("theme_key").isin("Staff Knowledge", "Store Experience"), "Delivery Speed")
    r = (r.withColumn("nps_category", cat).withColumn("nps_score", score)
         .withColumn("theme_key", F.when(driver_theme.isNotNull() & (F.col("nps_category") != "Promoter") & (U("dt", k) < 0.75), driver_theme)
                     .otherwise(base_theme))
         .withColumn("theme_key", F.coalesce(online_fix, F.col("theme_key"))))
    tmpl = stg("nps_templates")
    counts = tmpl.groupBy("theme_key", "nps_category").agg(F.max("n").alias("n"))
    stores = T("stores").select("store_id", "store_name")
    r = (r.join(counts, ["theme_key", "nps_category"], "left")
         .withColumn("idx", F.floor(U("ti", k) * F.col("n")).cast("int"))
         .join(tmpl.select("theme_key", "nps_category", "idx", "comment_theme", "template"), ["theme_key", "nps_category", "idx"], "left")
         .join(stores, "store_id", "left")
         .withColumn("has_comment", U("hc", k) < 0.65)
         .withColumn("comment_text", F.when(F.col("has_comment"),
                                            F.replace(F.replace("template", F.lit("{item}"), F.coalesce("item", F.lit("gear"))),
                                                      F.lit("{store}"), F.coalesce("store_name", F.lit("the store")))))
         .select(hid("NPS-", k).alias("response_id"), "response_date", "touchpoint", "customer_id", "order_id", "case_id",
                 "store_id", "store_name", "region", "nps_score", "nps_category",
                 F.when(F.col("has_comment"), F.coalesce("comment_theme", F.split("theme_key", "\\|").getItem(0))).alias("comment_theme"),
                 "comment_text"))
    write(r, "nps_survey_responses")


# ------------------------------------------------------------------------------------------------
# step: people (workforce monthly, labor daily)
# ------------------------------------------------------------------------------------------------
def step_people():
    print("step people")
    emp = T("employees")
    months = spark.createDataFrame(pd.DataFrame(dict(month_start=dims.months_in_window())))
    end = d(config.END_DATE)
    ms = F.col("month_start")
    me = F.least(F.last_day(ms), end)
    stores = T("stores").select("store_id", "store_name", "region")
    perm = F.col("employment_type") != "Seasonal"
    active_at = lambda x: (F.col("hire_date") <= x) & (F.col("termination_date").isNull() | (F.col("termination_date") > x))
    eligible = F.col("job_role").isin("Sales Associate", "Gear Specialist", "Department Lead")
    in_month = lambda c: (F.col(c) >= ms) & (F.col(c) <= me)
    x = (stores.select("store_id").crossJoin(months).join(emp.drop("store_name", "region"), "store_id")
         .groupBy("store_id", "month_start")
         .agg(F.sum(F.when(active_at(me), 1).otherwise(0)).alias("headcount_end_total"),
              F.sum(F.when(active_at(me) & perm, 1).otherwise(0)).alias("headcount_end_permanent"),
              F.sum(F.when(active_at(F.date_sub(ms, 1)) & perm, 1).otherwise(0)).alias("hc_start_perm"),
              F.sum(F.when(active_at(me) & ~perm, 1).otherwise(0)).alias("seasonal_headcount_end"),
              F.sum(F.when(in_month("hire_date"), 1).otherwise(0)).alias("hires_total"),
              F.sum(F.when(in_month("hire_date") & F.col("is_seasonal_hire"), 1).otherwise(0)).alias("seasonal_hires"),
              F.sum(F.when(in_month("termination_date") & perm & (F.col("termination_type") == "Voluntary"), 1).otherwise(0)).alias("voluntary_terminations"),
              F.sum(F.when(in_month("termination_date") & perm & (F.col("termination_type") == "Involuntary"), 1).otherwise(0)).alias("involuntary_terminations"),
              F.sum(F.when(in_month("termination_date") & ~perm, 1).otherwise(0)).alias("seasonal_separations"),
              F.sum(F.when(active_at(me) & eligible & F.col("is_certified_gear_specialist")
                           & (F.col("certification_date") <= me), 1).otherwise(0)).alias("cert"),
              F.sum(F.when(active_at(me) & eligible, 1).otherwise(0)).alias("elig"),
              F.avg(F.when(active_at(me) & perm, F.months_between(me, F.col("hire_date")))).alias("avg_tenure_months"),
              F.first(me).alias("me")))
    days_frac = F.dayofmonth(F.col("me")) / F.dayofmonth(F.last_day("month_start"))
    x = (x.join(stores, "store_id")
         .withColumn("avg_headcount_permanent", (F.col("hc_start_perm") + F.col("headcount_end_permanent")) / 2.0)
         .withColumn("annualized_turnover_rate", F.round(F.try_divide(F.col("voluntary_terminations") + F.col("involuntary_terminations"),
                                                                     F.col("avg_headcount_permanent")) * 12 / days_frac, 4))
         .withColumn("certified_specialist_pct", F.round(F.try_divide(F.col("cert"), F.col("elig")), 4))
         .withColumn("avg_tenure_months", F.round("avg_tenure_months", 1)))
    write(x, "store_workforce_monthly")

    rate = (emp.filter(~F.col("job_role").isin("Store Manager", "Assistant Store Manager"))
            .groupBy("store_id").agg(F.avg("hourly_rate").alias("rate")))
    high = F.col("store_id").isin(*story.HIGH_TURNOVER_STORES)
    dt = F.col("d")
    pnw_cut = (F.col("region") == "Pacific Northwest") & between(dt, story.TAC_CUTOVER_START, story.TAC_CUTOVER_END)
    k = ("store_id", "d")
    lab = (stg("store_days").join(rate, "store_id")
           .withColumn("scheduled_hours", F.round(F.greatest(F.lit(32.0), F.col("visitors") * 0.62 * F.exp(0.08 * N("sch", *k))), 1))
           .withColumn("ot_rate", F.when(high, 0.075).when(pnw_cut, 0.06).when(F.month(dt) == 12, 0.05).otherwise(0.025))
           .withColumn("co_rate", F.when(high, 0.065).when(F.month(dt) == 12, 0.04).otherwise(0.03))
           .withColumn("call_outs", F.round(F.col("scheduled_hours") / 7.5 * F.col("co_rate") * F.exp(0.5 * N("co", *k))).cast("int"))
           .withColumn("overtime_hours", F.round(F.col("scheduled_hours") * F.col("ot_rate") * F.exp(0.3 * N("ot", *k)), 1))
           .withColumn("worked_hours", F.round(F.col("scheduled_hours") - F.col("call_outs") * 7.0 * 0.6 + F.col("overtime_hours"), 1))
           .withColumn("labor_cost_amount", F.round((F.col("worked_hours") - F.col("overtime_hours")) * F.col("rate")
                                                    + F.col("overtime_hours") * F.col("rate") * 1.5, 2))
           .select("store_id", "store_name", "region", F.col("d").alias("work_date"), "scheduled_hours", "worked_hours",
                   "overtime_hours", "call_outs", "labor_cost_amount"))
    write(lab, "store_labor_daily")


STEPS = {"dims": step_dims, "local": step_local_facts, "sales": step_sales, "inventory": step_inventory,
         "returns": step_returns, "cases": step_cases, "nps": step_nps, "people": step_people}


def main():
    global spark
    ap = argparse.ArgumentParser()
    ap.add_argument("--steps", default=",".join(STEPS))
    ap.add_argument("--drop-staging", action="store_true")
    args = ap.parse_args()
    w = config.workspace_client()
    staging_id = schema_guard.prepare_schemas(w, config.CATALOG, config.SCHEMA)
    spark = config.spark_session()
    drop_foreign_keys()
    t0 = time.time()
    for s in args.steps.split(","):
        STEPS[s.strip()]()
    if args.drop_staging:
        staging = f"{config.CATALOG}.{STG}"
        if schema_guard.require_schema(w, staging, schema_guard.STAGING) != staging_id:
            raise RuntimeError(f"Refusing to delete {staging}: schema changed during generation.")
        w.schemas.delete(staging, force=True)
    print(f"done in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
