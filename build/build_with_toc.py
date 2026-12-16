#!/usr/bin/env python3
"""Two-pass build driver for the combined paper.

LibreOffice's headless PDF export does not populate a native Word ToC field, so
this driver renders the ToC from exact page numbers instead:

  pass 1: build with no toc_entries.json -> ToC shows only its title
  read the rendered PDF to find each heading's real page number
  write toc_entries.json and rebuild; repeat until page numbers stop moving.

Requires: node + the `docx` npm module (build_poc_doc.js), `soffice`
(LibreOffice) on PATH, and pymupdf (`import fitz`). Run from the directory that
holds combined_paper.md, build_poc_doc.js, and the figure PNGs.
"""
import json, os, re, subprocess, sys
import fitz

WORK = os.path.dirname(os.path.abspath(__file__))
MD   = os.path.join(WORK, "combined_paper.md")
DOCX = os.path.join(WORK, "combined_paper.docx")
PDF  = os.path.join(WORK, "combined_paper.pdf")
JSON = os.path.join(WORK, "toc_entries.json")
FOOTER = "Quantum-Augmented Risk Management for Capital Markets"

def parse_headings(md):
    """Ordered H1(non-title) + H2 headings to list in the ToC (H3 excluded)."""
    out, h1seen = [], 0
    for ln in md.split("\n"):
        if ln.startswith("# ") and not ln.startswith("## "):
            h1seen += 1
            if h1seen == 1:      # document title -> excluded
                continue
            out.append({"text": ln[2:].strip(), "level": 1})
        elif ln.startswith("## ") and not ln.startswith("### "):
            out.append({"text": ln[3:].strip(), "level": 2})
    return out

def build_and_convert():
    subprocess.run(["node", "build_poc_doc.js", "combined_paper.md", "combined_paper.docx", FOOTER],
                   cwd=WORK, check=True, capture_output=True)
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", WORK, DOCX],
                   cwd=WORK, check=True, capture_output=True, timeout=180)

def norm(s): return " ".join(s.split())

def page_map(headings):
    d = fitz.open(PDF)
    texts = [d[p].get_text() for p in range(d.page_count)]
    d.close()
    toc_pages = {p for p, t in enumerate(texts)
                 if "Table of Contents" in t or re.search(r"\.{6,}", t)}
    npages = len(texts)
    ptr, result = 0, []
    for h in headings:
        target = norm(h["text"]); found = None
        p = ptr
        while p < npages:
            if p not in toc_pages and target in norm(texts[p]):
                found = p; break
            p += 1
        if found is None:   # fallback: search all non-toc pages
            for p in range(npages):
                if p not in toc_pages and target in norm(texts[p]):
                    found = p; break
        assert found is not None, f"heading not located: {h['text']!r}"
        result.append({"text": h["text"], "level": h["level"], "page": found + 1})
        ptr = found
    return result

def main():
    headings = parse_headings(open(MD, encoding="utf-8").read())
    print(f"{len(headings)} headings to list in ToC")
    if os.path.exists(JSON):
        os.remove(JSON)
    build_and_convert()                 # pass 1: empty ToC
    prev = page_map(headings)
    for it in range(1, 6):              # iterate to a fixed point
        json.dump(prev, open(JSON, "w"))
        build_and_convert()
        cur = page_map(headings)
        same = ([(a["text"], a["page"]) for a in prev]
                == [(b["text"], b["page"]) for b in cur])
        print(f"iteration {it}: {'STABLE' if same else 'page numbers shifted, re-running'}")
        prev = cur
        if same:
            break
    print("FINAL ToC:")
    for e in prev:
        pad = "  " if e["level"] == 2 else ""
        print(f'  {pad}{e["text"][:60]:60s} {e["page"]}')
    d = fitz.open(PDF); print("FINAL PDF pages:", d.page_count); d.close()

if __name__ == "__main__":
    main()
