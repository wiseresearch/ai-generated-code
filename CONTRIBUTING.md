# Contributing

1. Every data change must cite a document id and page (`TaskX_DOCm pX`) and set an `evidence_status`.
2. Edit the evidence module (maintainers only; it is keyed by private provenance ids), then run `02_build_dataset.py`, `03_analyse.py`, `04_validate.py`; all checks must pass and the privacy scan must report zero hits.
3. Never add raw values normalised in place: keep `*_raw` and `*_normalized` side by side.
4. Do not add source code, screenshots, or verbatim report passages.
5. Log any disagreement between sources in `evidence_conflicts.csv` instead of choosing silently.
