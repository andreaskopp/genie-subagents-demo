"""Smaller fact tables simulated locally: employees, purchase orders, store replenishment, disruptions."""

import math
from datetime import date, timedelta

import numpy as np
import pandas as pd

from config import END_DATE, SEED, START_DATE
from datagen import dims
from datagen import story

THANKSGIVING = {2024: date(2024, 11, 28), 2025: date(2025, 11, 27), 2026: date(2026, 11, 26)}
CLOSED_DAYS = {THANKSGIVING[2025], THANKSGIVING[2026], date(2025, 12, 25)}

REGION_WAGE = {"Pacific Northwest": 23.0, "California": 24.0, "Mountain West": 21.0, "Southwest": 18.5,
               "Midwest": 19.0, "Northeast": 23.0, "Southeast": 18.0}
ROLE_WAGE = {"Store Manager": 2.05, "Assistant Store Manager": 1.45, "Department Lead": 1.2, "Sales Associate": 1.0,
             "Gear Specialist": 1.1, "Bike Technician": 1.18, "Cashier": 0.95, "Stock Associate": 0.98}
ROLE_HAZARD = {"Store Manager": 0.35, "Assistant Store Manager": 0.6, "Department Lead": 0.7, "Sales Associate": 1.15,
               "Gear Specialist": 0.8, "Bike Technician": 0.8, "Cashier": 1.4, "Stock Associate": 1.25}
VOL_REASONS = ["Voluntary - Pay", "Voluntary - Schedule", "Voluntary - Career Move", "Voluntary - Relocation",
               "Voluntary - Return to School", "Voluntary - Manager Relationship"]
INVOL_REASONS = ["Involuntary - Performance", "Involuntary - Attendance", "Involuntary - Policy Violation"]


def _rng(k):
    return np.random.default_rng(SEED + 100 + k)


def _months_between(a: date, b: date) -> int:
    return max(0, (b.year - a.year) * 12 + b.month - a.month - (b.day < a.day))


def _store_roles(s, rng):
    if s.store_format == "Flagship":
        h = int(rng.integers(55, 62))
    elif s.store_format == "Mountain Town":
        h = int(rng.integers(16, 20))
    else:
        h = int(round(23 + (s.square_feet - 14000) / 1000 * 0.9 + rng.integers(-1, 2)))
    roles = ["Store Manager"]
    roles += ["Assistant Store Manager"] * (1 if h < 30 else 2)
    roles += ["Department Lead"] * (2 if h < 20 else 3 if h < 30 else 6)
    roles += ["Bike Technician"] * ((4 if s.store_format == "Flagship" else 2) if s.has_bike_shop else 0)
    rest = h - len(roles)
    n_gear = int(round(rest * 0.22))
    n_cash = int(round(rest * 0.14))
    n_stock = int(round(rest * 0.12))
    roles += ["Gear Specialist"] * n_gear + ["Cashier"] * n_cash + ["Stock Associate"] * n_stock
    roles += ["Sales Associate"] * (h - len(roles))
    return roles


