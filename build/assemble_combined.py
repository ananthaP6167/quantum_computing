"""
Assemble combined paper from quantum_risk_writeup_v1.md + PoC_results_v2.md.
Inserts three postscripts; produces unified References and shared Acronyms Appendix.
"""
import re
from pathlib import Path

SOURCE_DIR = Path("/mnt/user-data/outputs")
QUANT_MD = SOURCE_DIR / "quantum_risk_writeup_v1.md"
POC_MD = SOURCE_DIR / "PoC_results_v2.md"
OUT_MD = SOURCE_DIR / "combined_paper.md"

# Read sources
quant = QUANT_MD.read_text()
poc = POC_MD.read_text()

# ---------------------------------------------------------------
# Cover page + combined abstract
# ---------------------------------------------------------------
cover = """# Quantum-Augmented Risk Management for Capital Markets: An Architectural Perspective and Empirical Loading-Layer Measurement

**Anantha Padmanabhan**
*Founder and Principal Researcher, Capital Markets AI*
*capmarkets-ai.com*
*June 2026*

![Cover Diagram: The Conceptual Synthesis of Risk, Intelligence, and Quantum Streams — A Layered Architectural Perspective](cover_diagram.png)

-----

This document combines two complementary works on quantum-augmented risk management for capital markets, presented together as a single citable artifact.

**Part 1: An Architectural Perspective.** A three-stream architectural framework synthesizing multifractal mathematics, LLM agentic AI, and a backend-agnostic compute layer designed to absorb quantum hardware advantages if and when they mature. Two streams are production-ready today; the third is positioned for future absorption through an integration substrate connecting on-premises trading infrastructure to cloud-mediated compute.

**Part 2: Empirical Loading-Layer Measurement.** The empirical companion. A direct numerical measurement of whether the multifractal cascade — the foundation of Part 1's risk-modeling layer — is efficiently representable as a matrix product state. This measurement was identified in Part 1 §8 Q1 as the experiment that would settle one of the architecture's central open questions; Part 2 reports its execution and result.

-----

## Combined Abstract

This document combines an architectural framework for quantum-augmented capital-markets risk management with an empirical measurement that updates one of the framework's central open questions. **Part 1** articulates a three-stream synthesis — multifractal mathematics (production-ready), LLM agentic AI (production-ready), and quantum compute (research-stage, structurally positioned for future absorption) — integrated through an event-mesh substrate connecting on-premises trading infrastructure to cloud-mediated compute. **Part 2** reports a direct numerical measurement of whether the multifractal cascade underlying Part 1's risk-modeling layer is efficiently representable as a matrix product state. The measurement was specified in Part 1 §8 Q1 as the experiment that would settle the loading-layer question; its result — that bond dimension saturates the maximum possible value 2^(K/2) at every nonzero intermittency tested up to K = 20, for both lognormal and conservative-binomial multiplier laws, and by deductive extension also for the balanced binary tree tensor network with natural qubit ordering — reopens the loading-layer question as a candidate location for quantum advantage. The architecture now carries two open quantum-advantage questions rather than one. The two-stream classical architecture is deployable today regardless of how either quantum question ultimately resolves.

<!-- pagebreak -->

# Part 1 — An Architectural Perspective

"""

# ---------------------------------------------------------------
# Extract architectural paper body, dropping its top H1, Acknowledgments, Appendix, References
# ---------------------------------------------------------------
# Find the line indices for the sections we want to keep
quant_lines = quant.split("\n")

# Find where Acknowledgments starts (we'll cut everything from there to the end)
ack_idx = None
for i, line in enumerate(quant_lines):
    if line.strip() == "## Acknowledgments":
        ack_idx = i
        break

# Find where the body starts — after the first H1 and its subtitle
# Line 0: "# Quantum-Augmented Risk Management for Capital Markets"
# Line 2: "## An Architectural Perspective"
# Line 4: "**Anantha Padmanabhan**"
# We want to keep from line 15 onward ("## Abstract")
body_start = None
for i, line in enumerate(quant_lines):
    if line.strip() == "## Abstract":
        body_start = i
        break

