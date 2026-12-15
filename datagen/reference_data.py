"""Curated reference data for Ridgeline Outdoor Co. City coordinates are real; companies and brands are fictional."""

import math

# --------------------------------------------------------------------------------------------
# Distribution centers: one per region.
# --------------------------------------------------------------------------------------------
DCS = [
    # dc_id, dc_name, city, state, region_served, lat, lon, sq_ft, opened, wms_platform, wms_go_live
    ("DC-TAC", "Tacoma Distribution Center", "Fife", "WA", "Pacific Northwest", 47.2390, -122.3570, 620000, "2011-04-01", "NextGen Cloud WMS", "2026-07-06"),
    ("DC-RNO", "Reno Distribution Center", "Sparks", "NV", "California", 39.5349, -119.7527, 710000, "2009-09-15", "Legacy WMS", None),
    ("DC-SLC", "Salt Lake City Distribution Center", "Salt Lake City", "UT", "Mountain West", 40.7700, -112.0100, 540000, "2014-03-01", "Legacy WMS", None),
    ("DC-DAL", "Dallas Distribution Center", "Coppell", "TX", "Southwest", 32.9546, -97.0150, 580000, "2015-06-01", "Legacy WMS", None),
    ("DC-COL", "Columbus Distribution Center", "Groveport", "OH", "Midwest", 39.8784, -82.8838, 650000, "2012-10-01", "Legacy WMS", None),
    ("DC-ALN", "Allentown Distribution Center", "Breinigsville", "PA", "Northeast", 40.5487, -75.6338, 690000, "2010-05-01", "Legacy WMS", None),
    ("DC-ATL", "Atlanta Distribution Center", "McDonough", "GA", "Southeast", 33.4473, -84.1469, 560000, "2016-08-01", "Legacy WMS", None),
]
REGION_DC = {r[4]: r[0] for r in DCS}

# --------------------------------------------------------------------------------------------
# Stores. Format drives size and traffic. All opened before 2024 (every store is comparable).
# --------------------------------------------------------------------------------------------
STORES = [
    # store_name, city, state, region, lat, lon, format
    ("Seattle Flagship", "Seattle", "WA", "Pacific Northwest", 47.6062, -122.3321, "Flagship"),
    ("Bellevue", "Bellevue", "WA", "Pacific Northwest", 47.6101, -122.2015, "Standard"),
    ("Tacoma", "Tacoma", "WA", "Pacific Northwest", 47.2529, -122.4443, "Standard"),
    ("Portland Pearl District", "Portland", "OR", "Pacific Northwest", 45.5152, -122.6784, "Standard"),
    ("Beaverton", "Beaverton", "OR", "Pacific Northwest", 45.4871, -122.8037, "Standard"),
    ("Spokane", "Spokane", "WA", "Pacific Northwest", 47.6588, -117.4260, "Standard"),
    ("Boise", "Boise", "ID", "Pacific Northwest", 43.6150, -116.2023, "Standard"),
    ("Bend", "Bend", "OR", "Pacific Northwest", 44.0582, -121.3153, "Mountain Town"),
    ("Eugene", "Eugene", "OR", "Pacific Northwest", 44.0521, -123.0868, "Standard"),
    ("San Francisco Flagship", "San Francisco", "CA", "California", 37.7749, -122.4194, "Flagship"),
    ("San Jose", "San Jose", "CA", "California", 37.3382, -121.8863, "Standard"),
    ("Berkeley", "Berkeley", "CA", "California", 37.8715, -122.2730, "Standard"),
    ("Sacramento", "Sacramento", "CA", "California", 38.5816, -121.4944, "Standard"),
    ("Santa Monica", "Santa Monica", "CA", "California", 34.0195, -118.4912, "Standard"),
    ("Pasadena", "Pasadena", "CA", "California", 34.1478, -118.1445, "Standard"),
    ("Irvine", "Irvine", "CA", "California", 33.6846, -117.8265, "Standard"),
    ("San Diego", "San Diego", "CA", "California", 32.7157, -117.1611, "Standard"),
    ("South Lake Tahoe", "South Lake Tahoe", "CA", "California", 38.9399, -119.9772, "Mountain Town"),
    ("Denver Flagship", "Denver", "CO", "Mountain West", 39.7392, -104.9903, "Flagship"),
    ("Boulder", "Boulder", "CO", "Mountain West", 40.0150, -105.2705, "Standard"),
    ("Colorado Springs", "Colorado Springs", "CO", "Mountain West", 38.8339, -104.8214, "Standard"),
    ("Fort Collins", "Fort Collins", "CO", "Mountain West", 40.5853, -105.0844, "Standard"),
    ("Salt Lake City", "Salt Lake City", "UT", "Mountain West", 40.7608, -111.8910, "Standard"),
    ("Park City", "Park City", "UT", "Mountain West", 40.6461, -111.4980, "Mountain Town"),
    ("Bozeman", "Bozeman", "MT", "Mountain West", 45.6770, -111.0429, "Mountain Town"),
    ("Missoula", "Missoula", "MT", "Mountain West", 46.8721, -113.9940, "Mountain Town"),
    ("Jackson Hole", "Jackson", "WY", "Mountain West", 43.4799, -110.7624, "Mountain Town"),
    ("Phoenix Scottsdale", "Scottsdale", "AZ", "Southwest", 33.4942, -111.9261, "Standard"),
    ("Tucson", "Tucson", "AZ", "Southwest", 32.2226, -110.9747, "Standard"),
    ("Las Vegas", "Las Vegas", "NV", "Southwest", 36.1699, -115.1398, "Standard"),
    ("Albuquerque", "Albuquerque", "NM", "Southwest", 35.0844, -106.6504, "Standard"),
    ("Austin", "Austin", "TX", "Southwest", 30.2672, -97.7431, "Standard"),
    ("Dallas", "Dallas", "TX", "Southwest", 32.7767, -96.7970, "Standard"),
    ("Houston Galleria", "Houston", "TX", "Southwest", 29.7390, -95.4637, "Standard"),
    ("San Antonio", "San Antonio", "TX", "Southwest", 29.4241, -98.4936, "Standard"),
    ("Chicago Flagship", "Chicago", "IL", "Midwest", 41.8781, -87.6298, "Flagship"),
    ("Naperville", "Naperville", "IL", "Midwest", 41.7508, -88.1535, "Standard"),
    ("Minneapolis", "Minneapolis", "MN", "Midwest", 44.9778, -93.2650, "Standard"),
    ("Madison", "Madison", "WI", "Midwest", 43.0731, -89.4012, "Standard"),
    ("Milwaukee", "Milwaukee", "WI", "Midwest", 43.0389, -87.9065, "Standard"),
    ("Ann Arbor", "Ann Arbor", "MI", "Midwest", 42.2808, -83.7430, "Standard"),
    ("Columbus", "Columbus", "OH", "Midwest", 39.9612, -82.9988, "Standard"),
    ("Indianapolis", "Indianapolis", "IN", "Midwest", 39.7684, -86.1581, "Standard"),
    ("St. Louis", "St. Louis", "MO", "Midwest", 38.6270, -90.1994, "Standard"),
    ("Boston Flagship", "Boston", "MA", "Northeast", 42.3601, -71.0589, "Flagship"),
    ("Natick", "Natick", "MA", "Northeast", 42.2835, -71.3495, "Standard"),
    ("Burlington", "Burlington", "VT", "Northeast", 44.4759, -73.2121, "Standard"),
    ("Portland Old Port", "Portland", "ME", "Northeast", 43.6591, -70.2568, "Standard"),
    ("North Conway", "North Conway", "NH", "Northeast", 44.0537, -71.1284, "Mountain Town"),
    ("Brooklyn", "Brooklyn", "NY", "Northeast", 40.6782, -73.9442, "Standard"),
    ("Stamford", "Stamford", "CT", "Northeast", 41.0534, -73.5387, "Standard"),
    ("Philadelphia", "Philadelphia", "PA", "Northeast", 39.9526, -75.1652, "Standard"),
    ("Pittsburgh", "Pittsburgh", "PA", "Northeast", 40.4406, -79.9959, "Standard"),
    ("Albany", "Albany", "NY", "Northeast", 42.6526, -73.7562, "Standard"),
    ("Atlanta Flagship", "Atlanta", "GA", "Southeast", 33.7490, -84.3880, "Flagship"),
    ("Charlotte", "Charlotte", "NC", "Southeast", 35.2271, -80.8431, "Standard"),
    ("Asheville", "Asheville", "NC", "Southeast", 35.5951, -82.5515, "Mountain Town"),
    ("Orlando", "Orlando", "FL", "Southeast", 28.5383, -81.3792, "Standard"),
    ("Tampa", "Tampa", "FL", "Southeast", 27.9506, -82.4572, "Standard"),
    ("Chattanooga", "Chattanooga", "TN", "Southeast", 35.0456, -85.3097, "Standard"),
    ("Richmond", "Richmond", "VA", "Southeast", 37.5407, -77.4360, "Standard"),
    ("Greenville", "Greenville", "SC", "Southeast", 34.8526, -82.3940, "Standard"),
]

