"""Figure 7: the missing businesses.
Counterfactual: high states grow at the low states' rate after
Sep 2025. Shaded gap = high-propensity applications that
never appeared. 3-month rolling average for readability.
"""
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

COL = "business_applications_high_propensity"
panel = pd.read_csv("data/clean/panel_v4_wages.csv")
g = (panel.groupby(["exposure_group", "month"])[COL].sum()
          .unstack("exposure_group").reset_index())
pre = (g["month"] >= "2024-10") & (g["month"] <= "2025-09")
high_pre, low_pre = g.loc[pre, "High"].mean(), g.loc[pre, "Low"].mean()
g["counterfactual"] = high_pre * (g["Low"] / low_pre)
g.loc[g["month"] <= "2025-09", "counterfactual"] = None
for c in ["High", "counterfactual"]:
    g[c + "_3m"] = g[c].rolling(3).mean()
g["date"] = pd.to_datetime(g["month"] + "-01")
post = g[g["month"] > "2025-09"]
missing = (post["counterfactual"] - post["High"]).sum()

fig, ax = plt.subplots(figsize=(10, 5.5))
d = g[g["month"] >= "2024-01"]
ax.plot(d["date"], d["High_3m"], color="#1f4e79", linewidth=2.5,
        label="High states, actual")
ax.plot(d["date"], d["counterfactual_3m"], color="#1f4e79", linewidth=2,
        linestyle="--", label="High states, if they grew like low states")
ax.fill_between(d["date"], d["High_3m"], d["counterfactual_3m"],
                where=d["counterfactual_3m"] > d["High_3m"],
                color="#c55a11", alpha=0.35, label="Missing businesses")
ax.axvline(pd.Timestamp("2025-09-19"), color="grey", linestyle="--", linewidth=1.2)
ax.set_title("High-propensity business applications in high-exposure states\n"
             "actual vs counterfactual, 3-month average", fontsize=12)
ax.set_ylabel("Applications per month")
ax.legend(frameon=False)
ax.grid(axis="y", alpha=0.3)
fig.tight_layout()
fig.savefig("figures/fig7_missing_businesses.png", dpi=200)
print(f"high pre avg/month: {high_pre:,.0f}   low pre avg/month: {low_pre:,.0f}")
print(f"missing applications Oct 2025-Nov 2026: {missing:,.0f}")
print("saved figures/fig7_missing_businesses.png")