quant_body = "\n".join(quant_lines[body_start:ack_idx])

# ---------------------------------------------------------------
# Insert three postscripts into the architectural paper body
# ---------------------------------------------------------------

# Postscript A: §4.1 light — after the §4.1 closing paragraph
# The §4.1 closing paragraph ends with "...the central open research questions of the architecture."
# (just before "### 4.2 The classical tensor-network objection")
postscript_4_1 = """
*Note: The numerical experiment proposed in this section — measuring how the bond dimension of the matrix-product-state representation of the cascade scales with cascade depth — has now been executed. The empirical result is reported as **Part 2** of this combined document, and updates the conjecture stated in §4.1 and §4.2 of efficient hierarchical preparation along the dyadic-scale chain. See the postscript to §4.2 below for the substantive empirical update; see Part 2 for full methodology, scope, and limitations.*
"""

quant_body = quant_body.replace(
    "### 4.2 The classical tensor-network objection",
    postscript_4_1 + "\n### 4.2 The classical tensor-network objection",
)

# Postscript B: §4.2 primary — at the end of §4.2 (just before "### 4.3 Relationship to prior work")
postscript_4_2 = """
**Postscript — empirical update from Part 2.** The architectural posture stated above — that financial cascades "probably fall on the low-entanglement, area-law side of the boundary" and that "the cascade-loading hypothesis is more likely to reduce to classical tractability than to demonstrate quantum necessity at the loading layer" — was a back-of-the-envelope expectation pending the direct numerical measurement identified in §8 Q1. Part 2 of this combined document reports that measurement. The empirical finding, for the matrix product state ansatz and (by deductive extension) the balanced binary tree tensor network with natural qubit ordering, is that bond dimension saturates the maximum possible value 2^(K/2) at every nonzero intermittency, every cascade depth tested up to K = 20, for both lognormal and conservative-binomial multiplier laws, at every L2 truncation accuracy ε ∈ {10⁻², 10⁻³, 10⁻⁶, 10⁻¹⁰}. The cascade does *not* fall on the area-law side under these representations.

The loading-layer question therefore reopens as a candidate location for quantum advantage, alongside the sampling-layer question discussed above. The architecture now carries two open quantum-advantage questions rather than one. The earlier framing of "loading is probably cheap classically" is not supported under the standard tensor-train ansatz at the cascade depths and tolerances tested. Two questions remain open: whether a tree tensor network respecting the cascade's *generative* tree (rather than the dyadic-scale ansatz tested in Part 2) compresses more efficiently, and whether a polynomial-depth quantum preparation circuit exists for the cascade. The careful scoping of Part 2 (necessary but not sufficient for quantum advantage; MPS and balanced-natural-ordering TTN only; K ≤ 20 brute-force; alternative tree topologies, higher K via tensor cross interpolation, and alternative truncation norms deferred to future work) is preserved; readers seeking full methodology, scope, and limitations should consult Part 2 directly.
"""

quant_body = quant_body.replace(
    "### 4.3 Relationship to prior work",
    postscript_4_2 + "\n### 4.3 Relationship to prior work",
)

# Postscript C: §8 Q1 light — at the end of Q1 (just before Q2)
postscript_8_q1 = """
*Empirical update — Q1 sub-question (a).* The classical numerical tensor-network experiment described above as the empirical approach to Q1 has been executed and is reported as Part 2 of this combined document. The headline result for the matrix product state ansatz and the balanced binary tree tensor network with natural qubit ordering: bond dimension saturates the maximum possible value 2^(K/2) at every nonzero intermittency tested, K ≤ 20, both multiplier laws. The hypothesized "classically simulable at the loading layer" outcome is not supported by the present measurement under these ansatzes for the cases tested. Sub-question (a) is therefore answered negative under MPS / balanced-natural-ordering TTN; sub-questions (b), (c), and (d) remain open. See Part 2 for full result, scope, and limitations.
"""

