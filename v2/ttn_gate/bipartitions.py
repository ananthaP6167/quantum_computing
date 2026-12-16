"""
V2 gating check — bond dimension across ARBITRARY bipartitions of the scale qubits.

Why this exists
---------------
V1 measured the Schmidt spectrum of the cascade amplitude state only at the K-1
"prefix" cuts {1..k} | {k+1..K} (the MPS cuts in coarse-to-fine scale order).
A tree tensor network (TTN) over the K scale qubits needs, on each edge, the
bipartition (S | complement) where S is the set of qubits below that edge. For a
balanced binary TTN in natural order S is a dyadic block [a..b]; only blocks that
touch an end of the chain are prefix cuts. For other topologies / orderings S is
an arbitrary subset.

Lower bound used throughout: if a TTN state phi has ||psi - phi||_2 <= eps and
bond dimension r on an edge, then phi has rank <= r across that edge's
bipartition, so by Eckart-Young r >= chi_eps(S) := min{chi : sum_{i>chi} sigma_i^2 <= eps^2}.
So chi_eps(S) is a rigorous lower bound on that edge's bond dimension, and it can
be measured by a plain SVD of the permuted amplitude tensor: no TTN code needed.

This module reuses V1's cascade construction and seed protocol unchanged.
"""
from __future__ import annotations

import itertools
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "code"))
import cascade as cas  # noqa: E402

EPS = (1e-2, 1e-3, 1e-6, 1e-10)


def amplitude(K: int, law: str, x: float, r: int) -> np.ndarray:
    """V1's amplitude state for realization r of cell (K, law, x): same seeds as V1."""
    return np.sqrt(cas.make_cascade(K, law, x, cas.seed_for(K, law, x, r)))


def sigma_for(psi: np.ndarray, K: int, S: tuple[int, ...]) -> np.ndarray:
    """Singular values of psi across (S | complement). Qubits are 0-indexed, 0 = coarsest."""
    Sc = [i for i in range(K) if i not in S]
    M = psi.reshape((2,) * K).transpose(list(S) + Sc).reshape(2 ** len(S), 2 ** (K - len(S)))
    return np.linalg.svd(M, compute_uv=False)


def chi(sigma: np.ndarray, eps: float) -> int:
    """
    Min number of singular values to keep so the discarded L2 weight is <= eps^2.

    Computed from the TAIL (sum of the smallest values) rather than as
    total - cumulative, so that eps = 1e-10 (eps^2 = 1e-20) is resolved. V1's
    cumulative-sum form cannot resolve eps^2 below ~1e-16 in float64.
    """
    s2 = sigma ** 2
    tail = np.cumsum(s2[::-1])[::-1]          # tail[j] = sum_{i >= j} sigma_i^2
    keep = int(np.sum(tail > eps ** 2))        # first j with tail[j] <= eps^2
    return max(1, keep)


def exact_rank(sigma: np.ndarray, shape_max: int) -> int:
    tol = sigma[0] * shape_max * np.finfo(float).eps
    return int(np.sum(sigma > tol))


def entropy(sigma: np.ndarray) -> float:
    p = sigma ** 2
    p = p[p > 1e-300]
    p = p / p.sum()
    return float(-(p * np.log(p)).sum())


def measure(psi: np.ndarray, K: int, S: tuple[int, ...]) -> dict:
    s = sigma_for(psi, K, S)
    mx = 2 ** min(len(S), K - len(S))
    out = {"size": len(S), "max": mx, "exact": exact_rank(s, 2 ** max(len(S), K - len(S))),
           "S_nats": entropy(s)}
    for e in EPS:
        out[f"{e:.0e}"] = chi(s, e)
    return out


def dyadic_blocks(K: int) -> list[tuple[tuple[int, ...], str]]:
    """Edges of the balanced binary TTN in natural order: dyadic blocks of qubits (K a power of 2)."""
    out, size = [], 1
    while size < K:
        for a in range(0, K, size):
            S = tuple(range(a, a + size))
            kind = "prefix/suffix (an MPS cut)" if (a == 0 or a + size == K) else "interior (NOT an MPS cut)"
            out.append((S, kind))
        size *= 2
    # the two half-blocks are the same bipartition: keep one
    seen, uniq = set(), []
    for S, kind in out:
        key = min(S, tuple(i for i in range(K) if i not in S))
        if key not in seen:
            seen.add(key)
            uniq.append((S, kind))
    return uniq


def all_bipartitions(K: int, sizes=None):
    """Every distinct bipartition (S | complement), |S| <= K/2, each listed once."""
    sizes = sizes or range(1, K // 2 + 1)
    for s in sizes:
        for S in itertools.combinations(range(K), s):
            if 2 * s == K and 0 not in S:      # S and its complement are the same cut
                continue
            yield S
