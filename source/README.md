# source/ — authored markdown behind the papers

Intermediate authored content. Useful for continuing/editing the papers, but note the
source→PDF deltas below.

| File | What it is |
|---|---|
| `quantum_risk_writeup_v1.md` | Part 1 source — the architectural perspective |
| `PoC_results_v2.md` | Part 2 source — the empirical PoC measurement write-up |
| `combined_paper.md` | Assembled combined source (Part 1 + Part 2 + postscripts), produced by `build/assemble_combined.py` |

## Important: `combined_paper.md` predates the final build-time edits

The deployed PDF (`paper/quantum_full_paper.pdf`, 55pp) had several edits applied **after** this
markdown, which are **not** reflected here:

- cover `capmarkets-ai.com` turned into a hyperlink; cover split onto its own page
- a Table of Contents added
- per-section page breaks in Part 1; §7.5 merged up; §8 "Empirical update" bolded; appendix breaks
- **the code-availability clause changed** — the "planned public release under a permissive
  open-source license" sentence was **removed**; this markdown still contains it

Those edits were applied via an enhanced `build_poc_doc.js` that was not recovered (see
`build/`). **Do not rebuild and redeploy from this markdown as-is** — you would reintroduce the
removed clause and lose the ToC/hyperlink. For the authoritative text, use the PDF in `paper/`.
To regenerate properly, the enhanced build script + these edits must be reconstructed first.
