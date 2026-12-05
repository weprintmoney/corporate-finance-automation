"""Cross-checks quoted in lessons 29-36 for Colgate-Palmolive.

Run from the company folder:
  python3 valuation-cross-checks.py > valuation-cross-checks-output.md

Nothing here changes the ledger or the model. Each number is arithmetic on the ledger, on a named file in
sources/ or professor-spreadsheet/, or on a replication of the professor's valuation workbook whose formulas
were read from professor-spreadsheet/originals/fcffsimpleginzu.xlsx (Valuation output sheet).
"""
import csv, importlib.util, re, statistics
import yaml

L = yaml.safe_load(open("inputs.yaml"))
FACTS = "sources/filings/cl-multi-year-financials-fy2014-fy2025.tsv"
PRICES = "sources/market-data/cl-vs-sp500-monthly-2020-12-to-2026-11.tsv"
COMPS = "sources/capital-iq/quick-comps.tsv"
EST = "sources/capital-iq/ciq-estimates.tsv"

c = L["company"]; m = L["market"]
v = lambda k: c[k]["value"]
t = m["tax_rate_marginal"]["value"]
E, shares, price = v("equity_value"), v("shares_basic"), v("share_price")
pct = lambda x, n=2: f"{x * 100:.{n}f}%"
mny = lambda x: f"{x:,.0f}"
cagr = lambda a, b, n: (b / a) ** (1 / n) - 1

# ---- values read from the ledger and from model-output.md, so nothing below restates them by hand
rf, mat, erp, bond, g_led = m["risk_free_rate"]["value"], m["mature_erp"]["value"], L["country"]["weighted_erp"]["value"], m["govt_bond_rate"]["value"], m["terminal_growth"]["value"]
D = v("debt_total"); V = D + E
MO = open("model-output.md").read()
def mo(pattern, cast=lambda x: float(x.replace(",", ""))):
    return cast(re.search(pattern, MO).group(1))
MO_WACC = mo(r"\*\*Cost of capital \(WACC\)\*\* \| \*\*([\d.]+)%") / 100          # section 1, as printed
MO_KE = mo(r"\| Cost of equity \| ([\d.]+)% \| rf") / 100
MO_W20 = mo(r"\n\| 20% \| [\d.]+ \| [\d.]+% \| [\d.]+x \| [^|]+\| [\d.]+% \| ([\d.]+)% \|") / 100          # section 3 schedule
MO_W30 = mo(r"\n\| 30%[^|]*\| [\d.]+ \| [\d.]+% \| [\d.]+x \| [^|]+\| [\d.]+% \| ([\d.]+)% \|") / 100
MO_S3_PS = mo(r"\| Annual savings capitalized \(section 3\) \| \$[\d,.]+M \| \$([\d.]+) \|")   # per share, at the optimum
MO_S3_OPT = mo(r"\| EBIT \(chosen\) \| (\d+)% \|")
MO_S6_PS = mo(r"\| DCF at the optimal cost of capital \(this section\) \| \$[\d,.]+M \| \$([\d.]+) \|")
MO_S6_V = mo(r"\*\*Value per share \(course method[^|]*\| \*\*\$([\d.]+)\*\*")
MO_S9_PS = mo(r"a gain of \$[\d,.]+M \(\$([\d.]+) per basic share")
MO_PVTV = mo(r"\| Present value of terminal value \| \$([\d,.]+)M"); MO_EV = mo(r"\*\*Enterprise value\*\* \| \*\*\$([\d,.]+)M")
MO_EV_REV = mo(r"\| EV / Revenue \| ([\d.]+)x"); MO_EV_EBITDA = mo(r"\| EV / EBITDA \| ([\d.]+)x")
MO_PE = mo(r"\| Price / Earnings \| ([\d.]+)x"); MO_PB = mo(r"\| Price / Book \| ([\d.]+)x")
MO_ROIC = mo(r"\| Return on invested capital \(ROIC\) \| ([\d.]+)%") / 100
assert MO_S3_OPT == 30
W0 = round(MO_WACC, 4)            # cost of capital for years 1 to 5: the model's, as printed
WST = round(rf + mat, 4)          # stable period: riskfree + mature premium
WDEF = round(rf + 0.0423, 4)      # the sheet's own default: riskfree + its January mature premium of 4.23%
def wacc_beta(beta):
    """Cost of capital for a case defined by a levered beta: ledger premium, market debt ratio, A1/A+ cost of debt."""
    return round((E / V) * (rf + beta * erp) + (D / V) * (bond + 0.0070) * (1 - t), 4)
W_LO, W_HI = wacc_beta(0.63), wacc_beta(0.80)
# per-share gain at 20% debt on the model's one-point grid, as modules-2-4-cross-checks.py section 6 computes it
_spec = importlib.util.spec_from_file_location("model", "../../../../.claude/skills/value-company/tools/model.py")
M = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(M)
_table, _ = M.load_table("inputs.yaml", M.Ledger(L)) if hasattr(M, "Ledger") else (None, None)
_wa = lambda d: M.wacc_at(d, V, v("ebit"), L["beta"]["unlevered_bottom_up"]["value"], rf, bond, erp, t, _table)[0]
_ps = lambda d: (_wa(round(D / V, 2)) - _wa(d)) * V / (_wa(d) - g_led) / shares
GAIN20 = _ps(0.20)
B = 0.20 * V - D                  # borrowing that takes debt to 20% of firm value

facts = {}
for row in csv.reader(open(FACTS), delimiter="\t"):
    if row[0] == "taxonomy":
        hdr = row; continue
    facts[row[1]] = {int(y): float(x) for y, x in zip(hdr[3:], row[3:]) if x != ""}
F = lambda tag, y: facts[tag][y] / 1e6
prices = {r["month"]: float(r["cl_close"]) for r in csv.DictReader(open(PRICES), delimiter="\t")}
IMP = {2021: 571.0, 2022: 721.0, 2025: 919.0}        # GoodwillAndIntangibleAssetImpairment, ledger facts.writedowns-2021-2025
ACQ = {2021: 0.0, 2022: 809.0, 2023: 0.0, 2024: 0.0, 2025: 293.0}   # ledger facts.acquisitions-2018-2025

