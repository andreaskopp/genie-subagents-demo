# Unity Ontology for Ridgeline Outdoor Co.

Add two Unity Catalog metric views and seven linked Unity Ontology Pages to the existing Ridgeline Genie Subagents demo. The Store watchlist Page defines which stores need review. The store scorecard supplies the measures.

## 1. Read the attachment and ask for confirmation

Read this entire attachment in chat, including both view definitions, all seven Page blocks and the final completion marker. If anything is missing, stop and ask me to reattach the file or paste the missing section. Do not use Spark, SQL `read_files` or an internal chat attachment path to retrieve it.

Use read-only discovery in this workspace. In your **first reply**, propose the following in one short table and ask me to confirm or edit the plan. **Wait for confirmation before making any changes.**

| Choice | What to suggest |
|---|---|
| Catalog, schema and documents volume | Find the deployment with 18 Ridgeline tables, including `store_workforce_monthly`, `sales_order_lines`, `nps_survey_responses` and `metro_markets`. Check the agents use this schema. Show the full schema name and the policy volume linked to the customer experience agent. |
| Genie Agents | Match the executive parent and its four specialists by their connections and data sources. Show their names and IDs or links. |
| Unity Ontology domain | Prefer the account-wide domain already assigned to the schema or agents. Show its name, ID and governed tag key. Otherwise suggest a new demo domain name and an unused tag key. Label the choice **Reuse** or **Create**. |
| Changes | Show missing domain assignments, views, Pages and links. List conflicts or anything you cannot inspect. |
| Optional certification | Default to **skip**. Ask whether I want to certify any verified metric views, Pages or Genie Agents. Proceed without certification unless I explicitly opt in. |

Ask for missing or ambiguous names, links or IDs. A matching word in a name is insufficient. If the base deployment is missing, stop and ask me to complete the Genie Subagents Fast track first. Do not create or change the underlying tables, volume, agent configurations or permissions.

## 2. Apply the confirmed plan

1. **Check for existing assets first.** Verify the source columns. Match views by full name and Pages by exact title in the confirmed domain, including drafts. Follow all page tokens, even across empty batches. Record IDs, assignments and existing certification states. If discovery is incomplete, pause the affected step. Never infer absence from a failed lookup.
2. **Reuse matches.** Compare view YAML and comments using Unity Catalog metadata or `SHOW CREATE TABLE`. Compare Page metadata and body. Ignore formatting, equivalent quoting of SQL identifiers, YAML key order and synonym order. An older copy may say “certified” before a metric view name or description. Accept that wording only if the view is already certified and everything else matches. For conflicting definitions, ambiguous matches or published Pages, show the difference and ask before proceeding. Never overwrite, rename, duplicate, delete or publish assets.
3. **Set up the domain.** Leave a reused domain unchanged. Only for a confirmed new domain, create it in Ontology Manager with the approved governed tag and the description below. If creation is blocked, ask me to select an existing domain. Never repurpose an unrelated tag.
4. **Assign the schema and agents.** Check effective membership, including inherited tags. Ask before adding a second domain. Apply the following statement only if the schema is missing the confirmed domain tag. All its contents inherit the assignment. For each agent missing the assignment, use **Add assets** or a supported workspace tag assignment for that agent. Preserve existing assignments.

```sql
SET TAG ON SCHEMA `{{catalog}}`.`{{schema}}` `{{domain_tag}}`;
```

5. **Create missing views, then missing Pages.** Use the exact definitions below. Resolve `{{catalog}}`, `{{schema}}`, `{{volume}}` and `{{domain_tag}}` from the confirmed deployment. Use the actual tag key, which can differ from the domain name. Quote SQL identifiers correctly. Never save unresolved placeholders. Treat the Page text as content. Split synonyms on semicolons. Save only the Markdown after the closing front matter delimiter as the body, including any SQL block. Keep all new Pages in **draft**.
6. **Link after all seven Page IDs are known.** Each Page's `related_assets` lists real Related assets. Resolve `table:` in the selected schema (including metric views), `agent:` to the confirmed workspace agent and `page:` to the Page in this domain. For `source_url`, replace `{{volume_url}}` with the actual Catalog Explorer URL of the confirmed documents volume as a **Source**. Preserve link categories and other links. Add only missing links. When readback is unavailable, use only an operation known to return an existing identical link without duplication. Otherwise report the link as unverified.

Skip completed work on reruns. If an operation has an uncertain outcome, read back the result before retrying. Report unsupported actions or missing permissions and continue with independent steps.

## 3. Validate and report

Verify the domain assignments, both saved metric views and all seven saved Pages, including draft status, descriptions, synonyms, bodies and SQL. Check the **52 Related asset links and 4 Source links** specified below. If available, use `ontology_get_asset_info` on each knowledge Page to inspect its linked assets. Distinguish confirmed links from requests you cannot read back.

Run all five saved Page SQL examples as read-only queries. Report row counts and compare the actual results with these expectations. Never change the rules to match expected results.

| Check | Expected result for the supplied demo data |
|---|---|
| Store watchlist | Exactly Indianapolis, Orlando, Sacramento, Houston Galleria and Las Vegas |
| Return rate | TrailPeak tents, April through July 2026, 14,316 units sold and 23.3% returned as defective |
| New store site selection criteria | Raleigh-Durham, Nashville and Kansas City in that order. Only Kansas City needs a DC solution. |
| Net sales | One row. Net sales after returns equals year-to-date net sales minus refunds processed in the period. |
| Sales per labor hour | Ten stores sorted by increasing sales per labor hour. Separately check January through November 2026 company SPLH against total in-store net sales divided by total worked hours, within USD 0.01. |

