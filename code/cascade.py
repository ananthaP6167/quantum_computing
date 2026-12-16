"""
Conservative multiplicative cascade on a binary tree.

Loading-Layer Entanglement Probe — PoC for "Quantum-Augmented Risk Management for
Capital Markets: An Architectural Perspective" (Padmanabhan 2026).

Builds a multiplicative cascade on a binary tree of depth K, producing 2^K leaf
masses that sum to 1. Two multiplier laws are supported: a conservative binomial
split and a lognormal split (with per-step conservation enforced by
renormalization of independent lognormal draws). Intermittency is the multifractal
strength parameter, with semantics that differ by law (see make_cascade docstring).

Leaf ordering convention: leaf i has K-bit binary representation b_1 b_2 ... b_K,
where b_1 (MSB) corresponds to the FIRST cascade step (the coarsest scale) and
b_K (LSB) corresponds to the LAST step (the finest scale). This is the natural
QTT scale-ordering required for the QTT cross-validation in Step 3.

Seed protocol (Gate B): seeds are derived deterministically from
(K, multiplier, intermittency, realization_index) via SHA-256 — see seed_for().
This guarantees that "realization #i" is exactly the same cascade across the
brute-force baseline (Step 2) and the QTCI build (Step 3), licensing the
method-vs-method cross-validation that backs trusting QTCI above the brute-force
memory wall.

Conventions and disciplines (carry into the paper's methods section):
- Conservative cascade: mass is preserved exactly at each step.
- Deterministic limit (lognormal λ²=0; binomial p=0.5): uniform leaf masses, all
  equal to 1/2^K. This is the strongest single sanity-check gate; bond dimension
  in this limit must be exactly 1 at every bipartition.
- Halt-on-failure for the deterministic-limit sanity check (Gate C): if any
  cascade-construction property fails, downstream measurements are not trustworthy.
"""

import hashlib
from typing import Literal

import numpy as np


MultiplierLaw = Literal["lognormal", "binomial"]


def seed_for(
    K: int,
    multiplier: MultiplierLaw,
    intermittency: float,
    realization_index: int,
) -> int:
    """
    Deterministic seed from cascade parameters and realization index (Gate B).

    Produces a 32-bit unsigned integer suitable as a numpy Generator seed. The
    mapping is content-addressed via SHA-256, which:

    - is reproducible across Python sessions and platforms (unlike Python's hash()),
    - is robust to floating-point intermittency values (hashes the byte
      representation, no precision drift),
    - has no collisions in practice for the parameter ranges we sweep.

    Identical (K, multiplier, intermittency, realization_index) always yields the
    same seed → the same cascade → the same brute-force and QTCI measurements,
    making the Step-3.4 cross-validation a comparison on identical cascades rather
    than statistical agreement on different ones.
    """
    key = f"{K}|{multiplier}|{intermittency!r}|{realization_index}".encode("utf-8")
    digest = hashlib.sha256(key).digest()
    return int.from_bytes(digest[:4], "big")