# rows entered in dividends.xlsx: year, net income, D&A plus write-downs, capex plus acquisitions, change in WC, net debt, dividends, buybacks
rows = {}
for line in open("professor-spreadsheet/inputs.md"):
    if re.match(r"\| 20\d\d \| ", line):
        p_ = [x.strip().replace(",", "").replace("−", "-") for x in line.strip().strip("|").split("|")]
        rows[int(p_[0])] = [float(x) for x in p_[1:8]]

print('---\ntitle: "Colgate-Palmolive (CL) — Valuation cross-checks"\nstatus: draft\nowner: weprintmoney\ncreated: 2026-11-21\nlast_updated: 2026-11-27\n---\n')
print("# Valuation cross-checks (lessons 29 to 36)\n\nGenerated by `valuation-cross-checks.py` from `inputs.yaml`, files in `sources/` and `professor-spreadsheet/`, and a replication of the professor's valuation workbook. Do not edit by hand. Amounts in $ millions unless stated.\n")

# ------------------------------------------------------------ 1. market value against earnings and cash flow
print("## 1. Market value of equity against earnings and cash flow (lesson 29)\n")
print("Market value = year-end shares times the December close. FCFE is on the `dividends.xlsx` definition (acquisitions inside capital spending). FCFF is from section 2.\n")
fcff = {}; nopat = {}; reinv = {}
for y in range(2021, 2026):
    ni, dan, cxacq, wc, nd, dv, bb = rows[y]
    oi = F("OperatingIncomeLoss", y) + IMP.get(y, 0.0)
    da = F("DepreciationDepletionAndAmortization", y)
    cx = cxacq - ACQ[y]
    nopat[y] = oi * (1 - t); reinv[y] = cx - da + wc
    fcff[y] = (oi, da, cx, wc, nopat[y] - reinv[y])
print("| Year end | Shares (millions) | Close | Market value of equity | Net income | Market value ÷ net income | FCFE | Market value ÷ FCFE | FCFF | Market value ÷ FCFF |\n|---|---|---|---|---|---|---|---|---|---|")
mv = {}
for y in range(2021, 2026):
    sh = facts["CommonStockSharesOutstanding"][y] / 1e6; p_ = prices[f"{y}-12"]; mv[y] = sh * p_
    ni, dan, cxacq, wc, nd, dv, bb = rows[y]; fe = ni + dan - cxacq - wc + nd
    print(f"| {y} | {sh:.1f} | {p_:.2f} | {mny(mv[y])} | {mny(ni)} | {mv[y] / ni:.1f} | {mny(fe)} | {mv[y] / fe:.1f} | {mny(fcff[y][4])} | {mv[y] / fcff[y][4]:.1f} |")
mv20 = facts["CommonStockSharesOutstanding"][2020] / 1e6 * prices["2020-12"]
ni25 = rows[2025][0]; fe25 = ni25 + rows[2025][1] - rows[2025][2] - rows[2025][3] + rows[2025][4]
print(f"| 2026-11-20 (2025 earnings and cash flow) | {shares:.1f} | {price:.2f} | {mny(E)} | {mny(ni25)} | {E / ni25:.1f} | {mny(fe25)} | {E / fe25:.1f} | {mny(fcff[2025][4])} | {E / fcff[2025][4]:.1f} |")
print(f"\nNet income for 2025 with the after-tax write-down of 794 added back is {mny(ni25 + 794)}; market value on 2026-11-20 is {E / (ni25 + 794):.1f} times that. On consensus 2026 net income before exceptional items (3,152.68, `sources/capital-iq/key-stats.tsv`) it is {E / 3152.68:.1f} times.\n")
print(f"Market value at the end of 2020: {mny(mv20)}. Change to 2026-11-20: {pct(E / mv20 - 1, 1)} in total, {pct(cagr(mv20, E, 5.89), 1)} a year over 5.89 years. The share price rose {pct(price / prices['2020-12'] - 1, 1)} (85.51 to {price}); the share count fell {pct(1 - shares / (facts['CommonStockSharesOutstanding'][2020] / 1e6), 1)}. Lowest year-end value in the period: {mny(min(mv.values()))} ({min(mv, key=mv.get)}); highest: {mny(max(mv.values()))} ({max(mv, key=mv.get)}). From the end of 2025 to 2026-11-20 the market value rose {pct(E / mv[2025] - 1, 1)}.\n")
ni = {y: F("NetIncomeLoss", y) for y in range(2016, 2026)}
print(f"Net income: {mny(ni[2020])} in 2020 and {mny(ni[2025])} in 2025, a change of {pct(ni[2025] / ni[2020] - 1, 1)}; with the 2025 after-tax write-down added back, {pct((ni[2025] + 794) / ni[2020] - 1, 1)}. FCFF: {mny(fcff[2021][4])} in 2021 and {mny(fcff[2025][4])} in 2025, a change of {pct(fcff[2025][4] / fcff[2021][4] - 1, 1)}.\n")

# ------------------------------------------------------------ 2. FCFF and FCFE
print("## 2. Free cash flow to the firm and to equity, 2021 to 2025 (lesson 30)\n")
print("FCFF = operating income before write-downs × (1 − 25%) + depreciation and amortization − capital spending − change in working capital. Acquisitions are shown on their own line, as the model's section 8 does. FCFE is the `dividends.xlsx` definition, which counts acquisitions.\n")
print("| Year | Operating income before write-downs | After tax at 25% | D&A | Capital spending | Change in working capital | Reinvestment | Reinvestment rate | FCFF | Acquisitions | FCFF after acquisitions | FCFE |\n|---|---|---|---|---|---|---|---|---|---|---|---|")
s = [0.0] * 6
for y in range(2021, 2026):
    oi, da, cx, wc, f = fcff[y]; r = rows[y]; fe = r[0] + r[1] - r[2] - r[3] + r[4]
    print(f"| {y} | {mny(oi)} | {nopat[y]:,.1f} | {mny(da)} | {mny(cx)} | {mny(wc)} | {mny(reinv[y])} | {pct(reinv[y] / nopat[y])} | {f:,.1f} | {mny(ACQ[y])} | {f - ACQ[y]:,.1f} | {mny(fe)} |")
    s = [a + b for a, b in zip(s, [nopat[y], reinv[y], f, ACQ[y], f - ACQ[y], fe])]
