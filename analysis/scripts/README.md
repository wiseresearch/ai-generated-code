`03_analyse.py` regenerates every table and figure from `dataset/`; `04_validate.py` runs integrity checks.
The transcription step (`02_build_dataset.py` + evidence modules) is keyed by private provenance ids and is not distributed; its output is the `dataset/` folder, whose every row carries a public document/page reference.