def make_cascade(
    K: int,
    multiplier: MultiplierLaw,
    intermittency: float,
    seed: int,
) -> np.ndarray:
    """
    Build a conservative multiplicative cascade on a binary tree of depth K.

    Returns an array `masses` of length 2^K. masses[i] is the mass assigned to
    leaf i, whose K-bit binary representation (MSB first) traces the path from
    the root to the leaf in the binary tree, with bit 0 meaning "left" and bit 1
    meaning "right" at each level. Masses sum to 1 (conservative).

    Parameters
    ----------
    K : int
        Number of cascade levels (depth of the binary tree). The number of leaves
        is 2^K. Must be >= 1.

    multiplier : {'lognormal', 'binomial'}
        The multiplier law at each parent node.

        'lognormal': at each parent, draw two independent lognormal random
        variables M_L, M_R with E[M] = 1/2 and Var[log M] = intermittency, then
        renormalize: m_L = M_L / (M_L + M_R), m_R = M_R / (M_L + M_R). This
        enforces per-step conservation (m_L + m_R = 1) at the cost of the
        marginal distribution being slightly deformed from pure lognormal.
        Standard numerical-multifractal-cascade construction.

        'binomial': at each parent, randomly assign the children's masses to
        (p, 1-p) or (1-p, p) with equal probability, where p = intermittency
        (the smaller mass).

    intermittency : float
        The multifractal-strength parameter. Semantics depend on the multiplier
        law (mirroring the standard parameterizations in each literature):

        - 'lognormal': intermittency = λ² (the variance of log M before
          per-step renormalization). Range: λ² >= 0. λ² = 0 is the deterministic
          limit (uniform splits, m_L = m_R = 1/2 at every parent).

        - 'binomial': intermittency = p (the smaller of the two child masses).
          Range: 0 < p <= 0.5. p = 0.5 is the deterministic limit (uniform
          splits, all leaf masses equal to 1/2^K).

        Both laws share a single uniform-cascade deterministic limit. The
        bond-dimension-equals-1 sanity check (Step 2.6 Gate C) applies uniformly
        to both at their respective deterministic-limit values.

    seed : int
        Random seed (use seed_for() to generate from parameters + realization
        index). Identical (K, multiplier, intermittency, seed) always produces
        the same cascade.

    Returns
    -------
    masses : np.ndarray of shape (2**K,)
        Leaf masses, summing to 1.
    """
    if K < 1:
        raise ValueError(f"K must be >= 1, got {K}")
    if multiplier == "lognormal":
        if intermittency < 0:
            raise ValueError(
                f"For lognormal, intermittency (λ²) must be >= 0, got {intermittency}"
            )
    elif multiplier == "binomial":
        if not (0 < intermittency <= 0.5):
            raise ValueError(
                f"For binomial, intermittency (p) must be in (0, 0.5], got {intermittency}"
            )
    else:
        raise ValueError(f"Unknown multiplier: {multiplier!r}")

    rng = np.random.default_rng(seed)
    masses = np.array([1.0])

    for _ in range(K):
        n_parents = masses.shape[0]

        if multiplier == "lognormal":
            sigma2 = intermittency
            if sigma2 == 0.0:
                m_L = m_R = np.full(n_parents, 0.5)
            else:
                sigma = np.sqrt(sigma2)
                # Set log-mean so E[M] = 1/2 before renormalization:
                #   E[M] = exp(mu + sigma^2/2) = 1/2  →  mu = -log(2) - sigma^2/2
                mu = -np.log(2.0) - sigma2 / 2.0
                M_L = rng.lognormal(mean=mu, sigma=sigma, size=n_parents)
                M_R = rng.lognormal(mean=mu, sigma=sigma, size=n_parents)
                total = M_L + M_R
                m_L = M_L / total
                m_R = M_R / total
        else:  # binomial
            p = intermittency
            if p == 0.5:
                m_L = m_R = np.full(n_parents, 0.5)
            else:
                # At each parent, with prob 1/2 the left child gets p (and right gets 1-p);
                # with prob 1/2 the assignment is flipped.
                flip = rng.random(n_parents) < 0.5
                m_L = np.where(flip, p, 1.0 - p)
                m_R = np.where(flip, 1.0 - p, p)

        # Distribute each parent's mass to its two children. Interleave so that
        # leaf indexing follows the MSB-first scale ordering: leaf 2k = left
        # child of parent k, leaf 2k+1 = right child.
        new_masses = np.empty(2 * n_parents)
        new_masses[0::2] = masses * m_L
        new_masses[1::2] = masses * m_R
        masses = new_masses

    return masses


# ---------------------------------------------------------------------------
# Sanity checks (Step 2.6, Gate C)
# ---------------------------------------------------------------------------

def check_mass_conservation(masses: np.ndarray, tol: float = 1e-12) -> tuple[bool, float]:
    """
    Sanity check #1: mass sums to 1 within tolerance.

    Cheap; should be run on every realization. Returns (passed, observed_total).
    """
    total = float(masses.sum())
    return abs(total - 1.0) < tol, total


def check_deterministic_uniform(masses: np.ndarray, K: int, tol: float = 1e-12) -> tuple[bool, float, float]:
    """
    Sanity check #2 (LOAD-BEARING GATE): at the deterministic-limit intermittency,
    all 2^K leaf masses must equal 1/2^K exactly.

    This is the strongest single check on the cascade-construction code. If it
    fails, downstream bond-dimension measurements are not trustworthy. Per Gate C,
    failure here HALTS Step 2 execution — no warn-and-continue.

    Returns (passed, min_mass, max_mass). At a passing deterministic limit,
    min_mass == max_mass == 1/2^K within tolerance.
    """
    expected = 1.0 / (2 ** K)
    min_m = float(masses.min())
    max_m = float(masses.max())
    passed = (abs(min_m - expected) < tol) and (abs(max_m - expected) < tol)
    return passed, min_m, max_m


def check_reproducibility(K: int, multiplier: MultiplierLaw, intermittency: float, seed: int) -> bool:
    """
    Sanity check #1b: same seed → exactly the same cascade across two calls.

    Cheap; protects against accidental use of global random state.
    """
    c1 = make_cascade(K, multiplier, intermittency, seed)
    c2 = make_cascade(K, multiplier, intermittency, seed)
    return bool(np.array_equal(c1, c2))


def check_seed_distinctness(K: int, multiplier: MultiplierLaw, intermittency: float) -> bool:
    """
    Sanity check: different realization indices yield different cascades.

    (Trivially true unless the seed function or RNG is broken.)
    """
    c0 = make_cascade(K, multiplier, intermittency, seed_for(K, multiplier, intermittency, 0))
    c1 = make_cascade(K, multiplier, intermittency, seed_for(K, multiplier, intermittency, 1))
    return not np.array_equal(c0, c1)


def deterministic_limit_value(multiplier: MultiplierLaw) -> float:
    """Return the intermittency value that gives the deterministic uniform cascade."""
    if multiplier == "lognormal":
        return 0.0
    elif multiplier == "binomial":
        return 0.5
    raise ValueError(f"Unknown multiplier: {multiplier!r}")