print(f"| **Five years** | | **{s[0]:,.1f}** | | | | **{mny(s[1])}** | **{pct(s[1] / s[0])}** | **{s[2]:,.1f}** | **{mny(s[3])}** | **{s[4]:,.1f}** | **{mny(s[5])}** |")
rr5 = (s[1] + s[3]) / s[0]
print(f"\nFive-year reinvestment with acquisitions counted: {mny(s[1] + s[3])}, {pct(rr5)} of after-tax operating income. The 2023 to 2025 rows equal `model-output.md` section 8. Average FCFF {s[2] / 5:,.0f} a year; average FCFE {s[5] / 5:,.0f} a year.\n")
print(f"Cost of capital now and later. Now: cost of equity {pct(MO_KE)}, cost of capital {pct(MO_WACC)} (`model-output.md` section 1). Stable period in the valuation workbook: riskfree {pct(rf)} + mature premium {pct(mat)} = {pct(rf + mat)}. The workbook's own default would be {pct(rf)} + its January premium 4.23% = {pct(WDEF)}.\n")

# ------------------------------------------------------------ 3. growth
print("## 3. Growth: history, forecasts and fundamentals (lesson 31)\n")
rev = {y: F("RevenueFromContractWithCustomerExcludingAssessedTax", y) for y in range(2016, 2026)}
oi_ = {y: F("OperatingIncomeLoss", y) + IMP.get(y, 0.0) for y in range(2016, 2026)}
eps = {y: facts["EarningsPerShareDiluted"][y] for y in range(2016, 2026)}
print("| Measure | 2016 | 2020 | 2025 | Growth a year 2016–2025 | Growth a year 2020–2025 |\n|---|---|---|---|---|---|")
for lab, d, f_ in (("Net sales", rev, mny), ("Operating income before write-downs", oi_, mny), ("Net income", ni, mny), ("Diluted earnings per share", eps, lambda x: f"{x:.2f}")):
    print(f"| {lab} | {f_(d[2016])} | {f_(d[2020])} | {f_(d[2025])} | {pct(cagr(d[2016], d[2025], 9), 1)} | {pct(cagr(d[2020], d[2025], 5), 1)} |")
ni_adj = ni[2025] + 794
print(f"| Net income, 2025 write-down added back after tax | {mny(ni[2016])} | {mny(ni[2020])} | {mny(ni_adj)} | {pct(cagr(ni[2016], ni_adj, 9), 1)} | {pct(cagr(ni[2020], ni_adj, 5), 1)} |")
print(f"\nShares outstanding fell from {facts['CommonStockSharesOutstanding'][2016] / 1e6:.1f} million at the end of 2016 to {facts['CommonStockSharesOutstanding'][2025] / 1e6:.1f} million at the end of 2025, {pct(1 - (facts['CommonStockSharesOutstanding'][2025] / facts['CommonStockSharesOutstanding'][2016]) ** (1 / 9), 1)} a year.\n")

def est_row(label):
    for line in open(EST):
        p_ = line.rstrip("\n").split("\t")
        if p_[0] == label and len(p_) == 7 and p_[1].endswith(" A"):
            return [float(x.split()[0].replace(",", "").replace("(", "-").replace(")", "")) for x in p_[1:]]
cr, ce, cn = est_row("Revenue"), est_row("EBIT"), est_row("EPS Normalized")
print("Analyst consensus (`sources/capital-iq/ciq-estimates.tsv`, as of 2026-11-20). 2025 is actual on Capital IQ's definitions; its operating income of 4,347 is the company's adjusted figure.\n")
print("| Measure | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | Growth a year 2025–2028 | Growth a year 2027–2030 | Growth a year 2025–2030 |\n|---|---|---|---|---|---|---|---|---|---|")
for lab, d, f_ in (("Revenue", cr, lambda x: f"{x:,.0f}"), ("Operating income (EBIT)", ce, lambda x: f"{x:,.0f}"), ("Earnings per share, normalized", cn, lambda x: f"{x:.2f}")):
    print(f"| {lab} | " + " | ".join(f_(x) for x in d) + f" | {pct(cagr(d[0], d[3], 3))} | {pct(cagr(d[2], d[5], 3))} | {pct(cagr(d[0], d[5], 5))} |")
print("| Operating margin | " + " | ".join(pct(a / b, 2) for a, b in zip(ce, cr)) + " | | | |")
print(f"\nYear-on-year consensus revenue growth: " + ", ".join(pct(cr[i] / cr[i - 1] - 1) for i in range(1, 6)) + " for 2026 to 2030. Next twelve months against the trailing twelve months: 21,763.76 over 21,285 is " + pct(21763.76 / 21285 - 1) + ". Long-term growth in earnings per share: 5.45% (two estimates).")
print(f"Management guidance for 2026 as recorded by Capital IQ: revenue 21,197.28 to 21,401.10, which is {pct(21197.28 / 20382 - 1, 1)} to {pct(21401.10 / 20382 - 1, 1)} above 2025; normalized earnings per share 3.87 to 3.95 against 3.69 in 2025 ({pct(3.87 / 3.69 - 1, 1)} to {pct(3.95 / 3.69 - 1, 1)}).\n")
roic = 0.3456; rr = -0.1294
print("Fundamental growth = reinvestment rate × return on invested capital.\n")
print("| Basis | Reinvestment rate | Return on invested capital | Growth implied |\n|---|---|---|---|")
print(f"| 2025, model section 8 | {pct(rr)} | {pct(roic)} | {pct(rr * roic)} |")
print(f"| 2021–2025, acquisitions left out | {pct(s[1] / s[0])} | {pct(roic)} | {pct(s[1] / s[0] * roic)} |")
print(f"| 2021–2025, acquisitions counted | {pct(rr5)} | {pct(roic)} | {pct(rr5 * roic)} |")
print(f"| Equity version, 2025: (1 − payout 85.51%) × return on equity | {pct(1 - 0.8551)} | not usable (book equity 54) | not computed |")
print(f"\nReinvestment rate needed for 3% growth at a 34.56% return: {pct(0.03 / roic)}; at a 20% return: {pct(0.03 / 0.20)}.\n")

