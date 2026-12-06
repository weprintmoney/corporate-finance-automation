---
title: "Colgate-Palmolive (CL) — DCF assumption register (submitted version)"
status: active
owner: weprintmoney
created: 2026-11-30
last_updated: 2026-12-05
---

# Colgate-Palmolive (CL) DCF: assumption register for the submitted valuation

The inputs behind the $64.61 in `final-report-submitted.pdf`, with a swing table, a reverse DCF and stacked cases. Numbers come from `dcf-stack-cases.py`, which replicates the workbook to the cent.

## Headline

| | Value |
|---|---|
| DCF value per share | $64.61 |
| Market price (2026-11-20) | $98.71 |
| Gap | value 35% below price (price 53% above value) |
| Peer EV/EBITDA implied price (6 household peers, median 15.35×) | $89.23 |
| Terminal value as share of operating assets | 59% |

Data: market 2026-11-20; balance sheet 2026-09-30; trailing 12 months to 2026-09-30. $M unless noted.

## 1. Assumption register

### Cash flows

| Input | Value | Why we chose it | Comparison point |
|---|---|---|---|
| Base revenue (TTM) | 21,285 | 10-K 2025 + 9M 2026 − 9M 2025 | |
| Base operating income (TTM) | 4,080 | Reported 3,161 + 919 non-cash goodwill/intangible write-down (Filorga). Restructuring and litigation charges left in: booked most years | Capital IQ EBIT 4,398 (excludes restructuring) |
| Revenue growth, year 1 | 2.25% | Consensus NTM revenue 21,764 | Consensus |
| Revenue growth, years 2–5 | 3.1% | Consensus 2027–30 CAGR 3.07% | 2016–25 actual 3.3%; mgmt says categories grow 1.5–3% |
| Operating margin, year 1 | 20.5% | Consensus 21.2% less 0.7 pt for restructuring charges consensus excludes | 2025 actual 20.7% (pre-write-down); 2017 24.0%; 10-yr high 26.0% |
| Target margin (year 5) | 21.3% | Consensus 2028 22% less same 0.7 pt | US household products average 18.6% |
| Sales to capital, years 1–10 | 2.2 | Colgate's own 2.22; US household products 2.21 | Sheet default (global) 1.79 |
| Tax rate | 23.5% effective → 25% marginal by year 10 | 2025 ex write-down 23.1%; 9M 2026 23.8% | Sheet default convergence |
| Advertising | Expensed (not capitalized) | Doesn't change cash flows; used only for ROIC (34.6% reported → 22.0% capitalized) | |

### Discount rate