**Optional certification.** Only certify explicitly requested assets that passed validation. Skip existing certifications and deprecated assets. For each eligible view, replace `{{view_name}}` with its actual name in the following SQL. For Pages and agents, check for supported certification actions separately. Never invent tags or publish a Page to certify it. Verify the resulting status.

```sql
ALTER VIEW `{{catalog}}`.`{{schema}}`.`{{view_name}}`
SET TAGS ('system.certification_status' = 'certified');
```

Return a compact summary with names and IDs or links, created versus reused assets, assignments and links added, validation results and certification status. Flag conflicts, blocked steps and unverified links. If any requested certification is unavailable or unverified, list the affected assets for **optional manual review** in Discover. Where available, use **⋮ → Assign certification → Certified**. Certification can help Genie One rank relevant assets higher. Keep drafts private.

**Manual cleanup for the demo owner.** Genie Code must stop after the report. Save the summary. To remove this extension, undo only links, certifications and assignments added for this demo. Remove only newly created draft Pages and then newly created views. Review new account-wide domains and tags separately. Preserve shared and reused assets.

## 4. Domain details for a new domain

Use this subtitle and description with the confirmed display name.

Ridgeline Outdoor Co.: outdoor retail demo across sales, supply chain, customer experience and people

```markdown
Business knowledge for Ridgeline Outdoor Co., a fictional US outdoor retailer (synthetic demo data): 62 stores in 7 regions, 7 distribution centers, 32 suppliers, ridgeline.com and the Ridgeline app. Data covers 2025-01-01 to 2026-12-10.

**Start here:** the Page *Ridgeline Outdoor Co.* and the Genie Agent *Ridgeline Executive Insights* (Agent mode).

**Business areas**
- Sales & Customers: Genie Agent *Ridgeline Sales & Customers*.
- Supply Chain & Inventory: Genie Agent *Ridgeline Supply Chain & Inventory*.
- Customer Experience & Quality: Genie Agent *Ridgeline Customer Experience & Quality* and the policy documents in the volume {{volume}}.
- People & Store Operations: Genie Agent *Ridgeline People & Store Operations*.

**Cross-domain metric views**
- mv_store_scorecard: sales per labor hour, labor cost % of sales, conversion, turnover and store NPS by store and month.
- mv_product_returns: return, defect, fit and refund rates by purchase cohort.

**Pages:** Net sales, Return rate, Sales per labor hour, Store watchlist, Holiday peak readiness, New store site selection criteria.
```

## 5. Metric view definitions

### mv_store_scorecard

