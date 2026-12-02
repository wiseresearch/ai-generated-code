# Dataset card

## Motivation
Harmonise the heterogeneous security assessments of eight goal-oriented tasks that built LLM-generated web applications so that recurring weaknesses and methodological gaps can be studied with explicit denominators and provenance.

## Composition
- 166 applications, 8 tasks (Task A–Task H), 13 LLM families; 17–24 applications per task.
- Tables: see `dataset/data_dictionary.md`. Findings: 1279 rows. Qualitative codes: 86 rows. Prompts: 60 rows, linked to all 166 applications by `dataset/application_prompts.csv`.
- Unit of analysis: the application (scenario × model cell or named app). Planned-but-not-generated applications are retained with `NA` metrics.

## Collection process
Written reports and slides were parsed (native text), read in full and transcribed value-by-value with page references; source code was **not** read. See `supplementary/extraction_protocol.md`.

## Prompts
`dataset/prompts.csv` holds the prompt text for every task. Six tasks published their prompt text, in the report or in a repository the report cites; those entries are reproduced verbatim in English translation and marked `prompt_origin = REPORTED`. Two tasks describe their prompting procedure without printing the text; their entries are reconstructions written from that description and the generated application source, marked `prompt_origin = RECONSTRUCTED`. Reconstructed entries are derived artefacts, not the original instructions, and are labelled as such in the table, the data dictionary and the paper.

## Preprocessing / normalisation
Raw values are always retained; normalised severity (CVSS bands > tool labels > qualitative labels), CWE/OWASP 2021, application-type taxonomy, complexity rubric, LLM-family dictionary. Rules: `dataset/normalization_rules.md`.

## Uses
Intended: evidence synthesis, benchmark design, reporting-standard proposals, teaching. Not intended: ranking LLM vendors (count types, tools, prompts and versions differ across tasks); estimating true vulnerability prevalence (tool alerts ≠ confirmed vulnerabilities).

## Distribution
Licence: CC BY 4.0 for data, documentation, analysis outputs and source trees; MIT for the analysis scripts (see `LICENSE`). Dataset tables contain no personal data; copied source trees were passed through an identifier redaction filter but were otherwise not content-reviewed (see `ETHICS_AND_PRIVACY.md`).

## Maintenance
Corrections via issues/PRs; maintainers apply them to the private evidence module and regenerate. Every value must carry a document/page reference.

## Known limitations
Five different count types; per-application counts missing for one task (bar chart only); model versions missing for some families; single-analyst coding; original reports not redistributable; prompt text for two tasks is reconstructed rather than reported.
