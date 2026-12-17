# Literature check: has the MMAR loading question been answered?

**Date:** 2026-12-16 · **Branch:** `v2-ttn-gate` (for review) · **Method:** web searches and reading of abstracts and, where reachable, paper text. Summaries below are my paraphrases; several pages were truncated, so each key claim should be confirmed against the paper before it is cited. A search finding nothing is not proof that nothing exists.

## Answer

1. **For MMAR or multifractal cascades specifically: no.** I found no paper that builds or costs a quantum loading circuit for MMAR, the Markov-switching multifractal, the multifractal random walk, or a multiplicative cascade. The only hit combining MMAR with quantum loading is SSRN 6874958 itself.
2. **For the general method: largely yes, and it changes the V2 question.** Herbert's own discussion section says his no-go depends on the loading integrals being estimated by classical Monte Carlo, and that when they can be computed analytically the quadratic advantage holds. A cascade's bin masses are known exactly from its multipliers. So "does MMAR escape Herbert's result?" is, in principle, already answered by Herbert: yes.
3. **What is still open is cost.** The field's working route for model-defined distributions is to load simple random numbers and compute the model coherently. Its resource estimates exist only for log-normal models. Nobody appears to have done that estimate for MMAR.
4. **For V1's measurement: no direct precedent found**, but there is adjacent work it should cite, and one line of classical work that competes with the quantum case.

## 1. MMAR-specific work

Nothing found beyond SSRN 6874958.

Nearest neighbour: **Thaksakronwong and Miyamoto (2026)**, quantum algorithms to amplitude-encode a correlated Gaussian vector and its exponential, aimed at rough volatility (the rough Bergomi variance process). They describe it as the first quantum framework for amplitude encoding of exponentiated Gaussian processes. Costs are polynomial in the number of time steps and rest on an assumed fast data loader. Rough volatility is a close relative of multifractal volatility, so this is the paper a V2 would be compared with first.

A 2026 review of quantum computing in finance (arXiv 2604.08180) treats loading as the dominant cost and discusses log-normal marginals, table loading and arithmetic circuits. In the part I could read it does not mention fat-tailed, multifractal or rough models.

## 2. Rule-based loading and the reach of Herbert's result

| Source | What it establishes |
|---|---|
| Grover and Rudolph (2002) | The condition for their method is that the density is *efficiently integrable*. Log-concave is given as an example, not as the requirement. |
| Herbert (2021) | No speedup for analytically defined log-concave distributions **when the Grover–Rudolph integrals are estimated by classical Monte Carlo**: the error in the first rotation angle shrinks only at the classical Monte Carlo rate and becomes the bottleneck. The discussion section adds that when the integral of p(x) is analytically computable, no classical Monte Carlo is needed and the quadratic advantage holds. It also notes circuit depth grows with accuracy and that other preparation methods may keep the speedup. |
| Chakrabarti et al. (2021), Goldman Sachs and IBM | "Grover-Rudolph methods are not applicable in practice." Introduces the re-parameterization method: the path is a function of independent Gaussians, so load those and compute the path with quantum arithmetic. Estimate for advantage: about 8k logical qubits, T-depth 54 million, run in about a second. Geometric Brownian motion only. |
| Stamatopoulos and Zeng (2024) | Quantum signal processing to avoid arithmetic. About 4.7k logical qubits and 10⁹ T-gates at a 45 MHz logical clock rate. |
| An et al. (2021) | Quadratic speedup for multilevel Monte Carlo on stochastic differential equations, including local volatility models. |
| Herbert (2022) | Fourier-series method that keeps the full quadratic advantage with no quantum arithmetic. |
| Sun et al. (arXiv 2021); Pagni et al. (2026) | An arbitrary n-qubit state needs a circuit of size about 2^n. Depth can be made small only by spending exponentially many extra qubits. This is the counting limit in the findings note, with the refinement that it constrains total resources, not depth alone. |

Reading: for a distribution defined by a model, the established approach is not to "load the distribution" at all. It loads independent simple random numbers and computes the model. A cascade is exactly such a function of independent multipliers. Doing this puts all the model's randomness in the quantum register, so it also handles the average over realizations, which is the object risk measures need.

## 3. Tensor-network compressibility: precedent for V1

No paper found that measures the bond dimension of a random multiplicative cascade.

Adjacent work:

- **Turbulent fields do compress.** Gourianov et al. (2022) find limited correlations between length scales in Navier–Stokes solutions and exploit them with tensor networks. Hölscher et al. (2025) derive a bond dimension that grows only polynomially in 1/ε for turbulent velocity fields. These are solutions of a deterministic equation with a decaying energy spectrum, not random measures with fresh randomness at every scale. V2 should explain the contrast, since a reader from this field will ask.
- **Distributions over outcomes compress even when realizations do not.** Gourianov et al. (2025) compress the joint probability density of a turbulent reacting flow by about 10⁶ in memory. Rodríguez-Aldavero and García-Ripoll (2026) compress characteristic functions of weighted sums of lognormal and Bernoulli variables as tensor trains and compute VaR and Expected Shortfall from them. The second is classical, aimed at financial risk, and is a direct classical competitor for the averaged object.
- **Entanglement of multifractal states is a studied topic.** Giraud, Martin and Georgeot (arXiv 2008) relate the entanglement entropy of random vectors, read as qubit states, to their multifractal exponents. De Tomasi and Khaymovich (2020) find entropy proportional to the fractal dimension for small dimension, saturating at the random-state value above a threshold. Neither uses cascades arranged by scale, but the link between fractal dimension and entanglement is established and should be cited where the findings note discusses the spectrum.

## 4. What this means for V2 (my reading)

- The MMAR question is unclaimed, as far as these searches show.
- The framing "does MMAR escape Herbert's no-go" should be dropped. Herbert's paper already grants the escape in principle for exactly integrable cases.
- A V2 that the field would recognise is a **resource estimate for coherent MMAR generation**, in the form of Chakrabarti et al.: logical qubits, T-count and clock rate, set beside the log-normal benchmarks above. This is also where the Goldman-type claim is decided, since that claim is about resource counts.
- V1 plus the all-splits check become the classical half: tensor networks do not shortcut a realization. The honest counterweight is that they do compress distributions, and that line of classical work is active.

Context on the Goldman position: Bloomberg (26 April 2026) reported that Goldman wound down its quantum team after internal work suggested a key portfolio problem would need at least 8 million logical qubits, against fewer than 100 today, while JPMorgan kept a team of more than 50. That concerns a portfolio problem, not Monte Carlo risk.

## Sources

- Herbert (2021), The Problem with Grover-Rudolph State Preparation for Quantum Monte-Carlo: https://arxiv.org/abs/2101.02240
- Grover and Rudolph (2002): https://arxiv.org/abs/quant-ph/0208112
- Chakrabarti et al. (2021), A Threshold for Quantum Advantage in Derivative Pricing: https://arxiv.org/abs/2012.03819
- Stamatopoulos and Zeng (2024), Derivative Pricing using Quantum Signal Processing: https://arxiv.org/abs/2307.14310v2
- An et al. (2021), Quantum-accelerated multilevel Monte Carlo: https://arxiv.org/abs/2012.06283
- Herbert (2022), Quantum Monte-Carlo Integration: The Full Advantage in Minimal Circuit Depth: https://arxiv.org/abs/2105.09100v3
- Thaksakronwong and Miyamoto (2026), rough volatility encoding: https://arxiv.org/abs/2604.22463
- Quantum Computing for Financial Transformation, review (2026): https://arxiv.org/pdf/2604.08180
- Intallura et al., survey of quantum Monte Carlo integration: https://arxiv.org/abs/2303.04945
- Sun et al., Asymptotically Optimal Circuit Depth for Quantum State Preparation: https://www.arxiv.org/abs/2108.06150
- Pagni et al. (2026), Fast quantum amplitude encoding of typical classical data: https://link.springer.com/article/10.1140/epjqt/s40507-026-00473-3
- Gourianov et al. (2022), A Quantum Inspired Approach to Exploit Turbulence Structures: https://arxiv.org/abs/2106.05782
- Hölscher et al. (2025), Quantum-Inspired Fluid Simulation of 2D Turbulence: https://arxiv.org/abs/2406.17823
- Gourianov et al. (2025), Tensor networks enable the calculation of turbulence probability distributions: https://arxiv.org/abs/2407.09169v2
- Rodríguez-Aldavero and García-Ripoll (2026), tensor-network Fourier methods for aggregate distributions: https://arxiv.org/html/2603.23106
- Giraud, Martin and Georgeot (arXiv 2008), Entropy of entanglement and multifractal exponents for random states: https://www.arxiv.org/abs/0807.3716
- De Tomasi and Khaymovich (2020), Multifractality meets entanglement: https://ar5iv.labs.arxiv.org/html/2001.03173
- Núñez Fernández et al., tensor cross interpolation: https://arxiv.org/pdf/2407.02454v3
- Bloomberg on Goldman and JPMorgan (26 April 2026): https://www.bloomberg.com/news/features/2026-04-26/wall-street-s-quantum-computing-divide-goldman-retreats-jpmorgan-invests
- Same story, Yahoo Finance: https://finance.yahoo.com/sectors/technology/articles/goldman-pulls-back-8-million-185000531.html
- SSRN 6874958: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6874958
