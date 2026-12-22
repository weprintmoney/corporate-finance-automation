#!/usr/bin/env python3
"""Run the numeric spine of a /value-company valuation from a ledger (inputs.yaml).

Sections, in course order:
  1. Cost of capital at actual weights (and at book weights, if book values are in the ledger)
  2. Synthetic rating from interest coverage, under each numerator the ledger supplies
  3. Optimal debt ratio: the iterative rating loop from 0% to 70% debt, per numerator
  4. Stress test: operating income down 10%, 20%, 30%
  5. Free cash flow to equity vs. cash returned, for each year in company.history
  6. DCF: explicit forecast, terminal value (two methods), bridge to value per share
  7. Relative valuation: the company's multiples against the peer median

Usage: python3 model.py <inputs.yaml> > model-output.md

Rates: the cost of equity starts from market.risk_free_rate (the government bond rate net of the
sovereign default spread). The cost of debt starts from market.govt_bond_rate, because rating default
spreads are measured over the government bond yield. The ratings table is the JSON file the ledger
names in market.ratings_table, so every valuation keeps the table it was run with.

Everything printed is computed from the ledger. Nothing here is a judgment call; the judgment
calls are the modeling_choices block in the ledger, which this script reports but does not make.
Generalized from the 2026-10 SolarWinds capital-structure rerun, which this model replaced.
"""
import json
import os
import statistics
import sys

import yaml



def load_table(ledger_path, L):
    """The ratings table the ledger names (a ratings-spreads.json snapshot), as (min coverage, spread, rating) rows."""
    rel = L.get("market.ratings_table")
    if not rel:
        sys.exit("model.py: ledger is missing market.ratings_table (path to a ratings-spreads.json snapshot)")
    here = os.path.dirname(os.path.abspath(ledger_path))
    path = os.path.join(here, str(rel))
    if not os.path.exists(path):                       # an alternatives/ ledger names the company folder's file
        path = os.path.join(os.path.dirname(here), str(rel))
    with open(path) as fh:
        data = json.load(fh)
    size = L.get("modeling_choices.firm_size_table", "small")
    rows = [(float(r["min_coverage"]), float(r["spread"]), r["rating"].split("/")[-1]) for r in data[size]]
    return sorted(rows), data.get("as_of", "unknown date")


class Ledger:
    def __init__(self, data):
        self.d = data

    def get(self, path, default=None):
        cur = self.d
        for key in path.split("."):
            if not isinstance(cur, dict) or key not in cur:
                return default
            cur = cur[key]
        if isinstance(cur, dict) and "value" in cur:
            return cur["value"]
        return cur if cur is not None else default

    def num(self, path, default=None):
        val = self.get(path, default)
        return float(val) if isinstance(val, (int, float)) and not isinstance(val, bool) else default


def money(x):
    return "${:,.1f}M".format(x)


def pct(x):
    return "{:.2%}".format(x)


def spread_for(cov, table):
    spread, rating = table[0][1], table[0][2]
    for lo, sp, name in table:
        if cov > lo:
            spread, rating = sp, name
    return spread, rating


def spread_for_rating(rating, table):
    name = str(rating).split("/")[-1].strip()
    for lo, sp, rname in table:
        if rname == name:
            return sp
    return None


def wacc_at(d, V, numerator, bu, rf, tb, erp, t, table):
    """Damodaran's loop: debt -> interest -> coverage -> rating -> rate, iterated to a fixed point.
    rf (net of sovereign default risk) prices equity; tb (the government bond rate) is the base for debt."""
    D = d * V
    kd = tb + .02
    for _ in range(50):
        cov = numerator / (D * kd) if D else 1e9
        sp, rating = spread_for(cov, table)
        kd = tb + sp
    interest = D * kd
    teff = t if interest <= numerator or not D else t * max(numerator, 0) / interest
    bl = bu * (1 + (1 - teff) * d / (1 - d)) if d < 1 else float("inf")
    ke = rf + bl * erp
    return (1 - d) * ke + d * kd * (1 - teff), (numerator / interest if D else None), rating, kd


# Ten-year cumulative default rates by rating, Altman's study of bonds, as tabled in lesson 21's slides.
# BB+ is not in the study and takes BB's rate; D is certain default.
ALTMAN_DEFAULT = {"AAA": 0.0007, "AA": 0.0051, "A+": 0.0060, "A": 0.0066, "A-": 0.0250, "BBB": 0.0754, "BB+": 0.1663,
                  "BB": 0.1663, "B+": 0.25, "B": 0.368, "B-": 0.45, "CCC": 0.5901, "CC": 0.70, "C": 0.85, "D": 1.0}


def optimum(V, numerator, bu, rf, tb, erp, t, table):
    grid = [x / 100 for x in range(0, 71)]
    rows = [(d,) + wacc_at(d, V, numerator, bu, rf, tb, erp, t, table) for d in grid]
    best = min(rows, key=lambda r: r[1])
    return best, rows