def build_employees(stores: pd.DataFrame):
    rng = _rng(1)
    rows = []
    eid = 200000
    for s in stores.itertuples():
        high = s.store_id in story.HIGH_TURNOVER_STORES
        target = story.HIGH_ANNUAL_TURNOVER if high else story.BASE_ANNUAL_TURNOVER * rng.uniform(0.9, 1.1)
        roles = _store_roles(s, rng)
        mult = np.array([ROLE_HAZARD[r] for r in roles])
        hazard = target * mult / mult.mean()  # annual hazard per slot
        cert_p = 0.25 if high else 0.62
        for role, h in zip(roles, hazard):
            ftp = 1.0 if role in ("Store Manager", "Assistant Store Manager", "Department Lead") else (0.3 if role == "Cashier" else 0.45)
            # Memoryless: the incumbent on START_DATE has Exp tenure behind and ahead.
            hire = START_DATE - timedelta(days=int(min(rng.exponential(365 / h), 15 * 365)) + 1)
            term = START_DATE + timedelta(days=int(rng.exponential(365 / h)))
            while hire <= END_DATE:
                eid += 1
                ended = term <= END_DATE
                reason = ttype = None
                if ended:
                    if rng.random() < 0.82:
                        p = np.array([0.24, 0.22, 0.2, 0.1, 0.08, 0.16 if high else 0.04])
                        reason, ttype = rng.choice(VOL_REASONS, p=p / p.sum()), "Voluntary"
                    else:
                        reason, ttype = rng.choice(INVOL_REASONS, p=[0.45, 0.4, 0.15]), "Involuntary"
                rows.append(_emp_row(eid, s, role, "Full-time" if rng.random() < ftp else "Part-time", False, hire,
                                     term if ended else None, reason, ttype, cert_p, rng))
                hire = term + timedelta(days=int(rng.integers(7, 36)))
                term = hire + timedelta(days=int(max(20, rng.exponential(365 / h))))
        # Seasonal hiring each autumn; separations in January.
        for year in (2024, 2025, 2026):
            ratio = {"Flagship": 0.25, "Standard": 0.22, "Mountain Town": 0.45 if s.is_snow_town else 0.25}[s.store_format]
            n = len(roles) * ratio * rng.uniform(0.85, 1.15)
            if year == 2026 and s.region == "Mountain West":
                n *= story.MW_SEASONAL_HIRE_FACTOR_2026
            for _ in range(int(round(n))):
                eid += 1
                hire = date(year, 10, 10) + timedelta(days=int(rng.integers(0, 47)))
                if hire > END_DATE:
                    continue
                u = rng.random()
                if u < 0.85:
                    term, reason, ttype = date(year + 1, 1, 3) + timedelta(days=int(rng.integers(0, 23))), "Seasonal End", "Seasonal End"
                    etype = "Seasonal"
                elif u < 0.95:
                    term, reason, ttype, etype = None, None, None, "Part-time"
                else:
                    term = date(year, 12, 1) + timedelta(days=int(rng.integers(0, 20)))
                    reason, ttype, etype = "Voluntary - Schedule", "Voluntary", "Seasonal"
                if term and term > END_DATE:
                    term, reason, ttype = None, None, None
                role = rng.choice(["Sales Associate", "Cashier", "Stock Associate"], p=[0.6, 0.25, 0.15])
                rows.append(_emp_row(eid, s, role, etype, True, hire, term, reason, ttype, 0.0, rng))
    df = pd.DataFrame(rows)
    df = df[(df.termination_date.isna()) | (df.termination_date >= START_DATE)].reset_index(drop=True)
    return df


def _emp_row(eid, s, role, etype, seasonal, hire, term, reason, ttype, cert_p, rng):
    until = term or END_DATE
    tenure_m = _months_between(hire, until)
    cert = False
    cert_date = None
    if role == "Gear Specialist":
        cert = True
        cert_date = hire + timedelta(days=int(rng.integers(30, 120)))
    elif role in ("Sales Associate", "Department Lead") and tenure_m >= 6 and rng.random() < cert_p:
        d = hire + timedelta(days=int(rng.integers(183, 430)))
        if d <= until:
            cert, cert_date = True, d
    if cert_date and cert_date > until:
        cert_date = until
    rate = REGION_WAGE[s.region] * ROLE_WAGE[role] * (1 + 0.02 * min(tenure_m / 12, 10)) * rng.uniform(0.95, 1.05)
    return dict(
        employee_id=f"E{eid}", store_id=s.store_id, store_name=s.store_name, region=s.region, job_role=role,
        employment_type=etype, is_seasonal_hire=seasonal, hire_date=hire, termination_date=term,
        termination_type=ttype, termination_reason=reason,
        employment_status="Terminated" if term else "Active", tenure_months=tenure_m,
        hourly_rate=round(rate, 2), is_certified_gear_specialist=cert, certification_date=cert_date,
    )


