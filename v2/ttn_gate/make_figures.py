"""Figures for FINDINGS.md (static PNG). Palette: dataviz reference slots 1 (blue) and 2 (orange)."""
import json, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, ORANGE = "#257de0", "#f47230"
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK,
                     "axes.edgecolor": AXIS, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2})

# ---------- Figure 1: all balanced cuts, K=16 ----------
d = json.load(open("results_E2_balanced_cuts_K16_per_cut.json"))
panels = [("lognormal|0.3", "Lognormal multipliers, λ² = 0.30"), ("binomial|0.2", "Binomial multipliers, p = 0.20")]
fig, axes = plt.subplots(2, 1, figsize=(9, 6.6), sharex=True)
bins = np.arange(0, 1.0001, 0.01)
for ax, (key, name) in zip(axes, panels):
    a = np.array(d[key]); vals = a[:, 2]; nat = a[a[:, 1] == 1][:, 2].mean()
    h, _ = np.histogram(vals, bins=bins)
    share = 100 * h / h.sum()
    ax.bar(bins[:-1] + 0.005, share, width=0.0078, color=BLUE, linewidth=0, zorder=3)
    ax.axvline(nat, color=INK2, lw=1.5, ls=(0, (6, 4)), zorder=4)
    ax.annotate(f"natural scale order,\nthe cut V1 measured: {nat:.2f}", xy=(nat, share.max() * 0.80),
                xytext=(nat - 0.03, share.max() * 0.80), ha="right", va="center", color=INK, fontsize=9.5)
    ax.annotate(f"all {len(vals)//3:,} balanced cuts\nland between {vals.min():.2f} and {vals.max():.2f}",
                xy=(vals.max() + 0.015, share.max() * 0.45), ha="left", va="center", color=INK, fontsize=9.5)
    ax.set_title(name, loc="left", fontsize=10.5, color=INK, pad=6)
    ax.set_ylabel("share of cuts (%)")
    ax.set_xlim(0, 1.2); ax.set_ylim(0, share.max() * 1.12)
    ax.yaxis.grid(True, color=GRID, lw=1); ax.set_axisbelow(True)
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    ax.tick_params(length=0)
axes[1].set_xticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
axes[1].set_xlabel("bond dimension needed at 1% accuracy, as a fraction of the maximum possible (256)")
axes[0].annotate("an efficient representation\nwould sit near zero", xy=(0.02, axes[0].get_ylim()[1] * 0.5),
                 ha="left", va="center", color=INK2, fontsize=9.5)
fig.suptitle("No way of splitting the 16 scale qubits compresses the cascade", x=0.065, ha="left",
             fontsize=13, fontweight="bold", color=INK, y=0.985)
fig.text(0.065, 0.905, "Every balanced split (8 qubits | 8 qubits) of a depth-16 cascade, 3 realizations each.\n"
         "Any chain ordering or tree network has to use splits like these.", fontsize=9.5, color=INK2, ha="left", linespacing=1.4)
fig.subplots_adjust(top=0.82, hspace=0.30, left=0.075, right=0.98, bottom=0.09)
fig.savefig("fig1_all_balanced_cuts_K16.png", dpi=200, facecolor="white")

# ---------- Figure 2: which edges of a balanced tree are MPS cuts (K=8 for legibility) ----------
fig, ax = plt.subplots(figsize=(9, 4.6))
leaf = {i: (i, 0) for i in range(1, 9)}
l1 = {j: (2 * j + 1.5, 1.15) for j in range(4)}          # nodes over (1,2),(3,4),(5,6),(7,8)
l2 = {j: (4 * j + 2.5, 2.3) for j in range(2)}            # nodes over (1..4),(5..8)
root = (4.5, 3.2)
def edge(p, q, covered):
    ax.plot([p[0], q[0]], [p[1], q[1]], color=BLUE if covered else ORANGE, lw=2.6, solid_capstyle="round", zorder=2)
for i in range(1, 9):   edge(leaf[i], l1[(i - 1) // 2], covered=i in (1, 8))
for j in range(4):      edge(l1[j], l2[j // 2], covered=j in (0, 3))
for j in range(2):      edge(l2[j], root, covered=True)
for p in list(l1.values()) + list(l2.values()) + [root]:
    ax.scatter(*p, s=70, color="white", edgecolor=INK2, linewidth=1.2, zorder=3)
for i in range(1, 9):
    ax.scatter(*leaf[i], s=90, color=INK, zorder=3, edgecolor="white", linewidth=2)
    ax.text(i, -0.28, f"q{i}", ha="center", va="top", fontsize=10, color=INK)
ax.text(1, -0.62, "coarsest scale", ha="center", va="top", fontsize=9, color=INK2)
ax.text(8, -0.62, "finest scale", ha="center", va="top", fontsize=9, color=INK2)
ax.annotate("top edge = the centre cut\n(q1–q4 | q5–q8), V1's headline measurement", xy=(5.3, 2.86), xytext=(6.15, 3.15),
            fontsize=9.5, color=INK, va="center", arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8))
ax.text(4.5, 1.78, "interior blocks, e.g.\n(q3,q4 | all the rest):\nnot among V1's cuts", ha="center", va="center", fontsize=9.5, color=INK)
ax.plot([9.0, 9.5], [1.9, 1.9], color=BLUE, lw=2.6); ax.text(9.62, 1.9, "edge is one of V1's cuts\n(a block touching an end)", va="center", fontsize=9.5)
ax.plot([9.0, 9.5], [1.1, 1.1], color=ORANGE, lw=2.6); ax.text(9.62, 1.1, "edge is NOT one of V1's cuts\n(an interior block)", va="center", fontsize=9.5)
ax.text(9.0, 0.25, "8 qubits: 5 of 13 edges covered\n16 qubits: 7 of 29 edges covered", va="center", fontsize=9.5, color=INK2)
ax.set_xlim(0, 13.2); ax.set_ylim(-1.0, 3.75); ax.axis("off")
fig.suptitle("A balanced tree network's edges are not a subset of the chain's cuts", x=0.03, ha="left",
             fontsize=13, fontweight="bold", color=INK, y=0.97)
fig.text(0.03, 0.885, "Each edge needs the split “qubits below it | all the rest”. Only blocks that touch an end of the chain "
         "are cuts the paper measured.", fontsize=9.5, color=INK2, ha="left")
fig.subplots_adjust(top=0.84, left=0.02, right=0.99, bottom=0.02)
fig.savefig("fig2_balanced_tree_edges.png", dpi=200, facecolor="white")
print("figures written")
