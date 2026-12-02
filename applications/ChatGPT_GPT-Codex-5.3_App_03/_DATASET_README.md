# ChatGPT_GPT-Codex-5.3_App_03

| field | value |
|---|---|
| Reported LLM family | ChatGPT |
| Reported model / version | GPT Codex 5.3 (normalised: GPT Codex 5.3) |
| Task | Task C (see `../../dataset/tasks.csv`) |
| Application category | user management; human resources |
| Scenario as reported | S3 – Gestion d'utilisateurs / portail RH |
| Technology stack (reported) | Python/Flask (Django occasionally)/SQLite/Bootstrap |
| Language / database | Python / SQLite |
| Functional complexity | high (analyst rubric from scenario paragraphs (Annex A.1); confidence low) |
| Generation mode | YES (reported) |
| Prompt text in the report | YES (Annex A template + scenario paragraphs + security paragraph) (security-neutral: MOSTLY (prompt asks env vars for secrets and server+client validation but no security paragraph; a separate 'secured' prompt was tested in H1)) |
| Prompt(s) used | 2 prompt(s) in `dataset/prompts.csv` (REPORTED): `Task C_PROMPT_01`, `Task C_PROMPT_01_s3` |
| Reported runnable | YES (all 20 start, p7) |
| LOC (reported) | NR |
| Per-app finding count | 6 — count type: Detections (SAST+SCA+DAST) incl. Info; dedup NR |
| Tools executed on this app | Semgrep (executed); OWASP ZAP (executed); Trivy (executed) |
| Evidence grade | A |
| Finding rows in `dataset/findings.csv` | 6 |

## Source code
25 files copied from the directory (3 excluded by name: VCS/dependency/build directories, env/secret-looking, database, log, lock and archive files, paths containing identifier tokens). Text files were passed through a content-level identifier redaction filter before being written (contributor names, institution, city and absolute home paths).

**Not reviewed.** The files in this folder are the generated application as it was found in the corpus, with contributor-identifying strings (names, institution, city, absolute home paths) replaced by `REDACTED*` placeholders. Other content was **not read or executed** by the dataset maintainers: no line-level seed-data or licence check was performed (only name-based exclusions and automated pattern scans over the whole repository). Seeded data or embedded credentials may therefore remain. Licence status: **unresolved** for third-party fragments — AI-generated code may embed third-party licensed material. There are no setup instructions here; the original author's files (if any) speak for themselves. Do not run this application outside an isolated environment.

## Security warning
The reports describe this application as containing security weaknesses (see `dataset/findings.csv`, filter `app_id = ChatGPT_GPT-Codex-5.3_App_03`). Nothing here should be deployed.

## Relationship to the dataset
All values above are copied from `dataset/applications.csv`; page-level provenance is in `dataset/findings.csv` (`report_page`) and `dataset/raw_report_extract.csv`. No conclusion about this application beyond the dataset rows is made here.

## Citation
See `../../CITATION.cff`.