def region_weekly_units(stores, metros, weights, products):
    """Expected weekly units per (region, month_start, sku): used for PO quantities and replenishment."""
    idx = dims.store_month_traffic_index(stores)
    st = stores.merge(idx, on="store_id")
    st["weekly_lines"] = st.base_visitors * st.traffic_index * st.base_conversion * 7 * dims.STORE_LINES_PER_ORDER
    store_lines = st.groupby(["region", "month"]).weekly_lines.sum().reset_index()
    rate, prox = dims.online_rate_per_household(metros)
    m = metros.assign(daily=rate * metros.households * metros._affinity * prox)
    online_lines = (m.groupby("region").daily.sum() * 7 * dims.ONLINE_LINES_PER_ORDER).rename("online_lines").reset_index()
    w = weights.copy()
    w["month"] = pd.to_datetime(w.month_start).dt.month
    w = w.merge(store_lines, on=["region", "month"]).merge(online_lines, on="region")
    w["units"] = np.where(w.channel_group == "store", w.weekly_lines, w.online_lines) * w.prob * dims.UNITS_PER_LINE
    return w.groupby(["region", "month_start", "sku"]).units.sum().reset_index()


def build_purchase_orders(suppliers, dcs, products, weekly_units):
    rng = _rng(2)
    wu = weekly_units.set_index(["region", "month_start", "sku"]).units
    dc_region = dict(zip(dcs.dc_id, dcs.region_served))
    sku_by_sup = products.groupby("primary_supplier_id")
    cost = dict(zip(products.sku, products.unit_cost))
    sub = dict(zip(products.sku, products.subcategory))
    cat = dict(zip(products.sku, products.category))
    line = dict(zip(products.sku, products.product_line))
    price = dict(zip(products.sku, products.list_price))
    rows = []
    po_seq = 0
    for sp in suppliers.itertuples():
        skus = sku_by_sup.get_group(sp.supplier_id).sku.tolist() if sp.supplier_id in sku_by_sup.groups else []
        if not skus:
            continue
        cadence = 28 if sp.default_transport_mode == "Ocean" else 14
        for dc in dcs.itertuples():
            region = dc_region[dc.dc_id]
            d = date(2024, 10, 1) + timedelta(days=int(rng.integers(0, cadence)))
            while d <= END_DATE:
                po_seq += 1
                po_number = f"PO-{d:%y%m}-{po_seq:05d}"
                lead = sp.contract_lead_time_days + int(rng.integers(-3, 6))
                promised = d + timedelta(days=lead)
                ln = 0
                for sku in skus:
                    if rng.random() > 0.55:
                        continue
                    ms = date(promised.year, promised.month, 1)
                    key_m = max(min(ms, date(END_DATE.year, END_DATE.month, 1)), date(2025, 1, 1))
                    units = wu.get((region, key_m, sku), 0.0) * (cadence / 7) * rng.uniform(1.7, 2.3) / 0.55
                    pack = 1 if price[sku] > 900 else (4 if price[sku] > 200 else 12)
                    qty = max(pack, int(math.ceil(units / pack)) * pack)
                    ln += 1
                    rows.append(_po_line(rng, sp, dc, po_number, ln, sku, d, promised, qty, cost[sku], sub[sku],
                                         cat[sku], line[sku]))
                d += timedelta(days=cadence)
    df = pd.DataFrame(rows)
    return df


