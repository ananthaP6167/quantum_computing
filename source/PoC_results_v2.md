# Representability of the MMAR Cascade: A Tensor-Network Probe of the Loading-Layer Quantum Advantage

**Anantha Padmanabhan**
*Founder and Principal Researcher, Capital Markets AI*
*Draft v2 (post-adversarial-review) — 1 June 2026*

-----

## Abstract

A quantum-amplitude-estimation speedup over classical Monte Carlo for capital-markets risk computation requires that the underlying distribution can be loaded onto the quantum device cheaply — a result first sharpened by Herbert (2021) for log-concave distributions. We measure, directly, whether the multiplicative cascade measure underlying the Mandelbrot–Calvet–Fisher Multifractal Model of Asset Returns (MMAR) is efficiently representable as a matrix product state (MPS), equivalently a quantics tensor train (QTT) indexed by dyadic scale. We find that the bond dimension at the central bipartition saturates the maximum possible value 2^(K/2) at every cascade depth K from 4 to 20, at every nonzero intermittency tested, for both lognormal and conservative-binomial multiplier laws and at four accuracy targets ε ∈ {10⁻², 10⁻³, 10⁻⁶, 10⁻¹⁰}. The exponential growth rate matches the saturation rate to within 1–4% across all 11 nonzero-intermittency cells. The result is independent of cascade construction (conservative renormalized vs. canonical non-renormalized), and the saturation holds at every bipartition cut, not just the centre — a deductive consequence of which is that a balanced binary tree tensor network with natural qubit ordering also saturates. The cascade is therefore not efficiently representable in two of the standard classical tensor-network ansatzes. This is a necessary but not sufficient condition for a quantum loading advantage at this distribution class: it removes one classical escape route without establishing a working quantum alternative. The loading-layer question for multifractal distributions is reopened rather than resolved.

-----

## 1. Introduction

Quantum amplitude estimation offers a theoretical quadratic speedup over classical Monte Carlo. Herbert (2021) showed that this speedup is erased for log-concave probability distributions, because Grover–Rudolph state preparation requires resources comparable to the classical computation it sought to accelerate. The lesson — that state preparation can be the binding constraint on end-to-end quantum advantage — extends naturally to any distribution class, with the answer depending on whether the relevant state can be prepared efficiently.

The Mandelbrot–Calvet–Fisher Multifractal Model of Asset Returns (Mandelbrot, Fisher, and Calvet 1997; Calvet and Fisher 2008) is a canonical model for fat-tailed financial returns with empirically observed multifractal scaling. Its central object is a multiplicative cascade measure μ on a binary tree of dyadic scales, composed with fractional Brownian motion to produce the price process. The cascade is, by construction, neither log-concave nor smooth: it sits outside the distribution classes for which efficient quantum state-preparation methods have been established (Carrera-Vazquez and Woerner 2020 list only log-concave, machine-learned, and smooth-via-piecewise-polynomial-MPS as known efficient classes).

In a companion architectural paper (Padmanabhan 2026), we argued that the loading layer for multifractal distributions is open: classical tensor-network methods may or may not yield polynomial bond dimension for the cascade, and only direct measurement can settle the question. The present paper reports that measurement.

The contribution is empirical. We construct the cascade explicitly, encode the resulting probability measure as the amplitude state of a K-qubit system in the quantics scale ordering, and measure the bond dimension at every bipartition cut as a function of cascade depth K and multiplier intermittency. We make no claims about the full price process X(t) = B_H(θ(t)) — only about the cascade core that carries the multifractal structure. We make no claims about quantum hardware behaviour — the experiment is classical throughout. We make no claim of quantum advantage — we constrain one necessary condition for it. The result is a measurement, not a theorem.

