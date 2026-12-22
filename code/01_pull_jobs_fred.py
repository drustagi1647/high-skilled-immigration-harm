"""Step 1: state employment levels from FRED (BLS CES via FRED).
Series: <STATE>NA = All Employees: Total Nonfarm in state, thousands, monthly, SA.
Source: Bureau of Labor Statistics via FRED, Federal Reserve Bank of St. Louis.
Why this measure: monthly state jobs, same definition all 6 states, before/after Sept 2025.
Headline later = y/y job growth %; level alone is too flat to see change."""
import csv, urllib.request, io
STATES=["CA","TX","NY","WV","MT","MS"]
rows={}
for s in STATES:
    url=f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}NA&cosd=2022-01-01"
    data=urllib.request.urlopen(url,timeout=30).read().decode()
    for r in csv.DictReader(io.StringIO(data)):
        v=r[f"{s}NA"]
        if v in (".",""): continue
        rows[(s,r["observation_date"][:7])]=float(v)*1000  # thousands -> jobs
with open("data/raw/fred_state_employment.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["state_abbr","month","employment_level"])
    for (s,mo),v in sorted(rows.items()): w.writerow([s,mo,int(v)])
print(f"{len(rows)} state-months")
for s in STATES:
    ms=sorted(m for (st,m) in rows if st==s)
    print(s, ms[0], "to", ms[-1], "latest", f"{rows[(s,ms[-1])]:,.0f}")