def _po_line(rng, sp, dc, po_number, ln, sku, order_date, promised, qty, unit_cost, subcat, cat, line):
    on_time_p, delay_med = sp.x_on_time_prob, 6.0
    if sp.supplier_id == "SUP-01" and date(2025, 5, 5) <= promised <= date(2025, 7, 20):
        on_time_p, delay_med = 0.45, 12.0
    if sp.supplier_id == "SUP-13" and date(2025, 8, 4) <= promised <= date(2025, 9, 26):
        on_time_p, delay_med = 0.40, 10.0
    if dc.dc_id == "DC-RNO" and sp.default_transport_mode == "Ocean" and date(2025, 3, 1) <= promised <= date(2025, 4, 15):
        on_time_p, delay_med = 0.65, 6.0
    if rng.random() < on_time_p:
        delay = -int(rng.integers(0, 4))
    else:
        delay = 1 + int(rng.lognormal(math.log(delay_med), 0.6))
    if dc.dc_id == "DC-TAC" and story.TAC_CUTOVER_START <= promised <= story.TAC_CUTOVER_END:
        delay = max(delay, 0) + int(rng.integers(4, 13))
    if sp.supplier_id == story.HOLIDAY_SUPPLIER_ID and date(2026, 10, 20) <= promised <= date(2026, 12, 15):
        if dc.dc_id == story.HOLIDAY_DC_ID:
            eta = story.HOLIDAY_ETA_FIRST + timedelta(days=int(rng.integers(0, (story.HOLIDAY_ETA_LAST - story.HOLIDAY_ETA_FIRST).days + 1)))
            delay = max((eta - promised).days, delay)
        else:
            delay = max(delay, int(rng.integers(12, 23)))
    expected = promised + timedelta(days=delay)
    transit = 28 if sp.default_transport_mode == "Ocean" else 4
    cancelled = rng.random() < 0.012
    if cancelled:
        status, actual, expected_out = "Cancelled", None, None
    elif expected <= END_DATE:
        status, actual, expected_out = "Received", expected, expected
    elif expected - timedelta(days=transit) <= END_DATE:
        status, actual, expected_out = "In Transit", None, expected
    else:
        status, actual, expected_out = "Open", None, expected
    rec = rej = 0
    if status == "Received":
        rec = int(round(qty * rng.uniform(0.96, 1.0)))
        rr = sp.x_qc_reject_rate * rng.uniform(0.6, 1.4)
        if (sp.supplier_id == story.DEFECT_SUPPLIER_ID and line == story.DEFECT_PRODUCT_LINE
                and story.DEFECT_PO_ORDER_START <= order_date <= story.DEFECT_PO_ORDER_END):
            rr = story.DEFECT_QC_REJECT_RATE * rng.uniform(0.8, 1.2)
        rej = int(rng.binomial(rec, min(rr, 1.0)))
    days_late = (expected_out - promised).days if expected_out else None
    mode = sp.default_transport_mode
    if mode == "Ocean" and rng.random() < 0.03:
        mode = "Air"
    return dict(
        po_line_id=f"{po_number}-{ln:02d}", po_number=po_number, supplier_id=sp.supplier_id,
        supplier_name=sp.supplier_name, dc_id=dc.dc_id, sku=sku, category=cat, subcategory=subcat,
        order_date=order_date, promised_delivery_date=promised, expected_delivery_date=expected_out,
        actual_delivery_date=actual, po_status=status, transport_mode=mode, quantity_ordered=qty,
        quantity_received=rec, quantity_rejected_qc=rej, unit_cost=unit_cost,
        po_line_value_amount=round(qty * unit_cost, 2),
        days_late=days_late, is_on_time=(days_late <= 0) if status == "Received" else None,
    )


