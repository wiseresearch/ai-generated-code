# Reproducibility checklist

- [x] All public tables regenerate from `pipeline/scripts/02_build_dataset.py` (transcribed evidence in `corpus_data.py`, `findings_data.py`).
- [x] All analysis tables/figures regenerate from the public dataset only: `python3 pipeline/scripts/03_analyse.py`.
- [x] Validation and privacy scan: `python3 pipeline/scripts/04_validate.py`.
- [x] Paths are relative to the repository root; random seed fixed (20260914) for id shuffling and audit sampling.
- [x] Dependencies: Python 3.11, pandas, matplotlib (pymupdf + python-pptx only for the private text-extraction step).
- [x] Missingness codes documented in `dataset/data_dictionary.md`; normalisation rules in `dataset/normalization_rules.md`.
- [ ] Original reports are not redistributed (privacy); page-level references are given as `TaskX_DOCm pX`.
- [ ] Inferential statistics were not performed (heterogeneous count types, n≤4 per model×task cell).
- [ ] Known failures: Task F per-application counts exist only in a bar chart (not digitised); Task G SAST counts per application not reported.