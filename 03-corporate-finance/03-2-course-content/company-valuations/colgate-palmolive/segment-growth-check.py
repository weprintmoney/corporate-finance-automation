"""Segment sales growth 2020-2025 and share of growth, from Capital IQ segments.tsv.
Run from the company folder: python3 segment-growth-check.py > segment-growth-check-output.md"""
import csv
rows = list(csv.reader(open("sources/capital-iq/segments.tsv"), delimiter="\t"))
start = next(i for i, r in enumerate(rows) if r and r[0] == "Revenues")
op = next(i for i, r in enumerate(rows) if r and r[0] == "Operating Profit Before Tax")
num = lambda s: float(s.replace(",", "").replace("(", "-").replace(")", ""))
rev = {r[0]: [num(x) for x in r[1:7]] for r in rows[start + 1:op] if r and r[0]}
prof = {r[0]: [num(x) for x in r[1:7]] for r in rows[op + 1:op + 9] if r and r[0]}
tot = rev.pop("Total Revenues"); growth = tot[-1] - tot[0]
seg_profit_2025 = sum(v[-1] for k, v in prof.items() if k not in ("Corporate", "Total Operating Profit Before Tax"))
print("| Segment | Sales 2020 $M | Sales 2025 $M | Growth a year | Share of 2020-25 sales growth | Share of 2025 sales | Share of 2025 segment profit |")
print("|---|---|---|---|---|---|---|")
for k, v in sorted(rev.items(), key=lambda kv: -kv[1][-1]):
    cagr = (v[-1] / v[0]) ** (1 / 5) - 1
    print(f"| {k} | {v[0]:,.0f} | {v[-1]:,.0f} | {cagr:.1%} | {(v[-1]-v[0])/growth:.0%} | {v[-1]/tot[-1]:.1%} | {prof[k][-1]/seg_profit_2025:.1%} |")
print(f"| Total | {tot[0]:,.0f} | {tot[-1]:,.0f} | {(tot[-1]/tot[0])**0.2-1:.1%} | 100% | 100% | 100% |")
