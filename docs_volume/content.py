"""Document content for the Customer Experience knowledge volume.

Each document: (file_name, title, meta lines, sections). A section is (heading, [blocks]); a block is a
paragraph string, ("bullets", [..]) or ("table", [header, row, ...]).
"""

DOCS = [
    ("Ridgeline_Return_and_Refund_Policy_2026.pdf", "Return & Refund Policy",
     ["Document CX-POL-001, version 2026.1", "Effective 2026-01-01, owner: Customer Experience", "Applies to all stores, ridgeline.com and the Ridgeline app"],
     [
         ("1. Purpose", [
             "This policy defines how Ridgeline Outdoor Co. accepts returns and issues refunds for products bought in our "
             "62 stores, on ridgeline.com and in the Ridgeline mobile app (including buy online, pick up in store, BOPIS). "
             "Store associates and customer care agents apply it the same way in every channel.",
         ]),
         ("2. Standard return window", [
             "Most items can be returned within 60 days of purchase (or of delivery for shipped orders) for a full refund "
             "to the original payment method. The item must be unused or lightly used and come with the receipt, order "
             "number or a loyalty account lookup.",
             ("table", [["Product group", "Return window", "Condition"],
                        ["Apparel, footwear, packs, camping, climbing, accessories", "60 days", "Unused or lightly used"],
                        ["Snow sports and water sports hardgoods", "60 days", "Unmounted skis and boards; no water use for boards and kayaks"],
                        ["Bikes and e-bikes", "30 days", "Fewer than 25 miles ridden; 10% restocking fee if used"],
                        ["Electronics (GPS, watches, power banks, headlamps)", "30 days", "All accessories included"],
                        ["Energy food and nutrition", "60 days", "Unopened only"],
                        ["Open Box items", "Final sale", "Defects handled under the warranty policy"]]),
             "Defects reported after the 60-day window are handled as warranty claims under CX-POL-003, not as returns.",
         ]),
         ("3. How customers can return", [
             ("bullets", [
                 "In-store: any Ridgeline store accepts returns from any channel. Refunds are issued immediately to card.",
                 "By mail: start the return at ridgeline.com/returns. Basecamp, Summit and Peak members get a free prepaid "
                 "label; non-members pay USD 7.95, deducted from the refund.",
                 "Gift returns without receipt: refunded as store credit at the lowest selling price in the last 60 days.",
             ]),
         ]),
         ("4. Refund timing", [
             "Card refunds post within 5-10 business days after the return is received. Mail returns are processed within "
             "3 business days of arrival at the DC returns desk. Store credit is available immediately.",
         ]),
         ("5. Price adjustments", [
             "If an item is reduced within 14 days of purchase, customers can request a one-time price adjustment instead of "
             "returning the item. Returns with reason 'Better Price Found' should be offered a price adjustment first.",
         ]),
         ("6. Return reasons and disposition", [
             "Every return is coded with one reason: Wrong Size/Fit, Defective/Damaged, Not as Described, Changed Mind, "
             "Unwanted Gift, Arrived Late or Better Price Found. Defective items are tagged 'Return to Vendor' (charged back to "
             "the supplier) or 'Destroy'. Resaleable items are restocked or sold as Open Box.",
         ]),
         ("7. Exceptions", [
             "Store managers may approve exceptions up to USD 250 per transaction. Larger exceptions need approval from the "
             "Customer Care Supervisor. Quality remedies announced in a Quality Incident Report (QIR) override the return "
             "window for the affected products.",
         ]),
     ]),

    ("Holiday_2026_Extended_Returns_Memo.pdf", "Holiday 2026 Extended Return Window",
     ["Memo CX-MEMO-2026-11, issued 2026-10-28", "From: VP Customer Experience, to: all stores and customer care"],
     [
         ("What changes", [
             "Items purchased between 2026-11-01 and 2026-12-24 in any channel can be returned until 2027-01-31, "
             "regardless of the standard return window. This covers holiday gifts, so gift recipients can exchange sizes "
             "and colors after the holidays.",
         ]),
         ("What is excluded", [
             ("bullets", [
                 "Bikes and e-bikes keep the standard 30-day window from purchase.",
                 "Opened electronics keep the 30-day window from delivery.",
                 "Open Box and final sale items stay final sale.",
             ]),
         ]),
         ("TrailPeak tents", [
             "TrailPeak tents bought in the holiday period are covered by the extended window like all other camping items. "
             "In addition, TrailPeak tents from lots affected by QIR-2026-014 (purchased 2026-04-01 to 2026-07-31) can be "
             "returned or replaced at any time under the quality remedy, with no return deadline.",
         ]),
         ("Operational notes", [
             "Expect gift returns to peak between 2026-12-26 and 2027-01-15. Stores add one returns associate on weekends in "
             "that period. Code gift returns as 'Unwanted Gift'. Mail returns use the free member label.",
         ]),
     ]),

    ("Ridgeline_Warranty_Policy.pdf", "Warranty Policy & Ridgeline Guarantee",
     ["Document CX-POL-003, version 2026.1", "Effective 2026-01-01, owner: Customer Experience and Product Quality"],
     [
         ("1. Ridgeline Guarantee (private label)", [
             "Ridgeline-brand products are guaranteed against manufacturing defects in materials and workmanship for the "
             "periods below. Normal wear, accidents, misuse and unauthorized repairs are not covered.",
             ("table", [["Product group (Ridgeline brand)", "Coverage"],
                        ["Packs, tents, sleeping bags, duffels", "Lifetime of the product"],
                        ["Apparel and outerwear", "2 years"],
                        ["Footwear", "1 year"],
                        ["Camp furniture and cookware", "2 years"]]),
         ]),
         ("2. Third-party brands", [
             "Third-party products carry the manufacturer's warranty. Ridgeline customer care handles the claim with the "
             "brand on the customer's behalf.",
             ("table", [["Brand / product", "Manufacturer coverage"],
                        ["Kestrel Cycles bikes and e-bikes", "Frame 5 years; e-bike motor and battery 2 years"],
                        ["Lumen Trail electronics", "2 years"],
                        ["Summit Edge skis, boards and boots", "1 year"],
                        ["Driftwood Paddle kayaks and boards", "2 years hull and seams"],
                        ["Basalt climbing gear", "1 year; life-safety items are never repaired, only replaced"]]),
         ]),
         ("3. Claim process", [
             ("bullets", [
                 "Customer contacts customer care or any store; the case is logged as 'Warranty Claim' (priority P2, "
                 "48-hour resolution target; P1 if the defect is safety-related).",
                 "Photos or an in-store inspection confirm the defect.",
                 "Remedy in this order: repair, replacement, store credit, refund.",
                 "Defective units are tagged 'Return to Vendor' so the supplier is charged back.",
             ]),
         ]),
         ("4. Safety-related defects", [
             "Defects on e-bike batteries and motors, helmets, ropes, climbing hardware or power banks are handled as P1 "
             "safety cases under the Customer Care SLA & Escalation Playbook and reported to Product Quality the same day.",
         ]),
     ]),

    ("Customer_Care_SLA_and_Escalation_Playbook.pdf", "Customer Care SLA & Escalation Playbook",
     ["Document CX-OPS-010, version 3.2", "Effective 2025-01-01, owner: Customer Care Operations"],
     [
         ("1. Scope", [
             "This playbook sets case priorities, response and resolution targets (SLAs), and escalation rules for all "
             "customer care cases opened by phone, chat, email, social media or in a store.",
         ]),
         ("2. Priorities and SLA targets", [
             ("table", [["Priority", "Definition", "First response", "Resolution target"],
                        ["P1 - Critical", "Safety risk (e-bike battery or motor, helmets, climbing ropes and hardware, power banks), suspected fraud", "1 hour", "24 hours"],
                        ["P2 - High", "Product defects, warranty claims, orders 8+ days late, billing disputes", "4 hours", "48 hours"],
                        ["P3 - Standard", "Late orders, returns and refunds, out of stock and backorders, sizing and fit", "8 hours", "72 hours"],
                        ["P4 - Low", "Product advice, loyalty program questions", "24 hours", "120 hours"]]),
             "SLA attainment is the share of cases resolved within the resolution target. Targets: P1 at least 95%; P2, P3 "
             "and P4 at least 90%. Attainment is reported weekly by priority and region.",
         ]),
         ("3. Escalation path", [
             ("bullets", [
                 "Tier 1 agent owns the case and the first response.",
                 "Tier 2 specialist team (product, bikes, payments) takes cases Tier 1 cannot solve within half of the target.",
                 "Customer Care Supervisor: every P1 not resolved within 12 hours, every repeated contact on the same issue, "
                 "and every social media complaint with more than 1,000 followers.",
                 "Director of Customer Care: P1 safety cases involving injury, and any incident with more than 50 related cases "
                 "in 7 days (triggers a Quality Incident Report with Product Quality).",
             ]),
         ]),
         ("4. Peak season staffing", [
             "From Black Friday to 15 January, care staffing increases by 20% and chat opens 7am-11pm local time. During "
             "major operational incidents (for example a DC system cutover) the Customer Care Supervisor can add a temporary "
             "overflow team and publish a proactive customer message.",
         ]),
         ("5. Case closure and CSAT", [
             "A case is closed when the customer confirms the solution or after 5 days without reply. Closed cases trigger a "
             "1-5 CSAT survey. Supervisors review every CSAT of 1 or 2 within two business days.",
         ]),
     ]),

    ("NPS_Program_Methodology.pdf", "Net Promoter Score (NPS) Program Methodology",
     ["Document CX-INS-002, version 2025.2", "Owner: Customer Insights"],
     [
         ("1. Survey triggers", [
             ("table", [["Touchpoint", "Trigger", "Sample"],
                        ["Store Purchase", "Email 2-9 days after an identified store or BOPIS purchase", "About 3% of identified orders"],
                        ["Online Purchase", "Email 2-9 days after delivery", "About 3% of digital orders"],
                        ["Support Interaction", "Email 1-3 days after case closure", "About 10% of closed cases"]]),
         ]),
         ("2. Calculation", [
             "Customers answer 'How likely are you to recommend Ridgeline to a friend?' on a 0-10 scale. Promoters score 9-10, "
             "passives 7-8 and detractors 0-6. NPS = % promoters minus % detractors, from -100 to +100. Never average the "
             "raw score. Report NPS with the number of responses; results with fewer than 100 responses are flagged as "
             "directional.",
         ]),
         ("3. Comment coding", [
             "Free-text comments are coded to one main theme: Staff Knowledge, Product Availability, Delivery Speed, Product "
             "Quality, Price & Value, Store Experience, Returns Process, Checkout & App, Support Experience.",
         ]),
         ("4. Targets and follow-up", [
             ("bullets", [
                 "Company targets for 2026: Store Purchase NPS +45, Online Purchase NPS +40, Support Interaction NPS +20.",
                 "Store managers call back every detractor within 48 hours.",
                 "A store below +25 for two consecutive months gets a joint review by the regional director, HR business "
                 "partner and Customer Insights (staffing, training, availability).",
             ]),
         ]),
     ]),

    ("QIR-2026-014_TrailPeak_Seam_Tape_Delamination.pdf", "Quality Incident Report QIR-2026-014: TrailPeak Seam Tape Delamination",
     ["Status: Closed (corrective action verified 2026-09-15)", "Opened 2026-05-18, owner: Product Quality", "Supplier: Dongguan Apex Outdoor Products (SUP-05), Dongguan, China"],
     [
         ("1. Summary", [
             "Seam tape on Ridgeline TrailPeak tents peeled away from the fly and floor seams after a few wet/dry cycles, "
             "causing leaks. The defect affected tents produced on the supplier's seam-taping line 3 from February to "
             "early July 2026 and sold from 2026-04-01 to 2026-07-31.",
         ]),
         ("2. Affected products", [
             ("table", [["SKU", "Product", "Lots"],
                        ["TN-1223", "Ridgeline TrailPeak 1P Ultralight Tent", "TPK-2606 to TPK-2627"],
                        ["TN-1224", "Ridgeline TrailPeak 2P Ultralight Tent", "TPK-2606 to TPK-2627"],
                        ["TN-1225", "Ridgeline TrailPeak 2P Tent", "TPK-2606 to TPK-2627"],
                        ["TN-1226", "Ridgeline TrailPeak 3P Tent", "TPK-2606 to TPK-2627"]]),
             "Other tents from the same supplier (Basecamp, Meadow, Summit, Ridge) use a different seam-taping line and are "
             "not affected.",
         ]),
         ("3. Detection timeline", [
             ("bullets", [
                 "April 2026: inbound QC reject rate on TrailPeak rose from about 1.5% to about 9% of received units.",
                 "2026-05-18: customer care flagged more than 50 TrailPeak defect cases in 7 days; QIR opened.",
                 "2026-06-02: containment started: 100% inspection at all DCs and a store stock hold, causing temporary "
                 "TrailPeak stockouts in June.",
                 "2026-07-15: supplier restored the original adhesive on line 3.",
                 "2026-08-01: first compliant shipments received; defect rate back to baseline.",
             ]),
         ]),
         ("4. Root cause", [
             "In February 2026 Dongguan Apex switched the seam-tape adhesive on line 3 from PU-HM 220 to a lower-cost PU-HM 180 "
             "hot-melt to save cost, without the change notification required by the Ridgeline supplier manual. The new "
             "adhesive loses bond strength after repeated wetting and drying. Incoming inspection sampled dry tents only, so "
             "the problem surfaced first in customer use.",
         ]),
         ("5. Corrective and preventive actions", [
             ("bullets", [
                 "Adhesive reverted to PU-HM 220; supplier change control re-audited (completed 2026-08-20).",
                 "Ridgeline incoming inspection adds a wet/dry cycle test for all seam-taped products.",
                 "Dongguan Apex credits 100% of landed cost for rejected and returned TrailPeak units plus USD 150,000 for "
                 "handling and customer goodwill.",
             ]),
         ]),
         ("6. Customer remedy", [
             "Customers who bought a TrailPeak tent between 2026-04-01 and 2026-07-31 can return it for a full refund or a "
             "free replacement at any time, regardless of the return window. Affected units also get a 2-year extended "
             "warranty on seams. Returns are coded 'Defective/Damaged' and disposed as 'Return to Vendor'. Claims after "
             "60 days are logged as warranty claims.",
         ]),
     ]),

    ("QIR-2025-009_Lumen_Trail_Headlamp_Battery_Door.pdf", "Quality Incident Report QIR-2025-009: Headlamp Battery Door Latch",
     ["Status: Closed 2025-06-30", "Opened 2025-03-11, owner: Product Quality", "Supplier: Shenzhen Lumen Electronics (SUP-08)"],
     [
         ("Summary", [
             "The battery door latch on the Lumen Trail 400 Lumen Headlamp (HL-1354) cracked when opened in cold weather. "
             "Root cause was a resin change at the molding subcontractor. Affected lots LT-2501 to LT-2504.",
         ]),
         ("Actions and remedy", [
             "Resin reverted in April 2025, cold-impact test added. Customers received a free replacement door kit or a "
             "replacement headlamp. No safety incidents were reported. The incident is closed and does not affect current stock.",
         ]),
     ]),

    ("Footwear_Fitting_Standard_for_Store_Associates.pdf", "Footwear Fitting Standard for Store Associates",
     ["Document OPS-STD-021, version 2025.1", "Owner: Store Operations and Learning"],
     [
         ("1. Why fitting matters", [
             "Footwear is our most returned category, and 'Wrong Size/Fit' is the main reason. A proper fitting reduces "
             "returns, blisters and detractor comments about staff knowledge. Target: footwear fit-related return rate below "
             "6% of units sold in each store.",
         ]),
         ("2. The 7-step fitting", [
             ("bullets", [
                 "Ask about the activity, terrain, pack weight and past fit problems.",
                 "Measure both feet (length, width, arch) standing; fit to the larger foot.",
                 "Fit with the socks the customer will hike in; offer Ridgeline merino hiker socks.",
                 "Check a thumb's width of space in front of the longest toe.",
                 "Lace properly and check heel lift on the incline ramp.",
                 "Walk at least 5 minutes in the store, including the ramp.",
                 "Explain break-in and the 60-day return window for unused boots.",
             ]),
         ]),
         ("3. Certification", [
             "Only certified Gear Specialists may do technical fittings for mountaineering and ski boots. Certification "
             "requires 6 months of tenure, the online course and a practical assessment by the store's lead specialist. "
             "Each store should keep at least 45% of its sales associates, gear specialists and department leads certified.",
         ]),
     ]),

    ("Product_Guide_TrailPeak_2P_Ultralight_Tent.pdf", "Product Guide: Ridgeline TrailPeak 2P Ultralight Tent (TN-1224)",
     ["Ridgeline private label, camping", "List price USD 428.95"],
     [
         ("Specifications", [
             ("table", [["Attribute", "Value"],
                        ["Capacity", "2 persons"], ["Minimum weight", "1.15 kg (2 lb 9 oz)"], ["Floor area", "2.7 m2"],
                        ["Fly", "15D ripstop nylon, silicone/PU coated, 1,200 mm"], ["Floor", "20D nylon, 1,500 mm"],
                        ["Seams", "Fully taped fly and floor"], ["Season", "3-season"]]),
         ]),
         ("Pitching", [
             "Stake the corners, attach the hubbed pole, clip the body, then cover with the fly and tension the guylines. "
             "Pitch time is about 4 minutes.",
         ]),
         ("Care", [
             "Dry the tent fully before storage. Do not machine wash. Never store wet; repeated long wet storage stresses "
             "seam tape. If a seam starts to lift, contact customer care. See QIR-2026-014 for the 2026 seam tape remedy.",
         ]),
     ]),

    ("Product_Guide_Storm_Shell_Rain_Jacket.pdf", "Product Guide: Ridgeline Storm Shell Rain Jacket",
     ["Ridgeline private label, outerwear", "SKUs RJ-1084 to RJ-1087, list price USD 140.95-146.95"],
     [
         ("Sizing", [
             ("table", [["Size", "Men's chest (in)", "Women's chest (in)"],
                        ["XS", "33-35", "31-33"], ["S", "35-37", "33-35"], ["M", "38-40", "35-37"], ["L", "41-43", "38-40"],
                        ["XL", "44-46", "41-43"]]),
             "Cut is regular fit with room for a fleece layer. Between sizes, choose the larger size.",
         ]),
         ("Care", [
             "Machine wash cold with technical wash, tumble dry low to reactivate the water repellent finish.",
         ]),
     ]),

    ("Product_Guide_Ascent_Mid_GTX_Fit_Guide.pdf", "Fit Guide: Trailhound Ascent Mid GTX Hiking Boot",
     ["Third-party brand Trailhound, footwear", "SKUs HB-1001 to HB-1004, list price USD 178.95-186.95"],
     [
         ("Fit profile", [
             "Medium volume, slightly narrow heel. Runs half a size small: most customers should go up half a size from their "
             "street shoe. Wide-foot customers should try the Basin Hiker instead.",
         ]),
         ("Break-in", [
             "Wear indoors for a few days, then short walks before a long trip. Unused boots can be returned within 60 days.",
         ]),
     ]),

    ("Product_Guide_Kestrel_Volt_E-Bikes.pdf", "Owner Guide: Kestrel Cycles Volt E-Bikes",
     ["Third-party brand Kestrel Cycles, cycling", "Volt Commuter EB-1306, Volt Trail EB-1307, Volt Cargo EB-1308"],
     [
         ("Battery care and safety", [
             ("bullets", [
                 "Charge only with the supplied charger, at room temperature, away from flammable materials.",
                 "Store at 40-60% charge if unused for more than two weeks.",
                 "Stop riding and contact Ridgeline immediately if the battery swells, smells or gets hot. These are P1 safety "
                 "cases.",
             ]),
         ]),
         ("Warranty and returns", [
             "Frame 5 years; motor and battery 2 years. Bikes can be returned within 30 days with fewer than 25 miles "
             "ridden; a 10% restocking fee applies to ridden bikes. Free first tune-up within 60 days at any store with a "
             "bike shop.",
         ]),
     ]),

    ("Product_Guide_Driftwood_Inflatable_Paddleboard.pdf", "Product Guide: Driftwood Paddle Inflatable 10'6 SUP",
     ["Third-party brand Driftwood Paddle, water sports", "SKU PB-1321"],
     [
         ("Setup", [
             "Inflate to 15 PSI with the dual-chamber pump; attach the center fin; check the leash before launch.",
         ]),
         ("Care and returns", [
             "Rinse with fresh water and dry before rolling. Boards used on water cannot be returned for 'Changed Mind'; "
             "defects are covered by the 2-year Driftwood warranty on hull and seams.",
         ]),
     ]),
]

