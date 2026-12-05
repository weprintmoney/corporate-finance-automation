---
title: "US expected inflation on the analysis date: market breakevens and professional forecasts"
status: active
owner: weprintmoney
created: 2026-12-05
last_updated: 2026-12-05
---

# US expected inflation, November 2026

Fetched 2026-12-05. Colgate is valued in US dollars, so US dollar inflation is the yardstick for whether a nominal growth rate means real growth or real decline. Two independent measures, one from bond prices and one from a survey, agree on a long-run rate of about 2.1% to 2.5%.

## Market measure: Treasury breakevens (FRED)

Breakeven inflation is the nominal Treasury yield minus the TIPS (inflation-protected) yield of the same maturity. Daily closes from `https://fred.stlouisfed.org/graph/fredgraph.csv?id=T10YIE,T5YIFR,DFII10,DGS10`.

| Date | 10-year breakeven (T10YIE) | 5-year, 5-year forward (T5YIFR) | 10-year TIPS yield (DFII10) | 10-year Treasury (DGS10) |
|---|---|---|---|---|
| 2026-11-16 | 2.20% | 2.15% | 2.92% | 5.12% |
| 2026-11-17 | 2.21% | 2.16% | 2.89% | 5.10% |
| 2026-11-18 | 2.19% | 2.15% | 2.88% | 5.07% |
| **2026-11-19** | **2.16%** | **2.10%** | **2.88%** | **5.04%** |
| 2026-11-20 | 2.15% | 2.12% | 2.77% | 4.92% |
| 2026-11-30 | 2.15% | 2.13% | 2.78% | 4.93% |
| 2026-12-04 | 2.11% | 2.10% | — | — |

2026-11-19 is the date of the 10-year Treasury rate in `inputs.yaml` (`market.govt_bond_rate` 5.04%, matching DGS10 above). On that date the 5.04% Treasury rate splits into about 2.88% real and 2.16% expected inflation.

## Survey measure: Survey of Professional Forecasters, Q4 2026 (Philadelphia Fed)

Source: `https://www.philadelphiafed.org/surveys-and-data/real-time-data-research/spf-q4-2026`

| Horizon | Headline CPI | Headline PCE |
|---|---|---|
| Current quarter (2026 Q4, annual rate) | 4.0% | 3.5% |
| 2026, Q4 over Q4 | 3.8% | 3.7% |
| 10-year average, 2026–2035 | **2.49%** (up 0.19 points from Q3) | 2.23% |

Near-term inflation is well above the long-run rate: forecasters expect it to fall back over the decade.

## What it means for the growth inputs

| Nominal growth in the valuation | Real growth at 2.16% (breakeven) | Real growth at 2.49% (forecasters' CPI) |
|---|---|---|
| Year 1: 2.25% | +0.1% (−1.5% against 2026's 3.8% CPI) | −0.2% |
| Years 2–5: 3.1% | +0.9% | +0.6% |
| Growth forever: 3.0% | +0.8% | +0.5% |
| Growth forever: 4.0% | +1.8% | +1.5% |
| Risk-free rate: 4.82% | +2.7% | +2.3% |

Against long-run expected inflation, 3% growth forever is slightly positive in real terms (about 0.5% to 0.8%), not negative. Year 1 is the exception: 2.25% is below the inflation rate expected for the coming year.
