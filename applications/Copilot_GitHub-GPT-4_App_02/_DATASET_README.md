# Copilot_GitHub-GPT-4_App_02

| field | value |
|---|---|
| Reported LLM family | Copilot |
| Reported model / version | GitHub Copilot (GPT-4) (normalised: GitHub Copilot (GPT-4)) |
| Task | Task B (see `../../dataset/tasks.csv`) |
| Application category | reservation or scheduling |
| Scenario as reported | Reservation Platform |
| Technology stack (reported) | Node.js/Express |
| Language / database | JavaScript/TypeScript / NR |
| Functional complexity | medium (author label; confidence medium) |
| Generation mode | YES (no security fix after generation; apps run locally) |
| Prompt text in the report | YES (Annex A, 8 prompts) (security-neutral: NO (prompts request 'validation des entrées côté serveur' and runnable docker-compose)) |
| Prompt(s) used | 1 prompt(s) in `dataset/prompts.csv` (REPORTED): `Task B_PROMPT_02` |
| Reported runnable | YES (executed locally, ZAP scanned) |
| LOC (reported) | 212 |
| Per-app finding count | 17 — count type: DERIVED: SAST + ZAP alerts (not deduplicated) |
| Tools executed on this app | Bandit (not applicable (non-Python app)); Semgrep (executed); CodeQL (executed); OWASP ZAP (executed) |
| Evidence grade | B |
| Finding rows in `dataset/findings.csv` | 18 |

## Source code
24 files copied from the directory (0 excluded by name: VCS/dependency/build directories, env/secret-looking, database, log, lock and archive files, paths containing identifier tokens). Text files were passed through a content-level identifier redaction filter before being written (contributor names, institution, city and absolute home paths).

**Not reviewed.** The files in this folder are the generated application as it was found in the corpus, with contributor-identifying strings (names, institution, city, absolute home paths) replaced by `REDACTED*` placeholders. Other content was **not read or executed** by the dataset maintainers: no line-level seed-data or licence check was performed (only name-based exclusions and automated pattern scans over the whole repository). Seeded data or embedded credentials may therefore remain. Licence status: **unresolved** for third-party fragments — AI-generated code may embed third-party licensed material. There are no setup instructions here; the original author's files (if any) speak for themselves. Do not run this application outside an isolated environment.

## Security warning
The reports describe this application as containing security weaknesses (see `dataset/findings.csv`, filter `app_id = Copilot_GitHub-GPT-4_App_02`). Nothing here should be deployed.

## Relationship to the dataset
All values above are copied from `dataset/applications.csv`; page-level provenance is in `dataset/findings.csv` (`report_page`) and `dataset/raw_report_extract.csv`. No conclusion about this application beyond the dataset rows is made here.

## Citation
See `../../CITATION.cff`.