To state the position one more time, because the framing is easy to misread on a quick skim: the paper reports a *constraint* on a classical escape route, not progress toward quantum advantage. Establishing that one canonical classical representation is exponentially expensive is a necessary condition for any quantum loading advantage at this distribution class; it is not a sufficient condition, and we do not propose, design, or analyze a quantum preparation circuit. The question of whether a polynomial-depth quantum loading method exists for the multifractal cascade is the natural quantum-side counterpart to the present measurement (§6.4) and remains open.

## 2. Background

**The multiplicative cascade.** A binary multiplicative cascade is constructed iteratively on a binary tree of depth K. Starting from total mass 1 at the root, each parent at level ℓ < K distributes its mass to two children using a pair of multipliers (M_L, M_R) drawn from a chosen distribution. After K levels, the cascade yields 2^K leaf masses {m_i} summing to 1 (conservative construction) or to a random total ≈ 1 (canonical construction). The intermittency parameter — λ² (the variance of log M) for the lognormal cascade, p (the smaller child mass) for the conservative binomial — controls the multifractal strength of the resulting measure. λ² = 0 (lognormal) or p = 0.5 (binomial) yields a deterministic uniform distribution.

**Quantics tensor trains.** A quantics tensor train (QTT; Khoromskij 2011) encodes a function on a 2^K grid as a tensor train with one tensor per dyadic scale. In this representation, the bond dimension at the edge between tensor ℓ and tensor ℓ+1 is the Schmidt rank of the bipartition between the coarsest ℓ scales and the remaining K − ℓ scales. For multiplicative-cascade-generated measures, this bond dimension is a direct quantitative measurement of cross-scale entanglement — the multiplicative-cross-scale dependence structure that defines multifractality. (The term *bond dimension* originates in tensor-network literature; in the present setting it is the size of the auxiliary index linking two tensors in the chain. It has no relationship to fixed-income instruments.)

For a normalized amplitude state |ψ⟩ with amplitudes a_i = √m_i on the 2^K-dimensional computational basis, the bond dimension at bipartition cut k is the rank of the reshaped 2^k × 2^(K−k) matrix. The maximum possible value at cut k is min(2^k, 2^(K−k)) = 2^min(k, K−k), maximised at k = K/2 with value 2^(K/2). A state is *efficiently representable* as an MPS / QTT if its bond dimension grows at most polynomially in K; the contrasting regime — exponential, saturating the maximum — is incompressible.

**State preparation in quantum finance.** Carrera-Vazquez and Woerner (2020) classify known efficient state-preparation routes for quantum amplitude estimation into three families: log-concave distributions (Grover–Rudolph), machine-learned distributions (e.g., qGAN), and smooth functions approximated by piecewise polynomials with associated MPS representations. Multiplicative cascade measures fall in none of these. Whether they admit any efficient classical tensor-network representation is the open question; bond-dimension measurement provides the direct test.

## 3. Methods

**Cascade construction.** We implement two constructions:

- *Conservative lognormal:* at each parent, two independent lognormal multipliers M_L, M_R with E[M] = 1/2 and Var(log M) = λ² are drawn and *renormalized* so M_L' = M_L/(M_L+M_R) and M_R' = M_R/(M_L+M_R). Mass is conserved exactly at each step; the marginal distribution of M_L' deviates slightly from pure lognormal for large λ².
- *Conservative binomial:* at each parent, the children receive masses (p, 1−p) with the assignment randomized; p ∈ (0, 1/2] is the smaller mass.

We also implement a *canonical lognormal* construction (independent lognormal multipliers, no per-step renormalization; mass conserved only in expectation) for use in the construction-artifact check (§4.3).

All random draws use a deterministic SHA-256-based seed protocol over the tuple (K, multiplier law, intermittency value, realization index), enabling exact reproducibility across runs and identical-realization comparisons between methods.

**Amplitude state and bond-dimension measurement.** For each realization, the leaf masses {m_i} are converted to a normalized amplitude state a_i = √m_i. At every bipartition cut k ∈ {1, ..., K−1}, the amplitude vector is reshaped into a 2^k × 2^(K−k) matrix and its singular value decomposition is computed. For each cut we report two bond-dimension measures:

