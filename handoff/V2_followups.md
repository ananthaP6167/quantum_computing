# V2 Followups — Out-of-Scope Observations Worth Pursuing Later

**Purpose.** Items surfaced during V1 PoC execution that are *out-of-scope* for the V1 paper but worth pursuing in a V2 paper or follow-up work. Captured contemporaneously per the end-of-Step-1 working agreement; the discipline is "real-time capture, not retroactive recall."

**Format.** Each entry is dated, with: the observation, why it's out-of-scope-for-V1, and the V2 path.

-----

## Entry 1 — Tree tensor network (TTN) cross-check

**Date observed:** End of Step-2.3 session (Fri 26 May 2026).
**Confirmed:** End of intermittency sweep (Sat 30 May 2026) — the V1 saturation result makes TTN comparison the single most important V2 question.

**Observation.** The cascade is natively a binary tree (each multiplicative step creates two children from one parent). The MPS / tensor-train ansatz used in V1 forces a one-dimensional ordering on this tree, which can artificially inflate bond dimension for tree-structured states. A *tree tensor network* (TTN), shaped to match the cascade's own binary tree, may compress the cascade dramatically more efficiently.

**Why out-of-scope for V1.** Implementing balanced-binary-tree TTN measurement is materially more work than MPS-SVD. The V1 paper is honest about the limitation (one ordering, MPS only) and acknowledges TTN as the natural extension. Adding TTN to V1 would expand timeline by 1-2 weeks minimum.

**V2 path.** Implement the matching balanced-binary-tree TTN; measure its bond dimension at every internal-node cut across the same intermittency grid; report the comparison. The two possible outcomes both yield clean results:
- **TTN also saturates:** the cascade is intrinsically high-entanglement regardless of ansatz → MPS result generalizes → loading-layer question is open in a strong sense.
- **TTN gives polynomial bond dim:** MPS result was an ordering artifact → cascade is efficiently representable in its natural tree basis → classical loading is cheap if you use the right ansatz, and the quantum question moves elsewhere.

Either is publishable. Likely V2 is *primarily* about this question.

-----

## Entry 2 — Alternative L2-norm choices for "accuracy"

**Date observed:** End of Step-2.3 session.

**Observation.** V1 uses the *L2 norm* to define truncation accuracy: bd@ε = min χ such that the L2 distance between the truncated state and the full state is ≤ ε. The choice of L2 is a methodological default rather than a principled one. Other natural choices for representing probability distributions:
- *Total variation* (L1 norm on the masses themselves, not the amplitudes): closer to how quantum-loading errors propagate.
- *Kullback-Leibler divergence*: the natural information-theoretic distance.
- *Sup-norm / L∞*: bounds the worst-case point-wise error.

Different norms could give very different bond-dimension scaling. Worth measuring.

**Why out-of-scope for V1.** L2 is the standard in the tensor-network literature; the V1 result is reported consistently in that norm. Adding alternative norms would require extending the measurement code and re-running the sweep, and the result-set would be harder to interpret without a clear primary headline.

**V2 path.** Repeat the sweep with at least L1 (total variation) and L∞ measurements. Compare bd@ε across norms. If norms give qualitatively different results, that's itself a methodological observation worth publishing.

-----

## Entry 3 — "Rank-full but information-light" as a structural finding

**Date observed:** End of Step-2.3 session.
**Confirmed:** End of intermittency sweep — entropy varies smoothly with intermittency (0.15 to 3.5 nats at K=20) while bond dim saturates uniformly. The pattern is real and consistent.

**Observation.** At every nonzero intermittency, the MPS bond dimension saturates the maximum (rank-full spectrum), but the von Neumann entanglement entropy is much less than the maximum (concentrated weight). This means the cascade's singular value spectrum has a *heavy tail* of small but above-tolerance values, with most of the L2 mass concentrated on the largest few. The cascade is "rank-full but information-light."

**Why out-of-scope for V1.** The V1 paper notes this pattern but treats it as a secondary observation supporting the main result. A focused analysis of the singular-value spectrum's *distribution* (Is it itself multifractal? Power-law? Heavy-tailed in a specific sense?) is a separate line of inquiry.

