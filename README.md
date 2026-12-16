# Quantum-Augmented Risk Management — Tensor-Network Representability of Multifractal Cascades

Supporting code, data, and papers for the empirical measurement of whether the
multifractal cascade underlying the Multifractal Model of Asset Returns (MMAR) is
efficiently representable as a matrix product state (MPS) / quantics tensor train (QTT).

**SSRN:** [paper 6874958](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6874958) —
*Quantum-Augmented Risk Management for Capital Markets: An Architectural Perspective and
Empirical Loading-Layer Measurement*.

**Author:** Anantha Padmanabhan, Capital Markets AI —
[capmarkets-ai.com/quantum-computing](https://capmarkets-ai.com/quantum-computing/)

---

## Headline result

Bond dimension of the MPS representation of the multiplicative cascade **saturates the
maximum possible value 2^(K/2)** at every nonzero intermittency tested, at every cascade
depth up to K = 20, for both lognormal and conservative-binomial multiplier laws, at every
accuracy tolerance ε ∈ {10⁻², 10⁻³, 10⁻⁶, 10⁻¹⁰}. The result holds at every bipartition cut
(a deductive consequence of which is that the balanced binary tree tensor network with
natural qubit ordering also saturates), and is independent of cascade construction
(conservative-renormalized vs. canonical non-renormalized agree within 1.3% at ε = 10⁻³).

![Bond-dimension saturation vs. intermittency at K=20, lognormal (left) and binomial (right)](paper/figures/compressibility_vs_intermittency_K20.png)

*Compressibility (bond dimension ÷ maximum possible) vs. intermittency at K = 20. At tight
tolerances the ratio sits at ~1 across the whole intermittency range — the spectrum is saturated.*

### What it means — and what it does not

The cascade is **not efficiently classically representable** under the ansatzes tested, which
**reopens the loading-layer question** as a candidate location for quantum advantage (the prior
architectural expectation was that the cascade was likely classically simulable at loading).

This is a **necessary but not sufficient** condition for a quantum loading advantage: it removes
one classical escape route without establishing a working quantum alternative. **No
quantum-advantage claim is made.** Scope is explicitly bounded to MPS and balanced-natural-ordering
TTN representations of the cascade measure μ (not the full MMAR price process X(t) = B_H(θ(t))),
the canonical lognormal and conservative-binomial constructions, cascade depths K ≤ 20, and the
L2 truncation norm. See the paper's scope-and-limitations section for the full accounting.

---

## Repository layout

```
code/                         Measurement implementation (Python; numpy, scipy, matplotlib)
  cascade.py                  Multiplicative-cascade construction; SHA-256 deterministic seeds
  measurement.py              Amplitude-state construction and bond-dimension / entropy measurement via SVD
  per_cut_check.py            Per-cut MPS saturation profile (the deductive TTN argument)
  construction_artifact_check.py   Conservative-vs-canonical cascade cross-check
  intermittency_sweep_runner.py    Incremental, resumable sweep driver
  intermittency_analyze.py    Analysis / plotting of the sweep results
  tests/
    test_cascade.py           Cascade sanity gates (mass conservation, deterministic limit, seed stability)
    test_measurement.py       Bond-dimension / entropy sanity gates
data/
  intermittency_sweep.jsonl   Canonical sweep results (60 cells × 30 realizations = 1800 cascade realizations)
build/
  assemble_combined.py        Combines the architectural (Part 1) and PoC (Part 2) sources into one document
  build_poc_doc.js            Markdown → DOCX converter used in the document pipeline
paper/
  quantum_full_paper.pdf          Combined paper, 55pp (Part 1 architectural perspective + Part 2 PoC measurement; SSRN 6874958)
  quantum_executive_summary.pdf   Executive summary, 7pp (includes the PoC-results loading-layer update)
  figures/                        Paper diagrams (cover, architecture, signal pipeline, compressibility result)
source/                           Authored markdown behind the papers (see source/README.md)
handoff/                          Orientation for future sessions: HANDOFF.md, V2_followups.md, prior build handoff
archive/                          Superseded paper versions (see archive/README.md)
```

## Reproducing the result

All randomness is derived from a deterministic SHA-256 seed protocol over the tuple
`(K, multiplier law, intermittency, realization index)`, so every reported number regenerates
exactly.

**Requirements:** Python 3.10+ with `numpy`, `scipy`, `matplotlib`
(`pip install numpy scipy matplotlib`).

```bash
# Sanity gates (run first — halt-on-failure discipline)
python3 code/tests/test_cascade.py
python3 code/tests/test_measurement.py

# Per-cut saturation profile (the deductive TTN argument)
python3 code/per_cut_check.py

# Full intermittency sweep (incremental / resumable)
python3 code/intermittency_sweep_runner.py

# Analyze / plot
python3 code/intermittency_analyze.py
```

Brute-force SVD becomes memory-infeasible above K ≈ 24; the K ≤ 20 sweep runs comfortably on a
laptop. Extension to higher K via tensor cross interpolation (QTCI) is future work.

## Continuing the work

V2 scope, sequencing, and the open questions are in [`handoff/HANDOFF.md`](handoff/HANDOFF.md)
(with the canonical `handoff/V2_followups.md`). To rebuild the paper from source, see
[`source/README.md`](source/README.md).

## Citation

> Padmanabhan, A. (2026). *Quantum-Augmented Risk Management for Capital Markets: An
> Architectural Perspective and Empirical Loading-Layer Measurement.* SSRN 6874958.

## Code availability

This measurement code is made available as the reproducibility companion to SSRN 6874958.

## Acknowledgments

Built with assistance from Claude (Anthropic); the measurement result underwent cross-model
adversarial review by Gemini (Google DeepMind) and Grok (xAI). The author retains responsibility
for intellectual content and all claims.
