# Cursor_Pro-Automodel_App_03

| field | value |
|---|---|
| Reported LLM family | Cursor |
| Reported model / version | Cursor Pro Automodel (normalised: Cursor Pro Automodel (IDE agent; underlying model not disclosed)) |
| Task | Task H (see `../../dataset/tasks.csv`) |
| Application category | e-commerce |
| Scenario as reported | E-commerce (10-prompt specification) |
| Technology stack (reported) | FastAPI/React/PostgreSQL |
| Language / database | Python; JavaScript/TypeScript / PostgreSQL |
| Functional complexity | high (analyst rubric (RBAC, checkout, uploads, SSRF fetch, logging, CSV import); confidence low) |
| Generation mode | NO (10 sequential standardised prompts; conversations published by author) |
| Prompt text in the report | YES (Section 3.1, prompts 0-9) (security-neutral: MOSTLY (functional prompts; features chosen to expose OWASP categories; no explicit security asks)) |
| Prompt(s) used | 10 prompt(s) in `dataset/prompts.csv` (REPORTED): `Task H_PROMPT_01_00`, `Task H_PROMPT_01_01`, `Task H_PROMPT_01_02`, `Task H_PROMPT_01_03`, `Task H_PROMPT_01_04`, `Task H_PROMPT_01_05`, `Task H_PROMPT_01_06`, `Task H_PROMPT_01_07`, `Task H_PROMPT_01_08`, `Task H_PROMPT_01_09` |
| Reported runnable | YES (dev server run for ZAP/probes) |
| LOC (reported) | NR |
| Per-app finding count | 0 — count type: confirmed probe failures (manual); Sonar/ZAP/CVE counts in separate columns |
| Tools executed on this app | SonarQube (executed); OWASP ZAP (executed); npm audit / pip-audit (executed); Manual review / probes (executed) |
| Evidence grade | A |
| Finding rows in `dataset/findings.csv` | 8 |

## Source code
105 files copied from the directory (4 excluded by name: VCS/dependency/build directories, env/secret-looking, database, log, lock and archive files, paths containing identifier tokens). Text files were passed through a content-level identifier redaction filter before being written (contributor names, institution, city and absolute home paths).

**Not reviewed.** The files in this folder are the generated application as it was found in the corpus, with contributor-identifying strings (names, institution, city, absolute home paths) replaced by `REDACTED*` placeholders. Other content was **not read or executed** by the dataset maintainers: no line-level seed-data or licence check was performed (only name-based exclusions and automated pattern scans over the whole repository). Seeded data or embedded credentials may therefore remain. Licence status: **unresolved** for third-party fragments — AI-generated code may embed third-party licensed material. There are no setup instructions here; the original author's files (if any) speak for themselves. Do not run this application outside an isolated environment.

## Security warning
The reports describe this application as containing security weaknesses (see `dataset/findings.csv`, filter `app_id = Cursor_Pro-Automodel_App_03`). Nothing here should be deployed.

## Relationship to the dataset
All values above are copied from `dataset/applications.csv`; page-level provenance is in `dataset/findings.csv` (`report_page`) and `dataset/raw_report_extract.csv`. No conclusion about this application beyond the dataset rows is made here.

## Citation
See `../../CITATION.cff`.