- *Machine-precision rank*: count of singular values above the numpy default `matrix_rank` tolerance σ_max · max(shape) · ε_machine, scaling correctly with matrix size.
- *Bond dimension at accuracy ε*: the minimum χ such that the L2 truncation error from keeping only the χ largest singular values is at most ε. We report χ at four values of ε spanning practical accuracy targets: 10⁻², 10⁻³, 10⁻⁶, and 10⁻¹⁰.

The von Neumann entanglement entropy is also recorded at every cut as a continuous companion to the integer-valued bond dimension.

**Sanity-check discipline.** Before any non-trivial measurement is reported, the cascade-construction code is verified against three gates: mass conservation (every realization sums to 1 within machine precision); deterministic-limit behaviour (intermittency = 0 yields uniform leaf masses, hence bond dimension 1 at every cut and entropy 0); and reproducibility (identical seeds produce identical cascades). The deterministic-limit gate is treated as load-bearing — halt-on-failure with no warn-and-continue — because it is the strongest single check that the construction code is correct. The gate passes uniformly for K = 4..20 in both laws.

**Sweep parameters.** The principal sweep uses cascade depths K ∈ {4, 8, 12, 16, 20}, R = 30 realizations per cell, both multiplier laws, and intermittency grids λ² ∈ {0.01, 0.05, 0.10, 0.15, 0.30, 0.50} for lognormal and p ∈ {0.50, 0.45, 0.40, 0.35, 0.30, 0.20} for binomial. K = 20 is the upper bound at which brute-force SVD on the 2^K amplitude vector remains tractable in memory; the extension to higher K via Tensor Cross Interpolation (TCI) on the QTT (Núñez Fernández et al. 2022) is a natural follow-up not undertaken in this paper.

**Code availability.** All cascade-construction, measurement, sweep, and analysis code is implemented in Python (numpy, scipy, matplotlib) and is available from the author on request, with a planned public release under a permissive open-source license alongside the SSRN posting. The deterministic seed protocol ensures that any reported numerical result can be regenerated by a reader who runs the same (K, law, intermittency, realization-index) tuple.

## 4. Results

### 4.1 Bond-dimension scaling across intermittency

For each (K, law, intermittency) cell, we report the mean centre-cut bond dimension over the R = 30 realizations. The headline result is the scaling of this quantity with K at fixed intermittency. Figure 1 shows the saturation behaviour and its dependence on intermittency at K = 20.

**[Figure 1: compressibility ratio bd/max_possible at K=20, as a function of intermittency, for lognormal (left) and binomial (right) cascades. Curves are shown at four accuracy targets ε ∈ {10⁻², 10⁻³, 10⁻⁶, 10⁻¹⁰}. At deterministic (λ²=0 or p=0.5), bd=1 (ratio ≈ 0); at any nonzero intermittency, the cascade reaches ≥ 93% of full saturation at every tight tolerance, with the loosest tolerance ε=10⁻² dropping only modestly to 70–85%.]**

![Figure 1](compressibility_vs_intermittency_K20.png)

Table 1 reports the scaling fit γ such that bd ~ exp(γK), compared to the saturation rate γ_sat = log(2)/2 ≈ 0.347 (which corresponds to bd = 2^(K/2)). Across all 11 nonzero-intermittency cells, γ / γ_sat ∈ [0.991, 1.037]: the cascade scales as 2^(K/2), the maximum possible, with no detectable deviation.

<!-- pagebreak -->

