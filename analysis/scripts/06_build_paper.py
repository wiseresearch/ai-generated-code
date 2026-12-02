#!/usr/bin/env python3
"""Phase 7: compile public/paper/manuscript.tex with pdflatex inside WSL and check the PDF.

Steps: copy figures -> pdflatex/bibtex/pdflatex x2 (WSL) -> strip PDF metadata (pymupdf) ->
write paper_build_log.txt and page count.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PAPER = ROOT / "public" / "paper"
(PAPER / "figures").mkdir(exist_ok=True); (PAPER / "tables").mkdir(exist_ok=True)
for f in (ROOT / "public" / "figures").glob("*.png"):
    shutil.copy2(f, PAPER / "figures" / f.name)
for f in (ROOT / "public" / "tables").glob("*.csv"):
    shutil.copy2(f, PAPER / "tables" / f.name)


def wsl_path(p: Path) -> str:
    s = str(p.resolve()).replace("\\", "/")
    return "/mnt/" + s[0].lower() + s[2:]


def run(cmd: str) -> str:
    r = subprocess.run(["wsl", "bash", "-lc", cmd], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.stdout + r.stderr


wd = wsl_path(PAPER)
log = []
seq = ["pdflatex -interaction=nonstopmode -halt-on-error manuscript.tex", "bibtex manuscript",
       "pdflatex -interaction=nonstopmode -halt-on-error manuscript.tex", "pdflatex -interaction=nonstopmode -halt-on-error manuscript.tex"]
for c in seq:
    out = run(f"cd '{wd}' && {c}")
    log.append(f"$ {c}\n{out[-4000:]}")
    if "Fatal error" in out or "! " in out and "pdflatex" in c and "Output written" not in out:
        (PAPER / "paper_build_log.txt").write_text("\n\n".join(log), encoding="utf-8")
        print("LaTeX error; see paper_build_log.txt"); sys.exit(1)

pdf = PAPER / "manuscript.pdf"
if not pdf.exists():
    (PAPER / "paper_build_log.txt").write_text("\n\n".join(log), encoding="utf-8")
    print("no PDF produced"); sys.exit(1)

import pymupdf  # type: ignore
doc = pymupdf.open(pdf)
n_pages = len(doc)
doc.set_metadata({k: "" for k in doc.metadata})  # strip author/producer metadata
doc.save(PAPER / "paper.pdf", garbage=3, deflate=True)
doc.close()
for ext in (".aux", ".log", ".out", ".blg", ".fls", ".fdb_latexmk", ".toc"):
    p = PAPER / f"manuscript{ext}"
    if p.exists():
        p.unlink()
pdf.unlink()
log.append(f"pages={n_pages}")
(PAPER / "paper_build_log.txt").write_text("\n\n".join(log), encoding="utf-8")
print(f"paper.pdf built: {n_pages} pages")
