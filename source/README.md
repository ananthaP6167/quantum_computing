# source/ — authored markdown + paper build source

| File | What it is |
|---|---|
| `quantum_risk_writeup_v1.md` | Part 1 source — the architectural perspective |
| `PoC_results_v2.md` | Part 2 source — the empirical PoC measurement write-up |
| `combined_paper.md` | **Build source of truth** for the deployed paper: assembled Part 1 + Part 2 with every final edit folded in (cover hyperlink + cover split, `<!-- toc -->` marker, Part 1 per-section page breaks, §7.5 merge, §8 bold label, appendix breaks, and the code-availability clause **as published** — "available from the author on request") |

`quantum_risk_writeup_v1.md` and `PoC_results_v2.md` are the pre-assembly components (combined via
`build/assemble_combined.py`); the manual final edits live in `combined_paper.md`, which is what
actually builds the deployed PDF.

## Rebuilding the paper

The deployed `paper/quantum_full_paper.pdf` regenerates from `combined_paper.md` +
`build/build_poc_doc.js` + `build/build_with_toc.py`.

**Requirements:** `node` with the `docx` npm module, `soffice` (LibreOffice) on PATH, and
`pymupdf` (`pip install pymupdf`).

Because figure references in the markdown are bare filenames (resolved relative to the markdown),
stage everything into one working directory first:

```bash
mkdir build-tmp && cd build-tmp
cp ../source/combined_paper.md .
cp ../build/build_poc_doc.js ../build/build_with_toc.py .
cp ../paper/figures/*.png .          # cover_diagram.png, architecture_diagram.png, etc.
python3 build_with_toc.py            # two-pass: builds -> reads real page numbers -> rebuilds ToC
```

The two-pass driver is needed because LibreOffice's headless PDF export does not auto-populate a
native Word ToC field; the driver renders the ToC from exact page numbers read back from the
first render, iterating until page numbers stop moving.

This reproduces the deployed 55pp PDF — verified identical in pages, body text, ToC page numbers,
code-availability clause, and cover hyperlink (the only diff is a non-meaningful text-extraction
ordering of superscript glyphs in the `10⁻ⁿ` tolerance list).
