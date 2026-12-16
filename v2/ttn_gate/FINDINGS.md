# V2 gating check: is a "generative-tree" tensor network a new experiment?

**Date:** 2026-12-16 · **Branch:** `v2-ttn-gate` (not merged; for review) · **Scope:** analysis and small numerical checks only. No tree-network code was built. The paper was not touched.

## Answer

1. **There is no separate generative-tree network to build.** The cascade's generative tree is a tree over the 2^K cells. A tensor network is a graph over the K scale qubits. The network that follows the generative tree level by level is the scale-ordered chain, which is what V1 measured.
2. **So I measured the thing a tree network actually depends on: every way of splitting the qubits.** A network that reproduces the state to accuracy ε needs, on each edge, at least the bond dimension χ_ε of that edge's split (Eckart–Young). This needs only an SVD per split.
   - K = 12: all 2,047 splits, 11 cells, 10 realizations. K = 16: all 32,767 splits, 4 cells, 3 realizations. K = 20: the natural split against 153 others, 2 cells, 2 realizations.
   - **No split is rank-deficient** (0 of 618,374), and **no split compresses meaningfully better than the natural one**. At K = 20 the natural scale order is the *best* of the 154 balanced splits tried.
3. **V2 Entry 1 is closed without a build**, for every chain ordering and every binary tree, at the depths above.
4. **Exact saturation is a general fact, not a cascade property.** It holds with probability one for any state whose amplitudes have a joint density (proof in §4). This explains the "jump at zero" (Entry 8).
5. **Paper §4.2 has an error in its premise.** Its conclusion survives, by direct measurement. Details and three smaller corrections are in §6.
6. **The interpretation needs a second look** before the paper is used in further expert outreach (§7). This is my reading, flagged for your adversarial review, not a settled result.

Confidence: items 1–5 are proven or measured here. Item 6 is argument, not measurement.

## 1. Two different trees

| | Leaves | Depth | What an edge means |
|---|---|---|---|
| Cascade's generative tree | the 2^K cells | K | "which half of this interval" |
| A tree tensor network | the K scale qubits | about log2 K | "these qubits vs all the others" |

Level d of the generative tree corresponds to qubit d. Walking from root to leaf is reading the bits coarse to fine. A tensor network that does this is a chain in scale order: its bond after qubit k has to carry "which of the 2^k depth-k nodes am I under". The bond can be smaller than 2^k only if different nodes have linearly dependent sub-cascades. In a random cascade every node's subtree is drawn independently, so nothing is shared.

A network whose graph literally is the generative tree would have 2^K − 1 tensors, one per node. That is the cascade's own parameter list, not a compression.

## 2. What V1's cuts covered

![Balanced tree edges](fig2_balanced_tree_edges.png)

Each edge of a tree network needs the split "qubits below the edge | all the rest". For a balanced binary tree in natural order these are dyadic blocks of qubits. Only blocks touching an end of the chain are chain cuts. That is 2·log2 K − 1 of the 2K − 3 edges: 7 of 29 at K = 16. The top edge is the centre cut, V1's headline measurement.

I measured all 29 edges directly at K = 16 (6 cells, 10 realizations, `results_E1_*.json`). Every interior block is at 100% of its maximum at every tolerance, including ε = 10⁻². The only edge below 100% is the top one, at the values V1 reported. So the paper's statement that the balanced tree saturates on every edge is **true**, but not for the reason given.

## 3. Every split of the qubits

![All balanced cuts](fig1_all_balanced_cuts_K16.png)

Two facts turn split-by-split numbers into statements about whole networks:

- Any chain ordering has a cut with K/2 qubits on each side.
- Any binary tree over K qubits has an edge with between K/3 and K/2 qubits on its smaller side.

Smallest possible value of a network's largest bond dimension, minimised over all splits and all realizations (natural chain = mean over realizations, as in V1):

| K | max | any chain order, ε=10⁻² | natural chain, ε=10⁻² | any chain order, ε=10⁻³ | natural chain, ε=10⁻³ | any binary tree, ε=10⁻² / 10⁻³ |
|---|---|---|---|---|---|---|
| 12 (11 cells) | 64 | 43–55 | 44–55 | 58–61 | 60–62 | 15–16 / 16 |
| 16 (4 cells) | 256 | 173–210 | 175–216 | 237–245 | 239–247 | 60–63 / 64 |

