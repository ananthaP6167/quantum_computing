# Project Handoff — Quantum-Augmented Risk Management (PoC + Paper)

**Purpose of this document.** Orient a fresh session quickly so it can continue the work
without re-deriving context. Read this first, then the paper and `V2_followups.md`.

**Last updated:** 2026-12-16.

---

## 1. What this project is

An empirical measurement, with its companion architectural paper, of whether the
multifractal cascade underlying the Multifractal Model of Asset Returns (MMAR) is
**efficiently representable as a matrix product state (MPS) / quantics tensor train (QTT)** —
a *necessary* condition for any quantum "loading" advantage at this distribution class.

- **Published:** SSRN **6874958** — *Quantum-Augmented Risk Management for Capital Markets:
  An Architectural Perspective and Empirical Loading-Layer Measurement.* Status: Distributed.
- **Author:** Anantha Padmanabhan, Capital Markets AI (capmarkets-ai.com).
- **Website:** capmarkets-ai.com/quantum-computing (hosts the combined paper + exec summary).

The published artifact is a **combined paper**: Part 1 (architectural perspective) + Part 2
(the PoC measurement). This repo is the code + data + paper home and a deployment source for
the website.

---

## 2. The headline result (V1 — complete)

Bond dimension of the MPS representation of the multiplicative cascade **saturates the maximum
possible value 2^(K/2)** at every nonzero intermittency tested, at every cascade depth up to
K = 20, for both lognormal and conservative-binomial multiplier laws, at every accuracy
tolerance ε ∈ {10⁻², 10⁻³, 10⁻⁶, 10⁻¹⁰}.

- Growth rate matches saturation rate to within 1–4% across all 11 nonzero-intermittency cells.
- Holds at **every** bipartition cut (deductive consequence: the balanced binary tree tensor
  network with **natural qubit ordering** also saturates).
- Construction-independent: conservative-renormalized vs. canonical non-renormalized agree
  within 1.3% at ε = 10⁻³.
- "Rank-full but information-light": spectrum saturates in count, but von Neumann entropy stays
  well below max (0.15–3.5 nats at K=20 vs. 6.93 max) and varies smoothly with intermittency.

### What it means — and the discipline around it (do not drift from this)

- The cascade is **not efficiently classically representable** under the tested ansatzes →
  this **reopens the loading-layer question** as a candidate location for quantum advantage.
  (The prior architectural expectation was that the cascade was *likely classically simulable*
  at loading, pushing the only open question to the sampling layer. That expectation is now
  overturned for the tested ansatzes.)
- The architecture now carries **two** open quantum-advantage questions (loading AND sampling),
  not one.
- **Necessary but not sufficient.** Exponential classical representation cost is necessary for a
  quantum loading advantage; it is *not* sufficient (a quantum loading method could also be
  exponential). **No quantum-advantage claim is made.**
- Language discipline: say **"representability"**, not "loading time." Keep the three-lab
  attribution convention (Claude/Anthropic build; Gemini/DeepMind + Grok/xAI adversarial review).

### Scope of V1 (what was and was not measured)

MPS and balanced-natural-ordering TTN only (not all classical representations); the **cascade
measure μ**, not the full MMAR price process X(t) = B_H(θ(t)); canonical lognormal and
conservative-binomial constructions only; cascade depths **K ≤ 20**; **L2** truncation norm.

---

## 3. Repository map

```
code/        measurement implementation (Python; numpy, scipy, matplotlib)
  cascade.py                     cascade construction; SHA-256 deterministic seeds
  measurement.py                 amplitude state + bond-dimension/entropy via SVD (every cut)
  per_cut_check.py               per-cut saturation profile (the deductive TTN argument)
  construction_artifact_check.py conservative-vs-canonical cross-check
  intermittency_sweep_runner.py  incremental/resumable sweep driver
  intermittency_analyze.py       analysis / plotting
  tests/                         sanity gates — mass conservation, deterministic limit, seed stability
data/
  intermittency_sweep.jsonl      canonical sweep: 60 cells × 30 realizations = 1800 realizations
                                 NOTE: stores derived bond dims + entropy means only — NOT the
                                 full singular-value spectra (matters for V2 Entries 2 & 3).
paper/
  quantum_full_paper.pdf         FINAL combined paper, 55pp (the SSRN/website version)
  quantum_executive_summary.pdf  FINAL exec summary, 7pp (incl. PoC-results update)
  figures/                       cover, architecture, signal-pipeline, compressibility(result)
source/                          authored markdown behind the PDFs (see source/README.md —
                                 combined_paper.md predates final build-time edits)
build/                           assemble_combined.py, build_poc_doc.js (handoff-era versions)
archive/                         older paper versions (see archive/README.md)
handoff/                         this file + V2_followups.md + prior build handoff
```

### Reproduce

```bash
python3 code/tests/test_cascade.py      # run gates first (halt-on-failure discipline)
python3 code/tests/test_measurement.py
python3 code/per_cut_check.py
python3 code/intermittency_sweep_runner.py   # resumable
python3 code/intermittency_analyze.py
```

All randomness derives from a SHA-256 seed over `(K, law, intermittency, realization index)`,
so every number regenerates exactly. Brute-force SVD is memory-infeasible above K ≈ 24.

---

## 4. V2 — scope and sequencing (NOT started)