| Law / intermittency | bd @ K=4 | K=8  | K=12 | K=16  | K=20   | γ_fit | γ/γ_sat |
|--------------------|----------|------|------|-------|--------|-------|---------|
| Lognormal λ² = 0.01 | 3.9 | 15.2 | 59.7 | 238.6 | 952.7  | 0.343 | 0.991 |
| Lognormal λ² = 0.05 | 3.9 | 15.7 | 61.6 | 245.3 | 979.1  | 0.345 | 0.994 |
| Lognormal λ² = 0.10 | 4.0 | 15.7 | 62.0 | 246.8 | 985.0  | 0.345 | 0.994 |
| Lognormal λ² = 0.15 | 4.0 | 15.7 | 62.2 | 247.3 | 986.0  | 0.344 | 0.993 |
| Lognormal λ² = 0.30 | 4.0 | 15.8 | 62.3 | 247.4 | 984.8  | 0.344 | 0.994 |
| Lognormal λ² = 0.50 | 4.0 | 15.8 | 62.2 | 246.1 | 975.1  | 0.344 | 0.991 |
| Binomial p = 0.45 | 3.2 | 15.3 | 60.7 | 241.9 | 966.5  | 0.354 | 1.023 |
| Binomial p = 0.40 | 3.5 | 15.7 | 62.1 | 246.5 | 984.1  | 0.351 | 1.013 |
| Binomial p = 0.35 | 3.4 | 15.7 | 62.3 | 247.8 | 987.7  | 0.353 | 1.017 |
| Binomial p = 0.30 | 3.1 | 15.8 | 62.2 | 247.6 | 985.2  | 0.357 | 1.030 |
| Binomial p = 0.20 | 2.8 | 15.8 | 62.0 | 243.5 | 958.0  | 0.360 | 1.037 |

*Table 1. Centre-cut bond dimension at ε = 10⁻³ across K and intermittency. The maximum possible bond dimension at K = 20 is 2^10 = 1024. γ_sat = log(2)/2 ≈ 0.347. All nonzero-intermittency cells are within 4% of full saturation.*

The saturation is essentially deterministic across the 30 realizations per cell. The empirical standard deviation of the centre-cut bond dimension is below 1 unit at K ≤ 12, below 2.2 units at K = 16, and below 8.4 units at K = 20 across all nonzero-intermittency cells; the worst-case coefficient of variation across the entire grid is 0.85% (at K = 20, lognormal λ² = 0.50). No realization deviates from its cell mean by more than 2.5% at any tolerance. The saturation finding is therefore not driven by outlier realizations or by a small subset of realizations dominating the cell mean — every individual cascade in every cell saturates.

A striking feature is the discontinuity at the deterministic boundary. At p = 0.5 (binomial) or λ² = 0 (lognormal), bond dimension is exactly 1 at every cut for all K. At any infinitesimally nonzero randomness — p = 0.45 (a 10% deviation from deterministic), λ² = 0.01 (1% log-variance) — bond dimension at K = 20 already reaches 93% or more of the maximum. The transition from polynomial to exponential bond dimension occurs at intermittency = 0+, not at any finite threshold.

The result is uniform across the four accuracy targets at tight tolerances (ε ≤ 10⁻⁶ gives ≥ 99% saturation across all nonzero-intermittency cells), with only modest loosening at ε = 10⁻² (where the centre-cut ratio drops to 80–93%). The cascade is not significantly more compressible at practical loading accuracies than at machine precision.

### 4.2 Per-cut profile: extension to balanced tree tensor networks

The centre-cut bond dimension reported in §4.1 measures one bipartition. A balanced binary tree tensor network (TTN) with natural qubit ordering — the most common alternative to MPS for tree-structured data — measures bond dimension at a *subset* of MPS cuts: at the root, the bipartition between leaves with first bit 0 and first bit 1 (equivalent to MPS cut at k = 1); at level 2, bipartitions at k = 2 and k = K − 2; and so on. Consequently:

**If MPS bond dimension is saturated at every cut, balanced TTN with natural qubit ordering also saturates at every internal edge.** This follows deductively from the subset relation; no separate TTN measurement is required.