FAQ_MD = """# Customer Care Quick Answers (FAQ)

Owner: Customer Care Operations. Last updated 2026-11-15.

## Loyalty program
- Tiers: **Basecamp** (free entry tier), **Summit** (USD 500+ spend in 12 months), **Peak** (USD 1,500+ spend in 12 months).
- Member coupon: 10% off one full-price item, issued every quarter. Shows up as promotion "Member Coupon".
- Peak members get free 2-day shipping and early access to the Anniversary Sale.

## Orders and delivery
- Standard delivery promise: 5 days from order. Orders later than that are "late"; orders 8+ days late are P2 cases.
- BOPIS orders are held for 5 days at the pickup store.
- During the Tacoma DC system cutover (2026-07-06 to 2026-08-23) many Pacific Northwest online orders shipped from Reno
  and arrived late. Agents could offer a USD 15 goodwill credit.

## Returns
- 60-day standard window, 30 days for bikes and electronics. See the Return & Refund Policy.
- Holiday 2026 purchases (Nov 1 - Dec 24) can be returned until 2027-01-31.
- TrailPeak tents bought 2026-04-01 to 2026-07-31: refund or replacement at any time (QIR-2026-014).

## Store hours
- Stores are closed on Thanksgiving Day and Christmas Day. Christmas Eve closes at 5pm.
"""

LOYALTY_DOCX = [
    ("Ridgeline Loyalty Program Terms", None),
    ("Effective 2026-01-01. Owner: Marketing and Customer Experience.", "meta"),
    ("1. Membership", "h"),
    ("Membership is free. Every member starts in the Basecamp tier. Members are identified at checkout by phone number, app or "
     "account login, so their purchases are linked to their customer ID.", "p"),
    ("2. Tiers", "h"),
    ("Basecamp: free entry tier. Summit: USD 500 or more in qualifying purchases in the last 12 months. Peak: USD 1,500 or more. "
     "Tiers are reviewed monthly.", "p"),
    ("3. Benefits", "h"),
    ("All members: free mail returns, quarterly 10% Member Coupon, birthday offer. Summit: early access to clearance events. "
     "Peak: free 2-day shipping, early access to the Anniversary Sale, free bike tune-ups.", "p"),
    ("4. Data", "h"),
    ("Ridgeline stores purchase history, home metro and store preference. Names and contact details are kept in the separate "
     "marketing system and are not available in analytics tables.", "p"),
]
