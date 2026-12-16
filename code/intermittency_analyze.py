"""
Analyze the intermittency sweep results and produce the three headline plots:
  1. Lognormal: bd-vs-K, one curve per λ², log-y, with max-possible reference.
  2. Binomial:  bd-vs-K, one curve per p,  log-y, with max-possible reference.
  3. Compressibility-vs-intermittency at fixed K=20, multiple ε accuracy targets.

Also print a scaling-fit summary table per (law, intermittency).
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


JSONL_PATH = "/home/claude/intermittency_sweep.jsonl"
GAMMA_SAT = float(np.log(2) / 2)  # full-saturation exponential rate


def load_cells():
    cells = []
    with open(JSONL_PATH) as f:
        for line in f:
            line = line.strip()
            if line:
                cells.append(json.loads(line))
    return cells


def cells_for(cells, law, intermittency):
    """Return cells for one (law, intermittency), sorted by K."""
    out = [c for c in cells if c["law"] == law and c["intermittency"] == intermittency]
    return sorted(out, key=lambda c: c["K"])


def fit_exponential(Ks, bds):
    """Fit log(bd) ~ γ K + δ, return γ."""
    log_bd = np.log(np.maximum(bds, 1.0))
    slope, _ = np.polyfit(Ks, log_bd, 1)
    return float(slope)


def regime_label(gamma):
    r = gamma / GAMMA_SAT
    if r > 0.95:
        return "SATURATED"
    elif r > 0.7:
        return "near-exp"
    elif r > 0.3:
        return "sub-exp"
    else:
        return "polynomial-like"


def make_plots(cells):
    K_VALUES = sorted({c["K"] for c in cells})
    Ks_arr = np.array(K_VALUES, dtype=float)
    max_possible_by_K = [2 ** min(c["center_cut"], c["K"] - c["center_cut"])
                         for c in cells_for(cells, "lognormal", 0.10)]
    max_possible_by_K = np.array(max_possible_by_K, dtype=float)

    # Use ε = 1e-3 as the primary tolerance for the bd-vs-K plots
    PRIMARY_EPS_KEY = "1e-03"

    # ---------------------------------------------------------------
    # Plot 1: Lognormal bd-vs-K, one curve per λ²
    # ---------------------------------------------------------------
    lognormal_lambdas = sorted({c["intermittency"] for c in cells if c["law"] == "lognormal"})
    fig, ax = plt.subplots(figsize=(8.5, 5.5))
    ax.semilogy(Ks_arr, max_possible_by_K, 'k--', label="max possible = 2^(K/2)", alpha=0.6, linewidth=1.5)
    cmap = plt.get_cmap("viridis")
    for i, lam2 in enumerate(lognormal_lambdas):
        rows = cells_for(cells, "lognormal", lam2)
        bds = np.array([r["center_bd_mean_by_eps"][PRIMARY_EPS_KEY] for r in rows])
        ax.semilogy(Ks_arr, bds, marker='o', linewidth=1.5,
                    color=cmap(i / max(len(lognormal_lambdas) - 1, 1)),
                    label=f"λ² = {lam2}")
    ax.set_xlabel("Cascade depth K")
    ax.set_ylabel(f"Center-cut bond dimension (mean over R=30, at ε = 1e-3)")
    ax.set_title("Lognormal cascade — bond dimension saturates at every nonzero intermittency")
    ax.legend(loc="lower right", fontsize=9, ncol=2)
    ax.grid(alpha=0.3, which="both")
    ax.set_xticks(K_VALUES)
    plt.tight_layout()
    plt.savefig("/mnt/user-data/outputs/intermittency_sweep_lognormal.png", dpi=130, bbox_inches="tight")
    plt.close()

    # ---------------------------------------------------------------
    # Plot 2: Binomial bd-vs-K, one curve per p
    # ---------------------------------------------------------------
    binomial_ps = sorted({c["intermittency"] for c in cells if c["law"] == "binomial"})
    fig, ax = plt.subplots(figsize=(8.5, 5.5))
    ax.semilogy(Ks_arr, max_possible_by_K, 'k--', label="max possible = 2^(K/2)", alpha=0.6, linewidth=1.5)
    for i, p in enumerate(binomial_ps):
        rows = cells_for(cells, "binomial", p)
        bds = np.array([r["center_bd_mean_by_eps"][PRIMARY_EPS_KEY] for r in rows])
        bds_plot = np.maximum(bds, 1)  # for log axis
        if p == 0.5:
            label = f"p = {p} (deterministic limit)"
        else:
            label = f"p = {p}"
        ax.semilogy(Ks_arr, bds_plot, marker='o', linewidth=1.5,
                    color=cmap(i / max(len(binomial_ps) - 1, 1)), label=label)
    ax.set_xlabel("Cascade depth K")
    ax.set_ylabel(f"Center-cut bond dimension (mean over R=30, at ε = 1e-3)")
    ax.set_title("Binomial cascade — bond dimension saturates at any asymmetry")
    ax.legend(loc="lower right", fontsize=9, ncol=2)
    ax.grid(alpha=0.3, which="both")
    ax.set_xticks(K_VALUES)
    plt.tight_layout()
    plt.savefig("/mnt/user-data/outputs/intermittency_sweep_binomial.png", dpi=130, bbox_inches="tight")
    plt.close()

    # ---------------------------------------------------------------
    # Plot 3: bd/max ratio at fixed K=20, vs intermittency, at multiple ε
    # ---------------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))
    eps_to_plot = ["1e-02", "1e-03", "1e-06", "1e-10"]
    markers = ["o", "s", "^", "d"]

    for ax, law, params, xlabel in [
        (ax1, "lognormal", lognormal_lambdas, "Lognormal intermittency λ²"),
        (ax2, "binomial",  binomial_ps,        "Binomial parameter p (0.5 = deterministic)"),
    ]:
        max_poss_K20 = 2 ** 10  # K=20 center cut max = 2^10 = 1024
        for i, eps_key in enumerate(eps_to_plot):
            ratios = []
            for p in params:
                c20 = [r for r in cells_for(cells, law, p) if r["K"] == 20][0]
                ratios.append(c20["center_bd_mean_by_eps"][eps_key] / c20["max_possible_bd"])
            ax.plot(params, ratios, marker=markers[i], linewidth=1.5,
                    label=f"ε = {eps_key}", markersize=8)
        ax.set_xlabel(xlabel)
        ax.set_ylabel("bd / max_possible at K=20")
        ax.set_title(f"{law.title()}: compressibility vs intermittency at K=20")
        ax.legend(loc="lower left" if law == "lognormal" else "upper left", fontsize=9)
        ax.grid(alpha=0.3)
        ax.set_ylim([-0.05, 1.05])
        if law == "binomial":
            ax.invert_xaxis()  # so deterministic (p=0.5) is on the left
    plt.tight_layout()
    plt.savefig("/mnt/user-data/outputs/compressibility_vs_intermittency_K20.png", dpi=130, bbox_inches="tight")
    plt.close()

    return lognormal_lambdas, binomial_ps


def print_scaling_table(cells):
    K_VALUES = sorted({c["K"] for c in cells})
    Ks_arr = np.array(K_VALUES, dtype=float)
    PRIMARY_EPS_KEY = "1e-03"

    print(f"\n{'='*80}\nSCALING ANALYSIS (ε = {PRIMARY_EPS_KEY}, R = 30)\n{'='*80}\n")
    print(f"  Reference: full saturation γ_sat = (log 2)/2 = {GAMMA_SAT:.4f}\n")

    for law, get_params in [("lognormal", lambda: sorted({c["intermittency"] for c in cells if c["law"] == "lognormal"})),
                            ("binomial",  lambda: sorted({c["intermittency"] for c in cells if c["law"] == "binomial"}))]:
        params = get_params()
        print(f"  {law.upper()}:")
        header = f"  {'intermittency':>14} | " + " | ".join(f"K={K:>3} bd" for K in K_VALUES) + " | γ_fit  | γ/γ_sat | regime"
        print(header)
        print("  " + "-" * (len(header)-2))
        for p in params:
            rows = cells_for(cells, law, p)
            bds = np.array([r["center_bd_mean_by_eps"][PRIMARY_EPS_KEY] for r in rows])
            gamma = fit_exponential(Ks_arr, bds)
            bd_str = " | ".join(f"{bd:>7.1f}" for bd in bds)
            print(f"  {p:>14.3f} | {bd_str} | {gamma:>6.3f} | {gamma/GAMMA_SAT:>7.3f} | {regime_label(gamma)}")
        print()


def print_entropy_summary(cells):
    """Compare bond dim saturation to entanglement entropy — the rank-full-but-information-light story."""
    K_VALUES = sorted({c["K"] for c in cells})
    print(f"\n{'='*80}\nENTROPY vs BOND-DIM (max-over-cuts means; rank-full but information-light?)\n{'='*80}\n")
    print(f"  Maximum-possible center entropy at K = log(2^(K/2)) = (K/2) log 2")
    print()
    for law in ["lognormal", "binomial"]:
        params = sorted({c["intermittency"] for c in cells if c["law"] == law})
        print(f"  {law.upper()}:")
        for p in params:
            rows = cells_for(cells, law, p)
            # report at K=20 only
            r = next((r for r in rows if r["K"] == 20), None)
            if r is None:
                continue
            ent_meas = r["max_entropy_mean"]
            ent_max = (r["K"] / 2) * np.log(2)
            bd = r["center_bd_mean_by_eps"]["1e-03"]
            bd_max = r["max_possible_bd"]
            print(f"    intermittency={p:>5.2f}: "
                  f"bd/bd_max = {bd/bd_max:>5.1%},  "
                  f"entropy = {ent_meas:>6.3f} nats  "
                  f"({ent_meas/ent_max:>5.1%} of max {ent_max:.3f})")
        print()


def main():
    cells = load_cells()
    print(f"Loaded {len(cells)} cells from {JSONL_PATH}\n")

    lognormal_lambdas, binomial_ps = make_plots(cells)
    print(f"Plots written:")
    print(f"  /mnt/user-data/outputs/intermittency_sweep_lognormal.png")
    print(f"  /mnt/user-data/outputs/intermittency_sweep_binomial.png")
    print(f"  /mnt/user-data/outputs/compressibility_vs_intermittency_K20.png")

    print_scaling_table(cells)
    print_entropy_summary(cells)


if __name__ == "__main__":
    main()
