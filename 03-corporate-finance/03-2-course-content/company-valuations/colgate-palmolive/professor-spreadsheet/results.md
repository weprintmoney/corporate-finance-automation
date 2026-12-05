---
title: "Colgate-Palmolive (CL) — results from the professor's spreadsheets"
status: active
owner: weprintmoney
created: 2026-11-21
last_updated: 2026-11-27
---

# Results from the professor's spreadsheets, analysis date 2026-11-20

Read on 2026-11-27 from the filled workbooks, which are `.xlsx` files calculated in Google Sheets. Inputs and their sources are in [inputs.md](inputs.md). Amounts in $M.

## capstru.xlsx — optimal debt ratio (cost of capital approach)

| Item | Current | Optimal | Change |
|---|---|---|---|
| Debt to capital | 8.78% | 30.00% | +21.22 points |
| Total debt | 7,554 | 25,806 | +18,252 |
| Beta | 0.73 | 0.90 | +0.17 |
| Cost of equity | 8.54% | 9.40% | +0.86 points |
| Rating | A1/A+ (actual) | A3/A− (synthetic) | |
| After-tax cost of debt | 4.31% | 4.45% | +0.14 points |
| Cost of capital | 8.16% | 7.91% | −0.25 points |
| Enterprise value | 84,407 | 90,070 | +5,663 (6.71%) |
| Value per share | $98.71 | $105.83 | +$7.12 (7.21%) |
| Interest coverage | 15.82 | 3.13 | |
| Debt to EBITDA | 1.56 | 5.32 | |
| Implied growth rate | 4.17% | | |

The current column agrees with `../model-output.md` section 1 (cost of capital 8.16%, debt ratio 8.78%).

| Debt ratio | Debt | Beta | Cost of equity | Interest | Interest coverage | Rating | Pre-tax cost of debt | Cost of capital |
|---|---|---|---|---|---|---|---|---|
| 0% | 0 | 0.68 | 8.29% | 0 | n/a | Aaa/AAA | 5.44% | 8.29% |
| 10% | 8,602 | 0.74 | 8.57% | 324 | 13.04 | Aaa/AAA | 5.44% | 8.13% |
| 20% | 17,204 | 0.81 | 8.94% | 828 | 5.10 | A2/A | 5.82% | 8.02% |
| 30% | 25,806 | 0.90 | 9.40% | 1,349 | 3.13 | A3/A− | 5.93% | 7.91% |
| 40% | 34,407 | 1.02 | 10.02% | 3,997 | 1.06 | Caa/CCC | 13.89% | 10.18% |
| 50% | 43,009 | 1.27 | 11.28% | not read | 0.55 | C2/C | 21.04% | 14.72% |

The sheet steps in tens. The repo model, on a one-point grid, puts the lowest cost of capital between 26% and 30% and rates the firm BBB at 30%, because it reprices all debt at the new rate. The workbook was run with "existing debt is refinanced" set to No, so it keeps current debt at its present interest; that is why its interest at 30% is 1,349 (the existing 267 plus the new debt of 18,252 at 5.93%) and its rating is A−.

## dividends.xlsx — cash returned against free cash flow to equity, 2018–2025

| Item | Eight-year total | Yearly average |
|---|---|---|
| Net income | 18,734 | 2,342 |
| Free cash flow to equity, before debt | 17,868 | 2,234 |
| Net debt issued | 951 | |
| Free cash flow to equity, at actual debt | 18,819 | |
| Dividends | 13,590 | 1,699 |
| Buybacks | 10,621 | 1,328 |
| Dividends plus buybacks | 24,211 | 3,026 |
| Dividend payout ratio | 72.54% | 73.95% |
| Cash returned as % of net income | 129.24% | |

| Year | Payout ratio | Cash paid as % of FCFE | Return on stock | Required return | Jensen's alpha |
|---|---|---|---|---|---|
| 2025 | 85.51% | 111.84% | −10.98% | 14.06% | −25.04% |
| 2024 | 61.92% | 122.29% | 16.57% | 19.53% | −2.96% |
| 2023 | 76.04% | 124.33% | 3.78% | 20.42% | −16.64% |
| 2022 | 94.73% | 119.10% | −5.44% | −12.58% | 7.14% |
| 2021 | 77.52% | 124.49% | 2.08% | 20.76% | −18.68% |
| 2020 | not read | not read | 27.17% (as entered) | 13.23% | 13.94% |
| 2019 | not read | not read | 18.60% (as entered) | 23.32% | −4.72% |
| 2018 | not read | not read | −19.19% (as entered) | −2.55% | −16.64% |

The sheet's return on equity (3,948% in 2025, 1,363% in 2024) is not usable: book equity was 54 and 212. Return on invested capital carries the project-quality argument instead.

For 2018–2020 only the required return and Jensen's alpha were read; the stock returns shown for those years are the inputs in [inputs.md](inputs.md). The averages of the performance ratios and the Forecasted Dividends & FCFE sheet were not read.

### Cash returned, net of option proceeds

Free cash flow to equity leaves out cash received when employees exercise options. Proceeds from option exercises (`../sources/filings/cl-multi-year-financials-fy2014-fy2025.tsv`, ProceedsFromStockOptionsExercised) were 329, 498, 874, 424, 418, 380, 638 and 101 for 2018 to 2025.

| Period | Cash returned less FCFE | Option proceeds | Gap net of option proceeds |
|---|---|---|---|
| 2018–2025 | 5,392 | 3,662 | 1,730 |
| 2021–2025 | 2,598 | 1,961 | 637 |

Buybacks net of option proceeds were 6,959 over 2018–2025 against 10,621 gross. The eight-year net gap is 7% of the 24,211 returned: Colgate returned about what it generated.