# --------------------------------------------------------------------------------------------
# Suppliers (fictional companies at real manufacturing hubs).
# --------------------------------------------------------------------------------------------
SUPPLIERS = [
    # id, name, country, city, lat, lon, tier, primary_category, lead_days, mode, on_time_prob, qc_reject_rate, rating
    ("SUP-01", "Saigon Summit Manufacturing", "Vietnam", "Ho Chi Minh City", 10.8231, 106.6297, "Strategic", "Footwear", 58, "Ocean", 0.86, 0.012, "B"),
    ("SUP-02", "Mekong Highland Apparel", "Vietnam", "Thu Dau Mot", 10.9804, 106.6519, "Strategic", "Outerwear", 60, "Ocean", 0.92, 0.009, "A"),
    ("SUP-03", "Hanoi Trailcraft Co.", "Vietnam", "Hanoi", 21.0278, 105.8342, "Preferred", "Packs", 62, "Ocean", 0.93, 0.008, "B"),
    ("SUP-04", "Da Nang Coastal Textiles", "Vietnam", "Da Nang", 16.0544, 108.2022, "Approved", "Apparel", 61, "Ocean", 0.90, 0.014, "B"),
    ("SUP-05", "Dongguan Apex Outdoor Products", "China", "Dongguan", 23.0207, 113.7518, "Strategic", "Camping", 55, "Ocean", 0.94, 0.015, "B"),
    ("SUP-06", "Ningbo Polar Textiles", "China", "Ningbo", 29.8683, 121.5440, "Strategic", "Outerwear", 52, "Ocean", 0.93, 0.010, "B"),
    ("SUP-07", "Xiamen Stride Footwear", "China", "Xiamen", 24.4798, 118.0894, "Preferred", "Footwear", 54, "Ocean", 0.91, 0.011, "C"),
    ("SUP-08", "Shenzhen Lumen Electronics", "China", "Shenzhen", 22.5431, 114.0579, "Preferred", "Electronics", 50, "Ocean", 0.95, 0.006, "B"),
    ("SUP-09", "Zhejiang Crestline Housewares", "China", "Yongkang", 28.8889, 120.0333, "Approved", "Camping", 53, "Ocean", 0.92, 0.010, "C"),
    ("SUP-10", "Qingdao Snowline Sports", "China", "Qingdao", 36.0671, 120.3826, "Preferred", "Snow Sports", 56, "Ocean", 0.92, 0.009, "B"),
    ("SUP-11", "Taichung Velo Works", "Taiwan", "Taichung", 24.1477, 120.6736, "Strategic", "Cycling", 48, "Ocean", 0.95, 0.004, "A"),
    ("SUP-12", "Tainan Precision Components", "Taiwan", "Tainan", 22.9997, 120.2270, "Preferred", "Cycling", 47, "Ocean", 0.96, 0.005, "A"),
    ("SUP-13", "Dhaka Riverbend Garments", "Bangladesh", "Dhaka", 23.8103, 90.4125, "Preferred", "Apparel", 68, "Ocean", 0.79, 0.018, "C"),
    ("SUP-14", "Chattogram Knitwear Ltd.", "Bangladesh", "Chattogram", 22.3569, 91.7832, "Approved", "Outerwear", 66, "Ocean", 0.84, 0.016, "C"),
    ("SUP-15", "Bandung Highlands Apparel", "Indonesia", "Bandung", -6.9175, 107.6191, "Approved", "Apparel", 63, "Ocean", 0.90, 0.012, "B"),
    ("SUP-16", "Surabaya Footwear Industries", "Indonesia", "Surabaya", -7.2575, 112.7521, "Approved", "Footwear", 64, "Ocean", 0.89, 0.013, "B"),
    ("SUP-17", "Tiruppur Organic Cotton Mills", "India", "Tiruppur", 11.1085, 77.3411, "Approved", "Apparel", 65, "Ocean", 0.88, 0.012, "A"),
    ("SUP-18", "Colombo Performance Textiles", "Sri Lanka", "Colombo", 6.9271, 79.8612, "Preferred", "Apparel", 62, "Ocean", 0.93, 0.007, "A"),
    ("SUP-19", "Montebelluna Calzature Alpine", "Italy", "Montebelluna", 45.7756, 12.0431, "Strategic", "Footwear", 38, "Ocean", 0.96, 0.004, "A"),
    ("SUP-20", "Dolomiti Climbing Gear S.r.l.", "Italy", "Lecco", 45.8566, 9.3977, "Preferred", "Climbing", 36, "Ocean", 0.97, 0.003, "A"),
    ("SUP-21", "Porto Trail Footwear", "Portugal", "Felgueiras", 41.3640, -8.1977, "Preferred", "Footwear", 34, "Ocean", 0.95, 0.006, "A"),
    ("SUP-22", "Allgaeu Bergsport GmbH", "Germany", "Kempten", 47.7286, 10.3158, "Preferred", "Packs", 35, "Ocean", 0.97, 0.004, "A"),
    ("SUP-23", "Niigata Metalworks", "Japan", "Tsubame", 37.6487, 138.9372, "Approved", "Camping", 40, "Ocean", 0.97, 0.003, "A"),
    ("SUP-24", "Busan Marine Gear", "South Korea", "Busan", 35.1796, 129.0756, "Approved", "Water Sports", 42, "Ocean", 0.95, 0.006, "B"),
    ("SUP-25", "Monterrey Outdoor Fabrication", "Mexico", "Monterrey", 25.6866, -100.3161, "Preferred", "Water Sports", 14, "Truck", 0.90, 0.010, "B"),
    ("SUP-26", "Vancouver Island Paddle Co.", "Canada", "Nanaimo", 49.1659, -123.9401, "Approved", "Water Sports", 12, "Truck", 0.94, 0.005, "A"),
    ("SUP-27", "Quebec Nordic Outfitting", "Canada", "Quebec City", 46.8139, -71.2080, "Approved", "Snow Sports", 12, "Truck", 0.93, 0.006, "A"),
    ("SUP-28", "Cascade Down & Feather", "United States", "Portland", 45.5152, -122.6784, "Preferred", "Camping", 10, "Truck", 0.96, 0.004, "A"),
    ("SUP-29", "Wasatch Ski Works", "United States", "Salt Lake City", 40.7608, -111.8910, "Preferred", "Snow Sports", 9, "Truck", 0.95, 0.005, "A"),
    ("SUP-30", "Front Range Nutrition", "United States", "Boulder", 40.0150, -105.2705, "Approved", "Accessories & Nutrition", 7, "Truck", 0.97, 0.003, "A"),
    ("SUP-31", "Blue Ridge Hammock Co.", "United States", "Asheville", 35.5951, -82.5515, "Approved", "Camping", 8, "Truck", 0.96, 0.004, "A"),
    ("SUP-32", "Green Mountain Wool Works", "United States", "Burlington", 44.4759, -73.2121, "Approved", "Apparel", 9, "Truck", 0.96, 0.004, "A"),
]