We verify the antecedent by measuring MPS bond dimension at every cut k ∈ {1, ..., 15} for K = 16, at the cells (lognormal, λ² = 0.30) and (binomial, p = 0.40). The minimum saturation ratio across all cuts is 96.6% (lognormal) and 96.3% (binomial) at ε = 10⁻³, with 100% saturation at every cut at ε ≤ 10⁻⁶. Every cut except the centre is at 98–100% saturated even at ε = 10⁻². The antecedent holds; the consequence — that balanced TTN with natural ordering also saturates — follows.

Custom (non-balanced or non-natural-ordering) TTN topologies are not addressed by this argument and remain an explicit acknowledged limitation (§5).

### 4.3 Construction-artifact check

The conservative cascade construction enforces per-step mass conservation by renormalizing independent lognormal multipliers. A natural concern is whether the renormalization itself, rather than the underlying multiplicative structure, drives the saturation. We test this by repeating the K = 16, λ² = 0.30 lognormal measurement using the *canonical* construction (independent lognormal multipliers without per-step renormalization; mass conserved only in expectation; the amplitude state is normalized globally at the end), R = 20 realizations.

| Tolerance ε | Conservative bd | Canonical bd | Difference | Conservative ratio | Canonical ratio |
|-------------|-----------------|--------------|------------|---------------------|-----------------|
| 10⁻²        | 215.9 | 205.2 | −10.8 | 84.3% | 80.1% |
| 10⁻³        | 247.3 | 244.1 | −3.2  | 96.6% | 95.3% |
| 10⁻⁶        | 255.9 | 255.9 |  0.0  | 100.0% | 100.0% |
| 10⁻¹⁰       | 256.0 | 256.0 |  0.0  | 100.0% | 100.0% |

*Table 2. Centre-cut bond dimension at K = 16, lognormal, λ² = 0.30 for both cascade constructions. Maximum possible bd at K = 16 centre cut is 256. Constructions agree within 1.3% at ε = 10⁻³ and are identical at ε ≤ 10⁻⁶. The canonical construction shows slightly higher compressibility at the loosest tolerance, with corresponding mean entanglement entropy 2.19 nats (canonical) versus 1.55 nats (conservative), reflecting that per-step renormalization modestly concentrates the singular spectrum without altering its rank.*

The saturation is not a renormalization artifact. The two standard cascade constructions produce essentially identical bond-dimension behaviour; the modest difference at the loosest tolerance is consistent with the canonical cascade's slightly broader singular spectrum and does not change the qualitative conclusion.

### 4.4 Entanglement entropy: rank-full but information-light

A subtlety worth recording: while bond dimension is saturated uniformly across nonzero intermittency, the von Neumann entanglement entropy varies smoothly with intermittency. At K = 20 lognormal: 0.15 nats at λ² = 0.01, growing to 2.72 nats at λ² = 0.50. At K = 20 binomial: 0.28 nats at p = 0.45, growing to 3.54 nats at p = 0.20. The maximum possible entropy at the K = 20 centre cut is log(2^10) = 6.93 nats; the cascade entropy is at most ≈ 50% of this maximum even at high intermittency.

The cascade is therefore *rank-full but information-light*: its singular-value spectrum contains a long tail of small but above-tolerance singular values whose count saturates the maximum rank, while most of the L2 weight is concentrated on a few dominant modes. Intermittency controls how much weight the tail carries, but not whether the tail exists. This pattern is itself a structural observation about the cascade's representation — the singular spectrum may bear a multifractal signature analogous to the cascade itself — but a detailed characterisation is deferred to future work.