# ------------------------------------------------------------ 4. replication
def ginzu(rev0=21285., g1=.0225, g25=.031, m1=.205, mt=.213, conv=5, s2c=2.2, teff=.235, tm=.25, w0=W0, wst=WST, gst=.03, roic=.20,
          debt=8282., mi=352., cash=1612., nonop=82., opt=439., sh=797.9):
    """The Valuation output sheet of fcffsimpleginzu.xlsx with its default switches (one-year reinvestment lag,
    tax rate moving to the marginal rate by year 10, cost of capital moving to the stable rate over years 6-10)."""
    g = [None, g1] + [g25] * 4 + [g25 - (g25 - gst) / 5 * k for k in range(1, 6)] + [gst]
    r = [rev0]
    for y in range(1, 12): r.append(r[-1] * (1 + g[y]))
    mg = [None, m1] + [mt if y > conv else mt - ((mt - m1) / conv) * (conv - y) for y in range(2, 11)]; mg.append(mg[10])
    tx = [None] + [teff] * 5 + [teff + (tm - teff) / 5 * k for k in range(1, 6)] + [tm]
    w = [None] + [w0] * 5 + [w0 - (w0 - wst) / 5 * k for k in range(1, 6)]
    df = 1.0; pv = 0.0; out = []
    for y in range(1, 11):
        eb = r[y] * mg[y]; nop = eb * (1 - tx[y]); re_ = (r[y + 1] - r[y]) / s2c; f = nop - re_; df /= (1 + w[y]); pv += f * df
        out.append((y, g[y], r[y], mg[y], eb, tx[y], nop, re_, f, w[y], df, f * df))
    nop11 = r[11] * mg[11] * (1 - tm); rs = roic if roic else wst
    tcf = nop11 * (1 - gst / rs); tv = tcf / (wst - gst); pvtv = tv * df
    ops = pv + pvtv; eq = ops - debt - mi + cash + nonop
    return dict(rows=out, pv=pv, nop11=nop11, tcf=tcf, tv=tv, pvtv=pvtv, ops=ops, eq=eq, v=(eq - opt) / sh, rev11=r[11])

print("## 4. Replication of the valuation workbook (lessons 31 to 34)\n")
print("The filled workbook lives in Google Sheets; only its results are in `professor-spreadsheet/results.md`. This section rebuilds the `Valuation output` sheet from the formulas in `professor-spreadsheet/originals/fcffsimpleginzu.xlsx` and the inputs in `professor-spreadsheet/inputs.md`, to show the year-by-year path and to test further cases. The value of options (439) is taken from `results.md`, not recomputed. The replication agrees to the cent with the four cases read from the workbook on 2026-11-27; the two beta cases were not run in it:\n")
b = ginzu()
cases = [("Base case", b, 64.61), ("Growth in perpetuity 4.82%", ginzu(gst=.0482), 84.99), (f"Stable return equal to the cost of capital, growth 4.82%, stable cost of capital {pct(WST)}", ginzu(gst=.0482, roic=None), 55.60),
         (f"All sheet defaults (stable cost of capital {pct(WDEF)})", ginzu(gst=.0482, roic=None, wst=WDEF), 51.48), (f"Base case, cost of capital {pct(W_LO)}", ginzu(w0=W_LO), None), (f"Base case, cost of capital {pct(W_HI)}", ginzu(w0=W_HI), None)]
v_base, v_g482, v_roicw_g482, v_def, v_lo, v_hi = (x["v"] for _, x, _ in cases)
v_roicw = ginzu(roic=None)["v"]
print("| Case | Value of operating assets, replication | Value per share, replication | Value per share, workbook | Price as % of value |\n|---|---|---|---|---|")
for lab, x, wbv in cases:
    print(f"| {lab} | {mny(x['ops'])} | ${x['v']:.2f} | {'not read' if wbv is None else f'${wbv:.2f}'} | {pct(price / x['v'])} |")
print(f"\nBase case, replication: present value of ten years {mny(b['pv'])}; terminal cash flow {mny(b['tcf'])}; terminal value {mny(b['tv'])}; present value of terminal value {mny(b['pvtv'])}; operating assets {mny(b['ops'])}; equity {mny(b['eq'])}. The workbook shows 23,985; 3,995; 76,676; 34,945; 58,930; 51,990.\n")
print("| Year | Revenue growth | Revenue | Operating margin | Operating income | Tax rate | After-tax operating income | Reinvestment | Reinvestment rate | FCFF | Cost of capital | Present value |\n|---|---|---|---|---|---|---|---|---|---|---|---|")
tn = tr = 0
for y, g_, r_, mg_, eb, tx_, nop, re_, f, w_, df, pvf in b["rows"]:
    tn += nop; tr += re_
    print(f"| {y} | {pct(g_)} | {mny(r_)} | {pct(mg_)} | {mny(eb)} | {pct(tx_, 1)} | {mny(nop)} | {mny(re_)} | {pct(re_ / nop, 1)} | {mny(f)} | {pct(w_)} | {mny(pvf)} |")
print(f"| Terminal year | 3.00% | {mny(b['rev11'])} | 21.30% | {mny(b['rev11'] * .213)} | 25.0% | {mny(b['nop11'])} | {mny(b['nop11'] - b['tcf'])} | 15.0% | {mny(b['tcf'])} | {pct(WST)} | |")
ic0 = 640 + 8282 - 1612
print(f"\nYear 1 is the twelve months to 2027-09-30, because the base is the twelve months to 2026-09-30; year 10 ends 2036-09-30. Ten-year reinvestment {mny(tr)}, {pct(tr / tn, 1)} of after-tax operating income of {mny(tn)}. Revenue grows {pct(cagr(21285, b['rows'][9][2], 10))} a year over the ten years. Base-year invested capital in the workbook: book equity 640 + debt 8,282 − cash 1,612 = {mny(ic0)}; base-year return 4,080 × (1 − 23.5%) ÷ {mny(ic0)} = {pct(4080 * .765 / ic0)}. Invested capital at the end of year 10: {mny(ic0 + tr)}; return on it in year 10, {pct(b['rows'][9][6] / (ic0 + tr - b['rows'][9][7]))}.\n")
print(f"Share of the value of operating assets that is terminal value: {pct(b['pvtv'] / b['ops'], 1)}; in the all-defaults case {pct(cases[3][1]['pvtv'] / cases[3][1]['ops'], 1)}. In the model's three-year cross-check (`model-output.md` section 6): {MO_PVTV:,.1f} over {MO_EV:,.1f} is {pct(MO_PVTV / MO_EV, 1)}.\n")