# --------------------------------------------------------------------------------------------
# US metro markets (customer home markets). Population in thousands (approximate).
# --------------------------------------------------------------------------------------------
METROS = [
    ("New York", "NY", 40.7128, -74.0060, 19500), ("Los Angeles", "CA", 34.0522, -118.2437, 12800),
    ("Chicago", "IL", 41.8781, -87.6298, 9400), ("Dallas-Fort Worth", "TX", 32.7767, -96.7970, 8100),
    ("Houston", "TX", 29.7604, -95.3698, 7500), ("Washington", "DC", 38.9072, -77.0369, 6300),
    ("Philadelphia", "PA", 39.9526, -75.1652, 6200), ("Miami", "FL", 25.7617, -80.1918, 6100),
    ("Atlanta", "GA", 33.7490, -84.3880, 6300), ("Boston", "MA", 42.3601, -71.0589, 4900),
    ("Phoenix", "AZ", 33.4484, -112.0740, 5000), ("San Francisco-Oakland", "CA", 37.7749, -122.4194, 4600),
    ("Riverside-San Bernardino", "CA", 34.0633, -117.6509, 4700), ("Detroit", "MI", 42.3314, -83.0458, 4300),
    ("Seattle", "WA", 47.6062, -122.3321, 4100), ("Minneapolis-St. Paul", "MN", 44.9778, -93.2650, 3700),
    ("San Diego", "CA", 32.7157, -117.1611, 3300), ("Tampa", "FL", 27.9506, -82.4572, 3300),
    ("Denver", "CO", 39.7392, -104.9903, 3000), ("Baltimore", "MD", 39.2904, -76.6122, 2800),
    ("St. Louis", "MO", 38.6270, -90.1994, 2800), ("Orlando", "FL", 28.5383, -81.3792, 2800),
    ("Charlotte", "NC", 35.2271, -80.8431, 2800), ("San Antonio", "TX", 29.4241, -98.4936, 2700),
    ("Portland", "OR", 45.5152, -122.6784, 2500), ("Sacramento", "CA", 38.5816, -121.4944, 2400),
    ("Pittsburgh", "PA", 40.4406, -79.9959, 2400), ("Austin", "TX", 30.2672, -97.7431, 2500),
    ("Las Vegas", "NV", 36.1699, -115.1398, 2300), ("Cincinnati", "OH", 39.1031, -84.5120, 2300),
    ("Kansas City", "MO", 39.0997, -94.5786, 2200), ("Columbus", "OH", 39.9612, -82.9988, 2200),
    ("Indianapolis", "IN", 39.7684, -86.1581, 2100), ("Cleveland", "OH", 41.4993, -81.6944, 2100),
    ("San Jose", "CA", 37.3382, -121.8863, 2000), ("Nashville", "TN", 36.1627, -86.7816, 2100),
    ("Virginia Beach", "VA", 36.8529, -75.9780, 1800), ("Providence", "RI", 41.8240, -71.4128, 1700),
    ("Jacksonville", "FL", 30.3322, -81.6557, 1700), ("Milwaukee", "WI", 43.0389, -87.9065, 1600),
    ("Raleigh-Durham", "NC", 35.7796, -78.6382, 2100), ("Oklahoma City", "OK", 35.4676, -97.5164, 1450),
    ("Memphis", "TN", 35.1495, -90.0490, 1340), ("Richmond", "VA", 37.5407, -77.4360, 1340),
    ("Louisville", "KY", 38.2527, -85.7585, 1290), ("Salt Lake City", "UT", 40.7608, -111.8910, 1270),
    ("New Orleans", "LA", 29.9511, -90.0715, 1270), ("Birmingham", "AL", 33.5186, -86.8104, 1120),
    ("Buffalo", "NY", 42.8864, -78.8784, 1160), ("Hartford", "CT", 41.7658, -72.6734, 1210),
    ("Rochester", "NY", 43.1566, -77.6088, 1080), ("Grand Rapids", "MI", 42.9634, -85.6681, 1100),
    ("Tucson", "AZ", 32.2226, -110.9747, 1060), ("Tulsa", "OK", 36.1540, -95.9928, 1020),
    ("Fresno", "CA", 36.7378, -119.7871, 1020), ("Omaha", "NE", 41.2565, -95.9345, 980),
    ("Bridgeport-Stamford", "CT", 41.0534, -73.5387, 950), ("Greenville", "SC", 34.8526, -82.3940, 950),
    ("Albuquerque", "NM", 35.0844, -106.6504, 920), ("Bakersfield", "CA", 35.3733, -119.0187, 910),
    ("Albany", "NY", 42.6526, -73.7562, 900), ("Knoxville", "TN", 35.9606, -83.9207, 900),
    ("El Paso", "TX", 31.7619, -106.4850, 870), ("Baton Rouge", "LA", 30.4515, -91.1871, 870),
    ("Allentown", "PA", 40.6023, -75.4714, 860), ("Columbia", "SC", 34.0007, -81.0348, 840),
    ("Charleston", "SC", 32.7765, -79.9311, 820), ("Boise", "ID", 43.6150, -116.2023, 790),
    ("Colorado Springs", "CO", 38.8339, -104.8214, 760), ("Little Rock", "AR", 34.7465, -92.2896, 750),
    ("Des Moines", "IA", 41.5868, -93.6250, 720), ("Spokane", "WA", 47.6588, -117.4260, 600),
    ("Madison", "WI", 43.0731, -89.4012, 680), ("Chattanooga", "TN", 35.0456, -85.3097, 570),
    ("Ann Arbor", "MI", 42.2808, -83.7430, 370), ("Fort Collins", "CO", 40.5853, -105.0844, 370),
    ("Eugene", "OR", 44.0521, -123.0868, 380), ("Reno", "NV", 39.5296, -119.8138, 500),
    ("Asheville", "NC", 35.5951, -82.5515, 470), ("Boulder", "CO", 40.0150, -105.2705, 330),
    ("Bend", "OR", 44.0582, -121.3153, 200), ("Bozeman", "MT", 45.6770, -111.0429, 120),
    ("Missoula", "MT", 46.8721, -113.9940, 120), ("Burlington", "VT", 44.4759, -73.2121, 230),
    ("Portland", "ME", 43.6591, -70.2568, 560), ("Provo-Orem", "UT", 40.2338, -111.6585, 700),
    ("Ogden", "UT", 41.2230, -111.9738, 700), ("Santa Barbara", "CA", 34.4208, -119.6982, 450),
    ("Santa Rosa", "CA", 38.4404, -122.7141, 490), ("Jackson", "WY", 43.4799, -110.7624, 35),
    ("Park City", "UT", 40.6461, -111.4980, 45), ("South Lake Tahoe", "CA", 38.9399, -119.9772, 55),
    ("North Conway", "NH", 44.0537, -71.1284, 50), ("Flagstaff", "AZ", 35.1983, -111.6513, 145),
    ("Santa Fe", "NM", 35.6870, -105.9378, 155), ("Duluth", "MN", 46.7867, -92.1005, 290),
    ("Billings", "MT", 45.7833, -108.5007, 185), ("Rapid City", "SD", 44.0805, -103.2310, 150),
    ("Sioux Falls", "SD", 43.5446, -96.7311, 290), ("Fargo", "ND", 46.8772, -96.7898, 260),
    ("Wichita", "KS", 37.6872, -97.3301, 650), ("Lexington", "KY", 38.0406, -84.5037, 520),
    ("Savannah", "GA", 32.0809, -81.0912, 420), ("Roanoke", "VA", 37.2710, -79.9414, 315),
    ("Harrisburg", "PA", 40.2732, -76.8867, 600), ("Syracuse", "NY", 43.0481, -76.1474, 650),
    ("Worcester", "MA", 42.2626, -71.8023, 980), ("Springfield", "MO", 37.2090, -93.2923, 480),
    ("Lansing", "MI", 42.7325, -84.5555, 540), ("Toledo", "OH", 41.6528, -83.5379, 640),
    ("Dayton", "OH", 39.7589, -84.1916, 815), ("Huntsville", "AL", 34.7304, -86.5861, 510),
    ("Pensacola", "FL", 30.4213, -87.2169, 510), ("Sarasota", "FL", 27.3364, -82.5307, 850),
    ("Fort Myers", "FL", 26.6406, -81.8723, 790), ("Greensboro", "NC", 36.0726, -79.7920, 780),
    ("Wilmington", "NC", 34.2257, -77.9447, 300), ("Corpus Christi", "TX", 27.8006, -97.3964, 420),
    ("Lubbock", "TX", 33.5779, -101.8552, 330), ("Medford", "OR", 42.3265, -122.8756, 225),
    ("Salem", "OR", 44.9429, -123.0351, 440), ("Olympia", "WA", 47.0379, -122.9007, 300),
    ("Bellingham", "WA", 48.7519, -122.4787, 230), ("Tri-Cities", "WA", 46.2804, -119.2752, 310),
    ("Coeur d'Alene", "ID", 47.6777, -116.7805, 180), ("Grand Junction", "CO", 39.0639, -108.5506, 160),
    ("St. George", "UT", 37.0965, -113.5684, 200), ("Redding", "CA", 40.5865, -122.3917, 180),
    ("San Luis Obispo", "CA", 35.2828, -120.6596, 280), ("Monterey-Salinas", "CA", 36.6777, -121.6555, 430),
    ("Stockton", "CA", 37.9577, -121.2908, 790), ("Oxnard-Ventura", "CA", 34.1975, -119.1771, 840),
]

