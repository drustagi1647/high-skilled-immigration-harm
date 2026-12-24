"""Phase 3: difference-in-differences.

Outcome: log high-propensity business applications.
Model: state fixed effects + month fixed effects + High x Post.
Coefficient = % change in high states after Sep 2025, relative
to low states, after removing each state's level and every
national month shock. SE clustered by state (only 6 clusters,
so treat p-values as rough).
Also: placebo with fake Sep 2024 date, and excluding California.
"""
import pandas as pd
import numpy as np
import statsmodels.formula.api as smf

panel = pd.read_csv("data/clean/panel_v4_wages.csv")
panel["log_biz"] = np.log(panel["business_applications_high_propensity"])
panel["high"] = (panel["exposure_group"] == "High").astype(int)

def run(df, post_start, label):
    d = df.copy()
    d["post"] = (d["month"] > post_start).astype(int)
    d["high_post"] = d["high"] * d["post"]
    m = smf.ols("log_biz ~ high_post + C(state_abbr) + C(month)", data=d).fit(
        cov_type="cluster", cov_kwds={"groups": d["state_abbr"]})
    coef, se, p = m.params["high_post"], m.bse["high_post"], m.pvalues["high_post"]
    print(f"{label}: {coef*100:+.1f}%  (SE {se*100:.1f}pp, p={p:.3f}, n={int(m.nobs)})")
    return coef

print("Difference-in-differences, high-propensity businesses")
run(panel, "2025-09", "Main (post = Oct 2025 onward)")
run(panel[panel["month"] <= "2025-09"], "2024-09",
    "Placebo fake fee Sep 2024 (pre-period only)")
run(panel[panel["state_abbr"] != "CA"], "2025-09", "Excluding California")
run(panel[panel["state_abbr"] != "TX"], "2025-09", "Excluding Texas")

# Same model, other outcomes, for honesty
panel["log_imm"] = np.log(panel["h1b_lca_certified"].where(
    panel["month"] <= "2026-09").fillna(0) + 1)
for col, label in [("log_imm", "Immigration (log certified LCA)"),
                   ("job_growth_yoy_pct", "Job growth y/y (pp)"),
                   ("wage_growth_yoy_pct", "Wage growth y/y (pp)")]:
    d = panel.dropna(subset=[col]).copy()
    if col == "wage_growth_yoy_pct":
        d = d[d["month"].str[5:7].isin(["01", "04", "07", "10"])]  # quarterly
    d["post"] = (d["month"] > "2025-09").astype(int)
    d["high_post"] = d["high"] * d["post"]
    m = smf.ols(f"{col} ~ high_post + C(state_abbr) + C(month)", data=d).fit(
        cov_type="cluster", cov_kwds={"groups": d["state_abbr"]})
    scale = 100 if col.startswith("log") else 1
    print(f"{label}: {m.params['high_post']*scale:+.1f} "
          f"(SE {m.bse['high_post']*scale:.1f}, p={m.pvalues['high_post']:.3f})")
