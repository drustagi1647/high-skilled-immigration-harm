"""Robustness on cached all-50 panel. Runs in seconds.
Tests: exposure terciles, top vs bottom quartile, log exposure,
excluding Sep 2026 spike, lagged post (Jan 2026), placebo Sep 2024.
"""
import pandas as pd
import numpy as np
import statsmodels.formula.api as smf

panel = pd.read_csv("data/clean/panel_all50.csv")
panel["log_biz"] = np.log(panel["biz"])

def run(df, xcol, post_start, label):
    d = df.copy()
    d["post"] = (d["month"] > post_start).astype(int)
    d["x_post"] = d[xcol] * d["post"]
    m = smf.ols("log_biz ~ x_post + C(state) + C(month)", data=d).fit(
        cov_type="cluster", cov_kwds={"groups": d["state"]})
    print(f"{label}: {m.params['x_post']*100:+.2f}% "
          f"(SE {m.bse['x_post']*100:.2f}, p={m.pvalues['x_post']:.3f}, "
          f"states={d['state'].nunique()})")

exp = panel.groupby("state")["exposure"].first()
panel["tercile_top"] = panel["state"].isin(exp[exp >= exp.quantile(2/3)].index).astype(int)
panel["tercile_bot"] = panel["state"].isin(exp[exp <= exp.quantile(1/3)].index).astype(int)
panel["quartile_top"] = panel["state"].isin(exp[exp >= exp.quantile(3/4)].index).astype(int)
panel["quartile_bot"] = panel["state"].isin(exp[exp <= exp.quantile(1/4)].index).astype(int)
panel["log_exp"] = np.log(panel["exposure"])
panel["above_median"] = panel["state"].isin(exp[exp >= exp.median()].index).astype(int)

run(panel, "exposure", "2025-09", "Main continuous (per LCA/100k, x100)")
run(panel[panel["tercile_top"] + panel["tercile_bot"] == 1], "tercile_top",
    "2025-09", "Top tercile vs bottom tercile")
run(panel[panel["quartile_top"] + panel["quartile_bot"] == 1], "quartile_top",
    "2025-09", "Top quartile vs bottom quartile")
run(panel, "above_median", "2025-09", "Top 25 vs bottom 25 (median split)")
run(panel, "log_exp", "2025-09", "Log exposure (per doubling x0.69)")
run(panel[panel["month"] != "2026-09"], "exposure", "2025-09",
    "Excluding Sep 2026 spike")
run(panel, "exposure", "2025-12", "Lagged post from Jan 2026")
run(panel[panel["month"] <= "2025-09"], "exposure", "2024-09",
    "Placebo fake fee Sep 2024")
print("\nExposure tercile cutoffs:", exp.quantile([1/3, 2/3]).round(0).tolist(),
      "per 100k workers")

# Graphs: indexed lines for tercile and quartile splits
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def indexed_fig(top_col, bot_col, title, fname, top_label, bot_label):
    d = panel[(panel[top_col] + panel[bot_col]) == 1].copy()
    d["grp"] = d[top_col]
    g = d.groupby(["grp", "month"])["biz"].sum().unstack(0)
    roll = g.rolling(12).sum()
    idx = roll.div(roll.loc["2025-09"]) * 100
    fig, ax = plt.subplots(figsize=(10, 6))
    x = pd.to_datetime(idx.index + "-01")
    ax.plot(x, idx[1], label=top_label, linewidth=2.5)
    ax.plot(x, idx[0], label=bot_label, linewidth=2.5)
    ax.axvline(pd.Timestamp("2025-09-19"), color="grey", linestyle="--")
    ax.set_ylabel("High-propensity business applications\n(12-month total, Sep 2025 = 100)")
    ax.set_title(title); ax.legend(); ax.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(fname, dpi=200); plt.close(fig)
    print("saved", fname)

indexed_fig("quartile_top", "quartile_bot",
            "Business formation: top vs bottom quartile H-1B exposure",
            "figures/fig9_quartile.png", "Top quartile", "Bottom quartile")
indexed_fig("tercile_top", "tercile_bot",
            "Business formation: top vs bottom tercile H-1B exposure",
            "figures/fig10_tercile.png", "Top tercile", "Bottom tercile")
