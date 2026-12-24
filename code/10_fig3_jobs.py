"""Figure 3: job growth, high vs low exposure states.

Average year-on-year employment growth (%) across the 3 states
in each group. Growth rate, not level, so CA and WV compare.
"""
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

panel = pd.read_csv("data/clean/panel_v4_wages.csv")
g = (panel.groupby(["exposure_group", "month"])["job_growth_yoy_pct"]
          .mean().reset_index())
g["date"] = pd.to_datetime(g["month"] + "-01")

fig, ax = plt.subplots(figsize=(10, 5.5))
for group, color in [("High", "#1f4e79"), ("Low", "#c55a11")]:
    d = g[g["exposure_group"] == group]
    ax.plot(d["date"], d["job_growth_yoy_pct"],
            label=f"{group}-exposure states", color=color, linewidth=2.5)
ax.axvline(pd.Timestamp("2025-09-19"), color="grey", linestyle="--", linewidth=1.2)
ax.axhline(0, color="black", linewidth=0.8)
ax.set_title("Job growth year-on-year: high vs low exposure states\n"
             "average of 3 states in each group", fontsize=12)
ax.set_ylabel("Employment growth vs same month last year (%)")
ax.legend(frameon=False)
ax.grid(axis="y", alpha=0.3)
fig.tight_layout()
fig.savefig("figures/fig3_jobs.png", dpi=200)
print(g[g["month"].isin(["2025-09", "2026-09", "2026-11"])]
      .to_string(index=False))
print("saved figures/fig3_jobs.png")
