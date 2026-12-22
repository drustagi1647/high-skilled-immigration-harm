"""Step 2: merge jobs into the panel and calculate job growth.
Inputs: data/clean/panel_skeleton.csv, data/raw/fred_state_employment.csv
Output: data/clean/panel_v1_jobs.csv
Calculations:
  jobs_added = employment_level this month - employment_level last month
  job_growth_yoy_pct = (employment_level / employment_level 12 months ago - 1) * 100
Why y/y: removes seasonal hiring (summer, Christmas) so months are comparable.
Source: BLS state employment via FRED (see 01_pull_jobs_fred.py)."""
import csv
jobs={}
for r in csv.DictReader(open("data/raw/fred_state_employment.csv")):
    jobs[(r["state_abbr"],r["month"])]=float(r["employment_level"])
def shift(month,n):
    y,m=map(int,month.split("-")); m+=n
    while m<1: m+=12; y-=1
    while m>12: m-=12; y+=1
    return f"{y}-{m:02d}"
rows=list(csv.DictReader(open("data/clean/panel_skeleton.csv")))
for r in rows:
    s,mo=r["state_abbr"],r["month"]
    lvl=jobs.get((s,mo)); prev=jobs.get((s,shift(mo,-1))); yr=jobs.get((s,shift(mo,-12)))
    r["employment_level"]=int(lvl) if lvl else ""
    r["jobs_added"]=int(lvl-prev) if lvl and prev else ""
    r["job_growth_yoy_pct"]=round((lvl/yr-1)*100,3) if lvl and yr else ""
with open("data/clean/panel_v1_jobs.csv","w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print(f"{len(rows)} panel rows written to data/clean/panel_v1_jobs.csv")
for r in rows:
    if r["month"]=="2026-11":
        print(r["state_abbr"], r["employment_level"], "jobs_added", r["jobs_added"], "growth_yoy_pct", r["job_growth_yoy_pct"])