| Input | Value | Why we chose it | Comparison point |
|---|---|---|---|
| Risk-free rate | 4.82% | 10-yr Treasury 5.04% less 0.22% US default spread (Aa1) | |
| Equity risk premium | 5.10% | Weighted by sales: 33% US at 3.61% (Damodaran Nov 2026 implied), 45% EM at 6.59%, 22% other developed at 4.32% | US-only 3.61%; EM adds 1.44 pt of the 5.10% |
| Beta (levered) | 0.73 | Bottom-up: household products 0.741 unlevered (77% of sales), food processing 0.469 (Hill's, 23%) → 0.68 unlevered, relevered at 9.6% D/E | Regression 0.32 (R² 0.06); 6 household peers median ≈0.41 |
| Cost of equity | 8.54% | 4.82% + 0.73 × 5.10% | |
| Pre-tax / after-tax cost of debt | 5.74% / 4.30% | S&P A+; 5.04% + 0.70% spread; 25% tax | Synthetic rating AAA |
| Debt ratio (market) | 8.78% | 7,554 debt incl. leases (fair value) / 86,021 | |
| Cost of capital, years 1–5 | 8.16% | | Damodaran Jan 2026 US household products industry average 7.03% |
| Cost of capital, stable (after year 10) | 8.21% | rf 4.82% + 3.39% mature premium (overrides sheet default 9.05%) | |

### Terminal

| Input | Value | Why we chose it | Comparison point |
|---|---|---|---|
| Growth forever | 3.0% | History 3.3%; consensus 2.3–3.5% | Sheet default = risk-free 4.82% |
| Return on new capital forever | 20% | Below today's 34.6% (42.7% base-year in sheet) because new money went to acquisitions; ≈ ad-capitalized 22% | Sheet default = cost of capital (8.21%) |
| Implied terminal reinvestment rate | 15% | 3% ÷ 20% | |

### Equity bridge

| Item | Value | Note |
|---|---|---|
| Value of operating assets | 58,930 | PV 10 yrs 23,985 + PV terminal 34,945 |
| − Debt | 8,282 | **Book**, incl. leases (WACC uses fair value 7,554: inconsistency worth +$0.91/share) |
| − Minority interests | 352 | Book. Market estimate ≈2,210 would cost −$2.33/share |
| + Cash | 1,612 | |
| + Non-operating assets | 82 | Equity-method investments |
| − Options | 439 | 12.6M at $79 strike, 4 yr, σ 19% |
| ÷ Shares | 797.9M | Incl. 3.0M RSUs/PSUs |
| Not deducted | Pension/retiree shortfall 1,283 (962 after tax) | Would cost −$1.21 to −$1.61/share |

## 2. Swing table: one input at a time

From a script that replicates the spreadsheet to the cent. Gap closed = share of the $34.10 gap.

| Change (one at a time) | Value | Change | Gap closed |
|---|---|---|---|
| Growth forever = risk-free 4.82% (sheet default) | $84.99 | +20.39 | 60% |
| Stable cost of capital 7.03% (household products industry average) | $79.52 | +14.91 | 44% |
| Growth forever 4.0% | $73.68 | +9.07 | 27% |
| Target margin 24% (2017 level) | $73.28 | +8.67 | 25% |
| Beta 0.41 (peer median), years 1–5 only | $70.98 | +6.37 | 19% |
| Cost of capital 7.03%, years 1–5 only | $69.42 | +4.81 | 14% |
| ERP US-only 3.61%, years 1–5 | $68.77 | +4.16 | 12% |
| Growth forever 3.5% | $68.68 | +4.07 | 12% |
| Stable ROIC 34.6% (no fade) | $67.86 | +3.26 | 10% |
| Revenue growth years 2–5 +1 pt | $67.65 | +3.04 | 9% |
| Consensus margins as published (no 0.7 pt haircut) | $67.14 | +2.53 | 7% |
| Beta 0.63 (regression + 2 SE) | $66.50 | +1.89 | 6% |
| Tax stays 23.5% forever | $65.65 | +1.04 | 3% |
| Stable cost of capital 8.16% (= current, not 8.21%) | $65.10 | +0.49 | 1% |

Cash-flow inputs (growth in years 1–5, margins, sales to capital, tax) barely move the value. The value depends almost entirely on the **long-run cost of capital** and **long-run growth**.

## 3. Reverse DCF: what the price requires

Each line changes one input alone:
- Flat cost of capital, all years: **6.53%** (we use 8.16% → 8.21%)
- With consensus margins: 6.65% at g = 3%, 6.97% at g = 3.5%, 7.30% at g = 4%
- Or target margin 31.9% (10-yr high 26.0%)
- Or growth forever 5.47% (above risk-free)
- Or revenue growth 12.3%/yr in years 2–5

## 4. Stacked cases: changes we can each defend, made together

| Stack | Value | vs price |
|---|---|---|
| A. Consensus margins (no haircut), stable cost of capital 8.16%, tax 23.5% forever, g 3.5% | $73.13 | −26% |
| B. A + Damodaran's household products industry cost of capital (7.03%) in all years | **$98.72** | **0%** |
| C. B + g 4% | $110.01 | +11% |
| D. Keep our cost of capital; consensus margins, tax 23.5%, g 4%, ROIC 25% | $80.58 | −18% |

**Stack B lands exactly on the price.** The whole gap comes down to one question: should Colgate's cost of capital be 8.16%, or the 7.03% industry average for US household products? Most of the 1.1-point difference comes from two choices:
1. Pricing 45% emerging-market sales at a 6.59% ERP, which adds about 1.1 points to the cost of equity.
2. Using an industry beta of 0.73 when every directly observed beta (Colgate 0.32, peers ≈0.41) is far lower.

## 5. The sector question

Colgate trades at 16.85× EV/EBITDA, against a 15.35× median for six household peers (P&G, Kimberly-Clark, Clorox, Church & Dwight, Reckitt, Henkel). Our cost of capital, applied the same way to those peers, would likely value them 25–35% below market too. So the report's real claim is that the whole branded-staples sector is overvalued by about a third. Is that more plausible than this alternative: our cost of capital for a low-beta, A+-rated staple is about 1 point too high, because we stacked an EM country-risk premium on an industry beta?

## Things we already know are soft

- Beta 0.73 is the least certain input. The regression beta is unusable (R² 0.06), but the peer betas are low too.
- The EM country-risk weighting is a course method (Damodaran's operations-weighted ERP), but US peers with similar EM exposure trade at similar multiples.
- The stable cost of capital (8.21%) is above the current one (8.16%), even though the beta is below 1.
- Growth forever (3%) is below the risk-free rate (4.82%). Damodaran allows that, but the sheet's default is g = rf.
- The bridge mixes book debt with a fair-value WACC weight. Minority interest is at book value. Pension is not deducted. Net effect is about −$1 to −$3 a share.
