"""Tests of the arbitrary-cut measurement itself."""
import itertools, numpy as np
import bipartitions as bp
rng = np.random.default_rng(1); K = 8
prod = np.ones(1)
for _ in range(K):
    v = rng.random(2) + 0.1; prod = np.kron(prod, v / np.linalg.norm(v))
assert all(bp.exact_rank(bp.sigma_for(prod, K, S), 2 ** K) == 1 for S in bp.all_bipartitions(K)), "product state must be rank 1 on every cut"
T = np.zeros((2,) * K)      # qubits 2 and 5 perfectly correlated, product elsewhere: rank 2 iff the cut separates them
for idx in itertools.product(range(2), repeat=K):
    T[idx] = (1.0 if idx[2] == idx[5] else 0.0) * np.prod([0.6 + 0.3 * b for i, b in enumerate(idx) if i not in (2, 5)])
T /= np.linalg.norm(T)
for S in bp.all_bipartitions(K):
    assert bp.exact_rank(bp.sigma_for(T.ravel(), K, S), 2 ** K) == (2 if ((2 in S) != (5 in S)) else 1)
psi = bp.amplitude(10, "lognormal", 0.3, 0); S = (1, 4, 6); Sc = tuple(i for i in range(10) if i not in S)
assert np.allclose(bp.sigma_for(psi, 10, S), bp.sigma_for(psi, 10, Sc)[:8])
print("sanity tests passed: product state, planted pair, complement symmetry")
