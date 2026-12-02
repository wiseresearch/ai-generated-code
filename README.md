# ai-generated-app-security-dataset

An anonymised, report-derived dataset harmonising **8 independent, goal-oriented tasks that evaluate the security of 166 LLM-generated web applications** (13 LLM families), with a reproducible extraction/analysis pipeline and an accompanying paper.

**What this is:** per-application metadata, per-finding records (raw + normalised severity/CWE/OWASP, evidence status, page provenance), qualitative codes, tool inventory, the prompt registry, evidence-quality grades, conflict log, analysis outputs and figures, **and the generated source trees** copied into `applications/<id>/`.

**What this is not:** a reviewed or runnable code corpus. Source files were not read by hand; name-based exclusions, a content-level identifier redaction filter (contributor names, institution, city and absolute home paths) and automated pattern scans were applied (see `ETHICS_AND_PRIVACY.md`, `applications/_source_inventory.csv`). Treat all code as untrusted and unlicensed.

## Layout
```
README.md  LICENSE  CITATION.cff  DATASET_CARD.md  ETHICS_AND_PRIVACY.md  CONTRIBUTING.md
applications/<Family>_<ModelTag>_App_NN/   generated source tree (unreviewed, identifier-redacted) + _DATASET_README.md (166 folders); _source_inventory.csv
dataset/                        applications.csv, findings.csv, qualitative_codes.csv, tools.csv, evidence_quality.csv,
                                prompts.csv, application_prompts.csv, tasks.csv, evidence_conflicts.csv,
                                raw_report_extract.csv, data_dictionary.md, normalization_rules.md
analysis/scripts/               03_analyse.py, 04_validate.py, 05_build_repository.py, 06_build_paper.py, 07_paper_consistency.py
                                (transcription step is private: keyed by provenance ids)
analysis/codebook.md, *.csv, tables/, figures/
paper/                          manuscript.tex, references.bib, paper.pdf, venue_positioning.md, submission_readiness.md
supplementary/                  extraction_protocol.md, inclusion_exclusion.md, quality_assessment.md, reproducibility_checklist.md
```

## Corpus at a glance
llm_family
ChatGPT     38
Claude      35
Gemini      23
DeepSeek    16
Copilot     11
Mistral      9
Composer     7
Llama        7
Cursor       5
Grok         4
Qwen         4
Windsurf     4
Kimi         3

## Regenerate
```
python3 analysis/scripts/03_analyse.py         # dataset/ -> analysis/, tables, figures (run from the research_artifacts root)
python3 analysis/scripts/04_validate.py        # integrity + privacy checks
```
Dependencies: Python >= 3.11, pandas, matplotlib. Seed 20260914. Counts are task-specific and must not be pooled across tasks (see `dataset/normalization_rules.md`, R8).