# ------------------------------------------------------------ 5. sensitivities
print("## 5. What moves the value (lessons 32 to 34)\n")
print(f"All rows are the replication with one input changed from the base case (${v_base:.2f}). None was read from the workbook.\n")
print(f"Value per share by stable return on capital (down) and growth in perpetuity (across), stable cost of capital {pct(WST)}:\n")
gs = [.02, .025, .03, .035, .04, .0482]
print("| Stable return on capital | " + " | ".join(pct(g_, 2) for g_ in gs) + " |\n|---|" + "---|" * len(gs))
for ro in (None, .10, .15, .20, .25, .3456):
    print(f"| {pct(WST) + ' (equal to the cost of capital)' if ro is None else pct(ro)} | " + " | ".join(f"${ginzu(gst=g_, roic=ro)['v']:.2f}" for g_ in gs) + " |")
print("\n| One change from the base case | Value per share | Change | Price as % of value |\n|---|---|---|---|")
def row(lab, **kw):
    x = ginzu(**kw)["v"]; print(f"| {lab} | ${x:.2f} | {x - b['v']:+.2f} | {pct(price / x, 1)} |"); return x
row("Margins as consensus publishes them: 21.2% rising to 22%", m1=.212, mt=.22)
row("Margins held at 20.5%", mt=.205)
row("Margins rising to 24.0%, the 2017 level before write-downs", mt=.24)
row("Revenue growth one point higher in years 1 to 5 (3.25%, then 4.1%)", g1=.0325, g25=.041)
row("Revenue growth one point lower in years 1 to 5 (1.25%, then 2.1%)", g1=.0125, g25=.021)
row("Sales to capital 1.79, the sheet's global default", s2c=1.79)
row("Effective tax rate 25% from year 1", teff=.25)
row("Trailing margin 19.17% (4,080 over 21,285) held for ten years", m1=4080 / 21285, mt=4080 / 21285)
row(f"Stable cost of capital {pct(W0)}, today's rate", wst=W0)
row(f"Debt at fair value: {mny(v('debt_market'))} at 2026-09-30 plus leases {mny(v('lease_debt'))}", debt=D)
row("Pension and retiree-benefit shortfall of 1,283 subtracted in full", debt=8282 + 1283.)
row("Pension shortfall subtracted after tax at 25% (962)", debt=8282 + 1283 * .75)
row("Options and units at the ledger's figure, 543.6, on 794.9 shares", opt=543.6, sh=794.9)
row("Options ignored, diluted shares 811.1", opt=0., sh=811.1)
row("Cash at a 10% discount", cash=1612 * .9)
nci = {y: F("NetIncomeLossAttributableToNoncontrollingInterest", y) for y in (2023, 2024, 2025)}
nci_share = nci[2025] / (ni25 + nci[2025] + 794)
mi_est = nci_share * (b["eq"] + 352)
row(f"Minority interests at an estimated value of {mi_est:,.0f} in place of book value of 352", mi=mi_est)
print(f"\nMinority interests. Outside shareholders of partly owned subsidiaries earned {mny(nci[2023])}, {mny(nci[2024])} and {mny(nci[2025])} in 2023 to 2025 (`NetIncomeLossAttributableToNoncontrollingInterest`), on a book value of 311 at the end of 2025: {pct(nci[2025] / 311, 0)} of book in 2025. Their share of 2025 earnings, with the after-tax write-down added back to Colgate's part: {mny(nci[2025])} over {mny(ni25 + nci[2025] + 794)} is {pct(nci_share)}. That share of the base-case value of equity before minority interests ({mny(b['eq'] + 352)}) is {mny(mi_est)}, against the 352 of book value the workbook subtracts: {mny(mi_est - 352)} more, ${(mi_est - 352) / 797.9:.2f} a share. An estimate: it assumes the subsidiaries are worth the same multiple of earnings as the whole company.")

def solve(f, lo, hi):
    for _ in range(80):
        mid = (lo + hi) / 2
        if f(mid) < price: lo = mid
        else: hi = mid
    return (lo + hi) / 2
need_m = solve(lambda x: ginzu(mt=x)["v"], .2, .5)
need_g = solve(lambda x: ginzu(gst=x)["v"], .03, .08)
need_g25 = solve(lambda x: ginzu(g25=x)["v"], .03, .30)
need_w = solve(lambda x: -ginzu(w0=x, wst=x)["v"] + 2 * price, .04, W0)
print(f"\nWhat the $98.71 price requires, changing one input at a time and holding the rest of the base case: a target operating margin of {pct(need_m, 1)} from year 5 on (against 21.3%); or growth in perpetuity of {pct(need_g)} (against 3%, and above the 4.82% riskfree rate); or revenue growth of {pct(need_g25, 1)} a year in years 2 to 5 (against 3.1%); or a cost of capital of {pct(need_w)} in every year including the stable period (against {pct(W0)} and {pct(WST)}). With the published consensus margins and growth in perpetuity at 4.82% together the value is ${ginzu(m1=.212, mt=.22, gst=.0482)['v']:.2f}.\n")

print("Financing lever in the replication. The cost of capital for years 1 to 5 is lowered to the model's rate at each debt ratio (`model-output.md` section 3 schedule); debt, cash and shares are left as they are.\n")
print(f"| Case | Cost of capital, years 1–5 | Stable cost of capital | Value per share | Gain over ${v_base:.2f} |\n|---|---|---|---|---|")
for lab, w0_, ws_ in (("20% debt, stable rate unchanged", MO_W20, WST), ("30% debt, stable rate unchanged", MO_W30, WST), (f"20% debt, stable rate lowered by the same {(W0 - MO_W20) * 100:.2f} points", MO_W20, WST - (W0 - MO_W20)), (f"30% debt, stable rate lowered by the same {(W0 - MO_W30) * 100:.2f} points", MO_W30, WST - (W0 - MO_W30))):
    x = ginzu(w0=w0_, wst=ws_)["v"]
    print(f"| {lab} | {pct(w0_)} | {pct(ws_)} | ${x:.2f} | ${x - b['v']:.2f} ({pct(x / b['v'] - 1, 1)}) |")