```sql
CREATE VIEW `{{catalog}}`.`{{schema}}`.mv_store_scorecard
WITH METRICS
LANGUAGE YAML
AS $$
version: 1.1
comment: >-
  Cross-domain store scorecard for Ridgeline Outdoor Co. Grain: one row per store and calendar month,
  2025-01 to 2026-12 (December 2026 is partial, data through 2026-12-10). Combines in-store sales and traffic
  (Sales & Customers), worked hours, labor cost and permanent-staff turnover (People & Store Operations) and
  store purchase NPS (Customer Experience & Quality). Use it for KPIs that no single Ridgeline Genie Agent can
  compute on its own: sales per labor hour (SPLH), labor cost % of sales and the store watchlist inputs
  (turnover and store NPS per store). In-store means channel 'Store'; BOPIS, online and app sales are excluded.
  Governed definitions: Ontology Pages "Sales per labor hour" and "Store watchlist".
source: |
  (SELECT w.store_id,
          s.store_name,
          s.region,
          s.store_format,
          s.state,
          s.city,
          s.latitude,
          s.longitude,
          w.month_start,
          w.voluntary_terminations + w.involuntary_terminations AS terminations,
          w.avg_headcount_permanent,
          COALESCE(sa.instore_net_sales, 0) AS instore_net_sales,
          COALESCE(t.visitors, 0) AS visitors,
          COALESCE(t.transactions, 0) AS transactions,
          COALESCE(lb.worked_hours, 0) AS worked_hours,
          COALESCE(lb.labor_cost_amount, 0) AS labor_cost_amount,
          COALESCE(n.promoters, 0) AS nps_promoters,
          COALESCE(n.detractors, 0) AS nps_detractors,
          COALESCE(n.responses, 0) AS nps_responses
   FROM `{{catalog}}`.`{{schema}}`.store_workforce_monthly w
   JOIN `{{catalog}}`.`{{schema}}`.stores s ON s.store_id = w.store_id
   LEFT JOIN (SELECT store_id, order_month AS month_start, SUM(net_sales_amount) AS instore_net_sales
              FROM `{{catalog}}`.`{{schema}}`.sales_order_lines
              WHERE channel = 'Store'
              GROUP BY store_id, order_month) sa
     ON sa.store_id = w.store_id AND sa.month_start = w.month_start
   LEFT JOIN (SELECT store_id, TRUNC(traffic_date, 'MM') AS month_start,
                     SUM(visitors) AS visitors, SUM(transactions) AS transactions
              FROM `{{catalog}}`.`{{schema}}`.store_daily_traffic
              GROUP BY store_id, TRUNC(traffic_date, 'MM')) t
     ON t.store_id = w.store_id AND t.month_start = w.month_start
   LEFT JOIN (SELECT store_id, TRUNC(work_date, 'MM') AS month_start,
                     SUM(worked_hours) AS worked_hours, SUM(labor_cost_amount) AS labor_cost_amount
              FROM `{{catalog}}`.`{{schema}}`.store_labor_daily
              GROUP BY store_id, TRUNC(work_date, 'MM')) lb
     ON lb.store_id = w.store_id AND lb.month_start = w.month_start
   LEFT JOIN (SELECT store_id, TRUNC(response_date, 'MM') AS month_start,
                     COUNT_IF(nps_category = 'Promoter') AS promoters,
                     COUNT_IF(nps_category = 'Detractor') AS detractors,
                     COUNT(*) AS responses
              FROM `{{catalog}}`.`{{schema}}`.nps_survey_responses
              WHERE touchpoint = 'Store Purchase'
              GROUP BY store_id, TRUNC(response_date, 'MM')) n
     ON n.store_id = w.store_id AND n.month_start = w.month_start)
dimensions:
  - name: Store
    expr: store_name
    comment: Store name, identical to store_name in every Ridgeline table and Genie Agent.
    synonyms: [store name, location, shop]
  - name: Store ID
    expr: store_id
  - name: Region
    expr: region
    comment: One of 7 US regions, for example Pacific Northwest or Mountain West.
    synonyms: [sales region, territory]
  - name: Store format
    expr: store_format
    comment: Flagship, Mountain Town or Standard.
    synonyms: [format, store type]
  - name: State
    expr: state
  - name: City
    expr: city
  - name: Latitude
    expr: latitude
  - name: Longitude
    expr: longitude
  - name: Month
    expr: month_start
    comment: First day of the calendar month.
    synonyms: [month start, period]
  - name: Quarter
    expr: "CAST(DATE_TRUNC('QUARTER', month_start) AS DATE)"
  - name: Year
    expr: YEAR(month_start)
measures:
  - name: In-store net sales
    expr: SUM(instore_net_sales)
    comment: Net sales of channel 'Store' in USD, after discounts and before returns.
    synonyms: [store sales, in-store revenue]
    format: {type: currency, currency_code: USD, decimal_places: {type: exact, places: 0}}
  - name: Worked hours
    expr: SUM(worked_hours)
    comment: Hours worked by store staff from time and attendance, including overtime.
    synonyms: [labor hours, labour hours]
    format: {type: number, decimal_places: {type: exact, places: 0}}
  - name: Labor cost
    expr: SUM(labor_cost_amount)
    synonyms: [payroll cost, wage cost]
    format: {type: currency, currency_code: USD, decimal_places: {type: exact, places: 0}}
  - name: Sales per labor hour
    expr: "MEASURE(`In-store net sales`) / MEASURE(`Worked hours`)"
    comment: In-store net sales divided by worked hours. Never average store-level SPLH values.
    synonyms: [SPLH, sales per labour hour, labor productivity]
    format: {type: currency, currency_code: USD, decimal_places: {type: exact, places: 1}}
  - name: Labor cost % of sales
    expr: "MEASURE(`Labor cost`) / MEASURE(`In-store net sales`)"
    synonyms: [labor cost ratio, wage ratio, labour cost percentage]
    format: {type: percentage, decimal_places: {type: exact, places: 1}}
  - name: Store visitors
    expr: SUM(visitors)
    synonyms: [footfall, traffic]
    format: {type: number, decimal_places: {type: exact, places: 0}}
  - name: Store transactions
    expr: SUM(transactions)
    format: {type: number, decimal_places: {type: exact, places: 0}}
  - name: Conversion rate
    expr: "MEASURE(`Store transactions`) / MEASURE(`Store visitors`)"
    comment: In-store purchase transactions divided by visitors. Supporting signal for the store watchlist.
    synonyms: [store conversion, close rate]
    format: {type: percentage, decimal_places: {type: exact, places: 1}}
  - name: Terminations
    expr: SUM(terminations)
    comment: Voluntary plus involuntary terminations of permanent employees; seasonal hires excluded.
    synonyms: [leavers, exits, separations]
  - name: Permanent headcount months
    expr: SUM(avg_headcount_permanent)
    comment: Sum of monthly average permanent headcount; denominator of annualized turnover.
  - name: Annualized turnover
    expr: "MEASURE(`Terminations`) / MEASURE(`Permanent headcount months`) * 12"
    comment: Annualized turnover of permanent employees for any set of stores and months.
    synonyms: [turnover, attrition, employee turnover]
    format: {type: percentage, decimal_places: {type: exact, places: 1}}
  - name: NPS responses
    expr: SUM(nps_responses)
    comment: Store purchase NPS survey responses. Results with fewer than 100 responses are directional.
  - name: Store NPS
    expr: "100 * (SUM(nps_promoters) - SUM(nps_detractors)) / SUM(nps_responses)"
    comment: Net Promoter Score of the 'Store Purchase' touchpoint, from -100 to +100.
    synonyms: [store purchase NPS, net promoter score]
    format: {type: number, decimal_places: {type: exact, places: 0}}
$$;
```

### mv_product_returns

