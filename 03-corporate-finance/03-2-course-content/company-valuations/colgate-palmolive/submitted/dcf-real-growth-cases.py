# Revised growth for the submitted DCF after the professor's 2026-12-04 comment that 2.5-3% growth is below inflation.
# ginzu() replicates the submitted fcffsimpleginzu workbook ($64.61); copied from dcf-stack-cases.py.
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
# Segment-built growth, 2025 sales weights
tot=4613+4776+4045+2962+2814+1172  # 2025 segment sales: Hill's, Latin America, North America, Europe, Asia Pacific, Africa/Eurasia
def blend(h,l,r): return (4613*h+4776*l+(tot-4613-4776)*r)/tot
print("weights Hill's %.1f%% LatAm %.1f%% rest %.1f%%"%(4613/tot*100,4776/tot*100,(tot-9389)/tot*100))
for lbl,(h,l,r) in {"cons: Hill's 6, LatAm 4, rest 2.5":(.06,.04,.025),
                    "mid: Hill's 7, LatAm 4.5, rest 3":(.07,.045,.03),
                    "high: Hill's 8, LatAm 5, rest 3":(.08,.05,.03)}.items():
    print(f"{lbl:40s} blended {blend(h,l,r):.2%}")
b,_=ginzu()
cases={
 "Base (as submitted)":{},
 "Yrs 2-5 3.75% (segment-built), g 3%":dict(g25=.0375),
 "Yrs 2-5 3.75%, g 3.5%":dict(g25=.0375,gst=.035),
 "Yrs 2-5 3.75%, g 4.0%":dict(g25=.0375,gst=.04),
 "Yrs 1 3%, yrs 2-5 4.25%, g 4.0%":dict(g1=.03,g25=.0425,gst=.04),
 "Yrs 2-5 3.75%, g 4.0%, ROIC 25%":dict(g25=.0375,gst=.04,roic=.25),
 "Yrs 2-5 3.75%, g 4.0%, ROIC = WACC (no excess returns)":dict(g25=.0375,gst=.04,roic=.0821),
}
for k,kw in cases.items():
    v,t=ginzu(**kw); print(f"{k:58s} {v:7.2f}  {v/P-1:+.0%} vs price  TV {t:.0%}")

# Real growth against expected inflation (../sources/market-data/inflation-expectations-2026-11-19.md)
for lbl,g in (("yr 1",.0225),("yrs 2-5 submitted",.031),("yrs 2-5 revised",.0375),("forever submitted",.03),("forever revised",.04)):
    print(f"real growth {lbl:18s} {g:.2%}: {g-.0216:+.2%} vs 2.16% breakeven, {g-.0249:+.2%} vs 2.49% SPF CPI")
# Buyback of $9.7B of new debt at the price, against each value (report section 5)
sh=9700/P
for lbl,v in (("submitted",64.61),("revised",ginzu(g25=.0375,gst=.04)[0])):
    print(f"buyback overpayment at {lbl} value {v:.2f}: {sh*(P-v):,.0f} ($M, {sh:.1f}M shares)")
