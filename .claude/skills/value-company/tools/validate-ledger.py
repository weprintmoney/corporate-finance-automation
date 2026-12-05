#!/usr/bin/env python3
"""Check a /value-company ledger (inputs.yaml) before the model runs.

Checks:
  - every field the schema requires for this company type is present (or listed in meta.omitted)
  - every input leaf is {value, source, as_of}; estimates carry a range
  - list rows (history, exposures, forecast years, peers, controlling holders) carry source and as_of
  - identities: equity = shares × price, debt_total = debt + leases + off-balance-sheet debt,
    risk-free rate = government bond rate − sovereign default spread, weights sum to one,
    weighted ERP matches exposures, terminal growth ≤ risk-free rate, years are consecutive
  - the ratings table: the snapshot file exists and is no older than RATINGS_TABLE_MAX_DAYS
  - staleness: rates and ERP past their windows are errors; other market inputs past 90 days warn
  - the United States row of country.exposures carries the US default spread on top of the mature premium
  - one date for each kind of number: balance-sheet items match meta.latest_filing, which must be the newest
    report a company of this type has filed; income and cash-flow items cover one period; no input cites a
    dataset snapshot when a newer edition sits in sources/market-data

Usage: python3 validate-ledger.py <inputs.yaml> [--schema <ledger-schema.yaml>]
Exit 1 on any ERROR. Warnings do not fail.
"""
import json
import os
import re
import sys
from datetime import date, datetime

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_SCHEMA = os.path.join(HERE, "..", "ledger-schema.yaml")

LEAF_SECTIONS = ["market", "beta", "company", "debt", "forecast"]

# How old an input may be at the analysis date. Rates move tens of basis points a month (the 10-year
# rose 54bp in September 2026), so they must be read close to the analysis date. Damodaran publishes the
# implied ERP monthly and the ratings table and industry betas each January.
MAX_AGE_DAYS = {
    "market.govt_bond_rate": 14,
    "market.risk_free_rate": 14,
    "market.sovereign_default_spread": 200,
    "market.mature_erp": 45,
    "market.ratings_table": 400,
    "beta.unlevered_bottom_up": 400,
}
RATINGS_TABLE_MAX_DAYS = 400
PRICE_MAX_DAYS = 14
US_DOWNGRADE = date(2025, 5, 16)     # Moody's moved the US from Aaa to Aa1

# One date for each kind of number.
# A US filer reports every quarter and has 40 to 45 days to file, so on any analysis date the newest balance
# sheet is at most about 135 days old. A foreign filer may report only twice a year.
LATEST_FILING_MAX_DAYS = {"public": 140, "foreign-public": 290}
HOLDINGS_MAX_DAYS = 140
# Amounts on a balance sheet. They feed the market-value debt ratio and the bridge from firm value to equity
# value, where they sit beside today's share price, so they come from the latest filed balance sheet.
BALANCE_SHEET_FIELDS = ["debt_face", "debt_book", "debt_market", "lease_debt", "off_balance_sheet_debt", "debt_total",
                        "cash", "minority_interests", "cross_holdings", "options_value"]
# Amounts for a period. Coverage, margins and returns divide one by another, so they cover the same period.
FLOW_FIELDS = ["revenue", "ebit", "ebitda_standardized", "interest_expense", "net_income", "da", "capex", "change_wc"]
US_NAMES = {"united states", "united states of america", "us", "usa"}
SNAPSHOT_NAME = re.compile(r"^(.+)-(\d{4}-\d{2}-\d{2})\.[A-Za-z0-9]+$")
LIST_FIELDS_WITH_SOURCE = ["company.history", "company.rd_history", "country.exposures", "forecast.years", "forecast.stress_cases", "peers", "governance.controlling_holders"]
SCALAR_LISTS = ["company.history", "company.rd_history", "country.exposures", "beta.segments", "forecast.years", "forecast.stress_cases", "peers",
                "governance.board", "governance.controlling_holders", "meta.omitted"]


def get(data, path):
    cur = data
    for key in path.split("."):
        if not isinstance(cur, dict) or key not in cur:
            return None
        cur = cur[key]
    return cur


def val(x):
    return x.get("value") if isinstance(x, dict) and "value" in x else x


def parse_date(s):
    try:
        return datetime.strptime(str(s), "%Y-%m-%d").date()
    except Exception:
        return None