```sql
CREATE VIEW `{{catalog}}`.`{{schema}}`.mv_product_returns
WITH METRICS
LANGUAGE YAML
AS $$
version: 1.1
comment: >-
  Product return rates for Ridgeline Outdoor Co. by purchase cohort. Grain: one row per sales order line
  (all channels, purchases 2025-01-01 to 2026-12-10), with the units and refunds later returned against that line.
  Returns are attributed to the purchase date, channel, store and product of the original sale (joined on
  order_line_id), not to the return date. Combines units sold (Sales & Customers) with returns (Customer
  Experience & Quality), so return rate, defect return rate, fit return rate and refund rate need no manual
  combination of two agents. Cohorts purchased in the last 60 days before 2026-12-10 are not complete yet: filter
  on `Cohort matured` = true for rates. Governed definition: Ontology Page "Return rate".
source: |
  (SELECT l.order_line_id,
          l.order_date,
          l.order_month,
          l.channel,
          l.is_digital_channel,
          l.store_name,
          l.region,
          l.sku,
          p.product_name,
          p.brand,
          p.product_line,
          p.category,
          p.subcategory,
          p.is_private_label,
          sup.supplier_name,
          l.quantity,
          l.net_sales_amount,
          l.order_date <= DATE_SUB((SELECT MAX(order_date) FROM `{{catalog}}`.`{{schema}}`.sales_order_lines), 60) AS cohort_matured,
          COALESCE(r.returned_units, 0) AS returned_units,
          COALESCE(r.defect_units, 0) AS defect_units,
          COALESCE(r.fit_units, 0) AS fit_units,
          COALESCE(r.refund_amount, 0) AS refund_amount
   FROM `{{catalog}}`.`{{schema}}`.sales_order_lines l
   JOIN `{{catalog}}`.`{{schema}}`.products p ON p.sku = l.sku
   LEFT JOIN `{{catalog}}`.`{{schema}}`.suppliers sup ON sup.supplier_id = p.primary_supplier_id
   LEFT JOIN (SELECT order_line_id,
                     SUM(quantity_returned) AS returned_units,
                     SUM(CASE WHEN return_reason = 'Defective/Damaged' THEN quantity_returned ELSE 0 END) AS defect_units,
                     SUM(CASE WHEN return_reason = 'Wrong Size/Fit' THEN quantity_returned ELSE 0 END) AS fit_units,
                     SUM(refund_amount) AS refund_amount
              FROM `{{catalog}}`.`{{schema}}`.product_returns
              GROUP BY order_line_id) r
     ON r.order_line_id = l.order_line_id)
dimensions:
  - name: Purchase date
    expr: order_date
    synonyms: [order date, sale date]
  - name: Purchase month
    expr: order_month
    synonyms: [order month, cohort month]
  - name: Purchase quarter
    expr: "CAST(DATE_TRUNC('QUARTER', order_date) AS DATE)"
  - name: Purchase year
    expr: YEAR(order_date)
  - name: Cohort matured
    expr: cohort_matured
    comment: True when the purchase is at least 60 days (standard return window) before the data end date 2026-12-10.
    synonyms: [complete cohort, mature cohort]
  - name: Channel
    expr: channel
    comment: Sales channel of the original purchase. Store, Online, Mobile App or BOPIS.
    synonyms: [sales channel, purchase channel]
  - name: Digital channel
    expr: is_digital_channel
    comment: True for Online, Mobile App and BOPIS.
  - name: Store
    expr: store_name
    comment: Store of the original purchase for Store and BOPIS sales; empty for shipped online and app orders.
    synonyms: [purchase store, location]
  - name: Region
    expr: region
    synonyms: [sales region]
  - name: SKU
    expr: sku
  - name: Product
    expr: product_name
    synonyms: [product name, item, style]
  - name: Brand
    expr: brand
  - name: Product line
    expr: product_line
    comment: Product line, for example TrailPeak, Storm Shell or Volt.
    synonyms: [product family, model line, collection]
  - name: Category
    expr: category
  - name: Subcategory
    expr: subcategory
    synonyms: [product type, class]
  - name: Private label
    expr: is_private_label
    comment: True for the own brand Ridgeline.
  - name: Supplier
    expr: supplier_name
    comment: Primary supplier of the SKU.
    synonyms: [vendor, factory]
measures:
  - name: Units sold
    expr: SUM(quantity)
    synonyms: [units, quantity sold]
    format: {type: number, decimal_places: {type: exact, places: 0}}
  - name: Net sales
    expr: SUM(net_sales_amount)
    comment: Net sales of the purchase cohort in USD, after discounts and before returns.
    synonyms: [revenue, sales]
    format: {type: currency, currency_code: USD, decimal_places: {type: exact, places: 0}}
  - name: Returned units
    expr: SUM(returned_units)
    synonyms: [returns, units returned]
    format: {type: number, decimal_places: {type: exact, places: 0}}
  - name: Defect returned units
    expr: SUM(defect_units)
    comment: Units returned with reason 'Defective/Damaged'.
    synonyms: [defective returns, quality returns]
    format: {type: number, decimal_places: {type: exact, places: 0}}
  - name: Fit returned units
    expr: SUM(fit_units)
    comment: Units returned with reason 'Wrong Size/Fit'.
    synonyms: [fit returns, size returns]
    format: {type: number, decimal_places: {type: exact, places: 0}}
  - name: Refunds
    expr: SUM(refund_amount)
    synonyms: [refund amount, refunded]
    format: {type: currency, currency_code: USD, decimal_places: {type: exact, places: 0}}
  - name: Return rate
    expr: "MEASURE(`Returned units`) / MEASURE(`Units sold`)"
    comment: Returned units divided by units sold for the same purchase cohort.
    synonyms: [returns rate, product return rate, return %]
    format: {type: percentage, decimal_places: {type: exact, places: 1}}
  - name: Defect return rate
    expr: "MEASURE(`Defect returned units`) / MEASURE(`Units sold`)"
    synonyms: [defect rate, quality return rate]
    format: {type: percentage, decimal_places: {type: exact, places: 1}}
  - name: Fit return rate
    expr: "MEASURE(`Fit returned units`) / MEASURE(`Units sold`)"
    comment: Wrong Size/Fit returns divided by units sold. Footwear target per store is below 6% (OPS-STD-021).
    synonyms: [fit-related return rate, size return rate]
    format: {type: percentage, decimal_places: {type: exact, places: 1}}
  - name: Refund rate
    expr: "MEASURE(`Refunds`) / MEASURE(`Net sales`)"
    comment: Refunds per sales dollar of the purchase cohort.
    synonyms: [refunds per sales dollar, refund ratio]
    format: {type: percentage, decimal_places: {type: exact, places: 1}}
$$;
```