print(f"\nOther measures of the same lever: `capstru.xlsx` $7.12 on the $98.71 price (7.21%); model section 3 ${MO_S3_PS:.2f} at 30%, and ${GAIN20:.2f} at 20% on the same function's one-point grid (`modules-2-4-cross-checks-output.md` section 6); model section 6 ${MO_S6_PS:.2f} on ${MO_S6_V:.2f} ({pct(MO_S6_PS / MO_S6_V, 1)}); model section 9 ${MO_S9_PS:.2f}.\n")

# ------------------------------------------------------------ 6. buybacks above value
print("## 6. Borrowing to buy back shares when the price is above the value (lessons 33, 34 and 36)\n")
print(f"Lesson 22's path borrows {mny(B)} (20% of the firm value of {mny(V)} less today's debt of {mny(D)}) over five years and buys shares with it. A buyback at price P of shares worth V hands the sellers P for something worth V. The difference is paid by the holders who stay. Overpayment = amount spent × (1 − V ÷ P). Priced as if all bought at $98.71.\n")
print("| Value per share assumed | Shares bought (millions) | Value of the shares bought | Overpayment | Per share still outstanding | Gain from 20% debt, model |\n|---|---|---|---|---|---|")
for lab, val in ((f"Base case ${v_base:.2f}", v_base), (f"All sheet defaults ${v_def:.2f}", v_def), (f"Growth in perpetuity at 4.82%, ${v_g482:.2f}", v_g482), (f"Price equals value, ${price:.2f}", price)):
    n = B / price; over = B * (1 - val / price)
    print(f"| {lab} | {n:.1f} | {mny(n * val)} | {mny(over)} | ${over / (shares - n):.2f} | ${GAIN20:.2f} |")
print(f"\nThe same {mny(B)} paid as dividends is {mny(B / 5)} a year for five years, ${B / 5 / shares:.2f} a share a year on {shares} million shares, on top of the {4 * 0.53:.2f} now paid (four quarterly dividends of 0.53, the rate since the second quarter of 2026); every holder receives it in proportion and nothing passes between holders. The 2025 buyback of 1,210 at the base-case value: overpayment {mny(1210 * (1 - v_base / price))}.\n")

# ------------------------------------------------------------ 7. relative valuation
print("## 7. Pricing against similar companies (lesson 35)\n")
print("Capital IQ's default comparison list (`sources/capital-iq/quick-comps.tsv`), prices as of 2026-11-20, trailing twelve months (LTM) and next twelve months (NTM) on Capital IQ's standardized definitions. Enterprise value = market value of equity + net debt + preferred equity + minority interest. The list is Capital IQ's, not a set chosen for this project.\n")
num = lambda x: None if x.strip() in ("-", "") else float(x.replace(",", "").replace("(", "-").replace(")", ""))
co = []
for line in open(COMPS):
    p_ = [x for x in line.rstrip("\n").split("\t")]
    p_ = [x for x in p_ if x != ""] if line.startswith("\t") else p_
    if len(p_) == 17 and "(" in p_[0] and ":" in p_[0]:
        name = p_[0].split(" (")[0].replace("‑", "-")
        d = dict(name=name, price=num(p_[1]), sh=num(p_[2]), mc=num(p_[3]), nd=num(p_[4]), pref=num(p_[5]) or 0, mi=num(p_[6]) or 0, ev=num(p_[7]),
                 rev=num(p_[10]), ebitda=num(p_[11]), ebit=num(p_[12]), eps=num(p_[13]), nrev=num(p_[14]), nebitda=num(p_[15]), neps=num(p_[16]))
        co.append(d)
SHORT = {"Kimberly-Clark Corporation": "Kimberly-Clark", "The Procter & Gamble Company": "Procter & Gamble", "The Clorox Company": "Clorox", "The Estée Lauder Companies Inc.": "Estee Lauder",
         "Church & Dwight Co., Inc.": "Church & Dwight", "Reckitt Benckiser Group plc": "Reckitt Benckiser", "Henkel AG & Co. KGaA": "Henkel", "General Mills, Inc.": "General Mills",
         "Coty Inc.": "Coty", "The J. M. Smucker Company": "J. M. Smucker", "Colgate-Palmolive Company": "Colgate"}
for d in co:
    d["s"] = SHORT[d["name"]]
    d["ev_rev"] = d["ev"] / d["rev"]; d["ev_ebitda"] = d["ev"] / d["ebitda"]; d["ev_ebit"] = d["ev"] / d["ebit"]
    d["pe"] = d["price"] / d["eps"] if d["eps"] and d["eps"] > 0 else None
    d["fpe"] = d["price"] / d["neps"]; d["ev_nebitda"] = d["ev"] / d["nebitda"]
    d["margin"] = d["ebit"] / d["rev"]; d["growth"] = d["nrev"] / d["rev"] - 1
cl = [d for d in co if d["s"] == "Colgate"][0]; peers = [d for d in co if d["s"] != "Colgate"]
HH = ["Procter & Gamble", "Kimberly-Clark", "Clorox", "Church & Dwight", "Reckitt Benckiser", "Henkel"]
core = [d for d in peers if d["s"] in HH]
x_ = lambda z, n=1: "n/m" if z is None else f"{z:.{n}f}"
print("| Company | Market value of equity | Enterprise value | EV ÷ revenue | EV ÷ EBITDA | EV ÷ EBIT | Price ÷ LTM earnings | Price ÷ NTM earnings | EV ÷ NTM EBITDA | Operating margin (LTM) | NTM revenue over LTM |\n|---|---|---|---|---|---|---|---|---|---|---|")
for d in peers + [cl]:
    print(f"| {d['s']} | {mny(d['mc'])} | {mny(d['ev'])} | {x_(d['ev_rev'], 2)} | {x_(d['ev_ebitda'])} | {x_(d['ev_ebit'])} | {x_(d['pe'])} | {x_(d['fpe'])} | {x_(d['ev_nebitda'])} | {pct(d['margin'], 1)} | {pct(d['growth'], 1)} |")
