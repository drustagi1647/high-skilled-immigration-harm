"""Phase 3b v2: all 50 states, continuous exposure. FAST version.
Only FY2025 LCA files needed for pre-period exposure.
Exposure = certified H-1B LCAs Oct 2024-Sep 2025 per 100k workers
(workers = BLS QCEW total covered employment, 2025 Q3).
Design: top 25 vs bottom 25 exposure states, diff-in-diff
with state + month fixed effects, plus indexed figure.
"""
import glob, io, time, urllib.request
import pandas as pd
import numpy as np
import statsmodels.formula.api as smf

STATES = "AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY".split()
FIPS = dict(zip(STATES, "01 02 04 05 06 08 09 10 12 13 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36 37 38 39 40 41 42 44 45 46 47 48 49 50 51 53 54 55 56".split()))

import os
if os.path.exists("data/clean/lca_pre_all50.csv"):
    exposure = pd.read_csv("data/clean/lca_pre_all50.csv")
    print("loaded cached LCA counts, skipping Excel files")
else:
    frames = []
    for f in sorted(glob.glob("data/raw/LCA_Disclosure_Data_FY2025_Q*.xlsx")):
        df = pd.read_excel(f, usecols=["CASE_NUMBER", "CASE_STATUS", "DECISION_DATE",
                                       "VISA_CLASS", "WORKSITE_STATE"])
        frames.append(df); print(f, len(df), flush=True)
    lca = pd.concat(frames).drop_duplicates("CASE_NUMBER")
    lca = lca[(lca["CASE_STATUS"] == "Certified") & (lca["VISA_CLASS"] == "H-1B")]
    lca["month"] = pd.to_datetime(lca["DECISION_DATE"]).dt.strftime("%Y-%m")
    pre = lca[(lca["month"] >= "2024-10") & (lca["month"] <= "2025-09")]
    exposure = (pre.groupby("WORKSITE_STATE").size().rename("lca_pre")
                  .reset_index().rename(columns={"WORKSITE_STATE": "state"}))
    exposure = exposure[exposure["state"].isin(STATES)]
    exposure.to_csv("data/clean/lca_pre_all50.csv", index=False)

emp = {}
for st in STATES:
    url = f"https://data.bls.gov/cew/data/api/2025/3/area/{FIPS[st]}000.csv"
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            txt = urllib.request.urlopen(req, timeout=30).read().decode()
            d = pd.read_csv(io.StringIO(txt), dtype=str)
            row = d[(d["own_code"] == "0") & (d["industry_code"] == "10")].iloc[0]
            emp[st] = float(row["month3_emplvl"])
            break
        except Exception as e:
            print(st, "retry", attempt, e); time.sleep(2)
print("employment pulled for", len(emp), "states")
exposure["workers"] = exposure["state"].map(emp)
exposure["exposure"] = exposure["lca_pre"] / exposure["workers"] * 100000
print(exposure.sort_values("exposure", ascending=False).head(10).to_string(index=False))
print(exposure.sort_values("exposure").head(5).to_string(index=False))

bfs = pd.read_csv("data/raw/bfs_monthly.csv", low_memory=False)
bfs = bfs[(bfs["sa"] == "U") & (bfs["naics_sector"] == "TOTAL")
          & (bfs["series"] == "BA_HBA") & (bfs["geo"].isin(STATES))]
months = ["jan","feb","mar","apr","may","jun","jul","aug","sep","oct","nov","dec"]
long = bfs.melt(id_vars=["geo", "year"], value_vars=months, var_name="m", value_name="biz")
long["biz"] = pd.to_numeric(long["biz"], errors="coerce")
long["month"] = (long["year"].astype(str) + "-"
                 + (long["m"].apply(months.index) + 1).astype(str).str.zfill(2))
biz = long.rename(columns={"geo": "state"})[["state", "month", "biz"]]
biz = biz[(biz["month"] >= "2023-01") & (biz["month"] <= "2026-11")].dropna()

panel = biz.merge(exposure[["state", "exposure"]], on="state")
panel["log_biz"] = np.log(panel["biz"])
median_exp = panel.groupby("state")["exposure"].first().median()
panel["high25"] = (panel["exposure"] >= median_exp).astype(int)
panel["post"] = (panel["month"] > "2025-09").astype(int)
panel["high_post"] = panel["high25"] * panel["post"]
print("median exposure cutoff:", round(median_exp), "per 100k workers")
print("top 25:", sorted(panel[panel.high25==1]["state"].unique()))
print("bottom 25:", sorted(panel[panel.high25==0]["state"].unique()))
m = smf.ols("log_biz ~ high_post + C(state) + C(month)", data=panel).fit(
    cov_type="cluster", cov_kwds={"groups": panel["state"]})
coef, se, p = m.params["high_post"], m.bse["high_post"], m.pvalues["high_post"]
print(f"\nTop 25 vs bottom 25 DiD: {coef*100:+.1f}% "
      f"(SE {se*100:.1f}pp, p={p:.3f}, n={int(m.nobs)})")

# Figure 8: indexed lines, top 25 vs bottom 25
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
g = panel.groupby(["high25", "month"])["biz"].sum().unstack(0)
roll = g.rolling(12).sum()
idx = roll.div(roll.loc["2025-09"]) * 100
fig, ax = plt.subplots(figsize=(10, 6))
x = pd.to_datetime(idx.index + "-01")
ax.plot(x, idx[1], label="Top 25 exposure states", linewidth=2.5)
ax.plot(x, idx[0], label="Bottom 25 exposure states", linewidth=2.5)
ax.axvline(pd.Timestamp("2025-09-19"), color="grey", linestyle="--")
ax.set_ylabel("High-propensity business applications\n(12-month total, Sep 2025 = 100)")
ax.set_title("Business formation: high vs low H-1B exposure states (25 vs 25)")
ax.legend(); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig("figures/fig8_25v25.png", dpi=200)
print("saved figures/fig8_25v25.png")
panel.to_csv("data/clean/panel_all50.csv", index=False)
exposure.to_csv("data/clean/exposure_all50.csv", index=False)
print("saved panel_all50.csv and exposure_all50.csv")