def main(path):
    with open(path) as fh:
        L = Ledger(yaml.safe_load(fh))

    table, table_as_of = load_table(path, L)
    company = L.get("meta.company")
    base_year = L.get("meta.base_year")
    currency = L.get("meta.currency")
    # Frontmatter for the repo's ownership check; no dates, so the output stays byte-identical for CI's diff
    print("---")
    print('title: "{} — Model Output"'.format(company))
    print("status: active")
    print("owner: {}".format(L.get("meta.analyst", "unknown")))
    print("---")
    print()
    print("# Model output: {} (base year {})".format(company, base_year))
    print()
    print("Generated by `.claude/skills/value-company/tools/model.py` from `{}`. Do not edit by hand; "
          "change the ledger and rerun.".format(path))
    print("Amounts in millions of {}. Rates as percentages. Ratings from Damodaran's {}-firm table, as of {} ({}).".format(
        currency, L.get("modeling_choices.firm_size_table", "small"), table_as_of, L.get("market.ratings_table")))
    print()

    # ---- inputs -------------------------------------------------------------------------------
    rf = L.num("market.risk_free_rate")
    tb = L.num("market.govt_bond_rate")
    sov = L.num("market.sovereign_default_spread")
    erp = L.num("country.weighted_erp") or L.num("market.mature_erp")
    t = L.num("market.tax_rate_marginal")
    g = L.num("market.terminal_growth")
    bu = L.num("beta.unlevered_bottom_up")
    D = L.num("company.debt_total")
    E = L.num("company.equity_value")
    cash = L.num("company.cash", 0.0)
    ebit = L.num("company.ebit")
    interest = L.num("company.interest_expense")
    # Coverage uses all interest incurred: interest capitalized into construction (data centers, plants)
    # is still owed to lenders, and leaving it out flatters the synthetic rating.
    interest_cov = interest + L.num("company.interest_capitalized", 0.0) if interest is not None else None
    for name, val in [("market.risk_free_rate", rf), ("market.govt_bond_rate", tb), ("equity risk premium", erp), ("market.tax_rate_marginal", t),
                      ("market.terminal_growth", g), ("beta.unlevered_bottom_up", bu), ("company.debt_total", D),
                      ("company.equity_value", E), ("company.ebit", ebit), ("company.interest_expense", interest)]:
        if val is None:
            sys.exit("model.py: ledger is missing {}".format(name))

    V = D + E
    d = D / V
    print("## Modeling choices (from the ledger)")
    print()
    for key in ["coverage_numerator", "firm_size_table", "sbc_treatment", "firm_value_basis", "beta_source",
                "kd_source", "terminal_method"]:
        print("- {}: {}".format(key, L.get("modeling_choices." + key, "(default)")))
    print()

    # ---- 1. cost of capital ---------------------------------------------------------------------
    bl = bu * (1 + (1 - t) * D / E)
    ke = rf + bl * erp
    kd_source = L.get("modeling_choices.kd_source", "observed")
    cov_ebit = ebit / interest_cov if interest_cov else None
    syn_spread, syn_rating = spread_for(cov_ebit if cov_ebit is not None else 1e9, table)
    kd_observed = L.num("debt.kd_pretax_observed")
    rating_actual = L.get("debt.rating_actual")
    if kd_source == "observed" and kd_observed is not None:
        kd, kd_label = kd_observed, "observed rate on the company's own debt"
        kd_basis = "at its observed rate"
    elif kd_source == "actual_rating" and rating_actual and spread_for_rating(rating_actual, table) is not None:
        kd, kd_label = tb + spread_for_rating(rating_actual, table), "government bond rate plus the spread for the {} agency rating".format(rating_actual)
        kd_basis = "at the {} agency rating's spread".format(rating_actual)
    else:
        kd, kd_label = tb + syn_spread, "government bond rate plus the synthetic-rating spread ({})".format(syn_rating)
        kd_basis = "at the synthetic {} rating's spread on the base year's interest expense".format(syn_rating)
    teff = t if interest <= ebit else t * max(ebit, 0) / interest
    wacc = (1 - d) * ke + d * kd * (1 - teff)

    print("## 1. Cost of capital at market weights")
    print()
    print("| Item | Value | How |")
    print("|---|---|---|")
    print("| Debt (D) | {} | company.debt_total |".format(money(D)))
    print("| Equity (E) | {} | company.equity_value |".format(money(E)))
    print("| Firm value (V = D + E) | {} | arithmetic |".format(money(V)))
    print("| Debt ratio (D/V) | {} | arithmetic |".format(pct(d)))
    print("| Debt to equity (D/E) | {:.4f} | arithmetic |".format(D / E))
    print("| Unlevered beta | {:.4f} | beta.unlevered_bottom_up |".format(bu))
    print("| Levered beta | {:.4f} | unlevered × (1 + (1 − t) × D/E) |".format(bl))
    print("| Government bond rate | {} | market.govt_bond_rate |".format(pct(tb)))
    if sov is not None:
        print("| Sovereign default spread | {} | market.sovereign_default_spread |".format(pct(sov)))
    print("| Risk-free rate | {} | market.risk_free_rate (government bond rate − sovereign default spread) |".format(pct(rf)))
    print("| Equity risk premium | {} | country.weighted_erp |".format(pct(erp)))
    print("| Cost of equity | {} | rf + levered beta × ERP |".format(pct(ke)))
    print("| Pre-tax cost of debt | {} | {} |".format(pct(kd), kd_label))
    print("| Marginal tax rate | {} | market.tax_rate_marginal |".format(pct(t)))
    if teff != t:
        print("| Effective tax benefit on interest | {} | interest exceeds operating income, so only part of it is deductible |".format(pct(teff)))
    print("| After-tax cost of debt | {} | pre-tax × (1 − t) |".format(pct(kd * (1 - teff))))
    print("| **Cost of capital (WACC)** | **{}** | E/V × ke + D/V × kd × (1 − t) |".format(pct(wacc)))
    # Book debt on the same definition as market debt: borrowings plus leases and other debt-like commitments
    Eb = L.num("company.equity_book")
    Db = (L.num("company.debt_book") or L.num("company.debt_face"))
    if Db is not None:
        Db += L.num("company.lease_debt", 0.0) + L.num("company.off_balance_sheet_debt", 0.0)
    if Eb and Db:
        Vb = Eb + Db
        wacc_book = (Eb / Vb) * ke + (Db / Vb) * kd * (1 - teff)
        print("| Cost of capital at book weights | {} | book D/V = {} ; for lesson 13's comparison only |".format(pct(wacc_book), pct(Db / Vb)))
    print()

    # ---- 2. synthetic rating --------------------------------------------------------------------
    numerators = [("EBIT", ebit)]
    amort = L.num("company.acquisition_amortization")
    if amort:
        numerators.append(("EBIT + acquisition amortization", ebit + amort))
    ebitda = L.num("company.ebitda_standardized")
    if ebitda:
        numerators.append(("EBITDA (standardized)", ebitda))
    ebitda_adj = L.num("company.ebitda_adjusted")
    print("## 2. Interest coverage and synthetic rating")
    print()
    if interest_cov != interest:
        print("Interest includes {} capitalized (company.interest_capitalized), so coverage reflects all interest incurred.".format(
            money(interest_cov - interest)))
        print()
    print("| Numerator | Amount | Interest | Coverage | Synthetic rating | Spread | Implied pre-tax cost of debt |")
    print("|---|---|---|---|---|---|---|")
    for label, num in numerators:
        cov = num / interest_cov
        sp, r = spread_for(cov, table)
        print("| {} | {} | {} | {:.2f}x | {} | {} | {} |".format(label, money(num), money(interest_cov), cov, r, pct(sp), pct(tb + sp)))
    if ebitda_adj:
        cov = ebitda_adj / interest_cov
        sp, r = spread_for(cov, table)
        print("| Company-adjusted EBITDA (adds back stock-based compensation; shown, not used) | {} | {} | {:.2f}x | {} | {} | {} |".format(
            money(ebitda_adj), money(interest_cov), cov, r, pct(sp), pct(tb + sp)))
    print()
    print("Agency rating in the ledger: {}.".format(rating_actual if rating_actual else "none disclosed"))
    print()

    # ---- 3. optimal debt ratio --------------------------------------------------------------------
    print("## 3. Optimal debt ratio (cost of capital approach)")
    print()
    print("Firm value held at {} ({} basis). Unlevered beta relevered at each debt ratio; the rating and the "
          "interest rate are iterated until they agree.".format(money(V), L.get("modeling_choices.firm_value_basis", "market")))
    print()
    chosen = L.get("modeling_choices.coverage_numerator", "ebit")
    chosen_label = {"ebit": "EBIT", "ebit_plus_acquisition_amortization": "EBIT + acquisition amortization",
                    "ebitda": "EBITDA (standardized)"}.get(chosen, "EBIT")
    results = {}
    print("| Coverage numerator | Optimal debt ratio | WACC at optimum | Rating at optimum | WACC at current ratio (same method) | Annual savings from moving | Value of moving (perpetuity at g) | Debt above (+) or below (−) optimum |")
    print("|---|---|---|---|---|---|---|---|")
    for label, num in numerators:
        (dopt, w_opt, cov_opt, r_opt, _), rows = optimum(V, num, bu, rf, tb, erp, t, table)
        w_cur = wacc_at(d, V, num, bu, rf, tb, erp, t, table)[0]
        savings = (w_cur - w_opt) * V
        gain = savings / (w_opt - g) if w_opt > g else float("nan")
        results[label] = dict(dopt=dopt, w_opt=w_opt, w_cur=w_cur, gain=gain, rows=rows)
        mark = " (chosen)" if label == chosen_label else ""
        print("| {}{} | {:.0%} | {} | {} | {} | {} | {} | {} |".format(
            label, mark, dopt, pct(w_opt), r_opt, pct(w_cur), money(savings), money(gain), money((d - dopt) * V)))
    print()
    print("### Schedule under the chosen numerator ({})".format(chosen_label))
    print()
    print("| Debt ratio | Levered beta | Cost of equity | Coverage | Rating | Pre-tax cost of debt | WACC |")
    print("|---|---|---|---|---|---|---|")
    rows = results.get(chosen_label, results["EBIT"])["rows"]
    dopt = results.get(chosen_label, results["EBIT"])["dopt"]
    for (dd, w, cov, r, kd_d) in rows:
        if round(dd * 100) % 10 == 0 or abs(dd - dopt) < 1e-9 or abs(dd - round(d, 2)) < 1e-9:
            bl_d = bu * (1 + (1 - t) * dd / (1 - dd))
            flag = " ← optimum" if abs(dd - dopt) < 1e-9 else (" ← current" if abs(dd - round(d, 2)) < 1e-9 else "")
            print("| {:.0%}{} | {:.3f} | {} | {} | {} | {} | {} |".format(
                dd, flag, bl_d, pct(rf + bl_d * erp), ("{:.2f}x".format(cov) if cov else "n/a"), r, pct(kd_d), pct(w)))
    print()

    # ---- 4. stress test --------------------------------------------------------------------------
    print("## 4. Stress test: operating income lower")
    print()
    chosen_num = dict(numerators).get(chosen_label, ebit)
    print("| Operating income | Numerator used | Optimal debt ratio | WACC at optimum |")
    print("|---|---|---|---|")
    for cut in [0.0, 0.1, 0.2, 0.3]:
        num = chosen_num * (1 - cut)
        (dopt_s, w_s, _, _, _), _ = optimum(V, num, bu, rf, tb, erp, t, table)
        print("| down {:.0%} | {} | {:.0%} | {} |".format(cut, money(num), dopt_s, pct(w_s)))
    print()

    # ---- 5. FCFE vs cash returned ------------------------------------------------------------------
    hist = L.get("company.history") or []
    if hist:
        print("## 5. Free cash flow to equity vs. cash returned")
        print()
        print("FCFE = net income + non-cash impairments − (capex − D&A) − change in working capital + (debt issued − debt repaid). "
              "Cash returned = dividends + buybacks.")
        print()
        print("| Year | Net income | Impairments added back | Net capex | Change in WC | Net new debt | FCFE | Cash returned | Returned − FCFE | Cash balance |")
        print("|---|---|---|---|---|---|---|---|---|---|")
        tot_fcfe = tot_ret = 0.0
        for r in hist:
            ni, da_, cx, wc = r.get("net_income", 0.0), r.get("da", 0.0), r.get("capex", 0.0), r.get("change_wc", 0.0)
            nd = r.get("debt_issued", 0.0) - r.get("debt_repaid", 0.0)
            imp = r.get("impairment", 0.0)
            fcfe = ni + imp - (cx - da_) - wc + nd
            ret = r.get("dividends", 0.0) + r.get("buybacks", 0.0)
            tot_fcfe += fcfe
            tot_ret += ret
            print("| {} | {} | {} | {} | {} | {} | {} | {} | {} | {} |".format(
                r.get("year"), money(ni), money(imp), money(cx - da_), money(wc), money(nd), money(fcfe), money(ret), money(ret - fcfe), money(r.get("cash", 0.0))))
        print("| **Total** | | | | | | **{}** | **{}** | **{}** | change {} |".format(
            money(tot_fcfe), money(tot_ret), money(tot_ret - tot_fcfe), money(hist[-1].get("cash", 0.0) - hist[0].get("cash", 0.0))))
        print()

    # ---- 6. DCF -------------------------------------------------------------------------------------
    years = L.get("forecast.years") or []
    if years:
        print("## 6. Discounted cash flow")
        print()
        fcffs, derived = [], False
        s2c = L.num("forecast.sales_to_capital")
        prev_rev = L.num("company.revenue")
        for r in years:
            if r.get("fcff") is not None:
                fcffs.append(float(r["fcff"]))
            else:
                derived = True
                rev, margin = float(r["revenue"]), float(r["ebit_margin"])
                reinvest = (rev - prev_rev) / s2c if s2c and prev_rev is not None else 0.0
                fcffs.append(rev * margin * (1 - t) - reinvest)
            prev_rev = float(r.get("revenue", prev_rev or 0.0))
        n = len(fcffs)
        wacc_stable = L.num("forecast.wacc_stable") or wacc
        # Lesson 32: a stable-growth firm has a beta closer to one and a debt ratio closer to the industry or its
        # optimum. When the ledger gives both, the terminal cost of capital is rebuilt from them instead of carrying
        # today's risk forever. The cost of debt is the one the section 3 schedule assigns at the stable debt ratio
        # (its rating and spread at that ratio), unless the ledger gives forecast.stable_cost_of_debt; if the ratio
        # is not on the schedule, today's rate is held.
        b_s, d_s = L.num("forecast.stable_beta"), L.num("forecast.stable_debt_ratio")
        stable_build = None
        if L.num("forecast.wacc_stable") is None and b_s is not None and d_s is not None:
            ke_s = rf + b_s * erp
            kd_s, kd_s_how = kd, "current pre-tax {} held unchanged".format(pct(kd))
            if L.num("forecast.stable_cost_of_debt") is not None:
                kd_s, kd_s_how = L.num("forecast.stable_cost_of_debt"), "forecast.stable_cost_of_debt"
            else:
                hit = next(((r_d, kd_d) for (dd, w_d, cov_d, r_d, kd_d) in results.get(chosen_label, results["EBIT"])["rows"]
                            if abs(dd - d_s) < 1e-9), None)
                if hit:
                    kd_s, kd_s_how = hit[1], "section 3 schedule at {} debt: {} rating, {} + spread".format(pct(d_s), hit[0], pct(tb))
            wacc_stable = (1 - d_s) * ke_s + d_s * kd_s * (1 - t)
            stable_build = (b_s, ke_s, d_s, kd_s, kd_s_how)
        roic_stable = L.num("forecast.stable_roic")
        method = L.get("modeling_choices.terminal_method", "consistent_reinvestment")
        last = years[-1]
        tv_growth = fcffs[-1] * (1 + g) / (wacc_stable - g)
        tv_consistent = None
        if roic_stable and last.get("revenue") is not None and last.get("ebit_margin") is not None:
            ebit_next = float(last["revenue"]) * (1 + g) * float(last["ebit_margin"])
            tv_consistent = ebit_next * (1 - t) * (1 - g / roic_stable) / (wacc_stable - g)
        tv = tv_consistent if (method == "consistent_reinvestment" and tv_consistent is not None) else tv_growth
        pv_explicit = sum(cf / (1 + wacc) ** (i + 1) for i, cf in enumerate(fcffs))
        pv_tv = tv / (1 + wacc) ** n
        ev = pv_explicit + pv_tv
        mi = L.num("company.minority_interests", 0.0)
        xh = L.num("company.cross_holdings", 0.0)
        opt = L.num("company.options_value", 0.0)
        equity = ev - D + cash - mi + xh
        sb, sd = L.num("company.shares_basic"), L.num("company.shares_diluted")
        print("Cash flows {} from the ledger's forecast{}. Discounted at the current cost of capital {}; terminal "
              "value at {} with perpetual growth {}.".format(
                  "derived" if derived else "taken", " (revenue × margin × (1 − t) − reinvestment)" if derived else "",
                  pct(wacc), pct(wacc_stable), pct(g)))
        print()
        if stable_build:
            b_s, ke_s, d_s, kd_s, kd_s_how = stable_build
            print("| Terminal-period cost of capital | Value | How |")
            print("|---|---|---|")
            print("| Stable beta | {:.2f} | forecast.stable_beta (lesson 32: betas move toward one) |".format(b_s))
            print("| Stable cost of equity | {} | rf {} + stable beta × ERP {} |".format(pct(ke_s), pct(rf), pct(erp)))
            print("| Stable debt ratio | {} | forecast.stable_debt_ratio |".format(pct(d_s)))
            print("| Pre-tax cost of debt | {} | {} |".format(pct(kd_s), kd_s_how))
            print("| After-tax cost of debt | {} | pre-tax × (1 − t) |".format(pct(kd_s * (1 - t))))
            print("| **Stable cost of capital** | **{}** | (1 − D/V) × ke + D/V × kd × (1 − t) |".format(pct(wacc_stable)))
            print()
            print("The terminal value is capitalized at the stable cost of capital and discounted back to today at the "
                  "current {}, the rate that applies during the forecast years.".format(pct(wacc)))
            print()
        print("Convention: each year's cash flow arrives at year end and is discounted whole years from the start of the "
              "forecast; the bridge uses base-year-end debt, cash and options. With an analysis date early in the first "
              "forecast year this is the same convention fairness opinions use (value as of the base-year end).")
        print()
        print("| Year | FCFF | Discount factor | Present value |")
        print("|---|---|---|---|")
        for i, (r, cf) in enumerate(zip(years, fcffs)):
            print("| {} | {} | {:.4f} | {} |".format(r.get("year"), money(cf), 1 / (1 + wacc) ** (i + 1), money(cf / (1 + wacc) ** (i + 1))))
        print()
        print("| Terminal value | Amount | Method |")
        print("|---|---|---|")
        print("| Final-year FCFF grown at g | {} | FCFF × (1 + g) ÷ (WACC − g){} |".format(money(tv_growth), " ← used" if tv is tv_growth else ""))
        if tv_consistent is not None:
            print("| Consistent reinvestment | {} | after-tax EBIT × (1 − g ÷ stable ROIC {}) ÷ (WACC − g){} |".format(
                money(tv_consistent), pct(roic_stable), " ← used" if tv is tv_consistent else ""))
            print("| Terminal reinvestment rate | {} | g ÷ stable ROIC |".format(pct(g / roic_stable)))
        print()
        print("| Bridge | Amount |")
        print("|---|---|")
        print("| Present value of explicit cash flows | {} |".format(money(pv_explicit)))
        print("| Present value of terminal value | {} |".format(money(pv_tv)))
        print("| **Enterprise value** | **{}** |".format(money(ev)))
        print("| − Debt | {} |".format(money(D)))
        print("| + Cash | {} |".format(money(cash)))
        if mi:
            print("| − Minority interests | {} |".format(money(mi)))
        if xh:
            print("| + Cross-holdings | {} |".format(money(xh)))
        print("| = Equity value before option claims | {} |".format(money(equity)))
        if sb:
            print("| − Value of options and RSUs | {} |".format(money(opt)))
            print("| **Value per share (course method: ÷ basic shares {:.1f}M)** | **${:.2f}** |".format(sb, (equity - opt) / sb))
        if sd:
            print("| Value per share (shortcut: ÷ diluted shares {:.1f}M, options ignored) | ${:.2f} |".format(sd, equity / sd))
        if sb and tv_consistent is not None:
            other = tv_growth if tv is tv_consistent else tv_consistent
            eq_other = ev - pv_tv + other / (1 + wacc) ** n - D + cash - mi + xh - opt
            print("| Value per share with the other terminal value ({}) | ${:.2f} |".format(
                "final-year FCFF grown at g" if tv is tv_consistent else "consistent reinvestment", eq_other / sb))
        price = L.num("company.share_price")
        if price and sb:
            print("| Market or transaction price ({}) | ${:.2f} |".format(L.get("meta.price_basis", "market"), price))
            print("| Course-method value ÷ price | {:.2f}x |".format(((equity - opt) / sb) / price))
        deal = L.num("company.deal_price")
        if deal and sb:
            print("| Deal price | ${:.2f} |".format(deal))
            print("| Course-method value ÷ deal price | {:.2f}x |".format(((equity - opt) / sb) / deal))
        print()
        if sb and roic_stable and last.get("revenue") is not None and last.get("ebit_margin") is not None:
            print("Sensitivity of value per share (course method) to the stable return on capital, which sets terminal "
                  "reinvestment (g ÷ ROIC). A return equal to the cost of capital means growth adds no value; a higher one "
                  "assumes lasting competitive advantage.")
            print()
            print("| Stable ROIC | Terminal reinvestment rate | Terminal value | Value per share |")
            print("|---|---|---|---|")
            ebit_n = float(last["revenue"]) * (1 + g) * float(last["ebit_margin"])
            for r_s in sorted({roic_stable, round(wacc_stable, 4), 0.10, 0.12, 0.15, 0.20, 0.30}):
                tv_s = ebit_n * (1 - t) * (1 - g / r_s) / (wacc_stable - g)
                eq_s = pv_explicit + tv_s / (1 + wacc) ** n - D + cash - mi + xh - opt
                print("| {}{} | {} | {} | ${:.2f} |".format(pct(r_s), " (ledger)" if r_s == roic_stable else "", pct(g / r_s), money(tv_s), eq_s / sb))
            print()
            # ROIC at which the consistent-reinvestment terminal value equals the FCFF-growth one
            need = 1 - tv_growth * (wacc_stable - g) / (ebit_n * (1 - t))
            if 0 < need < 1:
                print("The final-year-FCFF terminal value implies a stable ROIC of {} (terminal reinvestment {}).".format(pct(g / need), pct(need)))
            else:
                print("The final-year-FCFF terminal value implies terminal reinvestment of {}: it needs no reinvestment, or "
                      "negative reinvestment, to grow at {}.".format(pct(need), pct(g)))
            print()
            if stable_build:
                # the stable beta is a judgment (lesson 32: between about 0.8 and 1.2); show what it moves
                b_s, ke_s, d_s, kd_s, kd_s_how = stable_build
                bl_s = bu * (1 + (1 - t) * d_s / (1 - d_s))
                print("Sensitivity to the stable beta, which sets the stable cost of capital. Each row rebuilds the cost of "
                      "capital at the stable debt ratio {} with the same cost of debt {}; the first value column keeps the "
                      "return on new capital equal to that row's cost of capital (no excess returns), the others hold it at "
                      "the stated return.".format(pct(d_s), pct(kd_s)))
                print()
                print("| Stable beta | Stable cost of equity | Stable cost of capital | Value per share, return = cost of capital | at 10% | at 12% | at 15% |")
                print("|---|---|---|---|---|---|---|")
                for b_i, how_b in sorted({(0.8, ""), (b_s, " (ledger)"), (round(bl_s, 2), " (today's unlevered beta {:.2f} relevered at {})".format(bu, pct(d_s)))}):
                    ke_i = rf + b_i * erp
                    w_i = (1 - d_s) * ke_i + d_s * kd_s * (1 - t)
                    vals = []
                    for r_i in [w_i, 0.10, 0.12, 0.15]:
                        tv_i = ebit_n * (1 - t) * (1 - g / r_i) / (w_i - g) if w_i > g else float("nan")
                        vals.append((pv_explicit + tv_i / (1 + wacc) ** n - D + cash - mi + xh - opt) / sb)
                    print("| {:.2f}{} | {} | {} | ${:.2f} | ${:.2f} | ${:.2f} | ${:.2f} |".format(b_i, how_b, pct(ke_i), pct(w_i), *vals))
                print()
        # financing lever of the value of control
        res = results.get(chosen_label, results["EBIT"])
        if res["w_opt"] < wacc:
            pv_e2 = sum(cf / (1 + res["w_opt"]) ** (i + 1) for i, cf in enumerate(fcffs))
            # a stable-period rate from the ledger (given, or built from stable beta and debt ratio) already
            # assumes the mature capital structure, so only the forecast years move to the optimum
            ws2 = wacc_stable if (L.num("forecast.wacc_stable") is not None or stable_build) else res["w_opt"]
            # same terminal cash flow as above, capitalized at the optimal stable rate
            tv2_amt = tv * (wacc_stable - g) / (ws2 - g)
            ev2 = pv_e2 + tv2_amt / (1 + res["w_opt"]) ** n
            eq2 = ev2 - D + cash - mi + xh - opt
            print("Value of control, financing lever only: at the optimal cost of capital {} the enterprise value is {} "
                  "and value per share (course method) is ${:.2f}, against ${:.2f} at the status quo. The other levers "
                  "(operations, reinvestment, growth period) are judgment calls answered in lesson 34, not computed here.".format(
                      pct(res["w_opt"]), money(ev2), eq2 / sb if sb else float("nan"), (equity - opt) / sb if sb else float("nan")))
            print()
            if sb:
                print("Three measures of the gain from moving to the optimal debt ratio. They differ in basis, not in direction:")
                print()
                print("| Measure | Gain | Per basic share | Basis |")
                print("|---|---|---|---|")
                print("| DCF at the optimal cost of capital (this section) | {} | ${:.2f} | Status quo at {}, which prices today's debt {}; optimum at {} from the section 3 schedule. Discounts the forecast cash flows |".format(
                    money(ev2 - ev), (ev2 - ev) / sb, pct(wacc), kd_basis, pct(res["w_opt"])))
                print("| Annual savings capitalized (section 3) | {} | ${:.2f} | Both ends on the schedule's synthetic rates ({} to {}); savings on firm value {} grown at g in perpetuity |".format(
                    money(res["gain"]), res["gain"] / sb, pct(res["w_cur"]), pct(res["w_opt"]), money(V)))
                print("| Adjusted present value (section 9) | see section 9 | | Tax benefits less expected bankruptcy cost, at debt.bankruptcy_cost |")
                print()
        # stress cases on the forecast itself (growth and margin), valued with the same terminal method and bridge
        cases = L.get("forecast.stress_cases") or []
        rev0 = L.num("company.revenue")
        if cases and sb and roic_stable and rev0 and all(r.get("revenue") is not None and r.get("ebit_margin") is not None for r in years):
            m_rev = [float(r["revenue"]) for r in years]
            m_mar = [float(r["ebit_margin"]) for r in years]
            m_reinv = [m_rev[i] * m_mar[i] * (1 - t) - fcffs[i] for i in range(n)]
            m_drev = [m_rev[0] - rev0] + [m_rev[i] - m_rev[i - 1] for i in range(1, n)]
            base_vps = (equity - opt) / sb
            last_yr = years[-1].get("year")
            print("Stress cases on the forecast (forecast.stress_cases). Revenue grows at the case rate from the base year. The margin "
                  "follows the plan or is held at a fixed level. Each year's reinvestment is the plan's reinvestment (after-tax operating "
                  "income − FCFF) scaled by the ratio of the case's revenue increase to the plan's, so prepayment-funded growth scales "
                  "with growth. Terminal value and bridge as above.")
            print()
            print("| Case | Revenue growth | Margin | {} revenue | {} FCFF | Enterprise value | Value per share | vs. plan |".format(last_yr, last_yr))
            print("|---|---|---|---|---|---|---|---|")
            print("| Plan (management forecast) | {} | plan | {} | {} | {} | ${:.2f} | |".format(
                pct((m_rev[-1] / rev0) ** (1.0 / n) - 1), money(m_rev[-1]), money(fcffs[-1]), money(ev), base_vps))
            for c in cases:
                gr = float(c["revenue_growth"])
                mar = c.get("margin", "plan")
                held = None if mar == "plan" else float(mar)
                c_rev, c_f, prev = [], [], rev0
                for i in range(n):
                    r_i = prev * (1 + gr)
                    mg = m_mar[i] if held is None else held
                    scale = (r_i - prev) / m_drev[i] if m_drev[i] else 0.0
                    c_f.append(r_i * mg * (1 - t) - m_reinv[i] * scale)
                    c_rev.append(r_i)
                    prev = r_i
                pv_e = sum(cf / (1 + wacc) ** (i + 1) for i, cf in enumerate(c_f))
                mg_last = m_mar[-1] if held is None else held
                tv_c = c_rev[-1] * (1 + g) * mg_last * (1 - t) * (1 - g / roic_stable) / (wacc_stable - g)
                ev_c = pv_e + tv_c / (1 + wacc) ** n
                vps = (ev_c - D + cash - mi + xh - opt) / sb
                print("| {} | {} | {} | {} | {} | {} | ${:.2f} | {:+.2f} |".format(
                    c["name"], pct(gr), "plan" if held is None else pct(held), money(c_rev[-1]), money(c_f[-1]), money(ev_c), vps, vps - base_vps))
            print()

    # ---- 7. multiples -------------------------------------------------------------------------------
    peers = L.get("peers") or []
    rev = L.num("company.revenue")
    ni = L.num("company.net_income")
    if rev:
        print("## 7. Relative valuation")
        print()
        ev_co = E + D - cash
        print("Company enterprise value = equity {} + debt {} − cash {} = {}.".format(money(E), money(D), money(cash), money(ev_co)))
        print()
        print("| Multiple | {} | Peer median | Peers used |".format(company))
        print("|---|---|---|---|")

        def med(vals):
            vals = [v for v in vals if v is not None]
            return (statistics.median(vals), len(vals)) if vals else (None, 0)

        def ratio(a, b):
            return a / b if a is not None and b not in (None, 0) and b > 0 else None

        rows_m = [
            ("EV / Revenue", ratio(ev_co, rev), med([ratio(p.get("enterprise_value"), p.get("revenue")) for p in peers])),
            ("EV / EBITDA", ratio(ev_co, ebitda), med([ratio(p.get("enterprise_value"), p.get("ebitda")) for p in peers])),
            ("Price / Earnings", ratio(E, ni), med([ratio(p.get("market_cap"), p.get("net_income")) for p in peers])),
            ("Price / Book", ratio(E, Eb), med([ratio(p.get("market_cap"), p.get("equity_book")) for p in peers])),
        ]
        for label, own, (m, k) in rows_m:
            print("| {} | {} | {} | {} |".format(label, "{:.2f}x".format(own) if own else "n/a", "{:.2f}x".format(m) if m else "n/a", k))
        print()
        sb = L.num("company.shares_basic")
        if sb:
            m_rev = rows_m[0][2][0]
            m_ebitda = rows_m[1][2][0]
            opt_m = L.num("company.options_value", 0.0)
            print("Implied value per share uses the same bridge as the DCF: enterprise value − debt + cash − options and RSUs "
                  "({}), ÷ basic shares {:.1f}M.".format(money(opt_m), sb))
            print()
            if m_rev:
                print("- At the peer-median EV/Revenue of {:.2f}x: (({:.2f} × {}) − {} + {} − {}) ÷ {:.1f}M = ${:.2f}.".format(
                    m_rev, m_rev, money(rev), money(D), money(cash), money(opt_m), sb, (m_rev * rev - D + cash - opt_m) / sb))
            if m_ebitda and ebitda:
                print("- At the peer-median EV/EBITDA of {:.2f}x: ${:.2f}.".format(m_ebitda, (m_ebitda * ebitda - D + cash - opt_m) / sb))

        print()
        print("Peer rows marked `estimate: true` in the ledger carry ranges; the medians above use the point values.")
        print()

    # ---- 8. return on capital -------------------------------------------------------------------------
    ic = L.num("company.invested_capital")
    if ic:
        print("## 8. Return on capital vs. cost of capital (base year)")
        print()
        roic = ebit * (1 - t) / ic
        print("| Measure | Value | How |")
        print("|---|---|---|")
        print("| After-tax operating income | {} | company.ebit × (1 − marginal tax rate) |".format(money(ebit * (1 - t))))
        print("| Invested capital | {} | company.invested_capital |".format(money(ic)))
        print("| Return on invested capital (ROIC) | {} | after-tax operating income ÷ invested capital |".format(pct(roic)))
        print("| Cost of capital | {} | section 1 |".format(pct(wacc)))
        print("| ROIC − cost of capital | {} | arithmetic |".format(pct(roic - wacc)))
        print("| Economic value added (EVA) | {} | (ROIC − cost of capital) × invested capital |".format(money((roic - wacc) * ic)))
        gw = L.num("company.goodwill")
        if gw:
            print("| Goodwill share of invested capital | {} | company.goodwill ÷ invested capital |".format(pct(gw / ic)))
        if Eb and ni is not None:
            print("| Return on equity (ROE) | {} | company.net_income ÷ company.equity_book |".format(pct(ni / Eb)))
            print("| Cost of equity | {} | section 1 |".format(pct(ke)))
            print("| ROE − cost of equity | {} | arithmetic |".format(pct(ni / Eb - ke)))
        print()
        if hist:
            print("### By year (company.history)")
            print()
            print("Operating income excludes non-cash impairments. Reinvestment = capex − D&A + change in working capital; "
                  "FCFF = after-tax operating income − reinvestment. Marginal tax rate throughout.")
            print()
            print("| Year | Operating income ex impairments | After-tax operating income | Invested capital | ROIC | Reinvestment | Reinvestment rate | FCFF |")
            print("|---|---|---|---|---|---|---|---|")
            for r in hist:
                e = r.get("ebit", 0.0) + r.get("impairment", 0.0)
                at = e * (1 - t)
                reinv = r.get("capex", 0.0) - r.get("da", 0.0) + r.get("change_wc", 0.0)
                icr = r.get("invested_capital")
                print("| {} | {} | {} | {} | {} | {} | {} | {} |".format(
                    r.get("year"), money(e), money(at), money(icr) if icr else "n/a", pct(at / icr) if icr else "n/a",
                    money(reinv), pct(reinv / at) if at > 0 else "n/a", money(at - reinv)))
            print()
            amort_h = L.num("company.acquisition_amortization")
            if amort_h:
                print("D&A includes {} of amortization of intangibles acquired in past deals (base year). That charge needs no "
                      "replacement spending, so it makes reinvestment look negative; excluding it, base-year reinvestment is {} "
                      "and the reinvestment rate {}.".format(
                          money(amort_h), money(reinv + amort_h), pct((reinv + amort_h) / at) if at > 0 else "n/a"))
                print()

    # ---- 8a. R&D capitalized (lesson 14) --------------------------------------------------------------
    rd_hist = L.get("company.rd_history") or []
    life = L.get("modeling_choices.rd_amortizable_life")
    if ic and rd_hist and life:
        life = int(life)
        rd = {int(r["year"]): float(r["rd"]) for r in rd_hist}
        base = max(rd)
        gw = L.num("company.goodwill")
        print("### R&D capitalized (lesson 14)")
        print()
        print("Research and development is treated as a capital expense with a {}-year amortizable life "
              "(modeling_choices.rd_amortizable_life, from Damodaran's industry lookup). The research asset is the unamortized part "
              "of the last {} years' R&D. This year's R&D is added back to operating income and the asset's amortization subtracted. "
              "R&D is fully tax-deductible, so the after-tax adjustment is R&D − amortization with no tax factor.".format(life, life))
        print()

        def rd_adjust(n):
            if any(base - i not in rd for i in range(n + 1)):
                return None
            asset = sum(rd[base - i] * (n - i) / n for i in range(n))
            amort = sum(rd[base - i] for i in range(1, n + 1)) / n
            return asset, amort

        got = rd_adjust(life)
        if got is None:
            print("company.rd_history must cover {} through {} for a {}-year life.".format(base - life, base, life))
            print()
        else:
            asset, amort = got
            adj_ebit = ebit + rd[base] - amort
            adj_nopat = ebit * (1 - t) + (rd[base] - amort)
            adj_ic = ic + asset
            print("| Year | R&D | Unamortized share | Unamortized amount |")
            print("|---|---|---|---|")
            for i in range(life - 1, -1, -1):
                print("| {} | {} | {}/{} | {} |".format(base - i, money(rd[base - i]), life - i, life, money(rd[base - i] * (life - i) / life)))
            print()
            print("| Item | Value | How |")
            print("|---|---|---|")
            print("| Value of the research asset | {} | sum of the unamortized amounts |".format(money(asset)))
            print("| Amortization this year | {} | R&D of the prior {} years ÷ {} |".format(money(amort), life, life))
            print("| Adjusted operating income | {} | EBIT {} + R&D {} − amortization |".format(money(adj_ebit), money(ebit), money(rd[base])))
            print("| Adjusted after-tax operating income | {} | EBIT × (1 − t) + (R&D − amortization) |".format(money(adj_nopat)))
            print("| Adjusted invested capital | {} | invested capital + research asset |".format(money(adj_ic)))
            print("| **Adjusted ROIC** | **{}** | adjusted after-tax operating income ÷ adjusted invested capital |".format(pct(adj_nopat / adj_ic)))
            print("| Unadjusted ROIC | {} | section 8 |".format(pct(ebit * (1 - t) / ic)))
            print("| Cost of capital | {} | section 1 |".format(pct(wacc)))
            if gw:
                op_cap = adj_ic - gw
                print("| Operating capital: adjusted invested capital − goodwill | {} | the capital the business runs on, before the price paid to buy it |".format(money(op_cap)))
                print("| Return on operating capital | {} | adjusted after-tax operating income ÷ operating capital |".format(
                    pct(adj_nopat / op_cap) if op_cap > 0 else "not defined (operating capital ≤ 0)"))
            print()
            lives = [n for n in sorted({life, 3, 5, 10}) if rd_adjust(n) is not None]
            if len(lives) > 1:
                print("Sensitivity to the amortizable life:")
                print()
                print("| Life | Research asset | Amortization | Adjusted ROIC |{} |".format(" Return on operating capital" if gw else ""))
                print("|---|---|---|---|{}".format("---|" if gw else ""))
                for n in lives:
                    a_n, am_n = rd_adjust(n)
                    np_n = ebit * (1 - t) + (rd[base] - am_n)
                    row = "| {} years{} | {} | {} | {} |".format(n, " (used)" if n == life else "", money(a_n), money(am_n), pct(np_n / (ic + a_n)))
                    if gw:
                        oc = ic + a_n - gw
                        row += " {} |".format(pct(np_n / oc) if oc > 0 else "not defined")
                    print(row)
                print()

    # ---- 9. adjusted present value ------------------------------------------------------------------
    bc = L.num("debt.bankruptcy_cost")
    if bc is not None:
        print("## 9. Adjusted present value (lesson 21)")
        print()
        rows_apv = results.get(chosen_label, results["EBIT"])["rows"]
        cur = min(rows_apv, key=lambda r: abs(r[0] - d))
        p_cur = ALTMAN_DEFAULT.get(cur[3], 1.0)
        vu = (V - t * D) / (1 - p_cur * bc)
        print("Value of the firm with no debt = current firm value − present value of tax benefits (t × D) + expected bankruptcy "
              "cost, solved so that the cost is a share of the unlevered value. Default probabilities are Altman's ten-year "
              "rates by rating (lesson 21); ratings come from the section 3 schedule ({} numerator). Bankruptcy cost {} of firm "
              "value (debt.bankruptcy_cost). Tax benefit at each ratio = t × D × min(1, operating income ÷ interest).".format(
                  chosen_label, pct(bc)))
        print()
        print("| Item | Amount |")
        print("|---|---|")
        print("| Current firm value | {} |".format(money(V)))
        print("| − Tax benefit of current debt (t × D) | {} |".format(money(t * D)))
        print("| + Expected bankruptcy cost at the current rating ({}, default probability {}) | {} |".format(cur[3], pct(p_cur), money(p_cur * bc * vu)))
        print("| **Unlevered firm value** | **{}** |".format(money(vu)))
        print()
        best_apv, table_apv = None, []
        for (dd, w, cov, r, kd_d) in rows_apv:
            Dd = dd * V
            interest_d = Dd * kd_d
            taxb = t * Dd * min(1.0, chosen_num / interest_d) if interest_d > 0 else 0.0
            ebc = ALTMAN_DEFAULT.get(r, 1.0) * bc * vu
            val = vu + taxb - ebc
            table_apv.append((dd, r, taxb, ebc, val))
            if best_apv is None or val > best_apv[4]:
                best_apv = table_apv[-1]
        print("| Debt ratio | Rating | Default probability | Tax benefit | Expected bankruptcy cost | Levered firm value |")
        print("|---|---|---|---|---|---|")
        for (dd, r, taxb, ebc, val) in table_apv:
            if round(dd * 100) % 10 == 0 or dd == best_apv[0] or abs(dd - round(d, 2)) < 1e-9:
                flag = " ← APV optimum" if dd == best_apv[0] else (" ← current" if abs(dd - round(d, 2)) < 1e-9 else "")
                print("| {:.0%}{} | {} | {} | {} | {} | {} |".format(dd, flag, r, pct(ALTMAN_DEFAULT.get(r, 1.0)), money(taxb), money(ebc), money(val)))
        print()
        cur_val = [x for x in table_apv if abs(x[0] - round(d, 2)) < 1e-9]
        if cur_val:
            sb9 = L.num("company.shares_basic")
            print("APV optimum {:.0%}, firm value {}, against {} at the current ratio: a gain of {}{}.".format(
                best_apv[0], money(best_apv[4]), money(cur_val[0][4]), money(best_apv[4] - cur_val[0][4]),
                " (${:.2f} per basic share; compare the two other measures in section 6)".format((best_apv[4] - cur_val[0][4]) / sb9) if sb9 else ""))
            print()
        for alt in (0.10, 0.40):
            if abs(alt - bc) < 1e-9:
                continue
            vu_a = (V - t * D) / (1 - p_cur * alt)
            vals = [(dd, vu_a + taxb - ALTMAN_DEFAULT.get(r, 1.0) * alt * vu_a) for (dd, r, taxb, _, _) in table_apv]
            b = max(vals, key=lambda x: x[1])
            print("- At a bankruptcy cost of {} of firm value, the APV optimum is {:.0%}.".format(pct(alt), b[0]))
        print()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: model.py <inputs.yaml>")
    main(sys.argv[1])
