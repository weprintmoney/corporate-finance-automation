# Swing table and stacked cases for the Colgate DCF; replicates fcffsimpleginzu (copied from valuation-cross-checks.py ginzu()).
def ginzu(rev0=21285., g1=.0225, g25=.031, m1=.205, mt=.213, conv=5, s2c=2.2, teff=.235, tm=.25, w0=.0816, wst=.0821, gst=.03, roic=.20,
          debt=8282., mi=352., cash=1612., nonop=82., opt=439., sh=797.9):
    g = [None, g1] + [g25]*4 + [g25-(g25-gst)/5*k for k in range(1,6)] + [gst]
    r = [rev0]
    for y in range(1,12): r.append(r[-1]*(1+g[y]))
    mg = [None, m1] + [mt if y > conv else mt-((mt-m1)/conv)*(conv-y) for y in range(2,11)]; mg.append(mg[10])
    tx = [None] + [teff]*5 + [teff+(tm-teff)/5*k for k in range(1,6)] + [tm]
    w = [None] + [w0]*5 + [w0-(w0-wst)/5*k for k in range(1,6)]
    df=1.; pv=0.
    for y in range(1,11):
        f = r[y]*mg[y]*(1-tx[y]) - (r[y+1]-r[y])/s2c; df /= 1+w[y]; pv += f*df
    rs = roic if roic else wst
    tcf = r[11]*mg[11]*(1-tm)*(1-gst/rs); tv = tcf/(wst-gst)
    ops = pv+tv*df; return (ops-debt-mi+cash+nonop-opt)/sh, tv*df/ops
P=98.71
b,tvsh = ginzu(); print(f"base {b:.2f} (workbook 64.61); TV share {tvsh:.0%}")
def wacc_for(beta, erp=.051, rf=.0482, kd=.0430, dr=.0878):
    lev = beta/ (1+(1-.25)*.0962)*(1+(1-.25)*dr/(1-dr))  # input beta is already levered at 9.6% D/E
    return (1-dr)*(rf+beta*erp) + dr*kd
print("check wacc(0.73)", round(wacc_for(.73),4))
cases = {
 "Beta: peer median 0.41 (yrs 1-5 only)": dict(w0=wacc_for(.41)),
 "Beta: regression + 2 SE, 0.63": dict(w0=wacc_for(.63)),
 "ERP: US-only 3.61% (no EM country risk) yrs 1-5": dict(w0=wacc_for(.73, erp=.0361)),
 "Damodaran household-products industry cost of capital 7.03% (yrs 1-5)": dict(w0=.0703),
 "Stable cost of capital = current 8.16% (not 8.21%)": dict(wst=.0816),
 "Stable cost of capital 7.03% (industry avg)": dict(wst=.0703),
 "Growth forever 3.5%": dict(gst=.035),
 "Growth forever 4.0%": dict(gst=.04),
 "Growth forever = riskfree 4.82% (sheet default)": dict(gst=.0482),
 "Stable ROIC 34.56% (today's, no fade)": dict(roic=.3456),
 "Margins = consensus as published (21.2% -> 22.0%)": dict(m1=.212, mt=.22),
 "Margin to 24% (2017 level)": dict(mt=.24),
 "Tax stays 23.5% forever": dict(tm=.235),
 "Growth yrs 2-5 +1pt (4.1%)": dict(g25=.041),
}
rows=[]
for k,kw in cases.items():
    v,_=ginzu(**kw); rows.append((v-b,k,v))
for d,k,v in sorted(rows, reverse=True): print(f"{k:72s} {v:7.2f}  {d:+6.2f}  gap closed {d/(P-b):5.0%}")
# Stacked: each change individually defensible
stacks = {
 "A. Analyst-consensus stack: consensus margins, stable WACC 8.16%, tax 23.5% forever, g 3.5%": dict(m1=.212, mt=.22, wst=.0816, tm=.235, gst=.035),
 "B. A + US-weighted-industry WACC 7.03% all years": dict(m1=.212, mt=.22, wst=.0703, w0=.0703, tm=.235, gst=.035),
 "C. B + g 4% ": dict(m1=.212, mt=.22, wst=.0703, w0=.0703, tm=.235, gst=.04),
 "D. Keep our WACC; consensus margins, tax 23.5%, g 4%, ROIC 25%": dict(m1=.212, mt=.22, tm=.235, gst=.04, roic=.25),
}
for k,kw in stacks.items():
    v,_=ginzu(**kw); print(f"{k:90s} {v:7.2f}  {v/P-1:+.0%} vs price")
# reverse: single cost of capital (all years) that hits the price
lo,hi=.05,.09
for _ in range(60):
    m=(lo+hi)/2; v,_=ginzu(w0=m,wst=m)
    lo,hi = (m,hi) if v>P else (lo,m)
print(f"implied flat cost of capital: {m:.2%}")
for g in (.03,.035,.04):
    lo,hi=.05,.09
    for _ in range(60):
        m=(lo+hi)/2; v,_=ginzu(w0=m,wst=m,gst=g,m1=.212,mt=.22)
        lo,hi=(m,hi) if v>P else (lo,m)
    print(f"implied flat WACC at g={g:.1%} with consensus margins: {m:.2%}")
