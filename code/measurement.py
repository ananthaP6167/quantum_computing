"""
Amplitude state construction and bond-dimension measurement.

Step 2.2 — Amplitude state construction:
  Given cascade leaf masses {m_i}, build the normalized amplitude state |ψ⟩
  with amplitudes a_i = √m_i. Since masses sum to 1, ⟨ψ|ψ⟩ = 1 automatically.

Step 2.3 — Bond-dimension measurement via SVD at each bipartition:
  For each bipartition cut k ∈ {1, ..., K-1}, reshape the amplitude vector into
  a 2^k × 2^(K-k) matrix and compute its singular value decomposition. The bond
  dimension at that cut is the number of nonzero singular values; the
  entanglement entropy is the Shannon-like entropy of the squared singular
  values (which form a probability distribution since the state is normalized).

  Leaf ordering convention (from cascade.py): leaf i has K-bit binary
  representation with the MSB corresponding to the FIRST cascade step (coarsest
  scale). When we reshape (2^K,) → (2^k, 2^(K-k)) with row-major (C) order, the
  row index encodes the first k bits (the coarsest k scales) and the column
  index encodes the last K-k bits (the finest K-k scales). The bipartition at
  cut k therefore separates "coarsest k scales" from "finest K-k scales" —
  precisely the QTT scale-ordered cut.

Two notions of bond dimension are reported (both useful, scoping doc §8.5):
  - "exact" — number of singular values above an absolute floor (~1e-14, set
    by machine precision). This is the rank in the strict sense.
  - "effective" at tolerance ε — number of singular values above ε × σ_max.
    This is the bond dimension under truncation tolerance ε. We use ε = 1e-10
    throughout (scoping doc §8.5).

The von Neumann entanglement entropy across each cut is computed in nats from
the squared singular values: S = -Σ p_i log(p_i) where p_i = σ_i² (and Σ p_i = 1
for a normalized state).
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np


# Accuracy targets for principled bond-dimension reporting (scoping doc §8.5,
# extended after first measurement).
#
# For each ε, we report the minimum bond dimension χ such that truncating the
# MPS at χ retained singular values produces an L2 representation error of at
# most ε. This is the "principled" bond dimension: the cost of representing the
# state to a given accuracy. The ε values bracket the practical range:
#   1e-2 — 1% accuracy, pragmatic upper bound for many applications
#   1e-3 — 0.1% accuracy, typical engineering tolerance
#   1e-6 — high-accuracy regime
#   1e-10 — extreme accuracy, near numerical precision
# Reporting the full range tells us whether bond dimension is large because of
# many small "long-tail" singular values (cheap to truncate) or because of many
# large singular values (genuinely expensive).
ACCURACY_TARGETS: tuple[float, ...] = (1e-2, 1e-3, 1e-6, 1e-10)


@dataclass(frozen=True)
class CutMeasurement:
    """Bond-dimension and entanglement-entropy measurements at one bipartition cut."""

    cut: int  # bipartition index, 1 ≤ cut ≤ K-1
    bond_dim_exact: int  # rank at machine precision (rarely the right thing to report)
    bond_dim_at_accuracy: dict[float, int]  # min χ s.t. L2 truncation error ≤ ε, for each ε
    entropy_nats: float  # von Neumann entanglement entropy in nats
    sigma_max: float  # largest singular value
    n_sigma: int  # total number of singular values (= min(2^cut, 2^(K-cut)))


@dataclass(frozen=True)
class CascadeMeasurement:
    """All bipartite measurements for one cascade realization."""

    K: int
    cuts: tuple[CutMeasurement, ...]
    # Convenience: bond_dim across all cuts, per accuracy target
    bond_dim_max_exact: int
    bond_dim_max_at_accuracy: dict[float, int]
    entropy_max_nats: float


def amplitude_state(masses: np.ndarray) -> np.ndarray:
    """
    Step 2.2: Build the normalized amplitude state from cascade leaf masses.

    a_i = √m_i. Since masses sum to 1, ⟨ψ|ψ⟩ = 1.
    """
    if (masses < 0).any():
        raise ValueError("Negative leaf mass encountered (cascade-construction bug).")
    return np.sqrt(masses)


def measure_bond_dimensions(amplitudes: np.ndarray) -> CascadeMeasurement:
    """
    Step 2.3: Measure bond dimension and entanglement entropy at every bipartition.

    Parameters
    ----------
    amplitudes : np.ndarray, shape (2**K,)
        The normalized amplitude state (a_i = √m_i).

    Returns
    -------
    CascadeMeasurement
        Per-cut measurements plus convenience scalar summaries.
    """
    N = amplitudes.shape[0]
    # K = log2(N); guard against accidental non-power-of-2 inputs.
    K = int(round(np.log2(N)))
    if 2 ** K != N:
        raise ValueError(f"Amplitude length {N} is not a power of 2.")

    cuts: list[CutMeasurement] = []
    for cut in range(1, K):
        # Reshape: row index = first `cut` bits (coarsest), col index = last K-cut bits (finest).
        # numpy reshape with default C order does exactly this.
        M = amplitudes.reshape(2 ** cut, 2 ** (K - cut))
        # SVD; we only need the singular values for bond dimension and entropy.
        sigma = np.linalg.svd(M, compute_uv=False)

        sigma_max = float(sigma[0]) if sigma.size > 0 else 0.0

        # "Exact" (machine-precision) bond dimension: singular values above the
        # standard numerical-zero threshold for matrix rank — σ_max · max(shape) ·
        # ε_machine. This matches numpy.linalg.matrix_rank's default and scales
        # correctly with matrix size, so it works uniformly for K up to ~25.
        rank_tol = sigma_max * max(M.shape) * np.finfo(M.dtype).eps
        bond_dim_exact = int(np.sum(sigma > rank_tol))

        # Bond dimension at each accuracy target ε. The minimum χ such that
        # keeping the largest χ singular values gives an L2 truncation error
        # ≤ ε. Since the amplitude state is normalized, Σ σ_i² = 1, and the
        # truncation error² is Σ_{i > χ} σ_i² = 1 - Σ_{i ≤ χ} σ_i².
        #
        # So χ(ε) = min { χ : Σ_{i ≤ χ} σ_i² ≥ 1 - ε² } = the position just past
        # which the cumulative weight crosses 1 - ε².
        sigma_sq = sigma ** 2
        total_weight = float(sigma_sq.sum())
        cumulative_kept = np.cumsum(sigma_sq)  # in descending-σ order
        bond_dim_at_accuracy: dict[float, int] = {}
        for eps in ACCURACY_TARGETS:
            threshold = total_weight - eps ** 2
            # First index where cumulative >= threshold
            idx = int(np.searchsorted(cumulative_kept, threshold))
            # χ is (idx + 1); clamp to [1, n_sigma]
            bond_dim_at_accuracy[eps] = max(1, min(idx + 1, sigma.size))

        # Entanglement entropy in nats: S = -Σ p_i log(p_i), where p_i = σ_i².
        # Filter out values below the rank tolerance to avoid 0·log(0).
        p = sigma_sq[sigma > rank_tol]
        p = p / p.sum() if p.sum() > 0 else p
        entropy = float(-np.sum(p * np.log(p))) if p.size > 0 else 0.0

        cuts.append(
            CutMeasurement(
                cut=cut,
                bond_dim_exact=bond_dim_exact,
                bond_dim_at_accuracy=bond_dim_at_accuracy,
                entropy_nats=entropy,
                sigma_max=sigma_max,
                n_sigma=sigma.size,
            )
        )

    # Per-cut max for each accuracy target
    bd_max_at_acc: dict[float, int] = {}
    for eps in ACCURACY_TARGETS:
        bd_max_at_acc[eps] = max((c.bond_dim_at_accuracy[eps] for c in cuts), default=1)

    return CascadeMeasurement(
        K=K,
        cuts=tuple(cuts),
        bond_dim_max_exact=max((c.bond_dim_exact for c in cuts), default=1),
        bond_dim_max_at_accuracy=bd_max_at_acc,
        entropy_max_nats=max((c.entropy_nats for c in cuts), default=0.0),
    )


def check_deterministic_bond_dim_is_one(measurement: CascadeMeasurement) -> tuple[bool, str]:
    """
    Sanity check #2 (the LOAD-BEARING gate at the measurement level):

    At the deterministic-limit intermittency, every bipartition's bond dimension
    must be exactly 1 — both at machine precision and at every accuracy target —
    and entanglement entropy must be exactly 0 (the state is a product state).

    Per Gate C, failure here halts execution. Returns (passed, detail).
    """
    failures = []
    for c in measurement.cuts:
        if c.bond_dim_exact != 1:
            failures.append(f"cut {c.cut}: exact bond_dim = {c.bond_dim_exact} (expected 1)")
        for eps, bd in c.bond_dim_at_accuracy.items():
            if bd != 1:
                failures.append(f"cut {c.cut}: bond_dim@ε={eps:.0e} = {bd} (expected 1)")
        if abs(c.entropy_nats) > 1e-10:
            failures.append(f"cut {c.cut}: entropy = {c.entropy_nats:.3e} (expected ~0)")
    if failures:
        return False, "; ".join(failures[:5]) + ("..." if len(failures) > 5 else "")
    return True, f"all {len(measurement.cuts)} cuts: bond_dim = 1 at every ε, entropy = 0"
