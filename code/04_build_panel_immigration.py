"""Step 4: add certified H-1B LCA counts to the panel.

Source: DOL OFLC LCA disclosure files in data/raw, one per quarter.
Measure: CASE_STATUS exactly "Certified" and VISA_CLASS "H-1B",
grouped by WORKSITE_STATE and DECISION_DATE month.
Why: worksite state is where the job is, unlike USCIS employer address.
Limit: certified LCA is employer demand, not a visa issued or arrival.
"Certified - Withdrawn" is excluded: employer backed out after approval.
"""
import glob
import pandas as pd

files = sorted(glob.glob("data/raw/LCA_Disclosure_Data_FY*.xlsx"))
print("files found:", len(files))
cols = ["CASE_NUMBER", "CASE_STATUS", "DECISION_DATE", "VISA_CLASS",
        "WORKSITE_STATE", "TOTAL_WORKER_POSITIONS"]
parts = []
for f in files:
    d = pd.read_excel(f, usecols=cols)
    print(f, len(d))
    parts.append(d)
df = pd.concat(parts, ignore_index=True)
df = df.drop_duplicates(subset="CASE_NUMBER")
print("rows after dedupe by case number:", len(df))

ok = df[(df["CASE_STATUS"] == "Certified") & (df["VISA_CLASS"] == "H-1B")].copy()
ok["DECISION_DATE"] = pd.to_datetime(ok["DECISION_DATE"], errors="coerce")
ok["month"] = ok["DECISION_DATE"].dt.strftime("%Y-%m")
six = ["CA", "TX", "NY", "WV", "MT", "MS"]
ok = ok[ok["WORKSITE_STATE"].isin(six)]

monthly = (ok.groupby(["WORKSITE_STATE", "month"])
             .agg(h1b_lca_certified=("CASE_NUMBER", "count"),
                  h1b_workers_requested=("TOTAL_WORKER_POSITIONS", "sum"))
             .reset_index()
             .rename(columns={"WORKSITE_STATE": "state_abbr"}))
# year-on-year growth, needs the 2022 baseline files
monthly = monthly.sort_values(["state_abbr", "month"])
monthly["h1b_growth_yoy_pct"] = (
    monthly.groupby("state_abbr")["h1b_lca_certified"].pct_change(12) * 100).round(1)

panel = pd.read_csv("data/clean/panel_v1_jobs.csv")
panel = panel.drop(columns=["h1b_lca_certified"], errors="ignore")
out = panel.merge(monthly, on=["state_abbr", "month"], how="left")
out.to_csv("data/clean/panel_v2_immigration.csv", index=False)
print("panel rows:", len(out))
print("months with immigration data:", out["h1b_lca_certified"].notna().sum(), "of", len(out))
print(out[out["month"].isin(["2025-09", "2025-10", "2026-09"])]
      [["state_abbr", "month", "h1b_lca_certified", "h1b_growth_yoy_pct"]].to_string(index=False))
pre = out[(out["month"] >= "2024-10") & (out["month"] <= "2025-09")]
post = out[(out["month"] >= "2025-10") & (out["month"] <= "2026-09")]
for name, part in [("12 months before Oct 2025", pre), ("12 months from Oct 2025", post)]:
    print(name, part.groupby("exposure_group")["h1b_lca_certified"].mean().round(0).to_dict())