STATE_REGION = {
    **dict.fromkeys(["WA", "OR", "ID"], "Pacific Northwest"),
    "CA": "California",
    **dict.fromkeys(["CO", "UT", "MT", "WY"], "Mountain West"),
    **dict.fromkeys(["AZ", "NM", "TX", "OK", "NV"], "Southwest"),
    **dict.fromkeys(["IL", "WI", "MN", "MI", "OH", "IN", "MO", "IA", "KS", "NE", "SD", "ND"], "Midwest"),
    **dict.fromkeys(["MA", "VT", "NH", "ME", "NY", "CT", "RI", "PA", "NJ", "DE", "MD", "DC"], "Northeast"),
    **dict.fromkeys(["GA", "NC", "SC", "TN", "FL", "VA", "AL", "KY", "LA", "AR", "MS", "WV"], "Southeast"),
}
METRO_REGION_OVERRIDE = {("Reno", "NV"): "California"}

# Online outdoor affinity by metro (default 1.0, random spread applied in generation).
METRO_AFFINITY = {
    "Raleigh-Durham": 1.95, "Nashville": 1.80, "Kansas City": 1.70,
    "Miami": 0.45, "New Orleans": 0.55, "Memphis": 0.55, "El Paso": 0.55,
    "Detroit": 0.75, "Cleveland": 0.75, "Cincinnati": 0.8, "Buffalo": 0.75, "Jacksonville": 0.7,
    "Oklahoma City": 0.7, "Tulsa": 0.7, "Louisville": 0.8, "Birmingham": 0.7, "Omaha": 0.85,
    "Denver": 1.5, "Seattle": 1.45, "Portland": 1.4, "Boulder": 1.7, "Salt Lake City": 1.35,
    "Bozeman": 1.6, "Bend": 1.6, "Asheville": 1.45, "Burlington": 1.4, "Boise": 1.3,
}