## fcffsimpleginzu.xlsx — valuation

| Case | Value of operating assets | Present value of terminal value | Value per share | Price as % of value |
|---|---|---|---|---|
| Base case: stable return on capital 20%, growth in perpetuity 3%, stable cost of capital 8.21% | 58,930 | 34,945 | $64.61 | 152.78% |
| Growth in perpetuity at the sheet default, 4.82% | 75,196 | not read | $84.99 | 116.14% |
| Stable return equal to the cost of capital, growth 4.82%, stable cost of capital 8.21% | 51,739 | not read | $55.60 | 177.55% |
| All sheet defaults: return equals cost of capital, growth 4.82%, stable cost of capital 9.05% | 48,452 | 24,806 | $51.48 | 191.76% |
| Base case with cost of capital 7.71% (beta 0.63); replication, not read from the workbook | 60,424 | not read | $66.48 | 148.48% |
| Base case with cost of capital 8.50% (beta 0.80); replication, not read from the workbook | 57,832 | not read | $63.23 | 156.11% |
| Base case with cost of capital 6.68% for years 1–5 (peer-median beta 0.41), stable rate 8.21%; replication, not read from the workbook | 64,022 | not read | $70.99 | 139.0% |
| Base case with 6.68% as the stable cost of capital as well; replication, not read from the workbook | 82,627 | not read | about $94.31 | 104.7% |

The first four rows were read from the workbook. The last four are replication figures: they come from the repo's rebuild of the workbook's `Valuation output` sheet, which agrees with the four workbook rows to the cent (`../valuation-cross-checks-output.md` section 4). The two peer-beta rows are not printed in that file; they come from the same replication function in `../valuation-cross-checks.py`, run on 2026-11-27 with a beta of 0.41.

Base case detail:

| Item | Value |
|---|---|
| Present value of ten years of cash flow | 23,985 |
| Terminal cash flow | 3,995 |
| Terminal value | 76,676 |
| Present value of terminal value | 34,945 |
| Value of operating assets | 58,930 |
| − Debt | 8,282 |
| − Minority interests | 352 |
| + Cash | 1,612 |
| + Non-operating assets | 82 |
| Value of equity | 51,990 |
| − Value of options | 439 |
| Value of equity in common stock | 51,551 |
| Shares | 797.9 |
| Value per share | $64.61 |

The workbook is left in the base-case state. Its cost of capital is 8.16% in years 1 to 5, then 8.17%, 8.18%, 8.19%, 8.20% and 8.21% in years 6 to 10. The sheet's return on invested capital is 42.70% in the base year. Terminal value is 59.3% of the value of operating assets.

### Further cases from the replication

These were not run in the workbook. They are the replication with one input changed from the $64.61 base case (`../valuation-cross-checks-output.md` section 5):

| Case | Value per share |
|---|---|
| New investment earns only its cost (stable return 8.21%), growth 3% | $53.51 |
| Today's 34.56% return on capital forever, growth 4.82% | $93.62 |
| Margins as consensus publishes them, 21.2% rising to 22% | $67.14 |
| Margin held at the trailing 19.17% | $57.22 |
| Margins rising to 24.0%, the 2017 level | $73.28 |
| Sales to capital 1.79, the sheet's global default | $63.95 |
| Debt at fair value, 6,988 plus leases 566 | $65.52 (+$0.91) |
| Pension and retiree-benefit shortfall subtracted after tax | $63.40 (−$1.21) |
| Minority interests at an estimated 2,210 in place of book value of 352 | $62.28 |
| Those three bridge items together | $61.99 |
| Move to 20% debt (8.04% for years 1–5), stable rate unchanged or lowered by the same 0.12 points | $65.10 to $66.31, a gain of $0.49 to $1.70 |

What the $98.71 price requires, one input at a time: a target operating margin of 31.9%, or growth in perpetuity of 5.47%, or a cost of capital of 6.53% in every year.

## Evidence behind the valuation inputs

| Input | Evidence |
|---|---|
| Option maturity 4 years | FY2025 10-K stock option table: weighted-average remaining contractual life 4 years; options have an eight-year term |
| Effective tax rate 23.5% | FY2025 10-K MD&A: 26.1% reported, 23.1% excluding the write-down and other items. Q3 2026 10-Q: 23.8% for the first nine months of 2026 |
| Operating leases 566 at 2026-09-30 | The 10-Q gives no lease liability, so the year-end figure is carried forward |
| Stable return on capital 20% | A judgment. Benchmarks: the sheet's base-year return 42.70%; US household products after-tax return on capital 34.42% (Damodaran, January 2026) |
| Growth in perpetuity 3% | Consensus revenue growth 2.3% to 3.5% (Capital IQ); sales grew 3.3% a year from 2016 to 2025 |
| Margins 20.5% rising to 21.3% | Consensus margins (21.2% rising to 22%) leave out restructuring and similar charges; see the table below |

Charges the company leaves out of its adjusted operating profit, other than write-downs:

| Period | Reported operating profit plus write-downs | Company-adjusted operating profit | Charges left out |
|---|---|---|---|
| 2023 | 3,984 | 4,036 | 52 |
| 2024 | 4,268 | 4,353 | 85 |
| 2025 | 4,225 | 4,347 | 122 |
| First nine months of 2026 | 3,069 | 3,396 | 327 |

Sources: FY2025 and FY2024 10-K MD&A; Q3 2026 10-Q MD&A. The total is 586 over 3.75 years, about 156 a year, or roughly 0.7% of sales. The Strategic Growth and Productivity Program (approved July 2025, expanded April 2026) is estimated at 350 to 550 in total, of which 346 has been booked (10-Q note).
