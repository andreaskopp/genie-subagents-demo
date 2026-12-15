"""Integrity checks and storyline assertions on the generated data. Writes validation/expected.json.

Usage: uv run python -m validation.run_validation
The bundle job calls main(write=False): it compares against the committed expected.json instead, which proves that
a new workspace got exactly the numbers the README promises.
"""

import json
import math
import sys
from pathlib import Path

from databricks.sdk.service.sql import StatementState

import config

S = f"{config.CATALOG}.{config.SCHEMA}"
w = config.workspace_client()


def q(sql: str) -> list[dict]:
    r = w.statement_execution.execute_statement(statement=sql, warehouse_id=config.WAREHOUSE_ID, wait_timeout="50s")
    while r.status.state in (StatementState.PENDING, StatementState.RUNNING):
        r = w.statement_execution.get_statement(r.statement_id)
    if r.status.state != StatementState.SUCCEEDED:
        raise RuntimeError(f"{r.status.error.message}\n{sql}")
    cols = [c.name for c in r.manifest.schema.columns]
    return [dict(zip(cols, row)) for row in (r.result.data_array or [])]


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return v


INTEGRITY = {
    "orphan_sales_sku": f"select count(*) v from {S}.sales_order_lines s left anti join {S}.products p using (sku)",
    "orphan_sales_store": f"select count(*) v from {S}.sales_order_lines s left anti join {S}.stores t using (store_id) where s.store_id is not null",
    "orphan_sales_customer": f"select count(*) v from {S}.sales_order_lines s left anti join {S}.customers c using (customer_id) where s.customer_id is not null",
    "orphan_returns_line": f"select count(*) v from {S}.product_returns r left anti join {S}.sales_order_lines s using (order_line_id)",
    "orphan_cases_order": f"select count(*) v from {S}.customer_support_cases c left anti join (select distinct order_id from {S}.sales_order_lines) s using (order_id) where c.order_id is not null",
    "orphan_nps_order": f"select count(*) v from {S}.nps_survey_responses n left anti join (select distinct order_id from {S}.sales_order_lines) s using (order_id) where n.order_id is not null",
    "orphan_inventory_sku": f"select count(*) v from {S}.inventory_snapshots i left anti join {S}.products p using (sku)",
    "returns_before_purchase": f"select count(*) v from {S}.product_returns where return_date < purchase_date",
    "returns_qty_gt_sold": f"select count(*) v from {S}.product_returns r join {S}.sales_order_lines s using (order_line_id) where r.quantity_returned > s.quantity",
    "negative_net_sales": f"select count(*) v from {S}.sales_order_lines where net_sales_amount < 0",
    "future_dates": f"""select (select count(*) from {S}.sales_order_lines where order_date > '{config.END_DATE}')
                     + (select count(*) from {S}.product_returns where return_date > '{config.END_DATE}')
                     + (select count(*) from {S}.customer_support_cases where created_date > '{config.END_DATE}')
                     + (select count(*) from {S}.nps_survey_responses where response_date > '{config.END_DATE}') v""",
    "traffic_tx_mismatch": f"""select count(*) v from {S}.store_daily_traffic t left join
                     (select store_id, order_date, count(distinct order_id) n from {S}.sales_order_lines where channel = 'Store' group by all) s
                     on t.store_id = s.store_id and t.traffic_date = s.order_date where t.transactions <> coalesce(s.n, 0)""",
    "uncommented_columns": f"""select count(*) v from {config.CATALOG}.information_schema.columns
                     where table_schema = '{config.SCHEMA}' and (comment is null or comment = '')""",
    "uncommented_tables": f"""select count(*) v from {config.CATALOG}.information_schema.tables
                     where table_schema = '{config.SCHEMA}' and (comment is null or comment = '')""",
}