# --------------------------------------------------------------------------------------------
# Product catalog. Style-level models; apparel/footwear/packs expand to colorways.
# Each model is "ProductLine|Model detail". Seasonality and regional affinity profiles below.
# --------------------------------------------------------------------------------------------
CATEGORY_SHARE = {
    "Footwear": 0.16, "Outerwear": 0.13, "Apparel": 0.22, "Camping": 0.12, "Packs": 0.06,
    "Climbing": 0.05, "Cycling": 0.05, "Water Sports": 0.03, "Snow Sports": 0.06,
    "Electronics": 0.04, "Accessories & Nutrition": 0.08,
}

SEASONALITY = {  # month 1..12 mix weights
    "summer":   [0.40, 0.45, 0.70, 1.00, 1.40, 1.70, 1.75, 1.50, 1.00, 0.60, 0.45, 0.55],
    "winter":   [1.50, 1.10, 0.70, 0.35, 0.15, 0.10, 0.10, 0.15, 0.45, 1.00, 1.90, 2.40],
    "shoulder": [0.90, 0.80, 1.00, 1.00, 0.80, 0.60, 0.60, 0.80, 1.20, 1.40, 1.30, 1.40],
    "outdoor":  [0.70, 0.70, 0.90, 1.10, 1.30, 1.35, 1.30, 1.15, 1.00, 0.90, 0.85, 1.00],
    "gift":     [0.85, 0.80, 0.90, 0.95, 1.00, 1.00, 1.00, 1.00, 0.95, 0.95, 1.15, 1.60],
    "cycling":  [0.50, 0.60, 0.90, 1.20, 1.40, 1.40, 1.35, 1.25, 1.05, 0.80, 0.70, 0.90],
}

AFFINITY = {  # region multipliers in story.REGIONS order: PNW, CA, MW, SW, Midwest, NE, SE
    "snow":    [1.30, 1.00, 2.40, 0.35, 0.80, 1.60, 0.20],
    "water":   [1.00, 1.30, 0.80, 1.10, 1.00, 1.00, 1.60],
    "rain":    [2.20, 0.80, 0.70, 0.40, 0.90, 1.30, 1.00],
    "cold":    [1.10, 0.70, 1.50, 0.50, 1.50, 1.50, 0.60],
    "cycling": [1.20, 1.50, 1.30, 1.00, 0.90, 0.80, 0.80],
    "climb":   [1.30, 1.40, 1.60, 1.10, 0.70, 0.90, 0.90],
    "warm":    [0.70, 1.30, 0.80, 1.50, 0.80, 0.80, 1.50],
    "none":    [1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00],
}

COLORS = {
    "apparel": ["Slate Blue", "Forest Green", "Black", "Ember Orange", "Heather Grey", "Sandstone"],
    "footwear": ["Brown/Tan", "Black/Grey", "Olive", "Blue/Orange"],
    "packs": ["Black", "Alpine Green", "Glacier Blue", "Rust"],
}