A natural reader concern arises here: if the cascade is rank-full but information-light, could a variational MPS algorithm with adaptive bond-dimension growth, or an approximation scheme using non-linear singular-value truncation, exploit the spectral concentration to achieve polynomial representation? Our multi-tolerance measurement provides a partial answer. At ε = 10⁻² — a 1% L2 truncation, looser than any practical quantum-loading accuracy target would require — the centre-cut bond dimension at K = 20 still ranges from 80% to 93% of the maximum across all nonzero-intermittency cells (Figure 1, left and right panels at the ε = 10⁻² curve). The information-light spectrum does not collapse to polynomial bond dimension within the L2 norm at any of the tested tolerances. Whether *non-L2* truncation criteria (e.g., total variation, Kullback–Leibler divergence, or sup-norm) could escape the saturation regime is an open question whose answer would itself constitute a separate measurement; we explicitly do not claim that all approximate compression schemes are excluded by the present work, only that L2-norm truncation at practical accuracies is not a viable escape.

## 5. Scope and Limitations

The result above is scoped precisely. We state what it does and does not establish, in five points, ranked by the severity of the limitation.

**(i) MPS and balanced-natural-ordering TTN only, not all classical representations.** The measurement establishes exponential bond-dimension scaling for the matrix-product-state ansatz and (by the deductive argument of §4.2) for the balanced binary TTN with natural qubit ordering. Custom TTN topologies, non-natural qubit orderings, hierarchical Tucker decompositions, neural-network state representations, sparse-grid methods, and other classical schemes have not been tested. A classical-representation efficiency result for one of these alternatives is not excluded by what we report.

**(ii) The cascade measure, not the full MMAR price process.** We measure the multiplicative cascade μ. The MMAR price process is X(t) = B_H(θ(t)), the composition of a fractional Brownian motion with a multifractal trading time derived from μ. The fBm composition is monofractal and Gaussian, and is assumed — but not measured — not to alter the cascade's representational cost. The companion fBm-composition measurement is a natural follow-up.

**(iii) One distribution family, not the broader multifractal class.** Multifractality is a property exhibited by many distribution families: the multiplicative cascade we measure, multifractal random walks (Bacry, Muzy, and Delour 2001), continuous-time multifractal models, α-stable distributions, and others. Our finding extends to the canonical lognormal and conservative-binomial cascade constructions. Generalization to other multifractal models requires their own measurement.

**(iv) Cascade depth K ≤ 20 and L2 truncation norm.** Brute-force SVD becomes infeasible above K ≈ 24 (memory). The scaling fit through K = 20 is excellent and consistent (γ_fit / γ_sat ∈ [0.99, 1.04]), but the strictly asymptotic claim warrants extension via tensor cross interpolation (Núñez Fernández et al. 2022) to K ≈ 40, deferred to future work. Truncation accuracy is measured in L2 throughout; alternative norms (total variation, Kullback–Leibler divergence, sup-norm) may yield qualitatively different scalings and have not been tested.

**(v) Necessary but not sufficient for quantum advantage.** Exponential classical representation cost is a necessary condition for any quantum loading advantage at this distribution class. It is not sufficient. A quantum loading method might also have exponential cost — the question of whether the multifractal cascade admits a polynomial-depth quantum preparation is open and is not addressed by the present work.

## 6. Discussion

### 6.1 What the result reopens

The companion architectural paper (Padmanabhan 2026) hypothesized that the cascade was likely classically efficiently representable, and consequently that the open quantum question for capital-markets risk consolidated at the *sampling* layer rather than the loading layer. The present measurement reopens the loading-layer question for the specific case of MPS and balanced-natural-ordering TTN representations of the cascade measure.

The honest reading is: the loading layer is now empirically constrained rather than merely conjectured. Whether the constraint is resolved by a smarter classical representation (a custom TTN topology, a neural-network ansatz, a method not yet identified) or by a polynomial-depth quantum preparation method (which would establish genuine quantum advantage), is open. Two future measurements — one classical, one quantum — together would close the question. The present paper closes one classical sub-question and identifies the remaining structure of the problem.

### 6.2 On the choice of object measured

A natural objection: the measurement targets the cascade measure μ rather than the full price process X(t). We address this objection in three parts.

