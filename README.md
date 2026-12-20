# Construction Contracting Analysis: US federal awards, FY2016-FY2025

An analysis of ten years of US federal construction contract awards, written the
way a contractor's analyst would use it: how big the market is, who buys, how
concentrated it is, where the work is, and what a realistic bid pipeline looks
like by project size.

**Dataset:** [USASpending.gov award data](https://www.usaspending.gov/) - official
open data published by the US Department of the Treasury, Bureau of the Fiscal Service
**Licence:** US federal government work, public domain (no restrictions on reuse)
**Scope:** contract award types A-D (definitions, purchase orders, delivery and
BPA orders), NAICS 23 "Construction", fiscal years 2016-2025. Fiscal year 2025
runs 1 October 2024 to 30 September 2025.

This is an analysis of public data. It is not the contract book of any employer,
and the figures describe the public dataset, not any company's results.

![Construction contracting dashboard](dashboard/contracting_dashboard.png)

## The questions

1. How has federal construction spending moved over ten years?
2. Which agencies award the money?
3. How concentrated is the market among contractors?
4. What does the award-size mix look like, in count and in value?
5. Where is the work performed?
6. Which construction sub-sectors take the money?

## What the data says

| Headline | Value |
| --- | --- |
| FY2025 construction obligations | **$51.1 billion** |
| Contracts awarded in FY2025 | **53,653** |
| Defense share of FY2025 value | **61.5%** ($31.4bn) |
| Growth since FY2016 | **+78%** (from $28.7bn) |
| Top 10 contractors' share | **20.7%** |
| Largest single contract | **$3.1bn** (BCCG, a joint venture) |
| Awards over $250m | **114 contracts = 22% of all value** |
| Contracts under $100k | **36.5% of count, 0.6% of value** |

- **Steady, non-cyclical growth.** Obligations rose from $28.7bn in FY2016 to
  $51.1bn in FY2025, about 6.6% a year. The only dip is FY2021.
- **One customer decides the market.** Defense awards $31.4bn of the $51.1bn
  (61.5%); Homeland Security (12.1%), Veterans Affairs (6.9%), the Interior
  Department (4.5%) and GSA (2.9%) follow. Any bid strategy starts with Defense
  sub-agencies: Army $14.6bn, Navy $12.8bn, Air Force $3.8bn.
- **The value sits in a handful of very large projects.** 114 awards above $250m
  are 0.2% of contracts but 22.2% of the money. At the other end, 36.5% of
  contracts are under $100k and together they are 0.6% of value - a lot of
  administrative work for very little revenue.
- **The contractor base is competitive.** The ten largest contractors take 20.7%
  of the value; the biggest, BCCG, takes 6.1%. No single firm dominates.
- **Commercial and institutional building is the core sub-sector** at $30.6bn
  (59.9% of value), then other heavy and civil engineering at $10.3bn and
  highway, street and bridge at $1.2bn.
- **Work concentrates in a few states:** Washington ($25.0bn), California
  ($24.3bn), Texas ($15.7bn), Florida ($14.3bn), Maryland ($12.0bn) and Virginia
  ($11.5bn). Place-of-performance totals can overlap where one award covers
  several states, so they are read as concentration, not as a share of the total.

## Charts

| File | What it shows |
| --- | --- |
| `charts/fy_trend.png` | Obligations by fiscal year, FY2016-FY2025 |
| `charts/agencies.png` | Awarding agencies, FY2025 |
| `charts/size_mix.png` | Share of value by award size band |
| `charts/states.png` | Place of performance by state |
| `charts/naics.png` | Construction sub-sectors by value |
| `charts/recipients.png` | Largest contractors by value won |
| `dashboard/contracting_dashboard.png` | One-page dashboard with KPIs and six charts |

## Method

1. **Fetch** aggregate tables from the public USASpending API with `fetch_data.py`:
   obligations by fiscal year, by awarding agency and sub-agency, by contractor,
   by NAICS and PSC, by place-of-performance state, plus award counts and
   obligations in six award-size bands.
2. **Analyse:** growth rates, agency and contractor shares, value-versus-count
   mix by award size, state concentration and sub-sector split.
3. **Present:** one PNG per question plus a dashboard page.

The API is public and needs no key. `fetch_data.py` re-creates every file in
`data/` from scratch, so the whole analysis is reproducible.

## Run it

```bash
pip install -r requirements.txt
python fetch_data.py       # pulls the aggregates into data/ (~1 minute)
python analysis.py         # writes outputs/*.csv, outputs/kpis.json and charts/*.png
python make_dashboard.py   # writes dashboard/contracting_dashboard.png
```

## Files

```
fetch_data.py       USASpending API pull, no key required
analysis.py         metrics, result tables, charts
make_dashboard.py   one-page dashboard renderer
data/               the fetched aggregate tables (small, committed)
outputs/            tidy result tables and kpis.json
charts/             one PNG per chart
dashboard/          the dashboard page
```

## Credit

Data: USASpending.gov, published by the US Department of the Treasury's Bureau
of the Fiscal Service as open government data (public domain). All code, charts
and wording in this repository are original work written for this project.

Author: Mohamed Abdelmjeed