def build_replenishment(stores, dcs):
    rng = _rng(3)
    idx = dims.store_month_traffic_index(stores).set_index(["store_id", "month"]).traffic_index
    dc_on_time = {"DC-TAC": 0.965, "DC-RNO": 0.955, "DC-SLC": 0.95, "DC-DAL": 0.945, "DC-COL": 0.955,
                  "DC-ALN": 0.96, "DC-ATL": 0.95}
    rows = []
    sid = 0
    for s in stores.itertuples():
        d = START_DATE
        while d <= END_DATE:
            if d.weekday() in (0, 3) and d not in CLOSED_DAYS:
                sid += 1
                weekly_units = s.base_visitors * idx[(s.store_id, d.month)] * s.base_conversion * 7 * dims.STORE_LINES_PER_ORDER * dims.UNITS_PER_LINE
                req = int(round(weekly_units / 2 * rng.uniform(0.8, 1.2)))
                fill = rng.uniform(0.97, 1.0)
                p = dc_on_time[s.serving_dc_id]
                if date(d.year, 11, 20) <= d <= date(d.year, 12, 31):
                    p -= 0.06
                if s.serving_dc_id == "DC-TAC" and story.TAC_CUTOVER_START <= d <= story.TAC_CUTOVER_END:
                    p, fill = story.TAC_SHIPMENT_ON_TIME_CUTOVER, rng.uniform(0.6, 0.85)
                elif s.serving_dc_id == "DC-TAC" and story.TAC_CUTOVER_END < d <= story.TAC_RECOVERY_END:
                    p, fill = 0.82, rng.uniform(0.85, 0.97)
                if s.serving_dc_id == "DC-COL" and date(2025, 1, 6) <= d <= date(2025, 1, 9):
                    p = 0.2
                if s.serving_dc_id == "DC-ATL" and date(2025, 9, 29) <= d <= date(2025, 10, 1):
                    p = 0.1
                transit = max(1, math.ceil(s.distance_to_dc_miles / 500))
                planned = d + timedelta(days=transit)
                if rng.random() < p:
                    late = 0
                elif s.serving_dc_id == "DC-TAC" and story.TAC_CUTOVER_START <= d <= story.TAC_CUTOVER_END:
                    late = int(rng.integers(1, 7))
                else:
                    late = int(rng.choice([1, 1, 1, 2, 2, 3, 4]))
                actual = planned + timedelta(days=late)
                delivered = actual <= END_DATE
                shipped = int(round(req * fill))
                carrier = "Ridgeline Private Fleet" if s.distance_to_dc_miles < 250 else rng.choice(
                    ["Summit Freight", "Interstate LTL Partners", "Cascade Carriers"])
                rows.append(dict(
                    shipment_id=f"SH-{sid:06d}", dc_id=s.serving_dc_id, store_id=s.store_id, store_name=s.store_name,
                    region=s.region, ship_date=d, planned_delivery_date=planned,
                    actual_delivery_date=actual if delivered else None,
                    shipment_status="Delivered" if delivered else "In Transit",
                    is_on_time=(late == 0) if delivered else None, days_late=late if delivered else None,
                    units_requested=req, units_shipped=shipped, carrier=carrier,
                    distance_miles=s.distance_to_dc_miles,
                    freight_cost_amount=round(185 + 1.9 * s.distance_to_dc_miles + 0.12 * shipped, 2),
                ))
            d += timedelta(days=1)
    return pd.DataFrame(rows)


