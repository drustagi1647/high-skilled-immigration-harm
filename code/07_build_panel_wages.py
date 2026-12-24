"""Step 7: add average weekly wages to the panel.

Source: BLS Quarterly Census of Employment and Wages (QCEW),
total covered employment, all industries, by state.
Wages are quarterly, so the same value repeats for the 3 months
of that quarter. Latest available: 2026 Q2.
Headline: wage growth year-on-year percent, from BLS.
Limit: average, not median; bonuses make Q1 jump, so compare
same quarter last year, never quarter to quarter.
"""
import io
import urllib.request
import pandas as pd

areas = {"CA": "06000", "TX": "48000", "NY": "36000",
         "WV": "54000", "MT": "30000", "MS": "28000"}
rows = []
for state, fips in areas.items():
    for year in range(2022, 2027):
        for qtr in range(1, 5):
            if year == 2026 and qtr > 2:
                continue
            url = f"https://data.bls.gov/cew/data/api/{year}/{qtr}/area/{fips}.csv"
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            d = pd.read_csv(io.BytesIO(urllib.request.urlopen(req).read()), dtype=str)
            d = d[(d["own_code"] == "0") & (d["industry_code"] == "10")]
            for _, r in d.iterrows():
                rows.append({"state_abbr": state, "year": year, "qtr": qtr,
                             "avg_weekly_wage": float(r["avg_wkly_wage"]),
                             "wage_growth_yoy_pct": float(r["oty_avg_wkly_wage_pct_chg"])})
wages = pd.DataFrame(rows)
wages.to_csv("data/raw/qcew_state_wages.csv", index=False)
print("quarterly wage rows:", len(wages))

# expand each quarter to its 3 months for the monthly panel
expanded = []
for _, r in wages.iterrows():
    for m in range((r["qtr"] - 1) * 3 + 1, (r["qtr"] - 1) * 3 + 4):
        expanded.append({"state_abbr": r["state_abbr"],
                         "month": f"{int(r['year'])}-{m:02d}",
                         "avg_weekly_wage": r["avg_weekly_wage"],
                         "wage_growth_yoy_pct": r["wage_growth_yoy_pct"]})
monthly = pd.DataFrame(expanded)
panel = pd.read_csv("data/clean/panel_v3_businesses.csv")
out = panel.drop(columns=["avg_weekly_wage", "wage_growth_yoy_pct"],
                 errors="ignore").merge(monthly, on=["state_abbr", "month"], how="left")
out.to_csv("data/clean/panel_v4_wages.csv", index=False)
print("panel rows:", len(out))
print("months with wage data:", out["avg_weekly_wage"].notna().sum(), "of", len(out))
print(wages[wages["year"].isin([2025, 2026])].to_string(index=False))
