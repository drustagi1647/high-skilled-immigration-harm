"""Figure 6: dose-response scatter, one dot per state.
X: change in immigration index Sep 2025 to Sep 2026 (%).
Y: change in high-propensity business index, same window (%).
If dots slope up, bigger immigration falls go with slower
business growth.
"""
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

panel = pd.read_csv("data/clean/panel_v4_wages.csv").sort_values(["state_abbr", "month"])
mask = panel["month"] <= "2026-09"
panel.loc[mask, "h1b_lca_certified"] = panel.loc[mask, "h1b_lca_certified"].fillna(0)
for col in ["h1b_lca_certified", "business_applications_high_propensity"]:
    panel[col + "_r12"] = panel.groupby("state_abbr")[col].transform(
        lambda s: s.rolling(12).sum())

rows = []
for st, d in panel.groupby("state_abbr"):
    a = d[d["month"] == "2025-09"].iloc[0]
    b = d[d["month"] == "2026-09"].iloc[0]
    rows.append({
        "state": st, "group": a["exposure_group"],
        "imm_change": (b["h1b_lca_certified_r12"] / a["h1b_lca_certified_r12"] - 1) * 100,
        "biz_change": (b["business_applications_high_propensity_r12"]
                       / a["business_applications_high_propensity_r12"] - 1) * 100})
df = pd.DataFrame(rows)
print(df.to_string(index=False))

fig, ax = plt.subplots(figsize=(9, 6))
for _, r in df.iterrows():
    color = "#1f4e79" if r["group"] == "High" else "#c55a11"
    ax.scatter(r["imm_change"], r["biz_change"], s=110, color=color)
    ax.annotate(r["state"], (r["imm_change"], r["biz_change"]),
                xytext=(6, 6), textcoords="offset points", fontsize=11)
x = df["imm_change"].values
slope, intercept = np.polyfit(x, df["biz_change"].values, 1)
xs = np.linspace(x.min() - 1, x.max() + 1, 10)
ax.plot(xs, slope * xs + intercept, color="grey", linestyle="--", linewidth=1.2)
ax.axhline(0, color="black", linewidth=0.7)
ax.axvline(0, color="black", linewidth=0.7)
ax.set_xlabel("Change in certified H-1B applications, Sep 2025 to Sep 2026 (%)")
ax.set_ylabel("Change in high-propensity business applications (%)")
ax.set_title("Bigger immigration fall, slower business growth?", fontsize=13)
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig("figures/fig6_scatter.png", dpi=200)
print(f"slope: {slope:.2f}  (1% more immigration fall -> {slope:.2f}% business change)")
print("saved figures/fig6_scatter.png")