Reading: reordering the chain gains at most a few percent. The tree bound grows as about 2^(K/3), which is the worst case of a tree built to avoid balanced splits; it is still exponential.

K = 20, balanced splits, bond dimension as a fraction of 1024:

| Split | lognormal 0.30, ε=10⁻² | binomial 0.20, ε=10⁻² | entropy (nats), same order |
|---|---|---|---|
| natural (coarsest 10 \| finest 10) | 0.836 | 0.758 | 2.02 / 3.54 |
| interleaved (even \| odd scales) | 0.877 | 0.872 | 2.72 / 4.50 |
| 5 coarsest + 5 finest \| middle 10 | 0.869 | 0.836 | 2.47 / 4.00 |
| 150 random: minimum | 0.854 | 0.802 | 2.28 / 3.94 |
| 150 random: median | 0.875 | 0.861 | 2.66 / 4.40 |

The natural order V1 used is the most favourable ordering found, and it still saturates. The saturation is not an ordering artifact.

## 4. Why it saturates

**Exact factorisation at the natural cut.** With a_p = sqrt(mass of depth-k node p) and b_p = the unit amplitude vector of the sub-cascade below p, the matrix at cut k is M[p, s] = a_p · b_p(s). The b_p are independent and identically distributed. Their mean overlap is ρ^(K−k), with ρ = 2(E√W)² < 1 and W the split fraction. Measured against this formula at K = 20 (`results_E3_*.json`):

| Cell | ρ^(K/2) formula | measured overlap | top Schmidt weight |
|---|---|---|---|
| lognormal 0.01 | 0.9876 | 0.9876 | 0.9877 |
| lognormal 0.30 | 0.7192 | 0.7193 | 0.7206 |
| binomial 0.45 | 0.9752 | 0.9752 | 0.9752 |
| binomial 0.20 | 0.3487 | 0.3486 | 0.3649 |

This explains "rank-full but information-light" (Entry 3). One mode carries about ρ^(K/2) of the weight. The rest, 1 − ρ^(K/2), is spread over a bulk of 2^(K/2) − 1 modes whose profile tracks the depth-k node masses (log-correlation 0.95–0.99). At weak intermittency ρ is near 1, so the entropy is small while the rank is full. A simple model that replaces the bulk by the node masses overestimates entropy by 9–19% and the ε-rank at 10⁻² by 17–45%, so I do **not** use it to extrapolate. A quantitative theory of the bulk is open.

**Genericity theorem (exact rank).** For a conservative cascade whose split fraction has a density on (0,1) (the lognormal law at any λ² > 0), the amplitude state has maximal Schmidt rank across every split of the qubits simultaneously, with probability one.

*Proof.* The 2^K − 1 split fractions are independent with densities. The map from split fractions to leaf masses is a smooth bijection onto the open simplex, so the masses have a density, and so do the amplitudes on the positive part of the unit sphere. For a fixed split, rank deficiency means det(M Mᵀ) = 0. That is a polynomial in the amplitudes that is not identically zero, so its zero set has measure zero. There are finitely many splits. ∎

The same holds for any random state with a density. The binomial law is discrete, so the theorem does not apply; there the result is empirical (0 deficient splits in 102,350 at K = 12).

**Parameter count.** A depth-K realization is 2^K − 1 independent random numbers. A network with bond dimension χ over K qubits has on the order of K·χ³ parameters. No architecture reproduces a generic realization exactly unless K·χ³ reaches 2^K.

**How much the hierarchy buys.** Each realization against a shuffled copy of itself (same 2^K values, tree structure destroyed), centre cut, K = 20 (`results_E4_*.json`):

| Cell | entropy: cascade / shuffled | χ at ε=10⁻², fraction of max: cascade / shuffled |
|---|---|---|
| lognormal 0.01 | 0.13 / 0.26 | 0.679 / 0.827 |
| lognormal 0.30 | 2.02 / 3.66 | 0.840 / 0.936 |
| binomial 0.20 | 3.53 / 5.90 | 0.758 / 0.944 |