# name -> (sql returning one row, assertion on that row)
STORY = {
    "s1_pnw_store_q3_yoy": (f"""
        with r as (select region,
          sum(case when order_date between '2025-07-01' and '2025-09-30' then net_sales_amount end) q25,
          sum(case when order_date between '2026-07-01' and '2026-09-30' then net_sales_amount end) q26
          from {S}.sales_order_lines where channel = 'Store' group by region)
        select round(100 * (max(case when region = 'Pacific Northwest' then q26 / q25 end) - 1), 1) pnw_yoy_pct,
               round(100 * (min(case when region <> 'Pacific Northwest' then q26 / q25 end) - 1), 1) next_worst_yoy_pct,
               round(100 * (sum(case when region <> 'Pacific Northwest' then q26 end) / sum(case when region <> 'Pacific Northwest' then q25 end) - 1), 1) other_regions_yoy_pct,
               round(max(case when region = 'Pacific Northwest' then q25 - q26 end) / 1e6, 2) pnw_store_loss_musd
        from r""",
        lambda r: r["pnw_yoy_pct"] <= -10 and r["next_worst_yoy_pct"] - r["pnw_yoy_pct"] >= 10),
    "s1_pnw_total_and_digital_q3_yoy": (f"""
        select round(100 * (sum(case when order_date >= '2026-07-01' then net_sales_amount end)
                          / sum(case when order_date < '2026-01-01' then net_sales_amount end) - 1), 1) pnw_total_yoy_pct,
               round(100 * (sum(case when order_date >= '2026-07-01' and is_digital_channel then net_sales_amount end)
                          / sum(case when order_date < '2026-01-01' and is_digital_channel then net_sales_amount end) - 1), 1) pnw_digital_yoy_pct,
               round(100 * avg(case when order_date >= '2026-07-01' and fulfillment_dc_id is not null then cast(fulfillment_dc_id = 'DC-RNO' as int) end), 1) pnw_shipped_from_reno_pct_q3_26,
               round(100 * avg(case when order_date between '2026-07-06' and '2026-08-23' and delivery_days is not null then cast(is_delivered_late as int) end), 1) pnw_late_delivery_pct_cutover
        from {S}.sales_order_lines
        where region = 'Pacific Northwest' and (order_date between '2025-07-01' and '2025-09-30' or order_date between '2026-07-01' and '2026-09-30')""",
        lambda r: r["pnw_digital_yoy_pct"] >= 25),
    "s1_tac_replenishment_on_time": (f"""
        select round(100 * avg(case when dc_id = 'DC-TAC' and ship_date between '2026-07-06' and '2026-08-23' then cast(is_on_time as int) end), 1) tac_cutover_pct,
               round(100 * avg(case when dc_id <> 'DC-TAC' and ship_date between '2026-07-06' and '2026-08-23' then cast(is_on_time as int) end), 1) other_dcs_pct,
               round(100 * sum(case when dc_id = 'DC-TAC' and ship_date between '2026-07-06' and '2026-08-23' then units_shipped end)
                     / sum(case when dc_id = 'DC-TAC' and ship_date between '2026-07-06' and '2026-08-23' then units_requested end), 1) tac_fill_rate_pct
        from {S}.store_replenishment_shipments""",
        lambda r: r["tac_cutover_pct"] <= 65 and r["other_dcs_pct"] >= 90),
    "s1_pnw_store_stockouts": (f"""
        select round(100 * avg(case when snapshot_date between '2026-07-12' and '2026-08-23' then cast(is_stockout as int) end), 1) pnw_2026_pct,
               round(100 * avg(case when snapshot_date between '2025-07-13' and '2025-08-24' then cast(is_stockout as int) end), 1) pnw_2025_pct
        from {S}.inventory_snapshots where location_type = 'Store' and region = 'Pacific Northwest'""",
        lambda r: r["pnw_2026_pct"] >= 15 and r["pnw_2025_pct"] <= 6),
    "s1_pnw_cases": (f"""
        select sum(case when created_date between '2026-07-01' and '2026-08-31' then 1 end) jul_aug_2026,
               sum(case when created_date between '2025-07-01' and '2025-08-31' then 1 end) jul_aug_2025
        from {S}.customer_support_cases where region = 'Pacific Northwest'
          and case_category in ('Out of Stock / Backorder', 'Order Status / Late Delivery')""",
        lambda r: r["jul_aug_2026"] >= 3 * r["jul_aug_2025"]),
    "s2_trailpeak_qc": (f"""
        select round(100 * sum(case when actual_delivery_date between '2026-04-01' and '2026-07-31' then quantity_rejected_qc end)
                     / sum(case when actual_delivery_date between '2026-04-01' and '2026-07-31' then quantity_received end), 1) reject_pct_apr_jul_26,
               round(100 * sum(case when year(actual_delivery_date) = 2025 then quantity_rejected_qc end)
                     / sum(case when year(actual_delivery_date) = 2025 then quantity_received end), 1) reject_pct_2025
        from {S}.purchase_orders po join {S}.products p using (sku) where p.product_line = 'TrailPeak' and po_status = 'Received'""",
        lambda r: r["reject_pct_apr_jul_26"] >= 7 and r["reject_pct_2025"] <= 2.5),
    "s2_trailpeak_returns": (f"""
        with sold as (select sum(quantity) u, sum(net_sales_amount) ns from {S}.sales_order_lines s join {S}.products p using (sku)
                      where p.product_line = 'TrailPeak' and order_date between '2026-04-01' and '2026-07-31'),
             ret as (select sum(quantity_returned) u, sum(refund_amount) refund from {S}.product_returns r join {S}.products p using (sku)
                      where p.product_line = 'TrailPeak' and purchase_date between '2026-04-01' and '2026-07-31'
                      and return_reason = 'Defective/Damaged')
        select sold.u units_sold, ret.u defect_units, round(100 * ret.u / sold.u, 1) defect_return_pct, round(ret.refund) defect_refunds_usd
        from sold, ret""",
        lambda r: r["defect_return_pct"] >= 15 and r["units_sold"] >= 3000),
    "s3_turnover_stores": (f"""
        select round(100 * sum(case when store_id in ('ST-030','ST-034','ST-058','ST-013','ST-043') then voluntary_terminations + involuntary_terminations end)
                     / sum(case when store_id in ('ST-030','ST-034','ST-058','ST-013','ST-043') then avg_headcount_permanent end) * 12, 1) high_pct,
               round(100 * sum(case when store_id not in ('ST-030','ST-034','ST-058','ST-013','ST-043') then voluntary_terminations + involuntary_terminations end)
                     / sum(case when store_id not in ('ST-030','ST-034','ST-058','ST-013','ST-043') then avg_headcount_permanent end) * 12, 1) rest_pct
        from {S}.store_workforce_monthly where month_start between '2025-12-01' and '2026-11-01'""",
        lambda r: r["high_pct"] >= 65 and r["rest_pct"] <= 45),
    "s3_turnover_nps": (f"""
        select round(100 * (count_if(store_id in ('ST-030','ST-034','ST-058','ST-013','ST-043') and nps_category = 'Promoter')
                          - count_if(store_id in ('ST-030','ST-034','ST-058','ST-013','ST-043') and nps_category = 'Detractor'))
                     / count_if(store_id in ('ST-030','ST-034','ST-058','ST-013','ST-043')), 1) high_nps,
               round(100 * (count_if(store_id not in ('ST-030','ST-034','ST-058','ST-013','ST-043') and nps_category = 'Promoter')
                          - count_if(store_id not in ('ST-030','ST-034','ST-058','ST-013','ST-043') and nps_category = 'Detractor'))
                     / count_if(store_id not in ('ST-030','ST-034','ST-058','ST-013','ST-043')), 1) rest_nps
        from {S}.nps_survey_responses where touchpoint = 'Store Purchase' and year(response_date) = 2026""",
        lambda r: r["rest_nps"] - r["high_nps"] >= 25),
    "s3_turnover_fit_returns_conversion": (f"""
        with sold as (select store_id in ('ST-030','ST-034','ST-058','ST-013','ST-043') hi, sum(quantity) u from {S}.sales_order_lines
                      where category = 'Footwear' and channel in ('Store','BOPIS') and year(order_date) = 2026 group by 1),
             ret as (select s.store_id in ('ST-030','ST-034','ST-058','ST-013','ST-043') hi, sum(r.quantity_returned) u
                      from {S}.product_returns r join {S}.sales_order_lines s using (order_line_id)
                      where r.category = 'Footwear' and s.channel in ('Store','BOPIS') and year(s.order_date) = 2026 and r.return_reason = 'Wrong Size/Fit' group by 1),
             conv as (select store_id in ('ST-030','ST-034','ST-058','ST-013','ST-043') hi, sum(transactions) / sum(visitors) c
                      from {S}.store_daily_traffic where year(traffic_date) = 2026 group by 1)
        select round(100 * max(case when ret.hi then ret.u / sold.u end), 1) high_fit_return_pct,
               round(100 * max(case when not ret.hi then ret.u / sold.u end), 1) rest_fit_return_pct,
               round(100 * max(case when conv.hi then conv.c end), 1) high_conversion_pct,
               round(100 * max(case when not conv.hi then conv.c end), 1) rest_conversion_pct
        from sold join ret using (hi) join conv using (hi)""",
        lambda r: r["high_fit_return_pct"] >= 1.5 * r["rest_fit_return_pct"] and r["high_conversion_pct"] < r["rest_conversion_pct"] - 4),
    "s4_whitespace_top3": (f"""
        select concat_ws(' | ', collect_list(metro_name)) top3 from (
          select m.metro_name, sum(s.net_sales_amount) / (m.households / 1000) per_1k_hh
          from {S}.sales_order_lines s join {S}.metro_markets m using (metro_id)
          where s.is_digital_channel and year(s.order_date) = 2026 and m.nearest_store_distance_miles > 100
          group by m.metro_name, m.households order by per_1k_hh desc limit 3)""",
        lambda r: set(r["top3"].split(" | ")) == {"Raleigh-Durham, NC", "Nashville, TN", "Kansas City, MO"}),
    "s5_slc_holiday_wos": (f"""
        select round(sum(case when location_id = 'DC-SLC' then on_hand_units end) / sum(case when location_id = 'DC-SLC' then avg_weekly_demand_units end), 1) slc_wos,
               round(sum(case when location_id <> 'DC-SLC' then on_hand_units end) / sum(case when location_id <> 'DC-SLC' then avg_weekly_demand_units end), 1) other_dc_wos
        from {S}.inventory_snapshots
        where location_type = 'DC' and snapshot_date = '2026-12-06' and subcategory in ('Insulated Jackets', 'Ski Gloves & Mitts')""",
        lambda r: r["slc_wos"] < 2.5 and r["other_dc_wos"] >= 5),
    "s5_ningbo_open_pos": (f"""
        select count(*) open_lines, min(expected_delivery_date) first_eta, max(expected_delivery_date) last_eta, round(sum(po_line_value_amount)) value_usd
        from {S}.purchase_orders where supplier_id = 'SUP-06' and dc_id = 'DC-SLC' and po_status in ('Open', 'In Transit')
          and expected_delivery_date >= '2026-12-20'""",
        lambda r: r["open_lines"] > 0),
    "s5_mw_seasonal_hires": (f"""
        select sum(case when year(hire_date) = 2026 then 1 end) hires_2026, sum(case when year(hire_date) = 2025 then 1 end) hires_2025
        from {S}.employees where is_seasonal_hire and region = 'Mountain West' and month(hire_date) in (10, 11)""",
        lambda r: r["hires_2026"] <= 0.75 * r["hires_2025"]),
}


def same(a, b) -> bool:
    if isinstance(a, float) and isinstance(b, float):
        return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-6)
    return a == b


def main(write: bool = True):
    ok = True
    expected = {}
    print("Integrity")
    for name, sql in INTEGRITY.items():
        v = int(q(sql)[0]["v"])
        status = "PASS" if v == 0 else "FAIL"
        ok &= v == 0
        print(f"  {status} {name}: {v}")
    print("Storylines")
    for name, (sql, check) in STORY.items():
        row = {k: num(v) for k, v in q(sql)[0].items()}
        passed = bool(check(row))
        ok &= passed
        expected[name] = row
        print(f"  {'PASS' if passed else 'FAIL'} {name}: {row}")
    path = Path(__file__).with_name("expected.json")
    if write:
        path.write_text(json.dumps(expected, indent=2))
    else:
        ref = json.loads(path.read_text())
        diffs = [f"{k}.{c}: {v} (expected {ref[k].get(c)})" for k, row in expected.items() for c, v in row.items()
                 if k in ref and not same(v, ref[k].get(c))]
        ok &= not diffs
        print("Matches expected.json" if not diffs else "Differs from expected.json:\n  " + "\n  ".join(diffs))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
