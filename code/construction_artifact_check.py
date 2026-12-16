"""
Construction-artifact check.

Tests whether the V1 saturation finding is specific to the conservative
(renormalized) cascade construction, or whether it survives an alternative
construction. The standard alternative is the *canonical* cascade:

  - Conservative (V1 default): at each parent, draw two independent lognormal
    multipliers M_L, M_R with E[M] = 1/2 and Var(log M) = λ²; then RENORMALIZE
    so m_L = M_L / (M_L + M_R), m_R = M_R / (M_L + M_R). Per-step mass conserved
    exactly. The marginal distribution of m_L deviates slightly from pure
    lognormal at large λ².

  - Canonical (this check): same multiplier draws, but NO per-step renormalization.
    The per-leaf mass m_i is the product of multipliers along the root-to-leaf
    path. Mass conserved only in expectation; total mass T fluctuates per
    realization. Normalization is enforced GLOBALLY by dividing amplitudes by
    √T at the very end.

If the bond-dimension behavior is consistent across constructions, the V1
finding is not an artifact of renormalization. If they diverge significantly,
the V1 paper would need to acknowledge construction-specificity.

Run: K=16 lognormal λ²=0.30, R=20 realizations, both constructions. Report
the center-cut bd at each accuracy target.
"""
import hashlib

import numpy as np

import cascade as cas
import measurement as meas


K = 16
INTERMITTENCY = 0.30
N_REALIZATIONS = 20


def make_canonical_lognormal_cascade(K: int, intermittency: float, seed: int) -> np.ndarray:
    """
    Canonical lognormal cascade: independent lognormal multipliers, NO per-step
    renormalization. Mass conserved only in expectation. The returned masses
    sum to a random total T ≈ 1 (not exactly).
    """
    rng = np.random.default_rng(seed)
    masses = np.array([1.0])
    sigma2 = intermittency
    sigma = float(np.sqrt(sigma2))
    mu = -np.log(2.0) - sigma2 / 2.0  # so E[M] = 1/2

    for _ in range(K):
        n_parents = masses.shape[0]
        if sigma2 == 0.0:
            m_L = m_R = np.full(n_parents, 0.5)
        else:
            m_L = rng.lognormal(mean=mu, sigma=sigma, size=n_parents)
            m_R = rng.lognormal(mean=mu, sigma=sigma, size=n_parents)
        new_masses = np.empty(2 * n_parents)
        new_masses[0::2] = masses * m_L
        new_masses[1::2] = masses * m_R
        masses = new_masses
    return masses


def canonical_seed(K, intermittency, r):
    """Different seed space from the conservative seeds, to avoid coupling.
    We salt with 'canonical' so the two constructions are independent samples."""
    key = f"canonical|{K}|lognormal|{intermittency!r}|{r}".encode("utf-8")
    return int.from_bytes(hashlib.sha256(key).digest()[:4], "big")


def measure_one(masses):
    """Normalize and measure bd profile."""
    # For canonical, masses may not sum to 1 exactly; normalize via amplitudes.
    psi_unnorm = np.sqrt(np.maximum(masses, 0))  # √m_i (clip any tiny negatives from FP)
    norm = float(np.linalg.norm(psi_unnorm))
    if norm == 0:
        raise RuntimeError("Zero-norm state encountered.")
    psi = psi_unnorm / norm
    return meas.measure_bond_dimensions(psi)


def main():
    print(f"=== Construction-artifact check ===")
    print(f"K = {K}, lognormal, intermittency = {INTERMITTENCY}, R = {N_REALIZATIONS}\n")

    # Aggregate center-cut bd by construction and accuracy target
    results = {"conservative": {eps: [] for eps in meas.ACCURACY_TARGETS},
               "canonical":    {eps: [] for eps in meas.ACCURACY_TARGETS}}
    entropies = {"conservative": [], "canonical": []}
    total_masses_canonical = []

    for r in range(N_REALIZATIONS):
        # Conservative
        seed_c = cas.seed_for(K, "lognormal", INTERMITTENCY, r)
        masses_c = cas.make_cascade(K, "lognormal", INTERMITTENCY, seed_c)
        m_c = measure_one(masses_c)
        cc = m_c.cuts[len(m_c.cuts) // 2]
        for eps in meas.ACCURACY_TARGETS:
            results["conservative"][eps].append(cc.bond_dim_at_accuracy[eps])
        entropies["conservative"].append(m_c.entropy_max_nats)

        # Canonical
        seed_n = canonical_seed(K, INTERMITTENCY, r)
        masses_n = make_canonical_lognormal_cascade(K, INTERMITTENCY, seed_n)
        total_masses_canonical.append(float(masses_n.sum()))
        m_n = measure_one(masses_n)
        cn = m_n.cuts[len(m_n.cuts) // 2]
        for eps in meas.ACCURACY_TARGETS:
            results["canonical"][eps].append(cn.bond_dim_at_accuracy[eps])
        entropies["canonical"].append(m_n.entropy_max_nats)

    # Sanity: canonical cascade total mass should fluctuate but be ~1 on average
    tm = np.array(total_masses_canonical)
    print(f"  Canonical cascade total mass: mean = {tm.mean():.4f}, std = {tm.std():.4f}")
    print(f"  (Should be ~1.0 on average; nonzero std confirms canonical-not-conservative.)\n")

    # Report center-cut bd
    max_possible = 2 ** (K // 2)
    print(f"  Center-cut bond dimension (K={K}, max possible = {max_possible}):")
    print(f"  {'tolerance':>10}  {'conservative':>14}  {'canonical':>12}  {'diff':>6}  {'conserv ratio':>14}  {'canon ratio':>12}")
    for eps in meas.ACCURACY_TARGETS:
        cv = float(np.mean(results["conservative"][eps]))
        nv = float(np.mean(results["canonical"][eps]))
        rc = cv / max_possible
        rn = nv / max_possible
        print(f"  ε = {eps:<.0e}  {cv:>14.1f}  {nv:>12.1f}  {nv-cv:>+6.1f}  {rc:>13.1%}  {rn:>11.1%}")

    # Entropy comparison
    print()
    print(f"  Maximum entanglement entropy (over cuts), nats:")
    print(f"  conservative: mean = {np.mean(entropies['conservative']):.3f}, std = {np.std(entropies['conservative']):.3f}")
    print(f"  canonical:    mean = {np.mean(entropies['canonical']):.3f}, std = {np.std(entropies['canonical']):.3f}")
    print(f"  (max possible: log(2^(K/2)) = {(K/2)*np.log(2):.3f} nats)")

    # Verdict
    print()
    print(f"  ===== Verdict =====")
    cv_1em3 = float(np.mean(results["conservative"][1e-3]))
    nv_1em3 = float(np.mean(results["canonical"][1e-3]))
    rel_diff = abs(cv_1em3 - nv_1em3) / cv_1em3
    if rel_diff < 0.05 and cv_1em3 > 0.9 * max_possible and nv_1em3 > 0.9 * max_possible:
        print(f"  Both constructions saturate similarly (within {rel_diff:.1%} at ε=1e-3).")
        print(f"  → V1 saturation finding is not specific to renormalization.")
    elif rel_diff < 0.1:
        print(f"  Constructions agree closely ({rel_diff:.1%} relative difference at ε=1e-3).")
        print(f"  → V1 saturation finding survives the construction-artifact check.")
    else:
        print(f"  Constructions diverge ({rel_diff:.1%} relative difference at ε=1e-3).")
        print(f"  → Finding may be construction-specific; report carefully.")


if __name__ == "__main__":
    main()