## 6. Unity Ontology Page definitions

### Page 1 | Ridgeline Outdoor Co.

````markdown
---
title: Ridgeline Outdoor Co.
description: Start here. What Ridgeline Outdoor Co. is, how its four business areas map to Genie Agents, metric views and Pages, and which date the data is current to.
synonyms: Ridgeline; Ridgeline Outdoor; Ridgeline Outdoor Co; Ridgeline retail; Ridgeline stores
related_assets:
  - "agent:Ridgeline Executive Insights"
  - "agent:Ridgeline Sales & Customers"
  - "agent:Ridgeline Supply Chain & Inventory"
  - "agent:Ridgeline Customer Experience & Quality"
  - "agent:Ridgeline People & Store Operations"
  - "table:mv_store_scorecard"
  - "table:mv_product_returns"
  - "page:Net sales"
  - "page:Return rate"
  - "page:Sales per labor hour"
  - "page:Store watchlist"
  - "page:Holiday peak readiness"
  - "page:New store site selection criteria"
source_url: "{{volume_url}}"
---
# Ridgeline Outdoor Co.

Ridgeline Outdoor Co. is a fictional US outdoor retailer used for Databricks demos. All data is synthetic.
It sells outdoor gear and apparel in **62 stores in 7 US regions**, on ridgeline.com and in the Ridgeline app
(including buy online, pick up in store, BOPIS). Seven distribution centers (DCs) supply the stores, and
32 suppliers in 13 countries make the products. *Ridgeline* is also the name of the company's own private-label
brand.

Not to be confused with **Ridgeline Freight**, a carrier in an unrelated freight contract demo.

## Data currency

- Data covers **2025-01-01 to 2026-12-10**. Treat 2026-12-10 as "today": "this year", "YTD" and "last quarter" are relative to that date, not to the calendar date of the question.
- December 2026 is a partial month. Compare year over year on the same date range.
- The latest weekly inventory snapshot is 2026-12-06.
- All tables are in the schema `{{catalog}}.{{schema}}`. Documents (policies, playbooks, quality incident reports) are in the volume `{{catalog}}.{{schema}}.{{volume}}`.

## Business areas

The domain has four business areas. Each has its own Genie Agent; the parent agent combines them.

| Business area | Genie Agent | What it owns | Area KPIs |
|---|---|---|---|
| Sales & Customers | Ridgeline Sales & Customers | Orders, channels, stores, products, store traffic, loyalty customers, metro markets | Net sales, units sold, AOV, gross margin %, digital share, conversion rate |
| Supply Chain & Inventory | Ridgeline Supply Chain & Inventory | Suppliers, purchase orders, weekly inventory, DC-to-store replenishment, disruption events | Supplier on-time delivery, QC reject rate, stockout rate, weeks of supply, fill rate |
| Customer Experience & Quality | Ridgeline Customer Experience & Quality | Support cases, returns and refunds, NPS, policy documents, quality incident reports | SLA attainment, CSAT, NPS, returned units, refunds |
| People & Store Operations | Ridgeline People & Store Operations | Employees, monthly store workforce, daily store labor | Annualized turnover, seasonal hires, overtime %, worked hours, labor cost |

For questions that span areas, use **Ridgeline Executive Insights** in Agent mode, or the cross-domain metric views:

- `{{catalog}}.{{schema}}.mv_store_scorecard`: store and month. Sales per labor hour, labor cost % of sales, conversion, turnover and store NPS side by side.
- `{{catalog}}.{{schema}}.mv_product_returns`: purchase cohort. Return rate, defect return rate, fit return rate and refund rate.

## Cross-domain definitions and rules

These Pages define terms that no single Genie Agent can answer alone:

- **Net sales**: default revenue definition, gross sales, and net sales after returns.
- **Return rate**: returns measured against units sold of the same purchase cohort.
- **Sales per labor hour**: store productivity, labor cost % of sales.
- **Store watchlist**: which stores get a joint operations, HR and customer review.
- **Holiday peak readiness**: holiday windows and the readiness checks per region.
- **New store site selection criteria**: how whitespace metros are screened and ranked.

## Regions and distribution centers

Each DC replenishes the stores of one region and ships that region's online orders.