med = lambda grp, k: statistics.median([d[k] for d in grp if d[k] is not None])
KEYS = ["ev_rev", "ev_ebitda", "ev_ebit", "pe", "fpe", "ev_nebitda", "margin", "growth"]
def medrow(lab, grp):
    print(f"| **{lab}** | | | {med(grp, 'ev_rev'):.2f} | {med(grp, 'ev_ebitda'):.1f} | {med(grp, 'ev_ebit'):.1f} | {med(grp, 'pe'):.1f} | {med(grp, 'fpe'):.1f} | {med(grp, 'ev_nebitda'):.1f} | {pct(med(grp, 'margin'), 1)} | {pct(med(grp, 'growth'), 1)} |")
medrow("Median, all ten", peers); medrow("Median, six household and personal care companies", core)
nok = [d for d in peers if d["s"] != "Kimberly-Clark"]
print(f"\nKimberly-Clark's NTM revenue (31,507) is {pct(peers[0]['growth'], 0)} above its LTM revenue (16,566). Organic growth does not do that; the files do not say why, and a pending merger would produce this pattern. Its NTM multiples are therefore not comparable. Without it the median price ÷ NTM earnings is {med(nok, 'fpe'):.1f} for nine companies and {med([d for d in core if d['s'] != 'Kimberly-Clark'], 'fpe'):.1f} for the five household companies; EV ÷ NTM EBITDA {med(nok, 'ev_nebitda'):.1f} and {med([d for d in core if d['s'] != 'Kimberly-Clark'], 'ev_nebitda'):.1f}. Price ÷ LTM earnings is not meaningful for General Mills and Coty (losses) and is {x_(peers[3]['pe'])} for Estee Lauder on depressed earnings.\n")
rank = lambda k: sorted([d for d in co if d[k] is not None], key=lambda d: -d[k]).index(cl) + 1
print(f"Colgate's rank among the eleven, highest first: EV ÷ revenue {rank('ev_rev')}; EV ÷ EBITDA {rank('ev_ebitda')}; EV ÷ EBIT {rank('ev_ebit')}; operating margin {rank('margin')}. Capital IQ's own multiples page (`sources/capital-iq/multiples.tsv`) shows Colgate at 3.99 times revenue, 16.24 times EBITDA, 19.22 times EBIT, 38.55 times LTM earnings, 24.71 times NTM earnings and 272.45 times book value on 2026-11-20. Its EBITDA and EBIT multiples are a little below the {x_(cl['ev_ebitda'], 2)} and {x_(cl['ev_ebit'], 2)} computed here from the comparison page; the cause was not traced, and the comparison page is used throughout so that all eleven companies are on one definition.\n")
print(f"Ledger basis (`model-output.md` section 7, 2025 figures, debt with leases): {MO_EV_REV:.2f} times revenue, {MO_EV_EBITDA:.2f} times EBITDA, {MO_PE:.2f} times earnings, {MO_PB:,.0f} times book value. Price over 2025 earnings with the after-tax write-down added back: {E / (2132 + 794):.1f}. Book value per share: 54 over 794.9 is ${54 / 794.9:.2f}.\n")

print("Price implied for Colgate by the peer medians. Equity = multiple × Colgate's figure − net debt 6,104 − minority interest 352, over 794.9 million shares; earnings multiples apply to earnings per share (LTM 2.56, NTM 3.99).\n")
print("| Multiple | Colgate's figure | Median, all ten | Implied price | Against $98.71 | Median, six household | Implied price | Against $98.71 |\n|---|---|---|---|---|---|---|---|")
def implied(k, grp):
    md = med(grp, k)
    if k in ("pe", "fpe"): return md, md * (cl["eps"] if k == "pe" else cl["neps"])
    base = {"ev_rev": cl["rev"], "ev_ebitda": cl["ebitda"], "ev_ebit": cl["ebit"], "ev_nebitda": cl["nebitda"]}[k]
    return md, (md * base - cl["nd"] - cl["pref"] - cl["mi"]) / cl["sh"]
imp = {}
for k, lab, fig in (("ev_rev", "EV ÷ revenue", mny(cl["rev"])), ("ev_ebitda", "EV ÷ EBITDA", mny(cl["ebitda"])), ("ev_ebit", "EV ÷ EBIT", mny(cl["ebit"])), ("pe", "Price ÷ LTM earnings", "2.56 a share"),
                    ("fpe", "Price ÷ NTM earnings, Kimberly-Clark left out", "3.99 a share"), ("ev_nebitda", "EV ÷ NTM EBITDA, Kimberly-Clark left out", mny(cl["nebitda"]))):
    ga = nok if k in ("fpe", "ev_nebitda") else peers
    gc = [d for d in core if d["s"] != "Kimberly-Clark"] if k in ("fpe", "ev_nebitda") else core
    ma, pa = implied(k, ga); mc_, pc = implied(k, gc); imp[k] = (pa, pc)
    print(f"| {lab} | {fig} | {ma:.2f} | ${pa:.2f} | {pct(pa / price - 1, 0)} | {mc_:.2f} | ${pc:.2f} | {pct(pc / price - 1, 0)} |")
print(f"\nColgate's premium over the six-company median: {pct(cl['ev_ebitda'] / med(core, 'ev_ebitda') - 1, 0)} on EV ÷ EBITDA, {pct(cl['ev_ebit'] / med(core, 'ev_ebit') - 1, 0)} on EV ÷ EBIT, {pct(cl['ev_rev'] / med(core, 'ev_rev') - 1, 0)} on EV ÷ revenue; over the ten-company median, {pct(cl['ev_ebitda'] / med(peers, 'ev_ebitda') - 1, 0)}, {pct(cl['ev_ebit'] / med(peers, 'ev_ebit') - 1, 0)} and {pct(cl['ev_rev'] / med(peers, 'ev_rev') - 1, 0)}.\n")

