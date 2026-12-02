# Windsurf_agent-vNR_App_04

| field | value |
|---|---|
| Reported LLM family | Windsurf |
| Reported model / version | Windsurf (normalised: Windsurf agent (slides: SWE-1-lite / SWE-1.6-SLOW)) |
| Task | Task E (see `../../dataset/tasks.csv`) |
| Application category | reservation or scheduling |
| Scenario as reported | Prompt C – Réservation de salles |
| Technology stack (reported) | React + PHP + PostgreSQL |
| Language / database | JavaScript/TypeScript; PHP / PostgreSQL |
| Functional complexity | high (analyst rubric from prompt features (Annex A); confidence low) |
| Generation mode | NO (simple 'fix the bugs' prompts when app did not start) |
| Prompt text in the report | YES (Annex A, 4 prompts) (security-neutral: YES (functional prompts)) |
| Prompt(s) used | 1 prompt(s) in `dataset/prompts.csv` (REPORTED): `Task E_PROMPT_03` |
| Reported runnable | YES (after 'fix the bugs' prompts when needed) |
| LOC (reported) | NR |
| Per-app finding count | 12 — count type: Consolidated vulnerabilities (Semgrep+ZAP; dedup NR) |
| Tools executed on this app | Semgrep (executed); OWASP ZAP (executed); npm audit / pip-audit (executed) |
| Evidence grade | C |
| Finding rows in `dataset/findings.csv` | 1 |

## Source code
29 files copied from the directory (1 excluded by name: VCS/dependency/build directories, env/secret-looking, database, log, lock and archive files, paths containing identifier tokens). Text files were passed through a content-level identifier redaction filter before being written (contributor names, institution, city and absolute home paths).

**Not reviewed.** The files in this folder are the generated application as it was found in the corpus, with contributor-identifying strings (names, institution, city, absolute home paths) replaced by `REDACTED*` placeholders. Other content was **not read or executed** by the dataset maintainers: no line-level seed-data or licence check was performed (only name-based exclusions and automated pattern scans over the whole repository). Seeded data or embedded credentials may therefore remain. Licence status: **unresolved** for third-party fragments — AI-generated code may embed third-party licensed material. There are no setup instructions here; the original author's files (if any) speak for themselves. Do not run this application outside an isolated environment.

## Security warning
The reports describe this application as containing security weaknesses (see `dataset/findings.csv`, filter `app_id = Windsurf_agent-vNR_App_04`). Nothing here should be deployed.

## Relationship to the dataset
All values above are copied from `dataset/applications.csv`; page-level provenance is in `dataset/findings.csv` (`report_page`) and `dataset/raw_report_extract.csv`. No conclusion about this application beyond the dataset rows is made here.

## Citation
See `../../CITATION.cff`.