# Find Q2 to insert before it
# The line in source starts with "**Q2 — Verifiability under shot noise.**"
quant_body = quant_body.replace(
    "**Q2 — Verifiability under shot noise.**",
    postscript_8_q1 + "\n**Q2 — Verifiability under shot noise.**",
)

# ---------------------------------------------------------------
# PoC paper body — strip top H1, Acknowledgments, References, "End of draft" line
# ---------------------------------------------------------------
poc_lines = poc.split("\n")

# Find PoC Abstract section start (skip everything before)
poc_body_start = None
for i, line in enumerate(poc_lines):
    if line.strip() == "## Abstract":
        poc_body_start = i
        break

# Find PoC Acknowledgments start (cut from there onward)
poc_ack_idx = None
for i, line in enumerate(poc_lines):
    if line.strip() == "## 7. Acknowledgments":
        poc_ack_idx = i
        break

poc_body = "\n".join(poc_lines[poc_body_start:poc_ack_idx])

# ---------------------------------------------------------------
# Unified Acknowledgments
# ---------------------------------------------------------------
acknowledgments = """
<!-- pagebreak -->

## Acknowledgments

This combined document was prepared with assistance from **Claude (Anthropic)** as a thinking partner across outline development, structural framing, prose composition, and the empirical measurement work reported in Part 2 (cascade construction, bond-dimension measurement implementation, sweep design, plotting, and analysis). The architectural perspective in Part 1 and the empirical results in Part 2 underwent cross-model adversarial review by **Gemini (Google DeepMind)** and **Grok (xAI)** in separate review rounds; substantive reviewer feedback was incorporated into both parts. The author retains responsibility for intellectual content, citation choices, architectural positions, empirical methodology, and any errors. The reviewers were given the documents as standalone artifacts and asked for unsparing critique; their engagement materially improved both parts and the seams between them.
"""

# ---------------------------------------------------------------
# Unified References — merge and deduplicate
# ---------------------------------------------------------------
# Strategy: take architectural paper's references as base (longer, more complete),
# add PoC's PoC-specific entries that aren't already there.
# References already in architectural paper that overlap with PoC: Bacry/Delour/Muzy 2001,
# Calvet & Fisher 2008, Herbert 2021, Mandelbrot/Fisher/Calvet 1997.
# References in PoC NOT in architectural paper: Carrera-Vazquez & Woerner 2020, Guzman et al. 2026,
# Khoromskij 2011, Núñez Fernández et al. 2022, Sano et al. 2026, Tang et al. 2025.
# Padmanabhan 2026 (self-ref to architectural paper) is removed since Part 1 is now in the same document.

# Extract architectural paper's References section
ref_start = None
for i, line in enumerate(quant_lines):
    if line.strip() == "## References":
        ref_start = i
        break
quant_refs = "\n".join(quant_lines[ref_start + 1:])

# PoC-specific additions, in alphabetical-by-first-author order to slot into the merge
poc_additions = [
    "Carrera-Vazquez, A., and Woerner, S. (2020). \"Survey of quantum algorithms for finance: state preparation methods.\" *IBM Research Zurich Technical Report*.",
    "Guzman, J., Tiunov, A., and Aolita, L. (2026). \"Local Interpolation via Low-Rank Tensor Trains.\" arXiv:2601.03885.",
    "Khoromskij, B. N. (2011). \"O(d log N)-quantics approximation of N-d tensors in high-dimensional numerical modeling.\" *Constructive Approximation*, 34(2), 257–280.",
    "Núñez Fernández, Y., Jeannin, M., Dumitrescu, P. T., Kloss, T., Kim, J., Shinaoka, H., von Delft, J., Waintal, X., and Parcollet, O. (2022). \"Learning Feynman diagrams with tensor trains.\" *Physical Review X*, 12(4), 041018.",
    "Sano, M. et al. (2026). \"Entanglement scaling in matrix product state representation of smooth functions and their shallow quantum circuit approximations.\" *Physical Review Research*, 8(2).",
    "Tang, H. et al. (2025). \"Entanglement across scales: Quantics tensor trains as a natural framework for renormalization.\" arXiv:2507.19069.",
]

