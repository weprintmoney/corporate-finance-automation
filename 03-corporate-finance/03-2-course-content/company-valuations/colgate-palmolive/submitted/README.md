---
title: "Colgate-Palmolive (CL) — submitted report, professor feedback and revision in progress"
status: active
owner: weprintmoney
created: 2026-12-05
last_updated: 2026-12-05
---

# Submitted report and revision in progress

`final-report-submitted.pdf` is the report as submitted: $64.61 a share against a price of $98.71. It is newer than `../final-report.md` ($61.83), which stopped at the 2026-11-21 version. Between the two, the cost of capital moved from 8.34% to 8.16% (weighted equity risk premium 5.38% to 5.10%) and the workbook moved to trailing-twelve-month inputs. `dcf-assumption-register.md` lists every input behind $64.61.

## Professor's feedback, 2026-12-04

> Your valuation looks plausible. The one area of pushback is that your revenue growth rate of 2.5-3% would [put] them below the inflation rate, in terms of growth, and they would thus be shrinking in real terms. If that is your story, your valuation follows. If it is not, you may want to adjust the growth rate upwards to allow for real growth in at least some of their businesses.

Expected US inflation on the analysis date is 2.16% (10-year breakeven) to 2.49% (forecasters' 10-year CPI); see `../sources/market-data/inflation-expectations-2026-11-19.md`. On those figures the submitted 3% growth forever was about 0.5 to 0.8 points of real growth. Year 1 (2.25%) is below the 3.8% CPI forecast for 2026.

## Decision, 2026-12-05: raise growth

The report's own story is that Hill's grows in real terms (9.9% a year 2020–25, 44% of growth), so growth is raised:

| Input | Submitted | Revised | Why |
|---|---|---|---|
| Revenue growth, years 2–5 | 3.1% | 3.75% | Built by segment on 2025 sales: Hill's 6% (22.6%), Latin America 4% (23.4%), the rest 2.5%, about inflation (53.9%) |
| Growth forever | 3.0% | 4.0% | About 1.5 to 1.8 points of real growth; below the 4.82% risk-free rate |
| Value per share | $64.61 | **$75.99** | `dcf-real-growth-cases-output.txt` |
| Overpriced by | 35% | 23% | Against $98.71 |

`../inputs.yaml` now carries `terminal_growth` 0.04 and `../model-output.md` is regenerated from it (the repo model's three-year cross-check: $60.85 → $71.02). That model still uses the 2026-11-21 cost of capital of 8.34%, not the submitted 8.16%.

## Where to resume

1. **Workbook.** Enter years 2–5 growth 3.75% and growth forever 4% in the `fcffsimpleginzu` Google Sheet and confirm $75.99. The script replicates the workbook, but the report should quote the workbook.
2. **Report text** (the source document for the PDF):
   - Page 2: fair value $64.61 → $75.99; "overpriced by about 35%" → about 23%; the sentence calling "steady 3% growth forever" generous.
   - Page 5: buyback overpayment $3.33B → about $2.23B. It still exceeds the gain from the debt (about $1.8B), but by about 1.3 times, not "more than twice." The script gets $3.35B at $64.61 against the report's $3.33B; check which share count the report used.
   - Page 6: the growth bullets; the "earn back their cost" case $53.51 → $56.22. The $84.99 case (growth forever at 4.82%) stays as the ceiling.
   - Page 6: say why growth is above inflation (Hill's) and cite the inflation figures.
   - Page 7: "$65.10–$66.31 with the debt and dividend changes" needs rerunning with the new growth; it comes from the capital-structure work, not this script.
3. **Repo sync, optional.** `../final-report.md`, the lesson logs and `../professor-spreadsheet/results.md` still describe the 2026-11-21 version (8.34%, $61.83). Bring them to the submitted version only if the repo copy needs to match.

## Files

| File | What it is |
|---|---|
| `final-report-submitted.pdf` | The report as submitted |
| `dcf-assumption-register.md` | Every input behind $64.61, with a swing table, reverse DCF and stacked cases |
| `dcf-stack-cases.py`, `dcf-stack-cases-output.txt` | Replication of the submitted workbook ($64.61) with the swing table and stacked cases |
| `dcf-real-growth-cases.py`, `dcf-real-growth-cases-output.txt` | The revised growth cases, real growth against expected inflation, and the buyback overpayment at each value |
