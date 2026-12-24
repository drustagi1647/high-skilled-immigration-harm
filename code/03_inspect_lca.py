"""Step 3: inspect one DOL LCA file before integrating.
Prints rows, columns, date range, case status and visa class counts,
and certified H-1B counts for our 6 states by decision month."""
import pandas as pd
f = "data/raw/LCA_Disclosure_Data_FY2026_Q4.xlsx"
df = pd.read_excel(f)
print("rows:", len(df))
print("columns:", list(df.columns))
def find(*words):
    for c in df.columns:
        if all(w in c.upper() for w in words):
            return c
    return None
date_c = find("DECISION", "DATE") or find("RECEIVED", "DATE")
status_c = find("CASE", "STATUS")
visa_c = find("VISA", "CLASS")
state_c = find("WORKSITE", "STATE")
print("date column:", date_c)
print("status column:", status_c)
print("visa column:", visa_c)
print("worksite state column:", state_c)
df[date_c] = pd.to_datetime(df[date_c], errors="coerce")
print("decision dates:", df[date_c].min(), "to", df[date_c].max())
print(df[status_c].value_counts(dropna=False))
print(df[visa_c].value_counts(dropna=False))
ok = df[(df[status_c].astype(str).str.upper().str.startswith("CERTIFIED")) & (df[visa_c].astype(str).str.upper() == "H-1B")]
print("certified H-1B rows:", len(ok))
ok = ok.assign(month=ok[date_c].dt.strftime("%Y-%m"))
six = ok[ok[state_c].isin(["CA", "TX", "NY", "WV", "MT", "MS"])]
print(six.groupby([state_c, "month"]).size().unstack(fill_value=0))