# subcategory, code, category, models, gendered, colorway_group, price_lo, price_hi, season_label,
# seasonality, affinity, suppliers, brands, base_return_rate
CATALOG = [
    ("Hiking Boots", "HB", "Footwear", ["Ascent|Mid GTX", "Switchback|WP Mid", "Ridgewalker|Mid", "Talus|Low WP", "Summit Trek|Mid", "Basin|Hiker", "Crestline|Mid", "Cedar Ridge|WP"], True, "footwear", 140, 260, "All-Season", "outdoor", "none", ["SUP-01", "SUP-07", "SUP-19"], ["Ridgeline", "Trailhound", "Granite Peak"], 0.12),
    ("Trail Running Shoes", "TR", "Footwear", ["Velocity|Trail", "Scree|Runner", "Ultra Rush|", "Ridgeback|2", "Tempo|Trail", "Flowline|"], True, "footwear", 110, 170, "All-Season", "outdoor", "none", ["SUP-21", "SUP-07"], ["Trailhound", "Switchback Supply"], 0.13),
    ("Sandals", "SD", "Footwear", ["Riverbed|", "Canyon|Strap", "Driftwood|Slide", "Mesa|"], True, None, 45, 110, "Spring/Summer", "summer", "warm", ["SUP-16"], ["Trailhound", "Ridgeline"], 0.10),
    ("Winter Boots", "WB", "Footwear", ["Polar|Pac", "Snowline|Mid", "Tundra|Lace", "Icefall|WP"], True, "footwear", 120, 220, "Fall/Winter", "winter", "cold", ["SUP-07", "SUP-27"], ["Granite Peak", "Tundra Labs"], 0.11),
    ("Mountaineering Boots", "MB", "Footwear", ["Glacier|Pro GTX", "Alpine|Edge", "Couloir|"], False, None, 300, 550, "All-Season", "outdoor", "climb", ["SUP-19"], ["Granite Peak"], 0.08),
    ("Rain Jackets", "RJ", "Outerwear", ["Storm Shell|", "Cloudburst|", "Drizzle|Packable", "Tempest|3L", "Squall|", "Monsoon|2.5L"], True, "apparel", 120, 320, "All-Season", "shoulder", "rain", ["SUP-02", "SUP-15"], ["Ridgeline", "Alpenglow", "Cairnline"], 0.10),
    ("Insulated Jackets", "IJ", "Outerwear", ["Summit Down|Jacket", "Polar Loft|Hoody", "Ember|Parka", "Glacier|Puffy", "Firn|Down Parka", "Thermal Ridge|Vest"], True, "apparel", 160, 420, "Fall/Winter", "winter", "cold", ["SUP-06"], ["Ridgeline", "Alpenglow", "Tundra Labs"], 0.10),
    ("Softshell Jackets", "SJ", "Outerwear", ["Traverse|", "Windward|", "Scramble|"], True, "apparel", 110, 220, "All-Season", "shoulder", "none", ["SUP-02"], ["Cairnline", "Ridgeline"], 0.09),
    ("Fleece", "FL", "Outerwear", ["Basecamp|Fleece", "Hearth|Quarter Zip", "Cirrus|Grid", "Pinecone|Pullover"], True, "apparel", 60, 140, "Fall/Winter", "shoulder", "cold", ["SUP-14"], ["Ridgeline", "Alpenglow"], 0.09),
    ("Base Layers", "BL", "Apparel", ["Merino 150|Crew", "Merino 250|Quarter Zip", "Synthetic|Crew", "Merino|Bottoms"], True, "apparel", 40, 110, "Fall/Winter", "shoulder", "cold", ["SUP-18", "SUP-32"], ["Ridgeline", "Tundra Labs"], 0.09),
    ("Hiking Pants", "HP", "Apparel", ["Trailhead|Pant", "Convertible|Pant", "Canyon|Pant", "Scrambler|Short"], True, "apparel", 45, 120, "All-Season", "outdoor", "none", ["SUP-13", "SUP-15"], ["Ridgeline", "Cairnline"], 0.11),
    ("Shirts & Tees", "ST", "Apparel", ["Logo|Tee", "Sun|Hoody", "Trail|Button-Down", "Organic|Tee", "Long Sleeve|Tech Tee"], True, "apparel", 28, 75, "Spring/Summer", "outdoor", "warm", ["SUP-17", "SUP-13", "SUP-04"], ["Ridgeline", "Switchback Supply"], 0.08),
    ("Socks", "SK", "Apparel", ["Hiker|Crew Sock", "Trail Runner|Low Sock", "Ski|OTC Sock", "Merino|Everyday Sock", "Lightweight|Liner Sock", "Expedition|Sock"], False, None, 16, 28, "All-Season", "gift", "none", ["SUP-32"], ["Ridgeline", "Tundra Labs"], 0.03),
    ("Hats & Gloves", "HG", "Apparel", ["Trucker|Hat", "Sun|Hat", "Alpine|Beanie", "Liner|Gloves", "Fleece|Gloves"], False, None, 20, 60, "All-Season", "gift", "none", ["SUP-13", "SUP-04"], ["Ridgeline", "Switchback Supply"], 0.04),
    ("Tents", "TN", "Camping", ["TrailPeak|1P Ultralight", "TrailPeak|2P Ultralight", "TrailPeak|2P", "TrailPeak|3P", "Basecamp|4P Family", "Basecamp|6P Family", "Meadow|2P", "Meadow|3P", "Summit|4-Season 2P", "Ridge|Shelter Tarp"], False, None, 180, 650, "Spring/Summer", "summer", "none", ["SUP-05"], ["Ridgeline", "Alpenglow"], 0.06),
    ("Sleeping Bags", "SB", "Camping", ["Cascade|20F Down", "Cascade|0F Down", "Ember|30F Synthetic", "Summer|45F", "Kids|Camp Bag", "Alpine|-15F Expedition"], False, None, 70, 450, "All-Season", "summer", "none", ["SUP-28", "SUP-05"], ["Ridgeline", "Alpenglow"], 0.05),
    ("Sleeping Pads", "SP", "Camping", ["Featherlite|Air Pad", "Self-Inflating|Mat", "Foam|Z Pad", "Camp|Double Pad"], False, None, 40, 220, "Spring/Summer", "summer", "none", ["SUP-05"], ["Ridgeline", "Alpenglow"], 0.06),
    ("Stoves & Cookware", "SC", "Camping", ["Pocket|Stove", "Basecamp|2-Burner Stove", "Titanium|Pot Set", "Nesting|Cook Set", "French Press|Mug", "Camp|Kettle"], False, None, 30, 180, "All-Season", "summer", "none", ["SUP-09", "SUP-23"], ["Ridgeline", "Cairnline"], 0.04),
    ("Hammocks", "HM", "Camping", ["Blue Ridge|Single", "Blue Ridge|Double", "Bug Net|Hammock"], False, None, 50, 120, "Spring/Summer", "summer", "warm", ["SUP-31"], ["Switchback Supply"], 0.05),
    ("Camp Furniture", "CF", "Camping", ["Campfire|Chair", "Low|Beach Chair", "Roll|Table", "Camp|Cot"], False, None, 40, 180, "Spring/Summer", "summer", "none", ["SUP-09"], ["Ridgeline", "Switchback Supply"], 0.05),
    ("Daypacks", "DP", "Packs", ["Trailhead|18L", "Summit|24L", "Commuter|28L", "Hydration|12L", "Kids|Daypack", "Sling|6L"], False, "packs", 50, 170, "All-Season", "outdoor", "none", ["SUP-03", "SUP-22"], ["Ridgeline", "Cairnline"], 0.06),
    ("Backpacking Packs", "BP", "Packs", ["Long Trail|55L", "Ridgeline|65L", "Ultralight|45L", "Expedition|80L"], True, None, 180, 360, "All-Season", "summer", "none", ["SUP-03", "SUP-22"], ["Ridgeline", "Cairnline"], 0.07),
    ("Travel & Duffels", "TD", "Packs", ["Basecamp|Duffel 40L", "Basecamp|Duffel 70L", "Roller|Duffel 90L", "Carry-On|Travel Pack"], False, None, 90, 230, "All-Season", "gift", "none", ["SUP-03"], ["Ridgeline"], 0.05),
    ("Harnesses", "HR", "Climbing", ["Crag|Harness", "Alpine|Harness"], True, None, 60, 130, "All-Season", "outdoor", "climb", ["SUP-20"], ["Basalt"], 0.04),
    ("Ropes", "RP", "Climbing", ["Dynamic|9.5mm 60m", "Dynamic|9.8mm 70m", "Gym|10.2mm 40m"], False, None, 140, 320, "All-Season", "outdoor", "climb", ["SUP-20"], ["Basalt"], 0.02),
    ("Climbing Shoes", "CS", "Climbing", ["Edge|", "Smear|", "Crimp|"], True, None, 100, 190, "All-Season", "outdoor", "climb", ["SUP-19"], ["Basalt"], 0.09),
    ("Climbing Helmets", "CH", "Climbing", ["Crag|Helmet", "Alpine|Helmet"], False, None, 60, 120, "All-Season", "outdoor", "climb", ["SUP-22"], ["Basalt"], 0.03),
    ("Climbing Hardware", "HW", "Climbing", ["Locking|Carabiner", "Quickdraw|Set", "Belay|Device", "Chalk|Bag"], False, None, 15, 110, "All-Season", "outdoor", "climb", ["SUP-20", "SUP-22"], ["Basalt"], 0.02),
    ("Mountain Bikes", "MT", "Cycling", ["Ridgeback|Trail 29", "Switchback|Enduro", "Flow|Hardtail", "Ridgeback|Trail 27.5"], False, None, 1400, 4200, "All-Season", "cycling", "cycling", ["SUP-11"], ["Kestrel Cycles"], 0.03),
    ("Gravel Bikes", "GB", "Cycling", ["Gravelline|AL", "Gravelline|Carbon", "Backroad|Adventure"], False, None, 1500, 3800, "All-Season", "cycling", "cycling", ["SUP-11"], ["Kestrel Cycles"], 0.03),
    ("E-Bikes", "EB", "Cycling", ["Volt|Commuter", "Volt|Trail", "Volt|Cargo"], False, None, 2800, 5500, "All-Season", "cycling", "cycling", ["SUP-11"], ["Kestrel Cycles"], 0.04),
    ("Bike Helmets", "BH", "Cycling", ["Trail|MIPS Helmet", "Road|Helmet", "Kids|Helmet"], False, None, 50, 220, "All-Season", "cycling", "cycling", ["SUP-12"], ["Kestrel Cycles"], 0.04),
    ("Bike Accessories", "BA", "Cycling", ["Floor|Pump", "Bike|Lights Set", "Saddle|Bag", "Multi|Tool", "U-Lock|"], False, None, 20, 120, "All-Season", "cycling", "cycling", ["SUP-12"], ["Kestrel Cycles"], 0.03),
    ("Kayaks", "KY", "Water Sports", ["Recreational|10ft", "Touring|14ft", "Sit-on-Top|12ft", "Inflatable|Tandem"], False, None, 600, 1600, "Spring/Summer", "summer", "water", ["SUP-25"], ["Driftwood Paddle"], 0.04),
    ("Paddleboards", "PB", "Water Sports", ["Inflatable|10'6 SUP", "Touring|12'6 SUP", "Yoga|10' SUP"], False, None, 550, 1200, "Spring/Summer", "summer", "water", ["SUP-26"], ["Driftwood Paddle"], 0.05),
    ("PFDs", "PF", "Water Sports", ["Touring|PFD", "Kids|PFD", "Inflatable|Belt PFD"], False, None, 70, 160, "Spring/Summer", "summer", "water", ["SUP-24"], ["Driftwood Paddle"], 0.04),
    ("Paddles", "PD", "Water Sports", ["Carbon|Kayak Paddle", "Aluminum|Kayak Paddle", "Adjustable|SUP Paddle"], False, None, 90, 260, "Spring/Summer", "summer", "water", ["SUP-24"], ["Driftwood Paddle"], 0.03),
    ("Skis", "SI", "Snow Sports", ["All-Mountain|88", "Powder|106", "Carver|78", "Touring|95", "Freeride|112", "Junior|Ski"], False, None, 450, 850, "Fall/Winter", "winter", "snow", ["SUP-29"], ["Summit Edge"], 0.04),
    ("Snowboards", "SN", "Snow Sports", ["Freestyle|Board", "All-Mountain|Board", "Split|Board"], False, None, 400, 750, "Fall/Winter", "winter", "snow", ["SUP-10"], ["Summit Edge"], 0.04),
    ("Ski Boots", "SO", "Snow Sports", ["Pro|110", "Comfort|90"], True, None, 350, 750, "Fall/Winter", "winter", "snow", ["SUP-19"], ["Summit Edge"], 0.08),
    ("Goggles", "GG", "Snow Sports", ["Spherical|Goggle", "Cylindrical|Goggle", "Kids|Goggle"], False, None, 60, 240, "Fall/Winter", "winter", "snow", ["SUP-10"], ["Summit Edge"], 0.04),
    ("Ski Gloves & Mitts", "GM", "Snow Sports", ["Insulated|Glove", "Leather|Mitt", "Heated|Glove"], True, None, 40, 220, "Fall/Winter", "winter", "cold", ["SUP-06"], ["Summit Edge", "Tundra Labs"], 0.05),
    ("Ski Helmets", "SH", "Snow Sports", ["MIPS|Ski Helmet", "Kids|Ski Helmet"], False, None, 90, 220, "Fall/Winter", "winter", "snow", ["SUP-10"], ["Summit Edge"], 0.04),
    ("Headlamps", "HL", "Electronics", ["400|Lumen Headlamp", "800|Lumen Rechargeable", "Kids|Headlamp"], False, None, 25, 90, "All-Season", "gift", "none", ["SUP-08"], ["Lumen Trail"], 0.05),
    ("GPS & Navigation", "GP", "Electronics", ["Handheld|GPS", "Satellite|Messenger"], False, None, 250, 600, "All-Season", "gift", "none", ["SUP-08"], ["Lumen Trail"], 0.07),
    ("Outdoor Watches", "WT", "Electronics", ["Trail|GPS Watch", "Summit|Solar Watch"], False, None, 200, 700, "All-Season", "gift", "none", ["SUP-08"], ["Lumen Trail"], 0.08),
    ("Power & Solar", "PS", "Electronics", ["10K|Power Bank", "Solar|Panel 21W", "Lantern|Power Bank"], False, None, 40, 180, "All-Season", "gift", "none", ["SUP-08"], ["Lumen Trail"], 0.05),
    ("Water Bottles", "WB", "Accessories & Nutrition", ["Insulated|32oz Bottle", "Insulated|20oz Bottle", "Filter|Bottle", "Soft|Flask"], False, None, 15, 45, "All-Season", "gift", "none", ["SUP-09"], ["Ridgeline", "Switchback Supply"], 0.02),
    ("Trekking Poles", "TP", "Accessories & Nutrition", ["Carbon|Poles", "Aluminum|Poles"], False, None, 80, 180, "All-Season", "outdoor", "none", ["SUP-22"], ["Cairnline"], 0.03),
    ("Sunglasses", "SG", "Accessories & Nutrition", ["Glacier|Sunglasses", "Polarized|Sport"], False, None, 60, 180, "All-Season", "gift", "warm", ["SUP-12"], ["Alpenglow"], 0.05),
    ("Energy Food", "EF", "Accessories & Nutrition", ["Energy|Chews 12-Pack", "Trail|Bar 12-Pack", "Electrolyte|Mix", "Freeze-Dried|Meal 4-Pack"], False, None, 18, 40, "All-Season", "outdoor", "none", ["SUP-30"], ["Front Range"], 0.01),
    ("First Aid & Safety", "FA", "Accessories & Nutrition", ["Trail|First Aid Kit", "Bear|Spray", "Emergency|Bivy"], False, None, 15, 60, "All-Season", "outdoor", "none", ["SUP-30"], ["Ridgeline"], 0.02),
]