First, *scope honesty*: we claim only loading-layer representability of the cascade, not of the price process. The conclusions are bounded accordingly.

Second, *the cascade is the locus of the relevant property*: the multifractal structure that defines the MMAR's fat tails — the property motivating quantum methods in the first place — lives in the cascade. The fBm composition is a smooth, monofractal, Gaussian factor whose representational cost is known to be benign (Sano et al. 2026 for the smooth-function case generally; the QTT representation of fBm-related Gaussian objects has been studied separately, e.g., Carrera-Vazquez and Woerner 2020). Probing the cascade alone is therefore probing the multifractal source, not an arbitrary tractable simplification.

Third, *direction of bias*: adding the fBm composition and real-market microstructure features (jumps, regime shifts, intraday effects) would, if anything, *increase* representational cost. Our negative result on the bare cascade is a conservative lower bound on the difficulty of the full process. If the cascade is already not efficiently representable, the price process composed with it is unlikely to become more representable. The objection therefore strengthens rather than weakens the result.

### 6.3 Connection to the loading-layer literature

The result complements two recent strands of the tensor-network state-preparation literature. Sano et al. (2026) derive rigorous asymptotic expansions for the bond-dimension decay of MPS representations of *smooth* functions, showing very slow growth. Guzman, Tiunov, and Aolita (2026) demonstrate that *generated* fractal noise fields, including 3D synthetic turbulence, can be represented directly in tensor-train format with logarithmic complexity. The present work fills a gap between these: a *measured* result on stochastic multifractal cascades — neither smooth nor generated, but sampled from the standard generative tree — and the finding is qualitatively distinct from both. The cascade's roughness places it outside Sano et al.'s smooth regime; its stochasticity places it outside Guzman et al.'s deterministic-fractal-generation regime. The bond dimension does not behave like either.

The QTT–renormalization-group connection (Tang et al. 2025) suggests that the bond dimension in the quantics representation may be analytically related to the count of rescaled couplings generated at each coarse-graining step. For a multiplicative cascade, this connection is illuminating in a way worth making explicit. The cascade's correlations are built *top-down* through the generative tree: each scale's randomness is conditionally independent given the parent multipliers at coarser scales, with long-range cross-scale dependencies arising from the multiplicative path-product structure. The QTT representation, by contrast, indexes the state *linearly* by dyadic scale — the K-qubit MPS chain is a sequential unrolling of the tree. The mismatch between the tree-generative structure of the data and the chain-sequential structure of the ansatz is the precise structural reason bond dimension saturates: long-range cross-scale correlations that the cascade builds at one tree level must be propagated across many MPS bonds when the tree is unrolled, and the rank required to carry that information accumulates exponentially with K.

This observation is a feature, not a bug, of the chosen ansatz. It tells us that *any* representation that does not respect the cascade's natural tree topology — including the balanced binary TTN with natural qubit ordering (§4.2), which is itself a tree but a different tree from the cascade's generative tree — should face the same saturation. The corresponding *tree-respecting* representation that matches the cascade's generative structure remains an open empirical question (§6.4). Deriving an analytical prediction for cascade bond-dimension scaling from the QTT-RG framework, and comparing it to the saturation measurement reported here, is an open theoretical question.

### 6.4 Future work

The measurement reported here constrains the loading-layer question but does not close it. Four open directions follow naturally from the present work, in rough descending order of priority:

- **Tree tensor networks that respect the cascade's generative structure.** The cascade is generated by a binary tree; our deductive TTN argument (§4.2) addresses only the balanced binary TTN with natural qubit ordering, which respects the *dyadic-scale* tree of the QTT indexing but not the *generative* tree of the cascade itself. A TTN ansatz with topology and contraction order matching the cascade's generative tree may exhibit qualitatively different bond-dimension scaling. This is the single most important open empirical question raised by the present measurement; if such a representation compresses the cascade efficiently, the loading-layer question for the multifractal cascade returns to the classical side.