The cascade's structure cuts the entanglement entropy by 40–50% and lowers the bond dimension at 1% accuracy by 10–20%. It does not change the scaling.

**The "jump at zero" (Entry 8).** Exact rank jumps to the maximum at any nonzero intermittency, by the theorem. At a fixed accuracy ε there is a smooth onset: the bond dimension stays at 1 until the bulk weight 1 − ρ^(K/2) exceeds ε². Lognormal, K = 16, centre cut, max 256 (`results_E5_*.json`):

| λ² | bulk weight | exact rank | χ at 10⁻³ | χ at 10⁻² |
|---|---|---|---|---|
| 0 | 0 | 1 | 1 | 1 |
| 10⁻⁹ | 1e-9 | 256 | 1 | 1 |
| 10⁻⁶ | 1e-6 | 256 | 1.2 | 1 |
| 10⁻⁵ | 1e-5 | 256 | 90 | 1 |
| 10⁻⁴ | 1e-4 | 256 | 176 | 1.2 |
| 10⁻³ | 1e-3 | 256 | 218 | 89 |
| 10⁻² | 1e-2 | 256 | 238 | 174 |

The onset sits near λ² ≈ 16ε²/K, far below V1's smallest grid value of 0.01. The practical conclusion is unchanged; the claim that there is no finite threshold holds for exact rank only.

## 5. What this does to the V2 list

| Entry | Status after this check |
|---|---|
| 1. Tree network cross-check | **Closed.** No build needed. Exact rank by theorem; ε-rank exhaustively to K = 16, sampled at K = 20. |
| 2. Other norms (TV, KL, sup) | Open, unchanged. Cheap to run now with `bipartitions.py`. |
| 3. Structure of the spectrum | Largely explained (§4). Quantitative theory of the bulk is open. |
| 4. Other constructions | Exact rank covered by the theorem for any continuous law. ε-rank per construction still empirical. |
| 5. fBm composition | Open, unchanged. |
| 6. Higher K by cross interpolation | **Not feasible as designed.** Cross interpolation builds a low-rank tensor train. If V1 is right, the centre bond at K = 40 is about 10⁶ and a single tensor needs on the order of 10 TB. The method can only succeed where the claim fails. |
| 7. Analytic cross-check | For exact rank, the count is elementary: the number of independent sub-cascades, min(2^k, 2^(K−k)). The ε-rank needs a random-matrix calculation. |
| 8. Jump at zero | **Explained** (§4). |

One thing to watch from V1's own table: at loose tolerance the fraction of the maximum declines slowly with K in every cell from K = 8 on. Binomial p = 0.20 at ε = 10⁻²: 0.887, 0.838, 0.798, 0.758 for K = 8, 12, 16, 20. Entropy grows linearly in K at a rate below the maximum. Whether the growth exponent of the ε-rank is asymptotically below the saturation rate is open. A heuristic suggests it tends to the information dimension D1 times the saturation rate; I have not verified that.

## 6. Corrections to the paper (for a revision; your call)

1. **§4.2, premise.** "A balanced binary TTN with natural qubit ordering measures bond dimension at a *subset* of MPS cuts: at the root … k = 1; at level 2 … k = 2 and k = K − 2" is not correct. The root edge is the centre cut, and most edges are interior blocks that are not chain cuts. The conclusion stands on direct measurement (§2). Suggested replacement: state that the top edge is the centre cut, so the tree inherits the chain's largest bond, and cite the all-edge measurement.
2. **§4.1 and §4.4, "80–93%" at ε = 10⁻².** The data and the Figure 1 caption give 68–84% at K = 20. The 93% figure is the ε = 10⁻³ minimum.
3. **§4.1, "not at any finite threshold".** True for exact rank. At fixed ε the onset is near λ² ≈ 16ε²/K.
4. **§6.3 and §6.4, first bullet.** The chain-versus-tree mismatch is given as "the precise structural reason" for saturation, and a generative-tree network is called the most important open question. Both are answered here: the scale-ordered chain already follows the generative tree, every other ordering is the same or worse, and the reason is independent sub-cascades.
5. **§6.4, second bullet, and §5(iv).** The promised extension to K ≈ 40 by cross interpolation cannot be run if the result holds (Entry 6 above).
6. **Minor.** `measurement.py` computes the ε = 10⁻¹⁰ threshold as total − ε², which float64 cannot resolve. Recomputed from the tail sum, V1's numbers are unchanged (reproduced to two decimals at all four tolerances).
7. **Abstract wording.** "Saturates the maximum … at four accuracy targets" is exact at ε ≤ 10⁻⁶. At 10⁻³ it is 93–97% of the maximum and at 10⁻² it is 68–84%.