# Build merged references. Sort all entries by first author alphabetically.
existing_entries = [e.strip() for e in quant_refs.split("\n\n") if e.strip()]
all_entries = existing_entries + poc_additions

def first_author_key(entry):
    """Extract first author surname for sorting; strip leading whitespace and asterisks."""
    cleaned = entry.lstrip("* ").strip()
    # Take everything before the first comma as the author (e.g., "Bacry," -> "Bacry")
    # Edge case: some entries start with name followed by initials, e.g., "Bacry, E."
    # We want the surname only.
    first_comma = cleaned.find(",")
    if first_comma > 0:
        return cleaned[:first_comma].lower()
    return cleaned.lower()

all_entries_sorted = sorted(all_entries, key=first_author_key)

references_block = "## References\n\n" + "\n\n".join(all_entries_sorted)

# ---------------------------------------------------------------
# Shared Acronyms Appendix — extend with PoC-specific entries
# ---------------------------------------------------------------
# Get the architectural paper's appendix
appendix_start = None
for i, line in enumerate(quant_lines):
    if line.strip() == "## Appendix: Acronyms and terminology":
        appendix_start = i
        break

# Find the end of appendix (it ends before References)
appendix_end = ref_start
appendix_block = "\n".join(quant_lines[appendix_start:appendix_end])

# Trim the trailing "-----" separator if present
appendix_block = re.sub(r"\n-+\s*\n*\s*$", "\n", appendix_block)

# Build PoC-specific additions for the Quantum compute subsection
poc_acronym_additions = """
- **QTT** — Quantics Tensor Train. Tensor-train representation indexing a function on a 2^K grid by dyadic scale; equivalent to a matrix product state on K qubits for the amplitude state. Bond dimension in this representation is the Schmidt rank of bipartitions between coarse and fine scales.
- **TTN** — Tree Tensor Network. Tensor-network representation with tree topology rather than chain topology; bond dimension at each internal edge is the Schmidt rank of the bipartition induced by removing that edge.
- **TCI** — Tensor Cross Interpolation. Method for constructing tensor-train representations of functions sampled at strategically chosen points, avoiding the need to form the full exponentially-large amplitude vector.
- **SVD** — Singular Value Decomposition. Standard matrix factorization underlying the measurement of bond dimension; singular value count above a tolerance ε measures the rank of the bipartition matrix.
- **fBm** — Fractional Brownian motion. Gaussian, monofractal process indexed by the Hurst exponent H; composes with the multifractal cascade to produce the MMAR price process X(t) = B_H(θ(t)).
"""

# Insert PoC-specific entries into the Quantum compute subsection.
# Find the end of the Quantum compute block (right before "**AI and orchestration**")
appendix_block = appendix_block.replace(
    "**AI and orchestration**",
    poc_acronym_additions + "\n**AI and orchestration**",
)

# Wrap with pagebreak before
appendix_block = "<!-- pagebreak -->\n\n" + appendix_block

# ---------------------------------------------------------------
# Combine PoC body with part-2 header
# ---------------------------------------------------------------
part2_header = """
<!-- pagebreak -->

# Part 2 — Empirical Loading-Layer Measurement

"""

# ---------------------------------------------------------------
# Assemble final combined markdown
# ---------------------------------------------------------------
combined = cover + quant_body + part2_header + poc_body + acknowledgments + references_block + "\n\n" + appendix_block

OUT_MD.write_text(combined)
print(f"WROTE {OUT_MD} ({len(combined.split(chr(10)))} lines, {len(combined)} chars)")
