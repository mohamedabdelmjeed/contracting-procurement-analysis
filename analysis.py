"""US federal construction contracting analysis - USASpending public data.

Builds tidy tables in outputs/ and one PNG per chart in charts/.
Run:  python analysis.py --data-dir data --out-dir outputs
"""
from __future__ import annotations

import argparse
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

PALETTE = ["#1f4e79", "#2e75b6", "#8faadc", "#c55a11", "#f4b183", "#548235"]
plt.rcParams.update({
    "figure.dpi": 130, "font.size": 9, "axes.titlesize": 10,
    "axes.titleweight": "bold", "axes.edgecolor": "#bbbbbb",
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.7,
})


def load_category(path: str, limit: int | None = None) -> pd.DataFrame:
    data = json.load(open(path))
    raw = pd.DataFrame(data["results"])
    df = raw[["name", "amount"]].copy()
    if "code" in raw.columns:
        df["code"] = raw["code"]
    df["name"] = [n if isinstance(n, str) and n.strip() else "Uncoded" for n in df["name"]]
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    df = df.dropna(subset=["amount"]).sort_values("amount", ascending=False)
    return df.head(limit) if limit else df


def analyse(data_dir: str, out_dir: str) -> dict:
    os.makedirs(out_dir, exist_ok=True)
    trend = pd.read_csv(os.path.join(data_dir, "fy_trend.csv"))
    trend["obligations"] = pd.to_numeric(trend["obligations"])
    total_fy = float(trend.loc[trend["fiscal_year"] == 2025, "obligations"].iloc[0])

    agencies = load_category(os.path.join(data_dir, "cat_awarding_agency.json"), 10)
    agencies["share"] = agencies["amount"] / total_fy
    subagencies = load_category(os.path.join(data_dir, "cat_awarding_subagency.json"), 10)
    subagencies["share"] = subagencies["amount"] / total_fy
    recipients = load_category(os.path.join(data_dir, "cat_recipient.json"), 15)
    recipients["share"] = recipients["amount"] / total_fy
    naics = load_category(os.path.join(data_dir, "cat_naics.json"), 10)
    naics["share"] = naics["amount"] / total_fy
    psc = load_category(os.path.join(data_dir, "cat_psc.json"), 10)
    psc["share"] = psc["amount"] / total_fy

    geo = pd.DataFrame(json.load(open(os.path.join(data_dir, "geo_state.json")))["results"])
    geo = geo.sort_values("aggregated_amount", ascending=False).head(15)
    geo = geo.rename(columns={"display_name": "state", "aggregated_amount": "obligations"})
    geo["share"] = geo["obligations"] / total_fy

    buckets = pd.read_csv(os.path.join(data_dir, "size_buckets.csv"))
    labels = ["Under $100k", "$100k-$1m", "$1m-$10m", "$10m-$50m", "$50m-$250m", "Over $250m"]
    if len(buckets) == len(labels):
        buckets["bucket"] = labels
    buckets["share_value"] = buckets["obligations"] / buckets["obligations"].sum()
    buckets["share_count"] = buckets["awards"] / buckets["awards"].sum()

    growth = float(total_fy / trend["obligations"].iloc[0] - 1)
    cagr = float((total_fy / trend["obligations"].iloc[0]) ** (1 / (len(trend) - 1)) - 1)

    kpis = {
        "fy2025_obligations": total_fy,
        "fy2025_awards": int(buckets["awards"].sum()),
        "fy2016_obligations": float(trend["obligations"].iloc[0]),
        "growth_since_2016": growth,
        "cagr": cagr,
        "dod_share": float(agencies.iloc[0]["share"]),
        "top_agency": str(agencies.iloc[0]["name"]),
        "top10_recipient_share": float(recipients.head(10)["share"].sum()),
        "top_recipient": str(recipients.iloc[0]["name"]),
        "top_recipient_value": float(recipients.iloc[0]["amount"]),
        "mega_award_share": float(buckets.loc[buckets["bucket"] == "Over $250m", "share_value"].iloc[0]),
        "mega_award_count": int(buckets.loc[buckets["bucket"] == "Over $250m", "awards"].iloc[0]),
        "small_award_share_count": float(buckets.loc[buckets["bucket"] == "Under $100k", "share_count"].iloc[0]),
        "top_state": str(geo.iloc[0]["state"]),
        "top_state_obligations": float(geo.iloc[0]["obligations"]),
        "top_naics": str(naics.iloc[0]["name"]),
        "top_naics_share": float(naics.iloc[0]["share"]),
    }

    trend.to_csv(os.path.join(out_dir, "trend.csv"), index=False)
    agencies.to_csv(os.path.join(out_dir, "agencies.csv"), index=False)
    subagencies.to_csv(os.path.join(out_dir, "subagencies.csv"), index=False)
    recipients.to_csv(os.path.join(out_dir, "recipients.csv"), index=False)
    naics.to_csv(os.path.join(out_dir, "naics.csv"), index=False)
    psc.to_csv(os.path.join(out_dir, "psc.csv"), index=False)
    geo.to_csv(os.path.join(out_dir, "states.csv"), index=False)
    buckets.to_csv(os.path.join(out_dir, "size_buckets.csv"), index=False)
    with open(os.path.join(out_dir, "kpis.json"), "w") as fh:
        json.dump(kpis, fh, indent=2)
    return {"kpis": kpis, "trend": trend, "agencies": agencies, "subagencies": subagencies,
            "recipients": recipients, "naics": naics, "psc": psc, "geo": geo,
            "buckets": buckets}


