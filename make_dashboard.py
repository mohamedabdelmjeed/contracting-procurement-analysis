"""Render the one-page contracting dashboard PNG from outputs/ written by analysis.py."""
from __future__ import annotations

import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import Rectangle

NAVY, BLUE, LIGHT, ORANGE, GREY = "#1f3864", "#2e75b6", "#8faadc", "#c55a11", "#595959"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "axes.edgecolor": "#c9c9c9",
    "axes.labelcolor": "#404040", "axes.labelsize": 8.5, "axes.titlesize": 10,
    "axes.titleweight": "bold", "axes.titlecolor": NAVY, "axes.titlepad": 6,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": "#ececec", "grid.linewidth": 0.8, "xtick.color": "#595959",
    "ytick.color": "#595959", "xtick.labelsize": 8, "ytick.labelsize": 8,
})

OUT = "outputs"
k = json.load(open(f"{OUT}/kpis.json"))
trend = pd.read_csv(f"{OUT}/trend.csv")
agencies = pd.read_csv(f"{OUT}/agencies.csv")
recipients = pd.read_csv(f"{OUT}/recipients.csv")
states = pd.read_csv(f"{OUT}/states.csv")
naics = pd.read_csv(f"{OUT}/naics.csv")
buckets = pd.read_csv(f"{OUT}/size_buckets.csv")

fig = plt.figure(figsize=(17, 10.5), dpi=150)
fig.patch.set_facecolor("white")
fig.add_artist(Rectangle((0, 0.902), 1, 0.098, transform=fig.transFigure,
                         facecolor=NAVY, edgecolor="none"))
fig.text(0.028, 0.955, "CONSTRUCTION CONTRACTING PERFORMANCE", color="white",
         fontsize=23, fontweight="bold", va="center")
fig.text(0.028, 0.921, "US federal construction contract awards, fiscal years 2016-2025   |   "
         "public data: USASpending.gov (public domain)", color="#c9d6ea", fontsize=10.5,
         va="center")
fig.text(0.972, 0.938, "Data analysis portfolio project", color="#c9d6ea", fontsize=10,
         ha="right", va="center")

cards = [
    ("FY2025 obligations", f"${k['fy2025_obligations']/1e9:,.1f}b"),
    ("Contracts awarded", f"{k['fy2025_awards']:,}"),
    ("Defense share", f"{k['dod_share']*100:.0f}%"),
    ("Growth since FY2016", f"+{k['growth_since_2016']*100:.0f}%"),
    ("Top 10 contractors", f"{k['top10_recipient_share']*100:.0f}%"),
]
left, width, gap = 0.028, 0.18, 0.009
for i, (label, value) in enumerate(cards):
    x = left + i * (width + gap)
    fig.add_artist(Rectangle((x, 0.782), width, 0.09, transform=fig.transFigure,
                             facecolor="#f2f6fb", edgecolor="#d7e2f0"))
    fig.text(x + 0.012, 0.853, label.upper(), color=GREY, fontsize=8.2, va="center")
    fig.text(x + 0.012, 0.807, value, color=NAVY, fontsize=16.5, fontweight="bold", va="center")

gs = fig.add_gridspec(4, 2, left=0.152, right=0.678, top=0.755, bottom=0.075,
                      height_ratios=[1.15, 1, 1, 0.85], hspace=0.85, wspace=0.62)

ax = fig.add_subplot(gs[0, :])
ax.plot(trend["fiscal_year"], trend["obligations"] / 1e9, marker="o", color=BLUE, linewidth=2.2)
ax.fill_between(trend["fiscal_year"], trend["obligations"] / 1e9, color=LIGHT, alpha=0.4)
ax.set_title("Construction contract obligations by fiscal year: +78% in a decade")
ax.set_ylabel("USD billions")
ax.set_xticks(trend["fiscal_year"])

ax = fig.add_subplot(gs[1, 0])
a = agencies.head(7).iloc[::-1]
ax.barh([n.replace("Department of ", "Dept. of ")[:26] for n in a["name"]],
        a["amount"] / 1e9, color=BLUE)
ax.set_title("Awarding agencies, FY2025")
ax.set_xlabel("USD billions")

ax = fig.add_subplot(gs[1, 1])
ax.bar(buckets["bucket"], buckets["share_value"] * 100, color=ORANGE)
ax.set_title("Share of contract value by award size")
ax.set_ylabel("% of total value")
ax.tick_params(axis="x", rotation=30, labelsize=7.2)

ax = fig.add_subplot(gs[2, 0])
s = states.head(8).iloc[::-1]
ax.barh(s["state"], s["obligations"] / 1e9, color=BLUE)
ax.set_title("Where the work is performed")
ax.set_xlabel("USD billions")

ax = fig.add_subplot(gs[2, 1])
r = recipients.head(8).iloc[::-1]
ax.barh([n[:26] for n in r["name"]], r["amount"] / 1e9, color=ORANGE)
ax.set_title("Largest contractors, FY2025")
ax.set_xlabel("USD billions")

ax = fig.add_subplot(gs[3, :])
n = naics[naics["name"] != "Uncoded"].head(6).iloc[::-1]
ax.barh([x[:38] for x in n["name"]], n["amount"] / 1e9, color=LIGHT, edgecolor=BLUE)
ax.set_title("Construction sub-sectors by value (NAICS)")
ax.set_xlabel("USD billions")

fig.add_artist(Rectangle((0.712, 0.075), 0.26, 0.68, transform=fig.transFigure,
                         facecolor="#f7f9fc", edgecolor="#dbe4f0"))
fig.text(0.727, 0.727, "WHAT THE NUMBERS SAY", color=NAVY, fontsize=11.5,
         fontweight="bold", va="center")
notes = [
    ("62% defense",
     "The Department of Defense awards\nnearly two thirds of all federal\n"
     "construction value, so bid strategy\nfollows one customer."),
    ("114 big awards",
     "Awards over $250m are 0.2% of\ncontracts but 22% of the money:\n"
     "a few very large projects decide\nwhether a year is good."),
    ("36% tiny awards",
     "More than a third of contracts are\nunder $100k yet carry 0.6% of\n"
     "value: high admin load, low\nrevenue per contract."),
    ("Top 10 = 21%",
     "The ten biggest contractors take\nabout a fifth of the value, so the\n"
     "market stays open to new\nentrants."),
    ("WA and CA lead",
     "Washington and California carry\nthe largest place-of-performance\n"
     "totals; state figures can overlap\non multi-state awards."),
]
y = 0.685
for head, text in notes:
    fig.text(0.727, y, head, color=ORANGE, fontsize=10, fontweight="bold", va="top")
    fig.text(0.727, y - 0.028, text, color="#333333", fontsize=8.6, va="top", linespacing=1.45)
    y -= 0.128

fig.text(0.028, 0.028, "Source: USASpending.gov award data (US federal government open data, public "
         "domain), NAICS 23 construction, contract award types A-D. Code, charts and wording are "
         "original. Figures describe public data, not any employer's contract book.", color=GREY, fontsize=8)

fig.savefig("dashboard/contracting_dashboard.png", facecolor="white")
print("saved dashboard/contracting_dashboard.png")
