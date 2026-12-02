# Submission readiness

| item | status | note |
|---|---|---|
| Manuscript compiles (pdflatex, acmart sigconf) | YES | `paper.pdf`; build log in `paper_build_log.txt` |
| Length | ≈8 pages incl. references (see build log page count) | adjust `sigconf` vs. journal format per venue |
| Abstract numbers match results | YES | all numbers taken from `analysis/*.csv`; checked by `07_paper_consistency.py` |
| Tables match dataset | YES | Table 1 ← `tasks.csv` + `evidence_quality.csv`; Table 2 ← `theme_prevalence_within_protocol.csv`; Table 4 ← `sensitivity_analysis.csv` |
| Figures regenerable | YES | `03_analyse.py` |
| Denominators visible | YES | every prevalence given as n/N or k/8 tasks |
| Reported vs derived separated | YES | DERIVED values flagged in dataset; paper states "alert density", never "vulnerability density" |
| No person / course / institution identifiers | YES | privacy scan 0 hits over paper sources and PDF metadata stripped |
| Citations verified | PARTIAL | 8 verified references; 1 `[CITATION REQUIRED]` marker (recent whole-application benchmarks) |
| Anonymous for review | YES | `anonymous` class option; author list withheld |
| Threats to validity cover design limitations | YES | Table 5 + prose |
| Artifact availability statement | PENDING | repository license status unresolved (see `LICENSE`) |
| Ethics statement | YES | Study Design §Ethics + `ETHICS_AND_PRIVACY.md` |

## Blocking items before submission
1. Resolve redistribution rights / licence for derived data.
2. Replace `[CITATION REQUIRED]` with a systematic search of 2025–2026 literature.
3. Decide venue format (sigconf 2-column ≈8 pp vs. journal) and re-flow.
4. Optional but recommended: second coder for qualitative codes; digitise Task F per-app bar chart.