def build_disruptions():
    ev = [
        ("SCD-2025-001", "Weather", "Winter storm closes I-70/I-71 corridor", "DC-COL", None, "Midwest", "2025-01-06", "2025-01-09", "Medium", 180000,
         "Winter storm closed interstates around Columbus. Outbound replenishment to Midwest stores paused for two days; most shipments arrived 1-3 days late."),
        ("SCD-2025-002", "Port Congestion", "Los Angeles / Long Beach congestion", "DC-RNO", None, "California", "2025-03-03", "2025-04-15", "Medium", 240000,
         "Berth congestion at the San Pedro Bay ports delayed ocean containers bound for the Reno DC by 3-8 days."),
        ("SCD-2025-003", "Port Congestion", "Cat Lai terminal congestion (Ho Chi Minh City)", None, "SUP-01", None, "2025-05-05", "2025-07-20", "High", 610000,
         "Yard congestion and vessel bunching at Cat Lai delayed Saigon Summit Manufacturing footwear POs by 10-20 days. Hiking boot availability dipped ahead of summer."),
        ("SCD-2025-004", "Labor Shortage", "Heat-related absenteeism at Dallas DC", "DC-DAL", None, "Southwest", "2025-06-16", "2025-08-01", "Low", 90000,
         "Extreme heat raised absenteeism; pick capacity fell about 8%. Overtime covered most of the gap."),
        ("SCD-2025-005", "Supplier Capacity", "Power rationing at Dhaka garment factories", None, "SUP-13", None, "2025-08-04", "2025-09-26", "Medium", 320000,
         "Grid rationing in Dhaka cut production hours at Dhaka Riverbend Garments. Hiking pant and shirt POs arrived 7-15 days late."),
        ("SCD-2025-006", "Weather", "Tropical storm closes Atlanta DC", "DC-ATL", None, "Southeast", "2025-09-29", "2025-10-01", "Medium", 150000,
         "Tropical storm closed the Atlanta DC for 36 hours. Store shipments to the Southeast were rescheduled."),
        ("SCD-2025-007", "Carrier Capacity", "Holiday parcel capacity caps", None, None, None, "2025-11-24", "2025-12-22", "Low", 120000,
         "National parcel carriers capped daily pickups during peak. Online delivery times rose by about one day."),
        ("SCD-2025-008", "System Outage", "Order management slowdown on Cyber Monday", None, None, None, "2025-12-01", "2025-12-01", "Low", 70000,
         "Order management system latency for four hours on Cyber Monday. No orders lost; some confirmation emails were delayed."),
        ("SCD-2026-001", "Weather", "Winter storm at Allentown DC", "DC-ALN", None, "Northeast", "2026-01-25", "2026-01-27", "Medium", 160000,
         "Heavy snow closed the Allentown DC for one shift and delayed Northeast store deliveries."),
        ("SCD-2026-002", "Weather", "Ice storm at Columbus DC", "DC-COL", None, "Midwest", "2026-02-16", "2026-02-18", "Low", 80000,
         "Ice storm slowed yard operations; outbound trailers left up to one day late."),
        ("SCD-2026-003", "Equipment Shortage", "Container shortage in South China", None, "SUP-05", None, "2026-03-02", "2026-03-27", "Low", 60000,
         "Empty container shortage in the Pearl River Delta added about 5 days to some Dongguan sailings."),
        ("SCD-2026-004", "Supplier Quality", "TrailPeak tent seam-tape delamination (QIR-2026-014)", None, "SUP-05", None, "2026-04-06", "2026-07-31", "High", 1450000,
         "Dongguan Apex Outdoor Products switched seam-tape adhesive on the TrailPeak line without change notification. Inbound QC rejects rose to about 9% and customer defect returns spiked. Containment (100% inspection) from 2026-06-02; corrective action effective for shipments received from 2026-08-01."),
        ("SCD-2026-005", "System Cutover", "Tacoma DC WMS migration to NextGen Cloud WMS", "DC-TAC", None, "Pacific Northwest", "2026-07-06", "2026-08-23", "Critical", 4200000,
         "Cutover from the legacy WMS to NextGen Cloud WMS. Slotting errors and label-printing failures cut outbound capacity about 45%. Store replenishment on-time fell to about 55% and PNW store stockouts rose sharply. 70% of PNW online orders were rerouted to the Reno DC. Recovery completed by mid-September."),
        ("SCD-2026-006", "Weather", "Wildfire smoke closure at Reno DC", "DC-RNO", None, "California", "2026-08-10", "2026-08-12", "Low", 50000,
         "Hazardous air quality closed the Reno DC dock for two days during PNW reroute volume."),
        ("SCD-2026-007", "Port Congestion", "Vessel rollovers at Ningbo-Zhoushan", "DC-SLC", "SUP-06", "Mountain West", "2026-10-12", None, "High", 980000,
         "Repeated vessel rollovers at Ningbo delayed Ningbo Polar Textiles insulated jacket and ski glove POs. Shipments to the Salt Lake City DC are now expected between 2026-12-20 and 2027-01-05, after the holiday peak. Other DCs received their orders 2-3 weeks late."),
        ("SCD-2026-008", "Carrier Capacity", "Holiday 2026 parcel capacity caps", None, None, None, "2026-11-23", None, "Low", 110000,
         "Parcel carriers capped pickups for peak season. Online delivery estimates extended by one day."),
    ]
    rows = []
    for (i, t, title, dc, sup, region, s, e, sev, impact, desc) in ev:
        rows.append(dict(disruption_id=i, disruption_type=t, title=title, affected_dc_id=dc, affected_supplier_id=sup,
                         affected_region=region, start_date=date.fromisoformat(s),
                         end_date=date.fromisoformat(e) if e else None, severity=sev,
                         disruption_status="Ongoing" if e is None else "Resolved",
                         estimated_impact_amount=float(impact), description=desc))
    return pd.DataFrame(rows)
