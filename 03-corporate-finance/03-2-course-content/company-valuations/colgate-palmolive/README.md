---
title: "Colgate-Palmolive (CL) — Valuation Run"
status: draft
owner: weprintmoney
created: 2026-11-21
last_updated: 2026-11-27
---

# Colgate-Palmolive (CL)

A `/value-company` run for the course final project. Colgate-Palmolive is a US-listed consumer products company with two segments: Oral, Personal and Home Care (77% of 2025 sales) and Hill's Pet Nutrition (23%). About two-thirds of sales come from outside the United States.

| Item | Value |
|---|---|
| Type | public |
| Base year | FY2025 (10-K filed 2026-02-23) |
| Trailing twelve months and balance sheet | to 2026-09-30 (10-Q filed 2026-10-30) |
| Analysis date | 2026-11-20 |
| Currency | USD |

## Where the run stands

Done: sources compiled; ledger filled and validated; model run; lessons 1–36 and walkthrough steps 1–36 written, with the walkthrough summary and glossary; the professor's `capstru.xlsx`, `dividends.xlsx` and `fcffsimpleginzu.xlsx` filled in Google Sheets (`professor-spreadsheet/results.md`); debt design numbers from `macrodur.xlsx` (`professor-spreadsheet/macro-sensitivity-output.md`); valuation history, sensitivities and peer pricing in `valuation-cross-checks-output.md`. The valuation report is written (`final-report.md`, `final-report.docx`) and has been reviewed; the review's findings are corrected in the report and in the supporting files.

Corrected on 2026-11-27 (see the corrections log): the ledger, `model-output.md` and the three cross-check outputs are regenerated on the corrected inputs. The professor's three workbooks were rerun with the corrected inputs and read the same day (`professor-spreadsheet/inputs.md`, `professor-spreadsheet/results.md`). The valuation workbook agrees to the cent with the repo's replication in the four cases read (`valuation-cross-checks-output.md` section 4).

Where the valuation landed: $64.61 a share in the base case against a price of $98.71; $51.48 on all the workbook's defaults and $84.99 with growth in perpetuity at 4.82%; about $89 on the multiples of six household and personal care companies from Capital IQ's default list. The debt recommendation of 20% stands, with the cash paid out as dividends, not buybacks, while the price is above the estimated value (`lesson-22.md`, `lesson-34.md`).

The report's valuation runs in the professor's `fcffsimpleginzu.xlsx`. Section 6 of `model-output.md` is the repo cross-check on a three-year consensus forecast, not the valuation.

## Decisions made (2026-11-21, updated 2026-11-27)

| Decision | Choice | Alternative quoted beside it |
|---|---|---|
| Base operating income | 4,225: reported 3,306 plus the 919 non-cash write-down. Restructuring and litigation charges stay in; 2,211 of write-downs since 2021 is added back to invested capital | 3,306 as reported |
| Cost of debt | S&P's A+ rating, 5.74% | Synthetic AAA from coverage, 5.44% |
| Balance sheet date | The 10-Q for the quarter to 2026-09-30, the latest report filed before the analysis date: debt 7,554 (fair value 6,988 plus leases 566), cash 1,612, minority interests 352. Income and cash flows stay at fiscal 2025 | The 10-K balance sheet at 2025-12-31 |
| Equity risk premium date | Damodaran's start-of-November implied premium on the S&P 500, 3.61% | A premium recomputed after the 8.8% fall in the S&P 500 |
| United States premium | The 3.61% is the premium for the United States. The mature-market premium is 3.39%, that figure less the 0.22% default spread for the United States' Aa1 rating. United States sales are priced at 3.61%; the weighted premium is 5.10% | Reading 3.61% as the mature premium: 5.25% with nothing added for the United States, 5.32% with its 0.22% on top |
| Country risk table | Damodaran's July 2026 regional premiums | The January 2026 table |
| Beta for Hill's | Food Processing, 0.47 | No pet food industry in the dataset |
| Beta | Industry average, 0.73 levered: the course's method and an average over 188 companies. Confidence is low; the honest range is 0.41 to 0.80 | Median of six large household peers, about 0.41: cost of capital 6.68%, value $70.99 if it fades to the mature rate and about $94.31 if it lasts forever |
| Stable return on capital | 20% | The spreadsheet default: return equals cost of capital |
| Growth in perpetuity | 3%: consensus revenue growth is 2.3% to 3.5% and sales grew 3.3% a year from 2016 to 2025 | The spreadsheet default, the 4.82% riskfree rate |
| Forecast margins | 20.5% rising to 21.3%: consensus less about 0.7 points for restructuring and similar charges, which consensus leaves out and operating income here keeps in | Consensus as published, 21.2% rising to 22% |
| Sales to capital | 2.2: Colgate's own ratio and the US household products average | The spreadsheet's global default, 1.79 |
| Valuation headline | Base case with both stable-period overrides, quoted beside the all-defaults result | All sheet defaults only |
| Bankruptcy cost for the adjusted present value (lesson 21) | 15% of firm value, range 10% to 25%; added to the ledger as `debt.bankruptcy_cost` | 25%, the lecture's Disney figure; the optimum moves from 30% to 26% |
| Recommended debt ratio (lesson 19) | 20%: holds a synthetic A− rating with operating income 20% lower | 30%, the unconstrained optimum in `capstru.xlsx` and the model; 25% as a middle course |
| How the borrowed cash is paid out (lesson 34) | Dividends, regular or special, while the price is above the estimated value. A judgment that depends on the valuation being right | Buybacks, which become the better route only at or below value |
| Comparison companies (lesson 35) | Capital IQ's default list of ten, priced on the six household and personal care companies; the ledger's `peers` block stays empty | A peer set built for Colgate, weighted for Hill's, with `fetch-peer-facts.py` |

