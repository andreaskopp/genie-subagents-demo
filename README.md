# Databricks Genie Subagents and Unity Ontology for Ridgeline Outdoor Co.

A ready-to-deploy demo for [Genie Agents as subagents](https://docs.databricks.com/aws/en/genie-agents/set-up#add-genie-agents-as-subagents) (Beta).
A parent agent, **Ridgeline Executive Insights**, delegates to four domain agents built on synthetic but realistic data
for a fictional US outdoor retailer (62 stores, 7 DCs, 32 global suppliers, web and app channels).

[**Add Unity Ontology**](#add-unity-ontology-optional) to give Genie One shared business definitions and rules.
For example, the *Store watchlist* Page defines when a store needs review, and a metric view calculates
employee turnover and store Net Promoter Score (NPS) from the same data the subagents use.

```mermaid
flowchart TD
    P["Ridgeline Executive Insights<br/>(parent, subagents only)"]
    P --> S["Sales & Customers<br/>sales, traffic, customers, metros"]
    P --> C["Supply Chain & Inventory<br/>POs, inventory, DC shipments, disruptions"]
    P --> X["Customer Experience & Quality<br/>cases, returns, NPS + policy docs volume"]
    P --> H["People & Store Operations<br/>workforce, turnover, labor"]
```

## Fast track

One script deploys 18 tables, a documents volume and five agents in about 10 minutes. You need the
[Databricks CLI](https://docs.databricks.com/aws/en/dev-tools/cli/install) 1.21 or later, Bash, Python 3
(standard library only), a workspace with serverless compute and *Subagents in Genie Agents* enabled,
a SQL warehouse you can use, and a catalog where you can create a schema. Running the demo incurs
compute and storage charges.

**Use two dedicated schema names.** For a first deployment, pick an unused `BUNDLE_VAR_schema` and make sure
`<schema>_staging` is also unused. Setup deletes the entire staging schema. `scripts/destroy.sh` deletes both
schemas and **everything in them**, including anything you add later.

Use an existing CLI profile (`databricks auth profiles`) or create one with
`databricks auth login --host https://<workspace-url> --profile ridgeline`. From the repository root:

```bash
cp demo.env.example demo.env
# Edit demo.env: set your profile, catalog, schema and SQL warehouse ID.
scripts/deploy.sh
```

Open **Ridgeline Executive Insights** from the links the script prints, switch to **Agent mode** and try the
[demo script](#demo-script). Genie indexes the documents in the background, so document questions work 7 to 30 minutes
after the first deploy.

### Add Unity Ontology (optional)

After deploying the subagents, use **Genie Code** in the same workspace with **Unity Ontology** enabled.

1. Attach [ridgeline_unity_ontology.md](ontology/ridgeline_unity_ontology.md) to a new Genie Code chat. On GitHub, choose **Download raw file**.
2. Send **“Refer to the instructions in the attached file.”**
3. Confirm the proposed schema, domain and five agents. Certification is optional.

Genie Code creates or reuses two metric views and seven Pages. New Pages stay in draft.
It links Pages to tables, metric views, Genie Agents and document sources.
You can link Pages to one another manually. Both demos work without those links.

As the draft owner, ask **Genie One** *“Which Ridgeline stores are on the watchlist, and why?”*
Check that Genie One cites *Store watchlist* and flags Indianapolis, Orlando, Sacramento, Houston Galleria and Las Vegas.

#### Compare a custom agent with and without Unity Ontology

Run `uv sync --locked --group notebook` from the repository root with [uv](https://docs.astral.sh/uv/) and Python 3.12.
Open [the comparison notebook](ontology/ontology_agent_demo.ipynb) locally in VS Code or Jupyter, select the
repository’s `.venv` kernel, choose a Unity Gateway chat model in the first cell and run all cells.

The notebook reuses `demo.env`. Your profile needs access to the Pages, demo data, SQL warehouse,
Genie One MCP service and model. It executes generated SQL and incurs compute and model charges.
Set `PAIRS = 5` to compare repeatability. Scores use the stores returned by SQL.

### Clean up

If you added Unity Ontology, use the setup summary to remove only the Pages and links you created.
Review any new account-wide domain and tag separately. Run `scripts/destroy.sh` to remove the base demo,
including all metric views in the demo schema. It leaves Ontology Pages and domains in place.

## Demo script

Use the parent agent in **Agent mode** (subagents only work there). Ask for a map and Genie renders a point map when the
result has latitude and longitude. The numbers are the same in every workspace; the wording of answers varies.

![Stores by 2026 year-to-date net sales](docs/store_map_example.png)

### Single subagent (delegation)

| Question | Routed to | Expected result |
|---|---|---|
| Map our stores by 2026 year-to-date net sales | Sales | Point map with one marker per store, shaded by year-to-date net sales |
| Which suppliers had the worst on-time delivery in 2026? Show them on a world map | Supply Chain | Dhaka Riverbend 79.3%, Chattogram Knitwear 80.3%, Ningbo Polar 81.5%; best Dolomiti Climbing Gear 95.9% |
| Are P1 support cases meeting the SLA target from our escalation playbook? | Customer Experience (docs + data) | Playbook: 24h resolution, 95% attainment goal; actual 2026 P1 attainment 93.5%, below goal, weakest Jul and Nov |
| Does the holiday 2026 extended return window cover TrailPeak tents, and until when? | Customer Experience (docs) | Yes, until 2027-01-31; tents bought 2026-04-01 to 07-31 can be returned at any time under QIR-2026-014; cites the memo and QIR |
| Which 10 stores had the highest employee turnover in 2026? Show them on a map | People | Indianapolis and Orlando above 100%, then Sacramento, Houston Galleria, Las Vegas (75%+); next store about 60% |
| What was our marketing spend ROI last quarter? | none | Parent says no agent covers marketing spend and offers related sales data |

### Multiple subagents (reasoning across domains)

| Question | Routed to | Expected result |
|---|---|---|
| Why did Pacific Northwest sales drop in Q3 2026, and did the demand disappear or move online? | Sales, Supply Chain (often CX, People) | Store sales USD 8.57M to 7.30M (-14.8%) with flat traffic and conversion 31.2% to 26.5%; cause: Tacoma WMS cutover (stockouts, 50-68% on-time); digital +60% recovered about 60% of the loss, total PNW -4.8% |
| How big is the TrailPeak tent problem, what caused it and what did it cost us? | CX, Supply Chain, Sales | About 3,300 defective returns, USD 1.16M defect refunds (1.7M all TrailPeak refunds), QC rejects 9%; adhesive change at Dongguan Apex without notification (QIR-2026-014); finance estimate USD 1.45M; supplier credit per QIR |
| Do stores with high employee turnover have worse customer experience and sales performance? | People, CX, Sales | The five problem stores: turnover 86%, NPS about +11, conversion 23.6% and about 30% lower sales per visitor; other stores show no such link |
| Where should we open our next store? | Sales, Supply Chain | Raleigh-Durham (USD 1.8M online, 2,204 per 1k households, 130 mi to Charlotte, 352 mi to Atlanta DC), then Nashville and Kansas City (446 mi to nearest DC, Dallas) |
| Are we ready for the holiday peak in the Mountain West? | Supply Chain, Sales, People (often CX) | Demand on last year's pace; Salt Lake City DC at 1.5 weeks of supply for insulated jackets and ski gloves; 71 open Ningbo PO lines (USD 2.3M) arrive 2026-12-20 to 2027-02-08; seasonal hires down 43% |
| Give me an executive briefing for Q3 2026 with the top 3 issues and their root causes | all four | Q3 net sales USD 75.7M (+5.4% YoY); issues: Tacoma cutover, TrailPeak defect, care SLA drop in Jul-Aug (P2-P4 attainment about 73%) |

Routing tests worth showing: "Which suppliers have the highest QC reject rates?" (Supply Chain only, not CX) and
"Where are we late?" (ambiguous: suppliers, store deliveries or customer orders).

## What gets deployed

| Agent | Sources |
|---|---|
| Ridgeline Executive Insights | the four agents below as subagents, each with routing guidance |
| Ridgeline Sales & Customers | sales_order_lines, store_daily_traffic, customers, metro_markets, products, stores |
| Ridgeline Supply Chain & Inventory | purchase_orders, inventory_snapshots, store_replenishment_shipments, supply_chain_disruptions, suppliers, distribution_centers, metro_markets, products, stores |
| Ridgeline Customer Experience & Quality | customer_support_cases, product_returns, nps_survey_responses, products, stores + volume `cx_knowledge_docs` (15 files) |
| Ridgeline People & Store Operations | store_workforce_monthly, employees, store_labor_daily, stores |

The schema (default `ridgeline_outdoor`) holds 18 tables with about 7.4 million rows, 2025-01-01 to 2026-12-10:

| Domain | Tables (rows) |
|---|---|
| Shared | stores (62), products (378), metro_markets (132) |
| Sales | sales_order_lines (4.1M), customers (300k), store_daily_traffic (44k) |
| Supply chain | purchase_orders (47k), inventory_snapshots (2.3M, weekly), store_replenishment_shipments (12k), supply_chain_disruptions (16), suppliers (32), distribution_centers (7) |
| Customer experience | customer_support_cases (142k), product_returns (317k), nps_survey_responses (68k) |
| People | employees (4.4k), store_workforce_monthly (1.5k), store_labor_daily (44k) |

Stores, DCs, suppliers (world), metros and customers all carry `latitude` and `longitude` for maps. The volume
`cx_knowledge_docs` holds the return policy, holiday 2026 returns memo, warranty, loyalty terms (DOCX), care SLA
playbook, NPS methodology, two quality incident reports, footwear fitting standard, five product guides and an FAQ (MD).

The metadata is written for Genie and lives in Unity Catalog (from `metadata/uc_metadata.yaml`):
- Table comments state purpose, grain, coverage, keys and how to compute the main KPI.
- Column comments state meaning, unit, exact categorical values, aggregation rule and synonyms.
- 18 primary keys and 30 foreign keys, which Genie turns into join relationships.
- Facts carry `region`, `store_name`, category and month columns, so most questions need no joins.

Each domain agent adds a routing description, entity matching and synonyms on categorical
columns, hidden technical columns, KPI SQL expressions, 5-6 example queries, one short text instruction, sample
questions and benchmarks.

### Evaluate the parent agent

Open **Ridgeline Executive Insights → Benchmarks**, select **Agent mode** and run the questions after Genie
has indexed the documents. Review the answers and evidence in **Evaluations**. The [15 parent benchmarks](genie/agents/parent.yaml#L62)
are separate from the sample questions and the demo script:

- **One subagent (5):** promotion margins, holiday purchase orders, seasonal staffing, customer satisfaction and e-bike returns.
- **Two subagents (5):** staffing relative to traffic, refunds per sales dollar, jacket availability, replenishment versus backorders and potential goodwill credits.
- **Three or four subagents (5):** footwear fitting standards, TrailPeak quality trends, store costs, returns workload and a four-domain regional comparison.

All 15 questions have written grading criteria. The e-bike scenario relies on policy documents alone.
The other 14 include reference SQL, and two of those also require document citations: the goodwill credit
calculation and the footwear standards review. Reference SQL gives the judge a comparison, not the parent
direct access to tables. The `domains` and `documents` lists are for reviewers, not routing instructions.
See [how Genie rates benchmarks](https://docs.databricks.com/aws/en/genie-agents/monitor#benchmarks).

For an existing deployment, save any benchmarks you added in the UI before running `scripts/deploy.sh --agents-only`.
Redeploying replaces the agent configuration, including its benchmarks.

### Planted storylines

| # | Story | Signal in the data |
|---|---|---|
| 1 | Tacoma DC WMS cutover, 2026-07-06 to 08-23 | PNW in-store net sales Q3 -14.8% YoY (other regions +0.9% to +8.8%); Tacoma replenishment on-time 50% (others 96%), fill rate 74%; PNW store stockouts 20.8% vs 3.2%; 70% of PNW online orders shipped from Reno, 69% late; PNW digital +60%; disruption SCD-2026-005 |
| 2 | TrailPeak tent seam-tape defect (supplier Dongguan Apex) | QC rejects 9.1% vs 1.5%; 23.3% of 14,316 units sold Apr-Jul returned defective; USD 1.16M defect refunds; root cause and remedy in QIR-2026-014 |
| 3 | High turnover in 5 stores (Indianapolis, Orlando, Sacramento, Houston Galleria, Las Vegas) | Turnover 86% vs 38%; store NPS +11 vs +44; footwear fit returns 12.0% vs 4.7%; conversion 23.6% vs 31.2% |
| 4 | Expansion whitespace | Raleigh-Durham, Nashville, Kansas City lead online sales per 1,000 households with no store within 100 miles |
| 5 | Holiday 2026 readiness, Mountain West | Salt Lake City DC weeks of supply 1.5 (other DCs 6.5) for insulated jackets and ski gloves; 71 late Ningbo Polar Textiles PO lines (USD 2.3M) due from 2026-12-20; Mountain West seasonal hires 41 vs 72 |

## Deployment details

The repo is a Declarative Automation Bundle. `scripts/deploy.sh` checks the settings and the login, then deploys it in
two steps, because a Genie agent can only be created once its tables exist:
1. Target `data`: the serverless job "Ridgeline demo setup", which the script runs right away (about 7 minutes).
2. Target `agents`: the four domain agents, then the parent wired to them.

| Job task | What it does |
|---|---|
| `generate_data` | Creates the schema and the 18 tables (deterministic, so every workspace gets the same numbers) |
| `apply_metadata` | Table and column comments, primary and foreign keys, tags |
| `upload_documents` | Creates the volume and writes the 15 documents into it |
| `validate_data` | Integrity checks; fails if any storyline number differs from `validation/expected.json` |
| `validate_agent_sql` | Runs examples, SQL snippets and benchmark reference SQL across all five agents. It does not run or score Genie responses. |

Good to know:
- Reruns overwrite the 18 demo tables and matching document files. Deploy and destroy stop if either existing
  schema is not owned by the current user or lacks the expected Ridgeline schema comment. `--yes` skips only the
  confirmation, never these checks. Use `--agents-only` to update agents without rebuilding data.
- `demo.env` holds standard bundle settings (`DATABRICKS_CONFIG_PROFILE`, `BUNDLE_VAR_*`). You can also export them and
  run the `databricks bundle` commands yourself, for example in CI.
- Both scripts take another settings file as an argument (`scripts/deploy.sh prod.env`) and need bash (macOS, Linux,
  or WSL / Git Bash on Windows).
- Document questions need Lakebase, `ai_parse_document` and Foundation Model APIs in the workspace region.

Share the demo: grant `USE CATALOG` on the catalog plus `USE SCHEMA`, `SELECT` and `READ VOLUME` on the schema, and share
all five agents with at least CAN RUN. The parent can only call subagents the user can access.

Change an agent: edit `genie/agents/<agent>.yaml`, run `uv run python -m genie.build render`, then
`scripts/deploy.sh --agents-only`. A deploy overwrites edits made in the UI, so copy UI changes into the YAML first.

## Development

For local development, use Python 3.12 and [uv](https://docs.astral.sh/uv/). The lockfile uses public PyPI.
You can run the tests and render the agent definitions without Databricks credentials:

```bash
uv sync --locked
uv run python -m unittest discover -s tests
uv run python -m genie.build render          # rewrites resources/agents.genie_spaces.yml
uv run python -m docs_volume.build_docs      # previews the documents in docs_volume/out/
```

These commands connect to your workspace using `demo.env`:

```bash
uv run python -m datagen.generate            # all tables, about 5 minutes on serverless
uv run python -m metadata.apply_metadata     # comments, keys, tags (rerun after every generate)
uv run python -m validation.run_validation   # storyline checks, rewrites validation/expected.json
uv run python -m genie.build validate        # checks examples, SQL snippets and benchmark reference SQL
uv run python -m validation.run_agent_demos  # demo questions via the Agent mode API -> validation/agent_runs/
```

Generation is deterministic, so reruns reproduce the same numbers. The optional demo runner uses the
[Agent mode API](https://docs.databricks.com/api/genie/v1/agent-mode-create-response).
It saves answers as Markdown. Use the Genie UI for maps.

## Repository

| Path | Purpose |
|---|---|
| `scripts/`, `demo.env.example` | `deploy.sh`, `destroy.sh` and the settings template |
| `schema_guard.py` | Shared checks for the demo and staging schemas |
| `databricks.yml`, `resources/` | bundle with targets `data` and `agents`: the setup job and the generated agent resources |
| `jobs/run_step.py` | entry point for the setup job tasks |
| `datagen/` | reference data (real city coordinates), storyline parameters (`story.py`) and the generator |
| `metadata/` | `uc_metadata.yaml` (types, comments, keys, tags) and `apply_metadata.py` |
| `docs_volume/` | document content and the PDF/DOCX/MD builder |
| `genie/` | agent definitions in `agents/*.yaml`; `build.py` turns them into bundle resources |
| [`ontology/`](ontology/) | Optional Unity Ontology setup and custom agent comparison notebook |
| `validation/` | data checks, `expected.json` and the Agent mode demo runner |

## License

This project is licensed under the [Apache License, Version 2.0](LICENSE).