def main(argv):
    if not argv:
        sys.exit("usage: validate-ledger.py <inputs.yaml> [--schema <ledger-schema.yaml>]")
    ledger_path = argv[0]
    schema_path = argv[argv.index("--schema") + 1] if "--schema" in argv else DEFAULT_SCHEMA
    with open(ledger_path) as fh:
        L = yaml.safe_load(fh)
    with open(schema_path) as fh:
        S = yaml.safe_load(fh)

    errors, warnings = [], []
    ctype = get(L, "meta.type")

    # --- placeholders ----------------------------------------------------------------------------
    # `source: placeholder` marks a made-up value. It is never allowed.
    def walk_sources(x, path):
        if isinstance(x, dict):
            src = x.get("source")
            if isinstance(src, str) and src.strip().lower().startswith("placeholder"):
                errors.append("{} is a placeholder; source it, mark it an estimate with a range, or omit it".format(path))
            for k, v in x.items():
                walk_sources(v, "{}.{}".format(path, k) if path else k)
        elif isinstance(x, list):
            for i, v in enumerate(x):
                walk_sources(v, "{}[{}]".format(path, i))

    walk_sources(L, "")
    omitted = {o.get("field") for o in (get(L, "meta.omitted") or []) if isinstance(o, dict)}

    # --- required fields -------------------------------------------------------------------------
    for section, fields in S.items():
        for name, spec in fields.items():
            if name == "_row":
                path = section
            else:
                path = "{}.{}".format(section, name)
            req = spec.get("required_for", []) if isinstance(spec, dict) else []
            if ("all" in req or ctype in req) and get(L, path) is None and path not in omitted:
                errors.append("missing required field {} (required for {})".format(path, ", ".join(req)))

    # --- leaf shape ------------------------------------------------------------------------------
    for section in LEAF_SECTIONS:
        block = L.get(section) or {}
        for name, leaf in block.items():
            path = "{}.{}".format(section, name)
            if path in SCALAR_LISTS:
                continue
            if not isinstance(leaf, dict) or "value" not in leaf:
                errors.append("{} must be a mapping with value, source, as_of".format(path))
                continue
            for k in ("source", "as_of"):
                if not leaf.get(k):
                    errors.append("{} is missing {}".format(path, k))
            extra = set(leaf) - {"value", "source", "as_of", "note", "estimate", "range", "dated_exception"}
            if extra:
                errors.append("{} has unexpected keys {} (an unquoted comma in a string?)".format(path, sorted(map(str, extra))))
            if leaf.get("as_of") and not parse_date(leaf["as_of"]):
                errors.append("{} as_of is not YYYY-MM-DD".format(path))
            if leaf.get("estimate") and not leaf.get("range"):
                errors.append("{} is an estimate without a range".format(path))
    for path in ["country.weighted_erp", "governance.share_classes", "governance.marginal_investor", "governance.objectives"]:
        leaf = get(L, path)
        if leaf is not None and (not isinstance(leaf, dict) or "value" not in leaf or not leaf.get("source")):
            errors.append("{} must be a mapping with value, source, as_of".format(path))

    # --- list rows ---------------------------------------------------------------------------------
    for path in LIST_FIELDS_WITH_SOURCE:
        rows = get(L, path) or []
        if not isinstance(rows, list):
            errors.append("{} must be a list".format(path))
            continue
        for i, row in enumerate(rows):
            if not isinstance(row, dict):
                errors.append("{}[{}] must be a mapping".format(path, i))
                continue
            for k in ("source", "as_of"):
                if not row.get(k):
                    errors.append("{}[{}] is missing {}".format(path, i, k))
            if row.get("estimate") and not row.get("range"):
                errors.append("{}[{}] is an estimate without a range".format(path, i))

    # --- identities --------------------------------------------------------------------------------
    def num(path):
        v = val(get(L, path))
        return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None

    sb, price, E = num("company.shares_basic"), num("company.share_price"), num("company.equity_value")
    if sb and price and E:
        if abs(sb * price - E) / E > 0.01:
            errors.append("company.equity_value {:.1f} differs from shares_basic × share_price {:.1f} by more than 1%".format(E, sb * price))
    D, Dl = num("company.debt_total"), num("company.lease_debt")
    Dobs = num("company.off_balance_sheet_debt") or 0.0
    if D is not None and Dl is not None:
        bases = [num("company.debt_face"), num("company.debt_book"), num("company.debt_market")]
        candidates = [x + Dl + Dobs for x in bases if x is not None]
        if candidates and all(abs(c - D) / D > 0.005 for c in candidates):
            errors.append("company.debt_total {:.1f} is not debt_face, debt_book or debt_market plus lease_debt and off_balance_sheet_debt ({})".format(
                D, ", ".join("{:.1f}".format(c) for c in candidates)))
    exposures = get(L, "country.exposures") or []
    if exposures:
        wsum = sum(float(r.get("weight", 0)) for r in exposures)
        if abs(wsum - 1) > 0.005:
            errors.append("country.exposures weights sum to {:.3f}, not 1".format(wsum))
        werp = sum(float(r.get("weight", 0)) * float(r.get("erp", 0)) for r in exposures)
        stated = num("country.weighted_erp")
        if stated is not None and abs(werp - stated) > 0.0005:
            errors.append("country.weighted_erp {:.4f} does not match the exposures ({:.4f})".format(stated, werp))
    # The United States carries a country risk premium of its own since Moody's moved it to Aa1: the implied
    # premium on the S&P 500 is the United States premium, and the mature-market premium is that figure less
    # the US default spread. The Colgate-Palmolive run priced US sales at the mature premium with nothing added.
    mat = val(get(L, "market.mature_erp"))
    us_spread = val(get(L, "market.sovereign_default_spread")) if get(L, "meta.currency") == "USD" else None
    if isinstance(mat, (int, float)):
        for i, r in enumerate(exposures):
            if not isinstance(r, dict) or r.get("erp") is None:
                continue
            name = str(r.get("country", "")).strip().lower().replace(".", "")
            if float(r["erp"]) < mat - 0.00005:
                errors.append("country.exposures[{}] ({}) has a premium of {:.4f}, below market.mature_erp {:.4f}; no market "
                              "is priced below the mature-market premium".format(i, r.get("country"), float(r["erp"]), mat))
            elif name in US_NAMES and isinstance(us_spread, (int, float)) and us_spread > 0 and float(r["erp"]) < mat + us_spread - 0.0005:
                errors.append("country.exposures[{}] prices United States sales at {:.4f}, but the United States carries its own "
                              "default spread of {:.4f}: its premium is market.mature_erp {:.4f} plus that spread. If {:.4f} is the "
                              "implied premium on the S&P 500, it is the United States premium, and mature_erp should be that "
                              "figure less the spread".format(i, float(r["erp"]), us_spread, mat, mat))
    segments = get(L, "beta.segments") or []
    if segments:
        wsum = sum(float(r.get("weight", 0)) for r in segments)
        if abs(wsum - 1) > 0.005:
            errors.append("beta.segments weights sum to {:.3f}, not 1".format(wsum))
    g, rf, t = num("market.terminal_growth"), num("market.risk_free_rate"), num("market.tax_rate_marginal")
    tb, sov = num("market.govt_bond_rate"), num("market.sovereign_default_spread")
    if rf is not None and tb is not None and sov is not None and abs(tb - sov - rf) > 0.0005:
        errors.append("market.risk_free_rate {:.4f} is not govt_bond_rate {:.4f} − sovereign_default_spread {:.4f}".format(rf, tb, sov))
    adate = parse_date(get(L, "meta.analysis_date"))
    if sov == 0 and get(L, "meta.currency") == "USD" and adate and adate >= US_DOWNGRADE:
        errors.append("market.sovereign_default_spread is 0, but the US has been rated Aa1, not Aaa, since {}; "
                      "use the Aa1 spread from market-rates.json".format(US_DOWNGRADE))
    if g is not None and rf is not None and g > rf:
        errors.append("market.terminal_growth {:.4f} exceeds the risk-free rate {:.4f}".format(g, rf))
    if t is not None and not 0 <= t <= 0.5:
        errors.append("market.tax_rate_marginal {} is outside 0 to 0.5".format(t))
    for path in ["company.history", "forecast.years"]:
        rows = get(L, path) or []
        yrs = [int(r.get("year")) for r in rows if isinstance(r, dict) and r.get("year") is not None]
        if yrs and yrs != list(range(yrs[0], yrs[0] + len(yrs))):
            errors.append("{} years are not consecutive: {}".format(path, yrs))
    ebit, interest = num("company.ebit"), num("company.interest_expense")
    if ebit is not None and interest:
        print("coverage check: EBIT {:.1f} / interest {:.1f} = {:.2f}x".format(ebit, interest, ebit / interest))

    # --- ratings table ----------------------------------------------------------------------------
    rel = val(get(L, "market.ratings_table"))
    if rel:
        tpath = os.path.join(os.path.dirname(os.path.abspath(ledger_path)), str(rel))
        try:
            with open(tpath) as fh:
                table = json.load(fh)
            tdate = parse_date(table.get("as_of"))
            if not all(len(table.get(k) or []) == 15 for k in ("large", "small")):
                errors.append("market.ratings_table {} lacks 15-row large and small tables".format(rel))
            if not tdate:
                errors.append("market.ratings_table {} has no as_of date".format(rel))
            elif adate and (adate - tdate).days > RATINGS_TABLE_MAX_DAYS:
                errors.append("market.ratings_table {} is from {}, {} days before the analysis date (limit {}); "
                              "snapshot the current table from 03-3-supplemental-data/ratings-spreads.json".format(
                                  rel, tdate, (adate - tdate).days, RATINGS_TABLE_MAX_DAYS))
        except (OSError, ValueError) as exc:
            errors.append("market.ratings_table {} cannot be read ({})".format(rel, exc))

    # --- price and rates from the same date -----------------------------------------------------
    # A delisted company valued with today's rates against a price from before its deal compares the
    # deal with a world that did not exist when it was struck. The price must sit beside the rates.
    price_leaf = get(L, "company.share_price")
    pdate = parse_date(price_leaf.get("as_of")) if isinstance(price_leaf, dict) else None
    if adate and pdate and abs((adate - pdate).days) > PRICE_MAX_DAYS:
        errors.append("company.share_price is from {}, {} days from the analysis date {} (limit {}); value the company "
                      "as of the price date (for a delisted company, its last unaffected trading day) and fetch market "
                      "data for that date with scripts/refresh-market-data.py --as-of".format(
                          pdate, abs((adate - pdate).days), adate, PRICE_MAX_DAYS))
    if get(L, "meta.type") == "delisted" and get(L, "company.deal_price") is None:
        errors.append("company.deal_price is missing; a delisted company records both the unaffected price and the deal price")

    # --- one date for each kind of number --------------------------------------------------------
    # A debt ratio built from year-end debt and today's share price mixes two dates. The Colgate-Palmolive
    # run did this: debt, cash and minority interests came from the 10-K (2025-12-31) while the share count
    # came from the 10-Q (2026-09-30) and the price from 2026-11-20. Balance-sheet items come from the
    # latest filed report; income and cash-flow items share one period; a dataset is read from its newest
    # edition on file.
    def exempt(leaf):
        return isinstance(leaf, dict) and bool(str(leaf.get("dated_exception") or "").strip())

    lf = get(L, "meta.latest_filing")
    period_end = None
    if lf is not None:
        if not isinstance(lf, dict) or not all(lf.get(k) for k in ("form", "period_end", "filed")):
            errors.append("meta.latest_filing must be a mapping with form, period_end and filed")
        else:
            period_end, filed = parse_date(lf["period_end"]), parse_date(lf["filed"])
            if not period_end or not filed:
                errors.append("meta.latest_filing period_end and filed must be YYYY-MM-DD")
                period_end = None
            elif adate:
                if filed > adate:
                    errors.append("meta.latest_filing was filed {}, after the analysis date {}; use the latest report "
                                  "filed on or before the analysis date".format(filed, adate))
                limit = LATEST_FILING_MAX_DAYS.get(ctype)
                if limit is not None and (adate - period_end).days > limit:
                    errors.append("meta.latest_filing period ends {}, {} days before the analysis date (limit {} for a {} "
                                  "company); a newer quarterly or interim report has been filed. Fetch it and take the "
                                  "balance sheet from it".format(period_end, (adate - period_end).days, limit, ctype))
    if period_end:
        for name in BALANCE_SHEET_FIELDS:
            leaf = get(L, "company." + name)
            d = parse_date(leaf.get("as_of")) if isinstance(leaf, dict) else None
            if d and d != period_end and not exempt(leaf):
                errors.append("company.{} is dated {}, but the latest filed balance sheet is {} ({}); take it from that "
                              "report, or add dated_exception saying why the report does not give it".format(
                                  name, d, period_end, lf.get("form")))
        shares = get(L, "company.shares_basic")
        d = parse_date(shares.get("as_of")) if isinstance(shares, dict) else None
        if d and d < period_end and not exempt(shares):
            errors.append("company.shares_basic is dated {}, before the latest filed report ({}); use the cover page "
                          "of that report".format(d, period_end))

    flow_dates = {}
    for name in FLOW_FIELDS:
        leaf = get(L, "company." + name)
        d = parse_date(leaf.get("as_of")) if isinstance(leaf, dict) else None
        if d and not exempt(leaf):
            flow_dates.setdefault(d, []).append(name)
    if len(flow_dates) > 1:
        errors.append("income and cash-flow items cover different periods ({}); every one must cover the same twelve "
                      "months".format("; ".join("{}: {}".format(d, ", ".join(n)) for d, n in sorted(flow_dates.items()))))
    elif flow_dates and period_end and next(iter(flow_dates)) < period_end:
        warnings.append("income and cash-flow items are for the year to {}, while the balance sheet is {}; say in the "
                        "report that coverage and returns use the last full year, or move them to the trailing twelve "
                        "months".format(next(iter(flow_dates)), period_end))

    # A dataset snapshot cited by an input must be the newest edition of that dataset in sources/market-data.
    md_dir = os.path.join(os.path.dirname(os.path.abspath(ledger_path)), "sources", "market-data")
    editions = []
    if os.path.isdir(md_dir):
        for fname in sorted(os.listdir(md_dir)):
            m = SNAPSHOT_NAME.match(fname)
            if m and parse_date(m.group(2)) and (not adate or parse_date(m.group(2)) <= adate):
                editions.append((m.group(1), parse_date(m.group(2)), fname))

    def check_editions(node, path):
        src = node.get("source") if isinstance(node, dict) else None
        if not isinstance(src, str) or exempt(node):
            return
        for family, d, fname in editions:
            if fname not in src:
                continue
            newer = [(d2, f2) for fam2, d2, f2 in editions
                     if d2 > d and f2 not in src and (family == fam2 or family.startswith(fam2 + "-") or fam2.startswith(family + "-"))]
            if newer:
                d2, f2 = max(newer)
                errors.append("{} cites {} ({}), but {} ({}) is in sources/market-data; use the newer edition, or add "
                              "dated_exception saying why the older one is the latest for this figure".format(path, fname, d, f2, d2))

    for section in LEAF_SECTIONS:
        for name, leaf in (L.get(section) or {}).items():
            check_editions(leaf, "{}.{}".format(section, name))
    for path in ("country.exposures", "beta.segments"):
        for i, row in enumerate(get(L, path) or []):
            check_editions(row, "{}[{}]".format(path, i))
    check_editions(get(L, "country.weighted_erp"), "country.weighted_erp")

    if adate:
        for i, row in enumerate(get(L, "governance.controlling_holders") or []):
            d = parse_date(row.get("as_of")) if isinstance(row, dict) else None
            if d and (adate - d).days > HOLDINGS_MAX_DAYS and not exempt(row):
                warnings.append("governance.controlling_holders[{}] is dated {}, {} days before the analysis date; holdings are "
                                "reported quarterly, so use the latest quarter if it is on file".format(i, d, (adate - d).days))

    # --- staleness -------------------------------------------------------------------------------
    if adate:
        for section in ("market", "beta"):
            for name, leaf in (L.get(section) or {}).items():
                d = parse_date(leaf.get("as_of")) if isinstance(leaf, dict) else None
                if not d:
                    continue
                path, age = "{}.{}".format(section, name), (adate - d).days
                limit = MAX_AGE_DAYS.get(path)
                if limit is not None and age > limit:
                    errors.append("{} is {} days older than the analysis date (limit {}); refresh it".format(path, age, limit))
                elif limit is None and section == "market" and age > 90:
                    warnings.append("{} is {} days older than the analysis date".format(path, age))

    for w in warnings:
        print("WARN  " + w)
    for e in errors:
        print("ERROR " + e)
    print("{}: {} error(s), {} warning(s)".format(ledger_path, len(errors), len(warnings)))
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
