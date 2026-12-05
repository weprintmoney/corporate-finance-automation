"""Director and stockholder-proposal support at Colgate annual meetings, 2018-2026, from the 8-K Item 5.07 filings
saved in sources/filings/annual-meeting-votes/ (text of each 8-K from EDGAR).
Support = votes for / (for + against). Run from the company folder:
python3 governance-votes-check.py > governance-votes-check-output.md"""
import re, glob, os
print("| Meeting (8-K date) | Directors | Lowest director support | Say on pay | Stockholder proposals: support |")
print("|---|---|---|---|---|")
for f in sorted(glob.glob("sources/filings/annual-meeting-votes/*.txt")):
    t = re.sub(r"[ \t ]+", " ", open(f).read())
    L = [l.strip() for l in t.split("\n") if l.strip()]
    L = L[next(k for k, l in enumerate(L) if "Item 5.07" in l):]
    blocks, k = [], 0
    while k < len(L) - 2:
        nums, j = [], k + 1
        while j < len(L) and re.fullmatch(r"[\d,]+", L[j]):
            nums.append(int(L[j].replace(",", ""))); j += 1
        if len(nums) >= 2 and not re.fullmatch(r"[\d,]+", L[k]):
            blocks.append((L[k], nums)); k = j
        else:
            k += 1
    titles = [l for l in L if re.search(r"(stockholder proposal|advisory vote on the Company.s executive compensation|selection of Pricewaterhouse|Incentive Compensation Plan was approved|frequency of future)", l, re.I)]
    directors = [(n, v) for n, v in blocks if n != "Broker Non-Votes"]
    others = [v for n, v in blocks if n == "Broker Non-Votes"]
    sup = lambda v: v[0] / (v[0] + v[1])
    low = min(directors, key=lambda d: sup(d[1]))
    pay, props = "", []
    for title, v in zip(titles, others):
        if re.search("executive compensation was approved", title): pay = f"{sup(v):.1%}"
        m = re.search(r"stockholder proposal (?:regarding|on|entitled) (.*?) was (not )?approved", title, re.I)
        if m: props.append(f"{m.group(1).strip(' “”')}: {sup(v):.1%}{'' if m.group(2) else ' (passed)'}")
    print(f"| {os.path.basename(f)[-14:-4]} | {len(directors)} | {low[0]} {sup(low[1]):.1%} | {pay} | {'; '.join(props) or 'none'} |")