> **Update 2026-12-16 (branch `v2-ttn-gate`, pending review).** The gating question below has
> been worked. Result: Entry 1 closes without a tree-network build, Entry 8 is explained, and
> Entry 6 is not feasible as designed. Read `v2/ttn_gate/FINDINGS.md` before using the scope
> and sequencing in this section, which predate that result.

Full detail in `handoff/V2_followups.md` (8 entries, dated, with out-of-scope rationale + path).
Working scope settled in planning (Dec 2026):

**Core = Entries 1 / 2 / 3, all on the same cascade measure μ as V1** (held fixed as the
controlled variable; large infrastructure reuse since the V1 seeds regenerate the identical
states):

1. **TTN cross-check** — the headline/gate. Does a tree tensor network matched to the cascade's
   own binary tree compress better than MPS? Two clean outcomes: TTN also saturates (intrinsic
   high entanglement; loading-reopening hardens) **or** TTN goes polynomial (MPS result was a
   1D-ordering artifact; loading re-closes, quantum action moves to sampling).
2. **Alternative norms** — L1/total-variation, KL, L∞ vs. V1's L2. Not just robustness: TV/KL
   are the loading-relevant norms. Needs full SVD (U/V), so a re-run.
3. **SV-spectrum structure** — is the "rank-full but information-light" spectrum itself
   multifractal / power-law ("spectrum of the spectrum")? Needs the full spectra persisted.

**Robustness (fold in if cheap):** Entry 4 (alt cascade constructions), Entry 6 (QTCI to K≈40).
**Deeper / separate:** Entry 7 (analytical QTT-RG cross-check, Tang et al. 2025 arXiv 2507.19069),
Entry 8 (discontinuous transition at intermittency 0+). **Scope extension:** Entry 5 (fBm
composition → full X(t)).

### THE GATING QUESTION to resolve first (cheap, ~½ day, no heavy compute)

Does the cascade's **generative tree** differ from the **natural-ordering TTN** that V1 already
covered deductively (via `per_cut_check.py`: every TTN edge = an MPS cut, so per-cut saturation
⇒ natural-ordering TTN saturates)? The generative tree uses dyadic, contiguous bipartitions,
which may be a *subset* of what per-cut already settled. If so, Entry 1 narrows to *non-dyadic*
orderings/topologies (or collapses to a confirmation run); if not, Entry 1 is genuine new work
(~1.5–2 weeks build). **Resolve this before writing any TTN code** — it could save two weeks.

### Dependencies

1/2/3 are independent (no hard sequence). 2 and 3 share one re-run (capture U/V + full spectra
in a single sweep). 3 → 1 is interpretive only (a heavy-tailed-but-low-entropy spectrum is the
signature that a smarter ansatz might compress). Hardware: all of 1/2/3 run comfortably on a
laptop at K ≤ 20 (K=20 state vector ≈ 16 MB; RAM wall at K≈24).

### Thesis framing for V2

Don't pre-pick the headline — Entry 1's outcome *is* the headline and forks cleanly either way.
Frame V2 around the bulletproof question: **"Does V1's loading-reopening survive scrutiny along
the axes that could overturn it (ansatz, norm, rank-vs-entropy)?"** — publishable whichever way
the data breaks. Note: if Entry 1 returns *polynomial*, it nuances (does not contradict) the V1
public story, since V1 explicitly scoped itself to "MPS and balanced-natural-ordering TTN only."

### Three entries that were easy to miss in reconstruction

SV-spectrum structure (Entry 3), QTT-RG analytical cross-check (Entry 7), discontinuous
transition at 0+ (Entry 8). They emerged from the sweep data / a specific paper pointer, not
from the paper's scope section — check `V2_followups.md` directly rather than reconstructing.

---

## 5. Outreach & people (status)

- **Steve Herbert** (Quantinuum) — author of the 2021 no-go theorem (Grover–Rudolph loading
  bottleneck) that the paper engages. Replied on LinkedIn ("will try to take a look") and did
  not come back; no further contact as of Dec 2026. Thread is dormant.
- **SSRN 6874958** — Distributed. Early views-up/downloads-flat pattern was diagnosed as
  crawler/bot traffic (consistent with the pre-registered warning).
- **LinkedIn results post** — published (~June 2026), "Quantum-Augmented Risk — PoC Results."
  Same framing as the paper: loading-layer question reopens, necessary not sufficient, no
  quantum-advantage claim.
- SSRN quotable only for gate-model / trapped-ion firms (Quantinuum, IonQ); NOT for annealing
  (D-Wave — different paradigm).

### Literature to cite (identified, not yet integrated)

- Fernandez-Fuertes (Oct 2025 SSRN) — *Monetary Policy Shocks: LLMs and Central Bank
  Communication* (closest to the LLM-signal line).
- arXiv 2512.07867 (Nov 2025) — *LLM-Generated Counterfactual Stress Scenarios* (closest
  architectural match; uses factor mapping, not MMAR).

---

## 6. Hard boundaries

- **Treasury PoC is a SEPARATE workstream** (Nexus: LLM regime signals + deterministic MMAR
  engine; the classical, CPU-only "different → better → quantum-advantaged" claim ladder). It
  lives in its own session/repo. Do NOT merge it here, and do NOT let quantum claims reach into
  it or vice versa. This repo is quantum-only.
- Scope creep → `V2_followups.md`, never back into V1.
- The repo is currently **public**. Nothing in it assumes public; it can be flipped to private.
