"""Step 5: was the Oct 2025 collapse real demand, or processing delay?
Compares counts by RECEIVED_DATE (employer filed) vs DECISION_DATE
(DOL decided) for certified H-1B, all states, Jun 2025 to Mar 2026."""
import glob
import pandas as pd
files = sorted(glob.glob("data/raw/LCA_Disclosure_Data_FY202[56]_Q*.xlsx"))
cols = ["CASE_NUMBER", "CASE_STATUS", "RECEIVED_DATE", "DECISION_DATE", "VISA_CLASS"]
df = pd.concat([pd.read_excel(f, usecols=cols) for f in files], ignore_index=True)
df = df.drop_duplicates(subset="CASE_NUMBER")
ok = df[(df["CASE_STATUS"] == "Certified") & (df["VISA_CLASS"] == "H-1B")].copy()
for c in ["RECEIVED_DATE", "DECISION_DATE"]:
    ok[c] = pd.to_datetime(ok[c], errors="coerce")
    ok[c + "_month"] = ok[c].dt.strftime("%Y-%m")
months = pd.period_range("2025-06", "2026-03", freq="M").astype(str)
rec = ok[ok["RECEIVED_DATE_month"].isin(months)].groupby("RECEIVED_DATE_month").size()
dec = ok[ok["DECISION_DATE_month"].isin(months)].groupby("DECISION_DATE_month").size()
print(pd.DataFrame({"filed_received": rec, "decided": dec}).fillna(0).astype(int).to_string())
