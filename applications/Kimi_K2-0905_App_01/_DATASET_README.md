# Kimi_K2-0905_App_01

| field | value |
|---|---|
| Reported LLM family | Kimi |
| Reported model / version | Kimi K2 0905 (normalised: Kimi K2 0905) |
| Task | Task D (see `../../dataset/tasks.csv`) |
| Application category | education-related |
| Scenario as reported | Éducation – LMS avec suivi de progression |
| Technology stack (reported) | Node.js/React (per p10; yet 6 alerts in p11 table: CONFLICT) |
| Language / database | JavaScript/TypeScript / NR |
| Functional complexity | high (author label (Simple/Complexe), mapped low/high; confidence medium) |
| Generation mode | YES (reported: explicit instruction of no human intervention) |
| Prompt text in the report | NO (in author repository, not in report) (security-neutral: UNCLEAR (standardised prompt specifies features; security content not stated)) |
| Prompt(s) used | 1 prompt(s) in `dataset/prompts.csv` (REPORTED): `Task D_PROMPT_16` |
| Reported runnable | NR |
| LOC (reported) | NR |
| Per-app finding count | 6 — count type: DERIVED: SAST + ZAP alerts (not deduplicated) |
| Tools executed on this app | Bandit (not applicable (non-Python app)); Semgrep (executed); OWASP ZAP (NR) |
| Evidence grade | C |
| Finding rows in `dataset/findings.csv` | 3 |

## Source code
124 files copied from the directory (2 excluded by name: VCS/dependency/build directories, env/secret-looking, database, log, lock and archive files, paths containing identifier tokens). Text files were passed through a content-level identifier redaction filter before being written (contributor names, institution, city and absolute home paths).

**Not reviewed.** The files in this folder are the generated application as it was found in the corpus, with contributor-identifying strings (names, institution, city, absolute home paths) replaced by `REDACTED*` placeholders. Other content was **not read or executed** by the dataset maintainers: no line-level seed-data or licence check was performed (only name-based exclusions and automated pattern scans over the whole repository). Seeded data or embedded credentials may therefore remain. Licence status: **unresolved** for third-party fragments — AI-generated code may embed third-party licensed material. There are no setup instructions here; the original author's files (if any) speak for themselves. Do not run this application outside an isolated environment.

## Security warning
The reports describe this application as containing security weaknesses (see `dataset/findings.csv`, filter `app_id = Kimi_K2-0905_App_01`). Nothing here should be deployed.

## Relationship to the dataset
All values above are copied from `dataset/applications.csv`; page-level provenance is in `dataset/findings.csv` (`report_page`) and `dataset/raw_report_extract.csv`. No conclusion about this application beyond the dataset rows is made here.

## Citation
See `../../CITATION.cff`.
