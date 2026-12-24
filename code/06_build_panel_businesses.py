"""Step 6: add new-business applications to the panel.

Source: Census Business Formation Statistics, monthly CSV.
Series: BA_BA all applications, BA_HBA high-propensity (likely to hire),
BA_WBA planned wages. State data is not seasonally adjusted,
so compare year-on-year, same month last year.
Limit: EIN applications, not businesses that actually opened.
"""
import io
import urllib.request
import pandas as pd

url = "https://www.census.gov/econ/bfs/csv/bfs_monthly.csv"
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
raw = pd.read_csv(io.BytesIO(urllib.request.urlopen(req).read()))
raw.to_csv("data/raw/bfs_monthly.csv", index=False)
six = ["CA", "TX", "NY", "WV", "MT", "MS"]
keep = {"BA_BA": "business_applications_raw",
        "BA_HBA": "business_applications_high_propensity",
        "BA_WBA": "business_applications_planned_wages"}
d = raw[(raw["sa"] == "U") & (raw["naics_sector"] == "TOTAL")
        & (raw["series"].isin(keep)) & (raw["geo"].isin(six))].copy()
months = ["jan", "feb", "mar", "apr", "may", "jun",
          "jul", "aug", "sep", "oct", "nov", "dec"]
long = d.melt(id_vars=["series", "geo", "year"], value_vars=months,
              var_name="mon", value_name="value")
long["month"] = (long["year"].astype(str) + "-"
                 + (long["mon"].apply(months.index) + 1).astype(str).str.zfill(2))
long["value"] = pd.to_numeric(long["value"], errors="coerce")
long["col"] = long["series"].map(keep)
wide = (long.pivot_table(index=["geo", "month"], columns="col", values="value")
            .reset_index().rename(columns={"geo": "state_abbr"}))
wide = wide.sort_values(["state_abbr", "month"])
wide["high_propensity_growth_yoy_pct"] = (
    wide.groupby("state_abbr")["business_applications_high_propensity"]
        .pct_change(12) * 100).round(1)

panel = pd.read_csv("data/clean/panel_v2_immigration.csv")
drop = [c for c in panel.columns if c.startswith("business_applications")]
out = panel.drop(columns=drop).merge(wide, on=["state_abbr", "month"], how="left")
out.to_csv("data/clean/panel_v3_businesses.csv", index=False)
print("panel rows:", len(out))
print("months with business data:",
      out["business_applications_high_propensity"].notna().sum(), "of", len(out))
print(out[out["month"].isin(["2025-09", "2026-09", "2026-11"])]
      [["state_abbr", "month", "business_applications_raw",
        "business_applications_high_propensity",
        "high_propensity_growth_yoy_pct"]].to_string(index=False))
pre = out[(out["month"] >= "2024-10") & (out["month"] <= "2025-09")]
post = out[(out["month"] >= "2025-10") & (out["month"] <= "2026-09")]
for name, part in [("12 months before Oct 2025", pre), ("12 months from Oct 2025", post)]:
    print(name, part.groupby("exposure_group")
          ["business_applications_high_propensity"].mean().round(0).to_dict())
