---
title: "Colgate-Palmolive (CL) — Lesson 07: Country Risk Premiums"
status: active
owner: weprintmoney
created: 2026-11-21
last_updated: 2026-11-27
---

# Colgate-Palmolive (CL) — Lesson 07: Country Risk Premiums

### Lesson 07 — Country Risk Premiums

- **Lesson 07, Session 7 · Part 1 — "Implied Equity Risk Premiums and Building Country Risk Off Them"** ([transcript](../../01-foundations-and-discount-rates/lesson-07/session-7-part-1.md))
    - Quote: "a company's risk does not come from where it's incorporated but from where it does business."
    - Question for Colgate-Palmolive: How much of Colgate-Palmolive's revenue (or production, if that is the better measure) comes from outside its home country, and what is its revenue-weighted equity risk premium compared with the flat home-country number?
    - Sources needed: Revenue by geography; regional equity risk premiums.
    - Where to find: ledger `country.exposures`, `country.weighted_erp`, `market.mature_erp`, `facts.segment-results-2025`; `sources/filings/cl-10k-fy2025.txt` note 14; `sources/market-data/country-risk-regions-2026-07-01.md`.
    - Answer: About two-thirds. The 10-K says approximately two-thirds of net sales come from outside the United States and approximately 45% from emerging markets (`country.exposures`). The weight used for the risk premium is one-third, 33.33%, as the 10-K states it. The exact figure from note 14 is 32.67%: the two disclosed United States figures sum to $6,658M of $20,382M of net sales (`facts.segment-results-2025`). Revenue is the right measure for Colgate. Toothpaste, soap and pet food are sold to local consumers in local currency, and the risk that matters is whether those consumers keep buying and what their currency is worth. Production is local too in most regions, so it would give a similar picture, but the 10-K does not report production by country. The revenue-weighted premium is 5.10%, against 3.61% for the United States alone and a mature-market premium of 3.39% (`country.weighted_erp`, `market.mature_erp`). The 1.71 points over the mature premium is worth 1.25 points of cost of equity and 1.13 points of cost of capital: 8.54% and 8.16% with it, 7.29% and 7.03% without (`facts.cost-of-capital-alternatives`). It is the largest adjustment in the cost of capital, and ignoring it because Colgate is a New York company would be the mistake this lesson warns about.

- **Lesson 07, Session 7 · Part 2 — "Company Equity Risk Premiums and Implied ERP"** ([transcript](../../01-foundations-and-discount-rates/lesson-07/session-7-part-2.md))
    - Quote: "For every one of these companies, I'm looking past the country of incorporation to where they do business."
    - Question for Colgate-Palmolive: What is Colgate-Palmolive's weighted equity risk premium in numbers, which single country exposure moves it most, and what would make that exposure change?
    - Sources needed: Weights and premiums by region; sensitivity to the emerging-market share.
    - Where to find: ledger `country.exposures`, `facts.country-premium-method`, `facts.us-country-premium-treatment`, `facts.segment-results-2025`; `module-1-cross-checks-output.md` §3.
    - Answer: 5.10% = 33.33% × 3.61% + 45% × 6.59% + 21.67% × 4.32% (`country.exposures`). United States sales are priced at the 3.61% United States premium; emerging markets at the 3.39% mature-market premium plus 3.20%; other developed markets at 3.39% plus 0.93%. The emerging-market slice moves it most: it adds 1.44 of the 1.71 points over the mature premium, other developed markets add 0.20 and the United States' own 0.22% adds 0.07 (`facts.country-premium-method`). Inside that slice Latin America is the largest piece, $4,776M of sales at a 4.03% country risk premium, ahead of Asia Pacific at $2,814M and 1.41% and Africa/Eurasia at $1,172M and 4.09% (`country.exposures` source note). What would change it: the mix, and the premiums. If emerging markets were 40% or 50% of sales and not 45%, the weighted premium would be 4.95% or 5.25% (`facts.country-premium-method`). Latin American sales were flat in dollars in 2025 while Europe grew, which pulls the mix slowly toward lower-risk markets. Damodaran also re-rates every country each January and July.

## Module 1 Step — Questions for This Lesson

- **Country risk and weighted ERP**
  - What is the best measure of the company's country exposure (revenues, production, assets)? Revenues, by where the customer is. Consumer staples are sold and largely made in the same market, and revenue is the only measure the 10-K reports by region.
  - What is the geographic breakdown of that measure? United States 33.33%, emerging markets 45%, other developed markets 21.67% (`country.exposures`). The first two come from the company's own statement in note 14; the third is the remainder.
  - What is the weighted average ERP? 5.10% (`country.weighted_erp`; model-output.md §1).
  - Why might that ERP change? A shift in the sales mix; a change in sovereign ratings; a move in the mature-market premium, which has already happened since 2026-11-01 (lesson 6); or a change in the United States' rating, which sets the 0.22% between its premium and the mature-market premium (below).

## Notes

2026-11-27: balance sheet moved to the 10-Q for the quarter to 2026-09-30, country risk to the July 2026 table, and the United States premium separated from the mature-market premium; numbers above updated.

The weighted premium is 5.10%. Two limits on confidence, in order of size, and one point that is now settled.

First, the emerging-market premium of 3.20% is built from regional averages weighted by the Oral, Personal and Home Care regions' sales, because the 10-K gives no sales by country. A regional average treats Mexico and Argentina alike. This is an estimate, and it could be off by half a point either way.

Second, the three-way split uses the company's rounded statements ("approximately two-thirds", "approximately 45%"). The United States weight is one-third, as the 10-K states it; the exact figure from note 14 is 32.67%.

Third, a point that was open and is now closed. Damodaran's July 2026 table gives the United States, rated Aa1, a country risk premium of 0.22% over the mature market (`facts.us-country-premium-treatment`). The 3.61% implied premium on the S&P 500 is therefore the premium for the United States, and the mature-market premium is 3.39%. The ledger prices United States sales at 3.61% and adds the regional premiums to 3.39%, which gives the weighted 5.10%. Had 3.61% been read as the mature premium, the weighted premium would be 5.25% with nothing added for the United States, or 5.32% with its 0.22% on top (`module-1-cross-checks-output.md` §3). The report should state the reading adopted.

Hill's sells 66.4% of its product in the United States, and Oral, Personal and Home Care only 22.8% (`facts.segment-results-2025`). Lesson 10 uses one weighted premium for both; a segment-level valuation would give Hill's a lower one.