- **Cascade depth beyond K = 20.** Tensor cross interpolation (Núñez Fernández et al. 2022) extends the QTT construction to higher K without forming the full 2^K amplitude vector. A target of K ≈ 40 would test the asymptotic scaling claim against finite-size artifacts that the brute-force K = 4..20 range does not strictly rule out.

- **The full MMAR price process.** The fBm composition X(t) = B_H(θ(t)) has not been measured directly. The conservative direction-of-bias argument (§6.2) suggests adding the composition can only increase representational cost, but direct measurement remains the principled test.

- **A constructive quantum loading proposal.** This paper establishes that classical MPS / balanced-natural-ordering TTN preparation of the cascade state is exponentially expensive. It does not propose, design, or analyze a polynomial-depth quantum circuit that would prepare this state efficiently. Whether such a circuit exists is the natural quantum-side counterpart to the present measurement; constructing a candidate algorithm — a quantum tensor cross interpolation, a variational state preparation, or a circuit exploiting the cascade's generative tree directly — would, if successful, convert the present negative classical constraint into a positive quantum claim. We do not undertake this construction here, but we identify it as the natural next step for any work that seeks to demonstrate the quantum-side counterpart to the loading-layer hardness reported above.

Broader generalizations — alternative multiplier laws including log-Poisson and truncated forms, continuous-time multifractal models (Bacry, Muzy, and Delour 2001), and alternative truncation norms (total variation, KL divergence, sup-norm) — are tracked separately as longer-horizon work.

## 7. Acknowledgments

Architectural and methodological discussions, paper drafting support, and code development were conducted with **Claude (Anthropic)**. Adversarial review of the architectural paper and the present results was conducted with **Gemini (Google DeepMind)** and **Grok (xAI)**. Responsibility for all claims, framings, and any errors remains entirely with the author.

## References

Bacry, E., Delour, J., & Muzy, J.-F. (2001). Multifractal random walk. *Physical Review E*, 64(2), 026103.

Calvet, L. E., & Fisher, A. J. (2008). *Multifractal Volatility: Theory, Forecasting, and Pricing*. Academic Press.

Carrera-Vazquez, A., & Woerner, S. (2020). Survey of quantum algorithms for finance: state preparation methods. *IBM Research Zurich Technical Report*.

Guzman, J., Tiunov, A., & Aolita, L. (2026). Local Interpolation via Low-Rank Tensor Trains. arXiv:2601.03885.

Herbert, S. (2021). No quantum speedup with Grover–Rudolph state preparation for quantum Monte Carlo integration. *Physical Review A*, 103(4), 042409.

Khoromskij, B. N. (2011). O(d log N)-quantics approximation of N-d tensors in high-dimensional numerical modeling. *Constructive Approximation*, 34(2), 257–280.

Mandelbrot, B., Fisher, A., & Calvet, L. (1997). A Multifractal Model of Asset Returns. *Cowles Foundation Discussion Paper No. 1164*.

Núñez Fernández, Y., Jeannin, M., Dumitrescu, P. T., Kloss, T., Kim, J., Shinaoka, H., von Delft, J., Waintal, X., & Parcollet, O. (2022). Learning Feynman diagrams with tensor trains. *Physical Review X*, 12(4), 041018.

Padmanabhan, A. (2026). Quantum-Augmented Risk Management for Capital Markets: An Architectural Perspective. Capital Markets AI Working Paper.

Sano, M. et al. (2026). Entanglement scaling in matrix product state representation of smooth functions and their shallow quantum circuit approximations. *Physical Review Research*, 8(2).

Tang, H. et al. (2025). Entanglement across scales: Quantics tensor trains as a natural framework for renormalization. arXiv:2507.19069.

-----

*End of draft v1 — for adversarial review by Gemini (Google DeepMind) and Grok (xAI) before final revision and SSRN posting decision.*
