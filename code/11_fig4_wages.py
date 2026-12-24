"""Figure 4: wage growth, high vs low exposure states.

Average weekly wage growth year-on-year (%), BLS QCEW quarterly,
average of 3 states in each group. One point per quarter.
"""
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

panel = pd.read_csv("data/clean/panel_v4_wages.csv")
panel["quarter"] = panel["month"].str[:4] + "Q" + (
    (panel["month"].str[5:7].astype(int) - 1) // 3 + 1).astype(str)
g = (panel.groupby(["exposure_group", "quarter"])["wage_growth_yoy_pct"]
          .mean().reset_index())
g["date"] = pd.PeriodIndex(g["quarter"], freq="Q").to_timestamp()

fig, ax = plt.subplots(figsize=(10, 5.5))
for group, color in [("High", "#1f4e79"), ("Low", "#c55a11")]:
    d = g[g["exposure_group"] == group]
    ax.plot(d["date"], d["wage_growth_yoy_pct"], marker="o",
            label=f"{group}-exposure states", color=color, linewidth=2.5)
ax.axvline(pd.Timestamp("2025-09-19"), color="grey", linestyle="--", linewidth=1.2)
ax.set_title("Wage growth year-on-year: high vs low exposure states\n"
             "average weekly wage, quarterly, average of 3 states", fontsize=12)
ax.set_ylabel("Wage growth vs same quarter last year (%)")
ax.legend(frameon=False)
ax.grid(axis="y", alpha=0.3)
fig.tight_layout()
fig.savefig("figures/fig4_wages.png", dpi=200)
print(g[g["quarter"].isin(["2025Q3", "2025Q4", "2026Q1", "2026Q2"])]
      .to_string(index=False))
print("saved figures/fig4_wages.png")
