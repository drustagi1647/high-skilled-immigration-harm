# Data Dictionary (Phase 1 skeleton, fill as we pull each source)

One row = one state in one time period. This is called a panel.

| Column | Meaning | Source | Frequency |
|---|---|---|---|
| state | State name / abbreviation | - | - |
| period | Month or quarter | - | - |
| exposure_group | High (CA/TX/NY) or Low (WV/MT/MS) | ACS foreign-born share, H-1B volume | Fixed, pre-2025 |
| h1b_lca_certified | Certified H-1B labor condition applications, worksite state | DOL OFLC LCA disclosure | Quarterly |
| h1b_approvals | H-1B petition approvals | USCIS Employer Data Hub | Fiscal year/quarter |
| employment | Jobs in state | BLS state employment / QCEW | Monthly / quarterly |
| avg_weekly_wage | Average weekly wage | BLS QCEW | Quarterly |
| business_applications | New business applications | Census BFS | Monthly |
| high_propensity_applications | Applications likely to become employers | Census BFS | Monthly |
| planned_wage_applications | Applications with planned wages | Census BFS | Monthly |

Rule for every number: calculation, source, why this measure beats the alternative.
