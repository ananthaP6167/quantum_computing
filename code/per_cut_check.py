"""
Per-cut MPS saturation check (Option A from the TTN concern resolution).

For the balanced binary TTN with natural qubit ordering, every TTN edge
corresponds to an MPS cut at some k ∈ {1, ..., K-1}. So:
  if MPS bd is saturated at every cut, then balanced-natural-ordering TTN
  is also saturated, deductively.

This script verifies "MPS bd saturated at every cut" empirically by reporting
the full per-cut profile at two representative cells: K=16 lognormal λ²=0.30,
and K=16 binomial p=0.40. Saturation ratio bd/max_possible should be near 1
at every cut at every accuracy target.
"""
import numpy as np

import cascade as cas
import measurement as meas


CELLS = [
    ("lognormal", 0.30),
    ("binomial",  0.40),
]
K = 16
N_REALIZATIONS = 20


def main():
    print(f"=== Per-cut MPS profile, K = {K}, R = {N_REALIZATIONS} realizations per cell ===\n")
    for law, intermittency in CELLS:
        print(f"--- {law}, intermittency = {intermittency} ---")
        # Aggregate per-cut bd across realizations
        bd_by_cut = {cut: {eps: [] for eps in meas.ACCURACY_TARGETS}
                     for cut in range(1, K)}
        for r in range(N_REALIZATIONS):
            seed = cas.seed_for(K, law, intermittency, r)
            masses = cas.make_cascade(K, law, intermittency, seed)
            psi = meas.amplitude_state(masses)
            m = meas.measure_bond_dimensions(psi)
            for c in m.cuts:
                for eps in meas.ACCURACY_TARGETS:
                    bd_by_cut[c.cut][eps].append(c.bond_dim_at_accuracy[eps])

        # Print profile
        header = "  " + f"{'cut':>4} {'max':>8}"
        for eps in meas.ACCURACY_TARGETS:
            header += f"  bd@{eps:<6.0e}  ratio"
        print(header)
        for cut in range(1, K):
            max_possible = 2 ** min(cut, K - cut)
            row = f"  {cut:>4} {max_possible:>8}"
            for eps in meas.ACCURACY_TARGETS:
                mean_bd = float(np.mean(bd_by_cut[cut][eps]))
                ratio = mean_bd / max_possible
                row += f"  {mean_bd:>9.1f}  {ratio:>5.1%}"
            print(row)
        # Summary stat: minimum saturation ratio across cuts at ε=1e-3
        min_ratio_1em3 = min(
            float(np.mean(bd_by_cut[cut][1e-3])) / (2 ** min(cut, K - cut))
            for cut in range(1, K)
        )
        print(f"  → minimum saturation ratio across cuts at ε=1e-3: {min_ratio_1em3:.1%}\n")


if __name__ == "__main__":
    main()
