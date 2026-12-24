"""Figure 5: immigration index, one panel per state.
12-month rolling certified H-1B LCAs, Sep 2025 = 100.
"""
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

panel = pd.read_csv("data/clean/panel_v4_wages.csv")
panel = panel.sort_values(["state_abbr", "month"])
mask = panel["month"] <= "2026-09"
panel.loc[mask, "h1b_lca_certified"] = panel.loc[mask, "h1b_lca_certified"].fillna(0)
panel["rolling12"] = panel.groupby("state_abbr")["h1b_lca_certified"].transform(
    lambda s: s.rolling(12).sum())
base = panel[panel["month"] == "2025-09"].set_index("state_abbr")["rolling12"]
panel["index"] = panel.apply(
    lambda r: r["rolling12"] / base[r["state_abbr"]] * 100, axis=1)
panel["date"] = pd.to_datetime(panel["month"] + "-01")

order = ["CA", "TX", "NY", "WV", "MT", "MS"]
fig, axes = plt.subplots(2, 3, figsize=(12, 6), sharex=True, sharey=True)
for ax, st in zip(axes.flat, order):
    d = panel[panel["state_abbr"] == st]
    color = "#1f4e79" if d["exposure_group"].iloc[0] == "High" else "#c55a11"
    ax.plot(d["date"], d["index"], color=color, linewidth=2.2)
    ax.axvline(pd.Timestamp("2025-09-19"), color="grey", linestyle="--", linewidth=1)
    ax.axhline(100, color="black", linewidth=0.7)
    ax.set_title(f"{d['state'].iloc[0]} ({d['exposure_group'].iloc[0]})", fontsize=11)
    ax.grid(axis="y", alpha=0.3)
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=(1, 7)))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))
    ax.tick_params(axis="x", rotation=45, labelsize=8)
fig.suptitle("Certified H-1B applications by state, Sep 2025 = 100", fontsize=13)
fig.tight_layout()
fig.savefig("figures/fig5_six_states.png", dpi=200)
print(panel[panel["month"] == "2026-09"]
      [["state", "exposure_group", "index"]].to_string(index=False))
print("saved figures/fig5_six_states.png")
