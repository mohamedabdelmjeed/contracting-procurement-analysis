"""Pull US federal construction contract data from the public USASpending API.

Source : https://api.usaspending.gov  (official open data of the US Treasury,
         Bureau of the Fiscal Service; US federal government work, public domain)
Filters: contract award types A-D, NAICS 23 (Construction), fiscal years as
         noted. FY2025 = 1 Oct 2024 - 30 Sep 2025.
Run:  python fetch_data.py
"""
from __future__ import annotations

import json
import os
import time
import urllib.request

BASE = "https://api.usaspending.gov/api/v2/search/"
OUT = "data"
FY = {"start": "2024-10-01", "end": "2025-09-30"}


def post(path: str, payload: dict) -> dict:
    req = urllib.request.Request(
        BASE + path, data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", "User-Agent": "portfolio-analysis/1.0"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.loads(resp.read().decode())


def filters(start: str = FY["start"], end: str = FY["end"], **extra) -> dict:
    f = {"award_type_codes": ["A", "B", "C", "D"],
         "naics_codes": ["23"],
         "time_period": [{"start_date": start, "end_date": end}]}
    f.update(extra)
    return f


def main() -> None:
    os.makedirs(OUT, exist_ok=True)

    rows = []
    for year in range(2016, 2026):
        start, end = f"{year-1}-10-01", f"{year}-09-30"
        d = post("spending_over_time/", {"filters": filters(start, end), "group": "fiscal_year"})
        rows.append({"fiscal_year": int(d["results"][0]["time_period"]["fiscal_year"]),
                     "obligations": float(d["results"][0]["aggregated_amount"])})
        time.sleep(0.4)
    with open(f"{OUT}/fy_trend.csv", "w") as fh:
        fh.write("fiscal_year,obligations\n")
        for r in rows:
            fh.write(f"{r['fiscal_year']},{r['obligations']}\n")

    for cat, limit in (("awarding_agency", 20), ("awarding_subagency", 20),
                       ("recipient", 25), ("naics", 15), ("psc", 15)):
        d = post(f"spending_by_category/{cat}",
                 {"filters": filters(), "category": cat, "limit": limit, "page": 1})
        with open(f"{OUT}/cat_{cat}.json", "w") as fh:
            json.dump(d, fh, indent=1)
        time.sleep(0.4)

    geo = post("spending_by_geography/", {"filters": filters(), "scope": "place_of_performance",
                                          "geo_layer": "state", "spending_level": "awards"})
    with open(f"{OUT}/geo_state.json", "w") as fh:
        json.dump(geo, fh, indent=1)

    buckets = [("Under $100k", 0, 100000), ("$100k-$1m", 100000, 1000000),
               ("$1m-$10m", 1000000, 10000000), ("$10m-$50m", 10000000, 50000000),
               ("$50m-$250m", 50000000, 250000000), ("Over $250m", 250000000, None)]
    with open(f"{OUT}/size_buckets.csv", "w") as fh:
        fh.write("bucket,awards,obligations\n")
        for name, lo, hi in buckets:
            amt = [{"lower_bound": lo}] if hi is None else [{"lower_bound": lo, "upper_bound": hi}]
            count = post("spending_by_award_count/", {"filters": filters(award_amounts=amt)})
            over = post("spending_over_time/", {"filters": filters(award_amounts=amt),
                                                "group": "fiscal_year"})
            obligations = sum(float(r["aggregated_amount"]) for r in over.get("results", []))
            fh.write(f'"{name}",{count["results"]["contracts"]},{obligations}\n')
            time.sleep(0.4)

    print("done")


if __name__ == "__main__":
    main()
