"""National high-propensity business applications by sector.
Census BFS splits sector only nationally, not by state, so this is
a national check: Information (51, closest to tech) vs Professional/
Scientific (54) vs all sectors, indexed Sep 2025 = 100,
12-month rolling totals.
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
        (d["naics_sector"].isin(["NAICS51", "NAICS54", "TOTAL"]))]
long = sub.melt(id_vars=["naics_sector", "year"], value_vars=months,
                var_name="mon", value_name="v")
long["date"] = pd.to_datetime(
    long["year"].astype(str) + "-" +
    long["mon"].map({m: i + 1 for i, m in enumerate(months)}).astype(str) + "-01")
long["v"] = pd.to_numeric(long["v"], errors="coerce")
p = long.pivot_table(index="date", columns="naics_sector", values="v")
roll = p.rolling(12).sum()
idx = roll.div(roll.loc["2025-09-01"]) * 100
print(idx.loc["2025-09-01":].round(1).to_string())

fig, ax = plt.subplots(figsize=(10, 6))
plot = idx.loc["2023-06-01":]
ax.plot(plot.index, plot["NAICS51"], label="Information sector (tech)", linewidth=2.5)
ax.plot(plot.index, plot["NAICS54"], label="Professional/Scientific", linewidth=2.5)
ax.plot(plot.index, plot["TOTAL"], label="All sectors", linewidth=2.5, linestyle="--")
ax.axvline(pd.Timestamp("2025-09-19"), color="grey", linestyle="--")
ax.set_ylabel("High-propensity business applications, US\n12-month total, Sep 2025 = 100")
ax.set_title("New employer businesses by sector, national")
ax.legend(); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig("figures/fig11_tech_applications.png", dpi=200)
print("saved figures/fig11_tech_applications.png")