## 7. What the result does and does not imply (my reading; please stress-test)

- **(a) Measured.** Exact saturation is generic. The cascade-specific content of V1 is at finite accuracy, where the hierarchy buys 10–20% (§4).
- **(b) Counting argument, not computed here.** The same count binds quantum circuits. A realization with 2^K − 1 truly independent multipliers cannot be prepared with a number of gates polynomial in K either. So incompressibility of a realization does not by itself favour quantum loading over classical.
- **(c) What changes if the multipliers come from a rule.** In the code they come from a seed. Then a classical sampler draws a cell in K steps by walking down the tree, whatever the bond dimension. A quantum circuit that computes each split angle from the node label would prepare the state with resources polynomial in K. That is the Grover–Rudolph construction with the angles supplied by the generating rule instead of by integration. I have not costed it. Herbert's argument is about the cost of supplying those angles, so this is the precise question to put to it.
- **(d) My reading of "reopens the loading layer".** V1 plus this check show that tensor-network representation of a realization is exponentially costly for every chain order and tree. That removes tensor-network contraction as a classical shortcut, and equally removes tensor-network state preparation as a quantum loading route. It does not show that loading is where an advantage could sit. Because a cascade is trivially sampled classically, any advantage would be the usual quadratic one from amplitude estimation, conditional on a rule-based preparation circuit of acceptable cost. That is Part 1's sampling-layer framing. Part 1 §8 anticipated this outcome in these words: "If the resources grow without bound, loading is quantumly hard in the generic Herbert sense and the cascade's self-similarity confers no preparation advantage." The Part 2 abstract and the postscripts read the same outcome more favourably. You may have settled this in the earlier review; I raise it because (b) is a new fact.
- **(e) Which object.** Everything here is one realization. Risk measures average over realizations. Part 1 Q1(b) already lists this as open. The averaged object is where a real representability question remains.

## 8. Limits of this check

- Exhaustive only to K = 16 (3 realizations, 4 cells); K = 20 is sampled (154 balanced splits, 2 cells, 2 realizations).
- Lower bounds on bond dimension only. I did not construct networks, so nothing here says how close a real tree network gets to these bounds.
- Binary trees and chains. Other ansatz families (neural-network states, sparse grids) are covered by the parameter count for exact representation only.
- L2 norm throughout, as in V1.
- §7 is reasoning, not measurement.

## 9. Reproduce

```bash
cd v2/ttn_gate
python3 sanity_tests.py             # the arbitrary-cut measurement itself (product state, planted pair)
python3 reproduce_v1_check.py       # matches V1's sweep file at the centre cut
python3 balanced_tree_edges.py      # §2: all 29 edges of the balanced tree at K=16
python3 run_all_bipartitions.py 12 10 results_E2_all_bipartitions_K12.json          # §3, ~40 s
python3 run_all_bipartitions.py 16 3 results_E2_all_bipartitions_K16.json lognormal:0.01 lognormal:0.3 binomial:0.45 binomial:0.2   # §3, ~20 min
python3 run_sampled_K20.py 150      # §3, ~4 min
python3 record_balanced_cuts_K16.py # data behind fig1, ~5 min
python3 structure_check.py 20 3     # §4: overlap formula and node-mass model
python3 shuffle_control.py 20 3     # §4: cascade vs shuffled copy
python3 small_intermittency.py      # §4: the "jump at zero"
python3 summarize_results.py        # prints the §3 tables from the saved result files
python3 make_figures.py
```

All runs use V1's `cascade.py` and seed protocol unchanged. `bipartitions.py` holds the measurement; its centre-cut output matches V1's sweep file to two decimals. `run_log.txt` holds the console output of every check; re-running the fast ones reproduced the saved result files exactly.
