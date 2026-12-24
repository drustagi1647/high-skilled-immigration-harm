"""Missing tech businesses: Information-sector high-propensity
applications vs counterfactual growing like all sectors.
National, Census BFS. Counterfactual = tech pre-average
(Oct 2024-Sep 2025) x (all-sector applications / all-sector pre-average).
"""
import io, urllib.request
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

url = "https://www.census.gov/econ/bfs/csv/bfs_monthly.csv"
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
d = pd.read_csv(io.StringIO(urllib.request.urlopen(req, timeout=60).read().decode()),
                low_memory=False)
months = ["jan","feb","mar","apr","may","jun","jul","aug","sep","oct","nov","dec"]
sub = d[(d["sa"] == "U") & (d["series"] == "BA_HBA") & (d["geo"] == "US") &
        (d["naics_sector"].isin(["NAICS51", "TOTAL"]))]
long = sub.melt(id_vars=["naics_sector", "year"], value_vars=months,
                var_name="mon", value_name="v")
long["date"] = pd.to_datetime(
    long["year"].astype(str) + "-" +
    long["mon"].map({m: i + 1 for i, m in enumerate(months)}).astype(str) + "-01")
long["v"] = pd.to_numeric(long["v"], errors="coerce")
p = long.pivot_table(index="date", columns="naics_sector", values="v")
pre = p.loc["2024-10-01":"2025-09-01"].mean()
p["counterfactual"] = pre["NAICS51"] * (p["TOTAL"] / pre["TOTAL"])
post = p.loc["2025-10-01":"2026-11-01"]
missing = (post["counterfactual"] - post["NAICS51"]).sum()
print(f"Tech pre-average per month: {pre['NAICS51']:.0f}")
print(f"Missing tech applications Oct 2025-Nov 2026: {missing:.0f}")

plot = p.loc["2024-01-01":].rolling(3).mean()
fig, ax = plt.subplots(figsize=(10, 6))
ax.plot(plot.index, plot["NAICS51"], label="Actual tech applications", linewidth=2.5)
cf = plot["counterfactual"].copy()
cf.loc[cf.index < "2025-10-01"] = None
ax.plot(plot.index, cf, label="If tech had grown like all sectors",
        linewidth=2.5, linestyle="--")
ax.fill_between(plot.index, plot["NAICS51"], cf, where=(cf > plot["NAICS51"]),
                alpha=0.25, label="Missing tech businesses")
ax.axvline(pd.Timestamp("2025-09-19"), color="grey", linestyle="--")
ax.set_ylabel("Information-sector high-propensity applications\nper month, 3-month average")
ax.set_title("Missing tech employer businesses, national")
ax.legend(); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig("figures/fig12_missing_tech.png", dpi=200)
print("saved figures/fig12_missing_tech.png")
