"""Draws the agent graph (docs/figures/agent_graph.png). Mirrors Pipeline._build in src/agents/graph.py."""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

OUT = sys.argv[1] if len(sys.argv) > 1 else "docs/figures/agent_graph.png"
C = {"llm": "#0E7C6B", "stat": "#E8A33D", "human": "#1F3864", "rule": "#6B7A90", "io": "#F4F1EA"}
INK = "#16213A"
LOOP = "#B3541E"
GREY = "#7A7A7A"

fig, ax = plt.subplots(figsize=(14, 6.4), dpi=200)
ax.set_xlim(0, 17.6)
ax.set_ylim(0, 8.2)
ax.axis("off")

W, H = 2.3, 1.4
Y1, Y2, YB = 4.7, 2.3, 1.05          # main row, lower row, bottom routing lane
X = {"twin": 1.4, "mon": 4.0, "dia": 6.6, "cand": 9.3, "sim": 11.9, "gate": 15.5}
XL = {"fin": 6.6, "val": 10.6, "app": 15.5}


def box(x, y, title, sub, kind, w=W, h=H, txt="white", ts=13.5):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.18",
                                fc=C[kind], ec=INK, lw=1.4, zorder=3))
    ax.text(x, y + 0.22, title, ha="center", va="center", fontsize=ts, fontweight="bold", color=txt, zorder=4)
    ax.text(x, y - 0.28, sub, ha="center", va="center", fontsize=10.5, color=txt, zorder=4, linespacing=1.3)


def path(points, color=INK, ls="-", lw=1.9, label=None, lp=None, arrow=True):
    """Orthogonal polyline; the last segment carries the arrow head."""
    for a, b in zip(points[:-2], points[1:-1]):
        ax.plot([a[0], b[0]], [a[1], b[1]], color=color, ls=ls, lw=lw, zorder=2, solid_capstyle="butt")
    a, b = points[-2], points[-1]
    if arrow:
        ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=17, lw=lw, color=color, ls=ls,
                                     zorder=2, shrinkA=0, shrinkB=0))
    else:
        ax.plot([a[0], b[0]], [a[1], b[1]], color=color, ls=ls, lw=lw, zorder=2)
    if label:
        ax.text(*lp, label, ha="center", va="center", fontsize=11, color=color, style="italic", zorder=5,
                bbox=dict(fc="white", ec="none", pad=2))


# frame: the `candidates` graph node runs proposal and simulation together
fx0, fx1, fy0, fy1 = X["cand"] - 1.3, X["sim"] + 1.3, Y1 - 1.1, Y1 + 1.25
ax.add_patch(FancyBboxPatch((fx0, fy0), fx1 - fx0, fy1 - fy0, boxstyle="round,pad=0.02,rounding_size=0.25",
                            fc="#FBF8F0", ec="#B79B5E", lw=1.6, ls="--", zorder=1))
ax.text((fx0 + fx1) / 2, fy1 - 0.2, "graph node: candidates", ha="center", fontsize=11, color="#7A6330",
        style="italic", zorder=2)

box(X["twin"], Y1, "Digital twin", "SimPy 5-station\nline, KPIs", "io", txt=INK)
box(X["mon"], Y1, "Monitor", "LLM: reads a\nshift, flags", "llm")
box(X["dia"], Y1, "Diagnosis", "LLM: bottleneck\n+ fault type", "llm")
box(X["cand"], Y1 - 0.1, "Candidates", "LLM: up to 5\ntyped fixes", "llm", w=2.1, h=1.3)
box(X["sim"], Y1 - 0.1, "Simulation", "8 paired reps\n>=2%, p<.05", "stat", w=2.1, h=1.3, txt=INK)
box(X["gate"], Y1, "Human gate", "approve or\nreject best fix", "human", ts=12)
box(XL["app"], Y2, "Apply", "re-validate,\nthen apply", "rule")
box(XL["fin"], Y2, "Finalize", "outcome, trace,\nlog, report", "rule")
box(XL["val"], Y2, "Action validator", "3 typed actions, hard limits", "io", w=3.3, h=1.1, txt=INK)

# forward flow
yc = Y1 - 0.1
path([(X["twin"] + W / 2, Y1), (X["mon"] - W / 2, Y1)])
path([(X["mon"] + W / 2, Y1), (X["dia"] - W / 2, Y1)])
path([(X["dia"] + W / 2, yc), (X["cand"] - 1.05, yc)])
path([(X["cand"] + 1.05, yc), (X["sim"] - 1.05, yc)])
path([(X["sim"] + 1.05, yc), (X["gate"] - W / 2, Y1)], label="best fix", lp=(13.78, yc + 0.4))
path([(X["gate"], Y1 - H / 2), (X["gate"], Y2 + H / 2)], color=C["llm"], label="approve", lp=(X["gate"], 3.5))
path([(X["dia"], Y1 - H / 2), (X["dia"], Y2 + H / 2)], color=C["rule"], label="fault = none:\nno action", lp=(X["dia"], 3.5))
# Apply -> Finalize, routed below the validator lane
path([(XL["app"], Y2 - H / 2), (XL["app"], YB), (XL["fin"], YB), (XL["fin"], Y2 - H / 2)], label="applied", lp=(11.0, YB))

# loops back to Diagnosis (dashed, orthogonal)
path([((fx0 + fx1) / 2, fy1), ((fx0 + fx1) / 2, 6.55), (X["dia"] + 0.45, 6.55), (X["dia"] + 0.45, Y1 + H / 2)],
     color=LOOP, ls="--", label="no verified fix: re-diagnose", lp=(8.6, 6.55))
path([(X["gate"], Y1 + H / 2), (X["gate"], 7.35), (X["dia"] - 0.45, 7.35), (X["dia"] - 0.45, Y1 + H / 2)],
     color=LOOP, ls="--", label="rejected: feedback, re-diagnose (max 3 rounds)", lp=(11.2, 7.35))

# validator ties (dotted)
path([(X["cand"], fy0), (X["cand"], 3.55), (XL["val"] - 0.9, 3.55), (XL["val"] - 0.9, Y2 + 0.55)],
     color=GREY, ls=":", lw=1.5, arrow=True)
ax.text(10.55, 3.2, "every proposal is validated\nbefore it is simulated", fontsize=10.5, color="#555", ha="left",
        va="center", style="italic")
path([(XL["app"] - W / 2, Y2), (XL["val"] + 1.65, Y2)], color=GREY, ls=":", lw=1.5)

# title and legend
ax.text(8.8, 7.95, "Verify-before-act agent graph", ha="center", va="center", fontsize=18, fontweight="bold", color=INK)
legend = [("llm", "LLM role"), ("stat", "Statistical test"), ("human", "Human gate"),
          ("rule", "Deterministic step"), ("io", "Twin / validator")]
for xx, (k, t) in zip([0.8, 3.0, 6.0, 8.6, 12.0], legend):
    ax.add_patch(FancyBboxPatch((xx, 0.18), 0.32, 0.26, boxstyle="round,pad=0.01,rounding_size=0.05",
                                fc=C[k], ec=INK, lw=1))
    ax.text(xx + 0.45, 0.31, t, va="center", fontsize=11, color=INK)

fig.savefig(OUT, bbox_inches="tight", facecolor="white")
print("wrote", OUT)
