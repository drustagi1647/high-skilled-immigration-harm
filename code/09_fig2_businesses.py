"""Figure 2: new businesses, high vs low exposure states.

High-propensity business applications (Census BFS), 12-month
rolling total, indexed Sep 2025 = 100. Same method as Figure 1.
"""
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

COL = "business_applications_high_propensity"
panel = pd.read_csv("data/clean/panel_v4_wages.csv")
g = (panel.groupby(["exposure_group", "month"])[COL]
          .sum(min_count=1).reset_index())
g = g.sort_values(["exposure_group", "month"])
g["rolling12"] = g.groupby("exposure_group")[COL].transform(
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
ax.axhline(100, color="black", linewidth=0.8)
ax.set_title("High-propensity business applications: high vs low exposure\n"
             "12-month rolling total, Sep 2025 = 100", fontsize=12)
ax.set_ylabel("Index (Sep 2025 = 100)")
ax.legend(frameon=False)
ax.grid(axis="y", alpha=0.3)
fig.tight_layout()
fig.savefig("figures/fig2_businesses.png", dpi=200)
print(g[g["month"].isin(["2025-09", "2026-09", "2026-11"])]
      [["exposure_group", "month", "rolling12", "index"]].to_string(index=False))
print("saved figures/fig2_businesses.png")