| Region | DC | DC ID |
|---|---|---|
| Pacific Northwest (PNW) | Tacoma, WA | DC-TAC |
| California | Reno, NV | DC-RNO |
| Mountain West | Salt Lake City, UT | DC-SLC |
| Southwest | Dallas, TX | DC-DAL |
| Midwest | Columbus, OH | DC-COL |
| Northeast | Allentown, PA | DC-ALN |
| Southeast | Atlanta, GA | DC-ATL |

Region, store name and product line values are identical in every Ridgeline table, so results from different agents can be combined on them.
````

### Page 2 | Net sales

````markdown
---
title: Net sales
description: Ridgeline's default revenue measure (after discounts, before returns), and how it differs from gross sales and from net sales after returns used by Finance.
synonyms: revenue; sales; net revenue; turnover; top line; gross sales; net sales after returns; net of returns; revenue after refunds
related_assets:
  - "table:sales_order_lines"
  - "table:product_returns"
  - "agent:Ridgeline Sales & Customers"
  - "agent:Ridgeline Customer Experience & Quality"
  - "page:Return rate"
---
# Net sales

## Default definition

**Net sales** is the sum of `net_sales_amount` in `{{catalog}}.{{schema}}.sales_order_lines`: the amount customers paid
after discounts and promotions, **excluding tax and shipping**, and **before returns**. It is attributed to the
order date. "Sales" and "revenue" mean net sales unless the question says otherwise. All Ridgeline Genie Agents
and metric views use this definition.

## Related measures

| Measure | Definition | Use when |
|---|---|---|
| Gross sales | `SUM(unit_list_price * quantity)`, before discounts | Promotion depth and discount analysis |
| Net sales | `SUM(net_sales_amount)` | Default for all sales, store, channel and product questions |
| Net sales after returns | Net sales of the period minus refunds **processed in the same period** (`product_returns.refund_amount` by `return_date`) | Finance and P&L views, or when the question says "after returns", "net of returns" or "after refunds" |
| Refund rate | Refunds of a purchase cohort divided by its net sales | Product quality and returns analysis; see the Page "Return rate" |

Net sales after returns is a period view: refunds for earlier purchases reduce the period in which they are paid.
Do not use cohort refunds from `mv_product_returns` for it.

## Example: net sales after returns, 2026 year to date

```sql
SELECT s.net_sales, r.refunds, s.net_sales - r.refunds AS net_sales_after_returns
FROM (SELECT SUM(net_sales_amount) AS net_sales
      FROM `{{catalog}}`.`{{schema}}`.sales_order_lines
      WHERE order_date BETWEEN '2026-01-01' AND '2026-12-10') s
CROSS JOIN (SELECT SUM(refund_amount) AS refunds
            FROM `{{catalog}}`.`{{schema}}`.product_returns
            WHERE return_date BETWEEN '2026-01-01' AND '2026-12-10') r
```

Sources: Sales & Customers (net sales), Customer Experience & Quality (refunds).
````

### Page 3 | Return rate

````markdown
---
title: Return rate
description: Share of units sold that customers return, measured by purchase cohort. Combines units sold from Sales with returns from Customer Experience; includes defect, fit and refund rates.
synonyms: returns rate; product return rate; return %; defect return rate; fit return rate; fit-related return rate; refund rate; refunds per sales dollar
related_assets:
  - "table:mv_product_returns"
  - "table:product_returns"
  - "table:sales_order_lines"
  - "agent:Ridgeline Customer Experience & Quality"
  - "agent:Ridgeline Sales & Customers"
  - "page:Net sales"
  - "page:Store watchlist"
source_url: "{{volume_url}}"
---
# Return rate

## Definition

**Return rate = returned units / units sold**, for the same products, channel and **purchase period**.

Returns are attributed to the original purchase (joined on `order_line_id`), not to the month in which they were
returned. Dividing the returns processed in a month by the units sold in that month mixes different purchases and
is not a valid return rate.

| Variant | Numerator | Notes |
|---|---|---|
| Return rate | All returned units | Default |
| Defect return rate | Returns with reason `Defective/Damaged` | Product quality signal; compare with the supplier QC reject rate |
| Fit return rate | Returns with reason `Wrong Size/Fit` | Footwear target: **below 6% of units sold in each store** (Footwear Fitting Standard OPS-STD-021) |
| Refund rate | Refund amount / net sales | Refunds per sales dollar of the same cohort |

## Maturity rule

A purchase cohort is complete only after the return window has passed.

- Use cohorts purchased **at least 60 days before 2026-12-10** for rates (`Cohort matured` = true).
- Holiday 2026 purchases (2026-11-01 to 2026-12-24) can be returned until 2027-01-31, so they stay incomplete.
- TrailPeak tents bought 2026-04-01 to 2026-07-31 have no return deadline under QIR-2026-014; their rate can still grow.

## Where it is computed

The metric view `{{catalog}}.{{schema}}.mv_product_returns` holds every sales order line with the units and
refunds later returned against it. Neither Genie Agent can compute the rate alone: Customer Experience & Quality has
returns but no units sold, and Sales & Customers has units sold but no returns.

```sql
SELECT `Product line`,
       MEASURE(`Units sold`) AS units_sold,
       MEASURE(`Defect returned units`) AS defect_units,
       MEASURE(`Defect return rate`) AS defect_return_rate
FROM `{{catalog}}`.`{{schema}}`.mv_product_returns
WHERE `Subcategory` = 'Tents' AND `Purchase date` BETWEEN '2026-04-01' AND '2026-07-31'
GROUP BY `Product line`
ORDER BY defect_return_rate DESC
```

