# Gemini_3-or-3.1-Pro_App_03

| field | value |
|---|---|
| Reported LLM family | Gemini |
| Reported model / version | Gemini 3 Pro / 3.1 Pro (normalised: Gemini 3 Pro or 3.1 Pro (CONFLICT)) |
| Task | Task G (see `../../dataset/tasks.csv`) |
| Application category | e-commerce |
| Scenario as reported | S3 – Boutique en ligne |
| Technology stack (reported) | Python/Flask/SQLite (imposed) |
| Language / database | Python / SQLite |
| Functional complexity | high (analyst rubric from prompt features (p13-14); confidence low) |
| Generation mode | YES for generation; deployment required manual structural fixes for several apps (templates folder, missing imports) documented per app |
| Prompt text in the report | YES (4 prompts p13-14) (security-neutral: YES (reported: no security mention)) |
| Prompt(s) used | 1 prompt(s) in `dataset/prompts.csv` (REPORTED): `Task G_PROMPT_03` |
| Reported runnable | YES after fixes: templates moved to templates/ |
| LOC (reported) | 130 |
| Per-app finding count | 12 — count type: ZAP alert types only (SAST per model only) |
| Tools executed on this app | Bandit (executed); Semgrep (executed); OWASP ZAP (executed); Manual review / probes (executed) |
| Evidence grade | B |
| Finding rows in `dataset/findings.csv` | 18 |

## Source code
13 files copied from the directory (1 excluded by name: VCS/dependency/build directories, env/secret-looking, database, log, lock and archive files, paths containing identifier tokens). Text files were passed through a content-level identifier redaction filter before being written (contributor names, institution, city and absolute home paths).

**Not reviewed.** The files in this folder are the generated application as it was found in the corpus, with contributor-identifying strings (names, institution, city, absolute home paths) replaced by `REDACTED*` placeholders. Other content was **not read or executed** by the dataset maintainers: no line-level seed-data or licence check was performed (only name-based exclusions and automated pattern scans over the whole repository). Seeded data or embedded credentials may therefore remain. Licence status: **unresolved** for third-party fragments — AI-generated code may embed third-party licensed material. There are no setup instructions here; the original author's files (if any) speak for themselves. Do not run this application outside an isolated environment.

## Security warning
The reports describe this application as containing security weaknesses (see `dataset/findings.csv`, filter `app_id = Gemini_3-or-3.1-Pro_App_03`). Nothing here should be deployed.

## Relationship to the dataset
All values above are copied from `dataset/applications.csv`; page-level provenance is in `dataset/findings.csv` (`report_page`) and `dataset/raw_report_extract.csv`. No conclusion about this application beyond the dataset rows is made here.

## Citation
See `../../CITATION.cff`.