def charts(res, chart_dir):
    os.makedirs(chart_dir, exist_ok=True)
    t = res["trend"]
    fig, ax = plt.subplots(figsize=(8, 3.4))
    ax.plot(t["fiscal_year"], t["obligations"] / 1e9, marker="o", color=PALETTE[0], linewidth=2)
    ax.set_title("Federal construction contract obligations by fiscal year")
    ax.set_ylabel("USD billions"); ax.set_xlabel("Fiscal year")
    fig.tight_layout(); fig.savefig(f"{chart_dir}/fy_trend.png"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(6.5, 4))
    a = res["agencies"].head(8).iloc[::-1]
    ax.barh(a["name"], a["amount"] / 1e9, color=PALETTE[1])
    ax.set_title("Awarding agencies (fiscal year 2025)")
    ax.set_xlabel("Obligations (USD billions)")
    fig.tight_layout(); fig.savefig(f"{chart_dir}/agencies.png"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(6, 4))
    b = res["buckets"]
    ax.bar(b["bucket"], b["share_value"] * 100, color=PALETTE[3])
    ax.set_title("Share of contract value by award size")
    ax.set_ylabel("% of total value")
    ax.tick_params(axis="x", rotation=25, labelsize=7.5)
    fig.tight_layout(); fig.savefig(f"{chart_dir}/size_mix.png"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(6, 4))
    s = res["geo"].head(10).iloc[::-1]
    ax.barh(s["state"], s["obligations"] / 1e9, color=PALETTE[1])
    ax.set_title("Where the work is performed (top 10 states)")
    ax.set_xlabel("Obligations (USD billions)")
    fig.tight_layout(); fig.savefig(f"{chart_dir}/states.png"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(6.5, 4))
    n = res["naics"].head(8).iloc[::-1]
    ax.barh([x[:38] for x in n["name"]], n["amount"] / 1e9, color=PALETTE[2])
    ax.set_title("Construction sub-sectors by value")
    ax.set_xlabel("Obligations (USD billions)")
    fig.tight_layout(); fig.savefig(f"{chart_dir}/naics.png"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(6.5, 4))
    r = res["recipients"].head(10).iloc[::-1]
    ax.barh([x[:34] for x in r["name"]], r["amount"] / 1e9, color=PALETTE[3])
    ax.set_title("Largest contractors by value won")
    ax.set_xlabel("Obligations (USD billions)")
    fig.tight_layout(); fig.savefig(f"{chart_dir}/recipients.png"); plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", default="data")
    ap.add_argument("--out-dir", default="outputs")
    ap.add_argument("--chart-dir", default="charts")
    args = ap.parse_args()
    res = analyse(args.data_dir, args.out_dir)
    charts(res, args.chart_dir)
    print(json.dumps(res["kpis"], indent=2))
    print(res["agencies"].head(6).to_string(index=False))
    print(res["recipients"].head(6).to_string(index=False))
    print(res["geo"].head(6)[["state", "obligations", "share"]].to_string(index=False))
    print(res["buckets"].to_string(index=False))


if __name__ == "__main__":
    main()