# Product line naming nouns per subcategory (used in product_name).
NOUN = {
    "Hiking Boots": "Hiking Boot", "Trail Running Shoes": "Trail Running Shoe", "Sandals": "Sandal",
    "Winter Boots": "Winter Boot", "Mountaineering Boots": "Mountaineering Boot", "Rain Jackets": "Rain Jacket",
    "Insulated Jackets": "", "Softshell Jackets": "Softshell Jacket", "Fleece": "", "Base Layers": "Base Layer",
    "Hiking Pants": "", "Shirts & Tees": "", "Socks": "", "Hats & Gloves": "", "Tents": "Tent",
    "Sleeping Bags": "Sleeping Bag", "Sleeping Pads": "", "Stoves & Cookware": "", "Hammocks": "",
    "Camp Furniture": "", "Daypacks": "Daypack", "Backpacking Packs": "Backpack", "Travel & Duffels": "",
    "Harnesses": "", "Ropes": "Rope", "Climbing Shoes": "Climbing Shoe", "Climbing Helmets": "",
    "Climbing Hardware": "", "Mountain Bikes": "Mountain Bike", "Gravel Bikes": "Gravel Bike",
    "E-Bikes": "E-Bike", "Bike Helmets": "", "Bike Accessories": "", "Kayaks": "Kayak",
    "Paddleboards": "Paddleboard", "PFDs": "", "Paddles": "", "Skis": "Skis", "Snowboards": "Snowboard",
    "Ski Boots": "Ski Boot", "Goggles": "", "Ski Gloves & Mitts": "", "Ski Helmets": "", "Headlamps": "",
    "GPS & Navigation": "", "Outdoor Watches": "", "Power & Solar": "", "Water Bottles": "",
    "Trekking Poles": "", "Sunglasses": "", "Energy Food": "", "First Aid & Safety": "",
}


def haversine_miles(lat1, lon1, lat2, lon2):
    r = 3958.8
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))