## Open questions

| Question | Where raised |
|---|---|
| Moody's rating is not sourced | `sources/README.md` |
| `capstru.xlsx` rates the firm A− at 30% because it keeps existing debt at its present interest; the model reprices all debt and gets BBB. The report should say which it relies on | `lesson-18.md`, `professor-spreadsheet/results.md` |
| Currencies behind the 4,042 of foreign currency debt designated as a net investment hedge at 2026-09-30, and the duration of the notes, are not in the files | `lesson-23.md` |
| Ex-dividend price test not run (no daily prices); peer dividend data waits for the peer set | `lesson-25.md`, `lesson-28.md` |
| Minority interests are subtracted at book value, 352. On the earnings they receive (129 in 2025) an estimate is 2,210, which would put the base case at 62.28 | `lesson-33.md` |
| The pension and retiree-benefit shortfall of 1,283 is not subtracted in the valuation; after tax it is worth 1.21 a share | `lesson-33.md` |
| Kimberly-Clark's next-twelve-months figures on the Capital IQ page are 90% above its trailing revenue; the cause is not in the files and its forward multiples are left out | `lesson-35.md` |

## File map

| File | What it is |
|---|---|
| `inputs.yaml` | The ledger: every input with its source and date |
| `model-output.md` | Generated by `tools/model.py`; never hand-edited |
| `sources/` | Filings, Capital IQ pulls, market data; manifest in `sources/README.md` |
| `sources/market-data/country-risk-regions-2026-07-01.md` | Damodaran's July 2026 regional country risk premiums, added 2026-11-27; the ledger's country risk comes from here. The January file beside it still supplies the US industry averages |
| `lesson-01.md` … `lesson-12.md` | Module 1 question logs with answers (cost of capital) |
| `lesson-13.md` … `lesson-28.md` | Question logs for investment returns, financing mix and dividends |
| `lesson-29.md` … `lesson-36.md` | Question logs for valuation, value of control, relative valuation and the closing narrative |
| `walkthrough.md` | Plain-language trail, steps 1 to 36, with the ten-sentence summary and the glossary |
| `valuation-cross-checks.py`, `valuation-cross-checks-output.md` | Arithmetic quoted in lessons 29–36 (market value and cash flow history, growth, a replication of the valuation workbook with sensitivities, buybacks above value, peer multiples and regressions); generated, not hand-edited |
| `modules-2-4-cross-checks.py`, `modules-2-4-cross-checks-output.md` | Arithmetic quoted in lessons 13–28 (divisional rates, one-point debt schedule, stress tests, APV at other bankruptcy costs, FCFE by year, sector comparisons); generated, not hand-edited |
| `module-1-cross-checks.py`, `module-1-cross-checks-output.md` | Alternatives quoted in lessons 1–12 (regression diagnostics, cost of capital under other choices); generated, not hand-edited |
| `professor-spreadsheet/inputs.md`, `professor-spreadsheet/results.md` | What was typed into the professor's workbooks, and what they showed on 2026-11-27 |
| `professor-spreadsheet/originals/` | The professor's spreadsheets as downloaded 2026-11-21: `fcffsimpleginzu.xlsx`, `macrodur.xls`, `apv.xls`, `divfund.xls` |
| `final-report.md` | The report for submission: verdict, nine sections, judgment-call tables |
| `final-report.docx` | The Word version, built from `final-report.md` by `report-exhibits/build-report-docx.js` |
| `report-exhibits/` | The two exhibits (return on capital; cost of capital by debt ratio), the script that draws them, and the Word builder |
| `peer-payout-check.py`, `peer-payout-check-output.md` | Five-year dividends and buybacks against net income for Colgate and six household peers |
| `advertising-capitalized-check.py`, `advertising-capitalized-check-output.md` | Return on invested capital with advertising treated as an asset over three, five and ten years (the report's section 3 sensitivity) |

## Corrections log

| Date | What changed | Effect |
|---|---|---|
| 2026-11-27 | A reviewer found that the run mixed dates. Three corrections to the ledger, and one update. (1) The balance sheet moved from the 10-K (2025-12-31) to the 10-Q (2026-09-30): debt at fair value plus leases 7,554, cash and securities 1,612, minority interests 352; leases of 566 are carried forward because the 10-Q has no lease note; income and cash flows stay at fiscal 2025. (2) Country risk moved from Damodaran's January 2026 table to his July 2026 table (`sources/market-data/country-risk-regions-2026-07-01.md`): Latin America 4.03%, Asia 1.41%, Africa and Middle East 4.09%, Western Europe 0.93%. (3) The 3.61% implied premium on the S&P 500 is now treated as the United States premium, so the mature-market premium is 3.39%, emerging markets are priced at 6.59% and other developed markets at 4.32%. Update: top holders are Capital IQ's 2026-09-30 figures (BlackRock 8.80%, Vanguard Capital Management 7.13%, State Street 5.86%, Vanguard Portfolio Management 4.40%) | Debt ratio 8.78%; levered beta 0.7287; weighted premium 5.10%; cost of equity 8.54%; cost of capital 8.16%; stable-period cost of capital 8.21%; base-case value $64.61 a share, with the price at 152.78% of value. `model-output.md` and the three cross-check outputs are regenerated. The professor's three workbooks were rerun with the corrected inputs the same day: the valuation workbook shows $64.61 in the base case, matching the replication, and `capstru.xlsx` shows $105.83 a share at 30% debt against $98.71 |