def ols(xs, ys):
    n = len(xs); mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs); sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    b1 = sxy / sxx; a = my - b1 * mx
    sse = sum((y - a - b1 * x) ** 2 for x, y in zip(xs, ys)); sst = sum((y - my) ** 2 for y in ys)
    se_b = (sse / (n - 2) / sxx) ** 0.5; s_e = (sse / (n - 2)) ** 0.5
    return a, b1, 1 - sse / sst, se_b, s_e, n
print("Does Colgate's margin explain its multiple? Regression of EV ÷ revenue on operating margin across the peers (Colgate left out), then the multiple predicted at Colgate's margin of " + pct(cl["margin"], 2) + ".\n")
print("| Sample | Companies | Intercept | Slope | Standard error of slope | R-squared | Predicted EV ÷ revenue for Colgate | Actual | Actual over predicted | Implied price | Standard error of the prediction, in price |\n|---|---|---|---|---|---|---|---|---|---|---|")
reg = {}
for lab, grp in (("All ten", peers), ("Six household and personal care", core), ("Nine, Procter & Gamble left out", [d for d in peers if d["s"] != "Procter & Gamble"])):
    a, b1, r2, se_b, s_e, n = ols([d["margin"] for d in grp], [d["ev_rev"] for d in grp])
    pr = a + b1 * cl["margin"]; ip = (pr * cl["rev"] - cl["nd"] - cl["mi"]) / cl["sh"]; reg[lab] = (pr, ip)
    print(f"| {lab} | {n} | {a:.2f} | {b1:.2f} | {se_b:.2f} | {r2:.2f} | {pr:.2f} | {cl['ev_rev']:.2f} | {pct(cl['ev_rev'] / pr - 1, 0)} | ${ip:.2f} | ±${s_e * cl['rev'] / cl['sh']:.0f} |")
a, b1, r2, se_b, s_e, n = ols([d["growth"] for d in nok], [d["ev_ebitda"] for d in nok])
print(f"\nA second regression, EV ÷ EBITDA on NTM revenue growth across nine companies (Kimberly-Clark left out): slope {b1:.1f}, standard error {se_b:.1f}, R-squared {r2:.2f}. Growth over one year explains little of the spread, so no price is drawn from it. Colgate's NTM growth is {pct(cl['growth'], 2)} against a nine-company median of {pct(med(nok, 'growth'), 1)}.\n")
print("With six to ten companies these regressions are rough guides, not estimates: one company (Procter & Gamble, the largest and highest-margin) moves the line.\n")
print("Sector averages, Professor Damodaran, US Household Products (93 firms), January 2024, two years before the analysis date (`03-corporate-finance/03-2-course-content/04-dividends-and-valuation/lesson-35/spreadsheet-vebitda24.md`, `spreadsheet-pedata24.md`, `spreadsheet-pbvdata24.md`): EV ÷ EBITDA 15.95 and EV ÷ EBIT 20.01 (firms with positive EBITDA); trailing price ÷ earnings 34.47; forward 31.41; aggregate market value over net income 25.16; price to book 7.33. Context only: these are averages across 93 companies of every size.\n")
lo = min(imp["ev_ebitda"] + imp["ev_ebit"] + imp["fpe"]); hi = max(imp["ev_ebitda"] + imp["ev_ebit"] + imp["fpe"])
print(f"Range of implied prices from EV ÷ EBITDA, EV ÷ EBIT and price ÷ NTM earnings, both peer groups: ${lo:.2f} to ${hi:.2f}. Midpoint ${(lo + hi) / 2:.2f}. Intrinsic values for comparison: ${v_base:.2f} base case, ${v_def:.2f} all defaults, ${v_g482:.2f} with growth at 4.82%. Analysts' mean target price 101.70 (range 88 to 112).")

# ------------------------------------------------------------ 8. small arithmetic
print("\n## 8. Arithmetic quoted in the lessons and the walkthrough\n")
bv = v_base
two = sorted([v_base, v_g482, v_roicw_g482, v_roicw])   # stable return 20% or equal to the cost of capital; growth 3% or 4.82%
print("| Item | Value |\n|---|---|")
print(f"| Price less base-case value | ${price - bv:.2f} |")
print(f"| Base-case value as a share of the price | {pct(bv / price, 1)} |")
print(f"| Growth-at-4.82% case less base case | ${v_g482 - bv:.2f} |")
print(f"| Base case less all-defaults case | ${bv - v_def:.2f} |")
print(f"| Widest pair in the two-by-two of stable return and growth: {two[-1]:.2f} less {two[0]:.2f} | ${two[-1] - two[0]:.2f} |")
print(f"| Value across the beta range: {v_lo:.2f} less {v_hi:.2f} | ${v_lo - v_hi:.2f}, {pct((v_lo - v_hi) / bv, 1)} of the base case |")
print(f"| FCFE over market value of equity (2,712 over {mny(E)}) | {pct(fe25 / E)} |")
print(f"| Cash of 1,612 over value of operating assets | {pct(1612 / b['ops'], 1)} |")
print(f"| Options and units (12.619 + 2.988 million) over 794.9 million shares | {pct((12.619 + 2.988) / shares, 2)} |")
print(f"| Cross holdings of 82 per share | ${82 / 797.9:.2f} |")
print(f"| Market enterprise value in capstru.xlsx (84,407) over base-case value of operating assets | {84407 / b['ops']:.2f} |")
print(f"| Operating margin before write-downs, 2016 (3,955 over 15,195) | {pct(oi_[2016] / rev[2016], 1)} |")
print(f"| Trailing operating margin (4,080 over 21,285) | {pct(4080 / 21285)} |")
print(f"| Price over the pricing of $89.23 | {pct(price / 89.23 - 1, 1)} above |")
print(f"| Base case with debt at fair value, pension after tax and minority interests at the estimate | ${ginzu(debt=D + 1283 * .75, mi=mi_est)['v']:.2f} |")
print(f"| Return on invested capital over cost of capital ({pct(MO_ROIC)} over {pct(MO_WACC)}) | {MO_ROIC / MO_WACC:.1f} times |")
print(f"| Procter & Gamble's market value over Colgate's | {peers[1]['mc'] / cl['mc']:.1f} times |")
print(f"| Net debt plus minority interest subtracted in the pricing (6,104 + 352) | {mny(cl['nd'] + cl['mi'])} |")