**V2 path.** Direct investigation of the singular-value spectrum: is it scale-invariant (matching the cascade's own multifractal property)? Does it have a characteristic decay exponent that depends on intermittency? Such a "multifractal-spectrum-of-the-spectrum" finding would be a deeper structural result connecting the cascade's multifractality to its quantum-information-theoretic representation.

-----

## Entry 4 — Alternative cascade constructions

**Date observed:** End of Step-2.3 session.

**Observation.** V1 uses the *conservative cascade with lognormal multipliers via renormalization*: draw two independent lognormal multipliers, then renormalize them to sum to 1. This is a standard but not unique construction. Alternatives:
- *Canonical cascade*: lognormal multipliers without per-step renormalization (total mass conserved only in expectation).
- *Beta-distribution conservative cascade*: draw M from a Beta distribution chosen to match the first two moments of lognormal; set the other child as 1−M.
- *Continuous-cascade variants* (Bacry-Muzy-Delour MRW): not strictly tree-based, harder to compare.

Each may give different MPS bond-dimension behavior.

**Why out-of-scope for V1.** V1 uses one standard construction consistently. Adding alternatives is methodological breadth, not depth. Listed as "future work" in the V1 paper.

**V2 path.** Re-run the same sweep with at least the canonical and Beta-distribution constructions; report whether the saturation finding is construction-independent (likely) or construction-specific (would be surprising and worth knowing).

-----

## Entry 5 — fBm-composition representability

**Date observed:** PoC scoping session (Tue 26 May 2026); deferred throughout.

**Observation.** The full MMAR price process is X(t) = B_H(θ(t)), the composition of a fractional Brownian motion with a multifractal trading time. V1 measures the cascade measure (the multifractal core); the fBm composition is *assumed* not to add representational cost beyond either component, on the basis that fBm is monofractal/Gaussian and well-studied.

**Why out-of-scope for V1.** Measuring tensor-network bond dimension of fBm directly, and verifying the composition behaves as expected, requires substantial additional measurement infrastructure (fBm is continuous-time; need to discretize on a dyadic grid; ordering choices matter).

**V2 path.** Direct measurement of MPS bond dimension for fBm at the same depths; verify the composition behaves as the components' joint structure suggests. If the V1 saturation result holds for the cascade alone, the V2 question is whether the composition *also* saturates (probably) or whether the fBm provides some cancellation (unlikely).

-----

## Entry 6 — QTCI / push to high K

**Date observed:** End of intermittency sweep (Sat 30 May 2026).

**Observation.** V1 reaches K=20 via brute-force SVD. The original Step 3 plan was to extend to K≈40 via tensor cross interpolation (QTCI). With the K=20 saturation result so unambiguous and the γ_fit ≈ γ_sat agreement across all intermittencies, the qualitative conclusion is unlikely to change at higher K. But for asymptotic-claim defensibility — and to detect any "transient saturation" that might soften at very large K — a QTCI extension is still valuable.

**Why out-of-scope for V1.** Implementing/validating QTCI is several sessions of work; the V1 result is clean and complete at K=20, with explicit scope to that depth. Going to K=40 is a robustness check, not a new finding.

**V2 path.** Implement QTCI (via `quimb` or specialist library); re-run the lognormal sweep at K up to 40; confirm the saturation persists. Also useful as the empirical anchor for the QTT-RG analytical cross-check (entry 7).

-----

## Entry 7 — Analytical QTT-RG cross-check

**Date observed:** Scoping (Tue 26 May 2026); QTT-RG paper (arxiv 2507.19069) identified as the framework.

**Observation.** The QTT renormalization-group connection (Tang et al. 2025) precisely matches QTT bond dimension to the number of rescaled couplings generated in coarse-graining steps. Could yield an analytical prediction for cascade bond-dimension scaling — converting our empirical measurement into a theory-experiment confirmation.

**Why out-of-scope for V1.** The empirical result stands on its own; the analytical derivation is a separate (and harder) project.

**V2 path.** Attempt the RG-based derivation: identify the cascade's RG flow, derive the coupling-count formula, compare to measurement. Even a "no clean closed form" result is publishable as a structural observation.

-----

## Entry 8 — Discontinuous transition at intermittency=0+

**Date observed:** End of intermittency sweep (Sat 30 May 2026).

**Observation.** The binomial sweep shows a *discontinuous* jump from bd=1 (at p=0.5 exact) to bd≈966 (at p=0.45, K=20). The lognormal sweep similarly: λ²=0 gives bd=1, λ²=0.01 gives bd=952. The transition occurs at intermittency=0+ — infinitesimal randomness already saturates the spectrum. This is a striking phase-transition-like behavior.

**Why out-of-scope for V1.** V1 reports the saturation finding; the transition itself is at the deterministic-limit boundary and would require a focused study of how the spectrum opens up as intermittency rises from zero (very fine grid of λ² near 0).

**V2 path.** A focused sub-paper or extended-section analysis: how does the singular-value spectrum behave as intermittency goes from 0 to 0+? Is there a non-trivial perturbative regime where bond dim grows continuously before saturating? Connect to phase-transition concepts from many-body physics.

-----

*End of V2 followups (entries 1-8). Append new entries below as observed.*
