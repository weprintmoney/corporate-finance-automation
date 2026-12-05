"""Draw the two report exhibits, in the style of the SolarWinds report.

Run from the company folder:  python3 report-exhibits/make-exhibits.py
Reads model-output.md (section 1 cost of capital, section 3 schedule, section 8 return on capital by year).
"""
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BG, INK, MUTED, GRID, BLUE, ORANGE = "#FCFCFB", "#111111", "#555555", "#E6E6E6", "#2878D6", "#EE6A35"
plt.rcParams.update({"font.family": "Helvetica", "font.size": 12, "axes.edgecolor": "#888888", "axes.labelcolor": MUTED,
                     "xtick.color": MUTED, "ytick.color": MUTED})

mo = open("model-output.md").read()
wacc = float(re.search(r"\*\*Cost of capital \(WACC\)\*\* \| \*\*([\d.]+)%", mo).group(1))
roic = [(int(y), float(r)) for y, r in re.findall(r"^\| (20\d\d) \| \$[\d,.]+M \| \$[\d,.]+M \| \$[\d,.]+M \| ([\d.]+)% \|", mo, re.M)]
sched = {}
for line in mo.splitlines():
    m = re.match(r"\| (\d+)%[^|]*\| [\d.]+ \| [\d.]+% \| [^|]+ \| [A-Z+\-]+ \| [\d.]+% \| ([\d.]+)% \|$", line)
    if m: sched.setdefault(int(m.group(1)), float(m.group(2)))
debt_ratio = float(re.search(r"Debt ratio \(D/V\) \| ([\d.]+)%", mo).group(1))


def frame(title, subtitle, source):
    fig, ax = plt.subplots(figsize=(7, 3.6), dpi=200)
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
    fig.text(0.01, 0.955, title, fontsize=14.5, color=INK, ha="left", va="top")
    fig.text(0.01, 0.885, subtitle, fontsize=10.5, color=MUTED, ha="left", va="top")
    fig.text(0.01, 0.02, source, fontsize=8, color="#888888", ha="left", va="bottom")
    for side in ("top", "right"): ax.spines[side].set_visible(False)
    ax.grid(color=GRID, linewidth=0.9); ax.set_axisbelow(True); ax.tick_params(length=0)
    return fig, ax


def save(fig, name):
    fig.tight_layout(rect=(0, 0.06, 1, 0.80))
    fig.savefig(f"report-exhibits/{name}.png", facecolor=BG); plt.close(fig)


# Exhibit 1: return on invested capital by year against the cost of capital
fig, ax = frame("Return on capital is about four times the cost of capital",
                "After-tax operating income (excluding impairments) ÷ invested capital, against today's cost of capital",
                "Source: Calculated from Colgate-Palmolive 10-K filings, FY2023–FY2025; cost of capital as of 2026-11-20")
years = [str(y) for y, _ in roic]; vals = [r for _, r in roic]
bars = ax.bar(years, vals, width=0.5, color=BLUE)
for b in bars:
    ax.annotate(f"{b.get_height():.2f}%", (b.get_x() + b.get_width() / 2, b.get_height()), xytext=(0, 3),
                textcoords="offset points", ha="center", fontsize=11, color=INK)
ax.axhline(wacc, color="#444444", linewidth=1.5, linestyle=(0, (5, 3)))
ax.annotate(f"Cost of capital\n{wacc:.2f}%", (0.5, wacc), xytext=(0, 5), textcoords="offset points",
            ha="center", va="bottom", fontsize=10, color="#444444")
ax.set_ylim(0, 45); ax.set_ylabel("Return on invested capital (%)")
ax.grid(axis="x", visible=False)
save(fig, "exhibit-1-return-on-capital")

# Exhibit 2: cost of capital by debt ratio
fig, ax = frame("Cost of capital is lowest at 30% debt; Colgate carries 9%",
                "Cost of capital at each debt ratio, rating and interest rate recalculated at each step (EBIT-based coverage)",
                "Source: Calculated from Colgate-Palmolive FY2025 10-K, Q3 2026 10-Q and Damodaran's ratings and default spreads (January 2026)")
pts = sorted((d, w) for d, w in sched.items() if d <= 40)
ax.plot([d for d, _ in pts], [w for _, w in pts], color=BLUE, linewidth=2.4, marker="o", markersize=6, zorder=2)
cur = min(pts, key=lambda p: abs(p[0] - debt_ratio)); opt = min(pts, key=lambda p: p[1]); rec = next(p for p in pts if p[0] == 20)
ax.scatter([cur[0]], [cur[1]], s=90, color=ORANGE, zorder=3)
ax.scatter([opt[0]], [opt[1]], s=90, color=BLUE, zorder=3)
ax.annotate(f"Actual: {debt_ratio:.0f}% debt, {cur[1]:.2f}%", cur, xytext=(0, -20), textcoords="offset points", ha="center", fontsize=10.5, color=INK)
ax.annotate(f"Recommended: 20% debt, {rec[1]:.2f}%", rec, xytext=(0, 10), textcoords="offset points", ha="center", fontsize=10.5, color=INK)
ax.annotate(f"Optimum: {opt[0]}% debt, {opt[1]:.2f}%", opt, xytext=(0, -18), textcoords="offset points", ha="center", fontsize=10.5, color=INK)
if 50 in sched:
    top = pts[-1]
    ax.annotate(f"rises to {sched[50]:.2f}% at 50% debt", top, xytext=(-10, -2), textcoords="offset points", ha="right", fontsize=9.5, color=MUTED)
ax.set_xlabel("Debt as a share of firm value (%)"); ax.set_ylabel("Cost of capital (%)")
ax.set_xlim(-1.5, 41.5); ax.set_ylim(7.4, 10.8)
save(fig, "exhibit-2-cost-of-capital")
print("exhibits:", roic, wacc, pts)
