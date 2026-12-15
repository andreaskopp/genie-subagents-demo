"""Planted storylines. Generation, validation and the README all read these values."""

from datetime import date

# 1. Tacoma DC warehouse management system (WMS) cutover hits Pacific Northwest stores in Q3 2026.
TAC_CUTOVER_START = date(2026, 7, 6)
TAC_CUTOVER_END = date(2026, 8, 23)
TAC_RECOVERY_END = date(2026, 9, 13)
PNW_STORE_ORDER_FACTOR_CUTOVER = 0.70   # store transactions during the cutover
PNW_STORE_ORDER_FACTOR_RECOVERY = 0.88  # three-week recovery tail
PNW_ONLINE_UPLIFT_CUTOVER = 1.50        # part of the lost store demand moves online
PNW_ONLINE_REROUTE_SHARE = 0.70         # online orders shipped from Reno instead of Tacoma
PNW_STORE_STOCKOUT_RATE_CUTOVER = 0.21
TAC_SHIPMENT_ON_TIME_CUTOVER = 0.55

# 2. TrailPeak tent seam-tape defect at Dongguan Apex Outdoor Products.
DEFECT_SUPPLIER_ID = "SUP-05"
DEFECT_PRODUCT_LINE = "TrailPeak"
DEFECT_PO_ORDER_START = date(2026, 2, 9)    # POs ordered in this window carry the bad lots
DEFECT_PO_ORDER_END = date(2026, 6, 14)
DEFECT_SALE_START = date(2026, 4, 1)        # units sold from affected lots
DEFECT_SALE_END = date(2026, 7, 31)
DEFECT_RETURN_RATE = 0.22
DEFECT_QC_REJECT_RATE = 0.09
DEFECT_DETECTED = date(2026, 5, 18)
DEFECT_CORRECTIVE_ACTION_EFFECTIVE = date(2026, 8, 1)
TRAILPEAK_SALES_FACTOR_AFTER = 0.80         # reputation dip after detection

# 3. High associate turnover stores (outside PNW and Mountain West).
HIGH_TURNOVER_STORES = ["ST-030", "ST-034", "ST-058", "ST-013", "ST-043"]
BASE_ANNUAL_TURNOVER = 0.40
HIGH_ANNUAL_TURNOVER = 1.00
BASE_CONVERSION = 0.31
HIGH_TURNOVER_CONVERSION = 0.235

# 4. Expansion whitespace: strong online demand, no store within 100 miles.
WHITESPACE_METROS = {"Raleigh-Durham": 1.95, "Nashville": 1.80, "Kansas City": 1.70}

# 5. Holiday 2026 readiness: Ningbo Polar Textiles shipments to Salt Lake City DC are late.
HOLIDAY_SUPPLIER_ID = "SUP-06"
HOLIDAY_DC_ID = "DC-SLC"
HOLIDAY_SUBCATEGORIES = ["Insulated Jackets", "Ski Gloves & Mitts"]
HOLIDAY_DELAY_START = date(2026, 10, 12)
HOLIDAY_ETA_FIRST = date(2026, 12, 20)
HOLIDAY_ETA_LAST = date(2027, 1, 5)
MW_SEASONAL_HIRE_FACTOR_2026 = 0.58         # Mountain West seasonal hiring vs plan

REGIONS = [
    "Pacific Northwest",
    "California",
    "Mountain West",
    "Southwest",
    "Midwest",
    "Northeast",
    "Southeast",
]