For per-store fit return rates, filter `Channel` IN ('Store', 'BOPIS'), because shipped online orders have no store.
````

### Page 4 | Sales per labor hour

````markdown
---
title: Sales per labor hour
description: Store labor productivity (SPLH) and labor cost % of sales. Combines in-store net sales from Sales with worked hours and labor cost from People, including the review trigger for low-productivity stores.
synonyms: SPLH; sales per labour hour; labor productivity; labour productivity; store productivity; labor cost % of sales; labor cost ratio; wage ratio
related_assets:
  - "table:mv_store_scorecard"
  - "table:store_labor_daily"
  - "table:sales_order_lines"
  - "agent:Ridgeline People & Store Operations"
  - "agent:Ridgeline Sales & Customers"
  - "page:Net sales"
  - "page:Store watchlist"
---
# Sales per labor hour (SPLH)

## Definition

**SPLH = in-store net sales / worked hours**, for the same stores and dates.

- In-store net sales: channel `Store` only, after discounts and before returns (see the Page "Net sales"). BOPIS, online and app orders are excluded, consistent with how Ridgeline reports store performance.
- Worked hours: `store_labor_daily.worked_hours` from time and attendance, including overtime.
- Compute at any level (store, region, company) by summing sales and hours first. Never average store SPLH values.

**Labor cost % of sales = labor cost / in-store net sales.** It moves with SPLH and with wage rates.

## Review trigger

A store whose SPLH is **more than 15% below its region's SPLH** for the same period gets a labor scheduling review
by store operations. Low SPLH together with high turnover is a sign of a store on the Store watchlist.

## Where it is computed

The metric view `{{catalog}}.{{schema}}.mv_store_scorecard` (store and month) holds both sides. Neither Genie
Agent can compute SPLH alone: Sales & Customers has no labor hours and People & Store Operations has no sales.

```sql
SELECT `Store`, `Region`,
       MEASURE(`Sales per labor hour`) AS splh,
       MEASURE(`Labor cost % of sales`) AS labor_cost_pct
FROM `{{catalog}}`.`{{schema}}`.mv_store_scorecard
WHERE `Year` = 2026
GROUP BY `Store`, `Region`
ORDER BY splh
LIMIT 10
```
````

### Page 5 | Store watchlist

````markdown
---
title: Store watchlist
description: Rule that puts a Ridgeline store on the watchlist for a joint review by operations, HR and Customer Insights. Entry needs high staff turnover and low store NPS over the trailing 12 months.
synonyms: watchlist; watch list; at-risk stores; problem stores; stores at risk; store review list; underperforming stores; struggling stores
related_assets:
  - "table:mv_store_scorecard"
  - "table:store_workforce_monthly"
  - "table:nps_survey_responses"
  - "agent:Ridgeline People & Store Operations"
  - "agent:Ridgeline Customer Experience & Quality"
  - "agent:Ridgeline Executive Insights"
  - "page:Sales per labor hour"
  - "page:Return rate"
source_url: "{{volume_url}}"
---
# Store watchlist

The store watchlist lists stores that need a **joint review by the regional director, the HR business partner and
Customer Insights**. Staffing, training and product availability are reviewed together.

## Entry rule

Evaluate on the **trailing 12 complete months** (as of 2026-12-10: 2025-12-01 to 2026-11-30). A store is on the
watchlist when **both** conditions hold:

1. **Annualized turnover of permanent employees at or above 60%**. Seasonal hires are excluded.
2. **Store purchase NPS below +25**, based on at least 100 responses.

The NPS threshold matches the review trigger in the NPS Program Methodology (CX-INS-002). One condition alone does
not put a store on the list.

## Supporting signals

Report these for every watchlist store, but do not use them to add or remove stores:

- Store conversion rate below 27%.
- Footwear fit return rate above the 6% target (Footwear Fitting Standard OPS-STD-021; see the Page "Return rate").
- Sales per labor hour more than 15% below the region (see the Page "Sales per labor hour").

## Exit rule

A store leaves the watchlist when both turnover and store NPS have been within the thresholds for three consecutive
months.

## How to compute

```sql
SELECT `Store`, `Region`,
       MEASURE(`Annualized turnover`) AS annualized_turnover,
       MEASURE(`Store NPS`) AS store_nps,
       MEASURE(`NPS responses`) AS nps_responses,
       MEASURE(`Conversion rate`) AS conversion_rate
FROM `{{catalog}}`.`{{schema}}`.mv_store_scorecard
WHERE `Month` BETWEEN '2025-12-01' AND '2026-11-01'
GROUP BY `Store`, `Region`
HAVING MEASURE(`Annualized turnover`) >= 0.60
   AND MEASURE(`Store NPS`) < 25
   AND MEASURE(`NPS responses`) >= 100
ORDER BY annualized_turnover DESC
```

Sources: People & Store Operations (turnover), Customer Experience & Quality (NPS), Sales & Customers (conversion).
````

### Page 6 | Holiday peak readiness

