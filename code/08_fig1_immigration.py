"""Figure 1: did high-skilled immigration actually fall?

Certified H-1B LCAs, 12-month rolling total, indexed so
Sep 2025 = 100. Rolling 12 months removes lottery seasonality
and spreads the Oct 2025 shutdown hole across the year.
High = CA+TX+NY, Low = WV+MT+MS.
"""
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

panel = pd.read_csv("data/clean/panel_v4_wages.csv")
g = (panel.groupby(["exposure_group", "month"])["h1b_lca_certified"]
          .sum(min_count=1).reset_index())
g = g.sort_values(["exposure_group", "month"])
g["rolling12"] = g.groupby("exposure_group")["h1b_lca_certified"].transform(
    lambda s: s.rolling(12).sum())
base = g[g["month"] == "2025-09"].set_index("exposure_group")["rolling12"]
g["index"] = g.apply(lambda r: r["rolling12"] / base[r["exposure_group"]] * 100, axis=1)
g["date"] = pd.to_datetime(g["month"] + "-01")

fig, ax = plt.subplots(figsize=(10, 5.5))
for group, color in [("High", "#1f4e79"), ("Low", "#c55a11")]:
    d = g[g["exposure_group"] == group]
    ax.plot(d["date"], d["index"], label=f"{group}-exposure states",
            color=color, linewidth=2.5)
ax.axvline(pd.Timestamp("2025-09-19"), color="grey", linestyle="--", linewidth=1.2)
ax.annotate("$100,000 H-1B fee\n19 Sep 2025", xy=(pd.Timestamp("2025-09-19"), 104),
            fontsize=9, color="grey")
ax.axhline(100, color="black", linewidth=0.8)
ax.set_title("Certified H-1B applications: high vs low exposure states\n"
             "12-month rolling total, Sep 2025 = 100", fontsize=12)
ax.set_ylabel("Index (Sep 2025 = 100)")
ax.legend(frameon=False)
ax.grid(axis="y", alpha=0.3)
fig.tight_layout()
fig.savefig("figures/fig1_immigration.png", dpi=200)
print(g[g["month"].isin(["2025-09", "2026-09"])]
      [["exposure_group", "month", "rolling12", "index"]].to_string(index=False))
print("saved figures/fig1_immigration.png")