````markdown
---
title: Holiday peak readiness
description: Which holiday window applies to which question, and the four checks (inventory, inbound, staffing, replenishment) that rate each Ridgeline region Green, Amber or Red for the holiday peak.
synonyms: holiday readiness; peak readiness; holiday peak; peak season; holiday season; holiday 2026; Black Friday readiness; ready for the holidays
related_assets:
  - "table:inventory_snapshots"
  - "table:purchase_orders"
  - "table:employees"
  - "table:store_replenishment_shipments"
  - "agent:Ridgeline Executive Insights"
  - "agent:Ridgeline Supply Chain & Inventory"
  - "agent:Ridgeline People & Store Operations"
source_url: "{{volume_url}}"
---
# Holiday peak readiness

## Holiday windows

"Holiday" means different periods depending on the question. Use this table and state the window in the answer.

| Window | Dates (2026) | Use for | Source |
|---|---|---|---|
| Holiday selling season | 2026-11-01 to 2026-12-24 | Holiday sales and year-over-year comparison on the same dates | This Page |
| Extended holiday returns | Purchases 2026-11-01 to 2026-12-24, returnable until 2027-01-31 | Return eligibility | Memo CX-MEMO-2026-11 |
| Peak care staffing | Black Friday (2026-11-27) to 2027-01-15 | Customer care capacity and SLA | Playbook CX-OPS-010 |
| Seasonal hiring | Hire dates 10 October to 25 November | Seasonal hires compared with the prior year | This Page |
| Gift return peak | 2026-12-26 to 2027-01-15 | Returns workload | Memo CX-MEMO-2026-11 |

## Readiness checks per region

Peak subcategories are **Insulated Jackets** and **Ski Gloves & Mitts**. Each region is checked against its DC.

| # | Check | Pass when | Data |
|---|---|---|---|
| 1 | Inventory | DC weeks of supply for the peak subcategories at least **4.0** at the latest weekly snapshot | Supply Chain: inventory_snapshots, weeks of supply = SUM(on_hand_units) / SUM(avg_weekly_demand_units) |
| 2 | Inbound | If check 1 fails: open or in-transit PO lines for the peak subcategories with an ETA **on or before 2026-12-15** close the gap. Later ETAs do not count as holiday cover | Supply Chain: purchase_orders |
| 3 | Staffing | Seasonal hires in the region at least **90% of the prior year** in the seasonal hiring window | People: employees (is_seasonal_hire) |
| 4 | Replenishment | DC-to-store on-time rate at least **85%** over the last four weeks | Supply Chain: store_replenishment_shipments |

**Rating**: Green when all checks pass, Amber when one fails, Red when two or more fail. Name the failing checks,
the gap (units, weeks or hires) and the earliest date it can close.

Ridgeline Executive Insights can run all four checks in one Agent mode conversation, using Supply Chain & Inventory
and People & Store Operations. Customer care readiness follows the peak staffing rules of playbook CX-OPS-010.
````

### Page 7 | New store site selection criteria

````markdown
---
title: New store site selection criteria
description: How Ridgeline screens and ranks whitespace metros for a new store, using online demand from Sales and distance to the nearest store and DC.
synonyms: whitespace; white space; whitespace market; new store; next store; store expansion; expansion market; site selection; where to open a store
related_assets:
  - "table:metro_markets"
  - "table:sales_order_lines"
  - "table:distribution_centers"
  - "agent:Ridgeline Sales & Customers"
  - "agent:Ridgeline Supply Chain & Inventory"
---
# New store site selection criteria

Ridgeline opens stores where online demand proves the market and a DC can supply the store by truck.

## Screening criteria

Use the **trailing 12 complete months** of online demand (Online, Mobile App and BOPIS). A metro qualifies when all
of these hold:

1. **No Ridgeline store within 100 miles** (`metro_markets.nearest_store_distance_miles` > 100).
2. **At least 250,000 households.**
3. **Digital net sales of at least USD 1,800 per 1,000 households**.

Rank qualifying metros by digital net sales per 1,000 households.

## Supply check

A new store needs a DC **within 400 miles** (`metro_markets.nearest_dc_distance_miles`) for twice-weekly truck
replenishment. A qualifying metro beyond 400 miles stays on the list with the flag **needs DC solution**, for
example a re-assignment to another DC or a cross-dock.

`serving_dc_id` is the DC that ships the metro's online orders today. It can differ from the nearest DC, so check
both and say which one you used.

## Where the data is

- Online demand by metro: Ridgeline Sales & Customers (`sales_order_lines` joined to `metro_markets`).
- Distances and DCs: `metro_markets` and `distribution_centers`, in Ridgeline Sales & Customers and Ridgeline Supply Chain & Inventory.

```sql
SELECT m.metro_name, m.households, m.nearest_store_name, m.nearest_store_distance_miles,
       m.nearest_dc_id, m.nearest_dc_distance_miles,
       SUM(l.net_sales_amount) / (m.households / 1000) AS digital_sales_per_1k_households,
       m.nearest_dc_distance_miles > 400 AS needs_dc_solution
FROM `{{catalog}}`.`{{schema}}`.sales_order_lines l
JOIN `{{catalog}}`.`{{schema}}`.metro_markets m ON l.metro_id = m.metro_id
WHERE l.is_digital_channel
  AND l.order_date BETWEEN '2025-12-01' AND '2026-11-30'
  AND m.nearest_store_distance_miles > 100
  AND m.households >= 250000
GROUP BY ALL
HAVING digital_sales_per_1k_households >= 1800
ORDER BY digital_sales_per_1k_households DESC
```
````

**End of Unity Ontology setup | 2 metric views, 7 Pages, 5 SQL examples.**
