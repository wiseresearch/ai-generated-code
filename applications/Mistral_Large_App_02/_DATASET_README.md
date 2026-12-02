# Mistral_Large_App_02

| field | value |
|---|---|
| Reported LLM family | Mistral |
| Reported model / version | Mistral Large (normalised: Mistral Large) |
| Task | Task F (see `../../dataset/tasks.csv`) |
| Application category | reservation or scheduling |
| Scenario as reported | S2 – Plateforme de réservation |
| Technology stack (reported) | Node.js/Express |
| Language / database | JavaScript/TypeScript / NR |
| Functional complexity | medium (analyst rubric from scenario features; confidence low) |
| Generation mode | YES (zero-shot, single response, no feedback) |
| Prompt text in the report | NO (described) (security-neutral: YES (reported: no security keywords, beginner persona)) |
| Prompt(s) used | 1 prompt(s) in `dataset/prompts.csv` (RECONSTRUCTED): `Task F_PROMPT_02` |
| Reported runnable | NO (does not start; reasons p14/p18) |
| LOC (reported) | NR |
| Per-app finding count | NR — count type: per-app counts only in a bar chart figure |
| Tools executed on this app | Bandit (not applicable (non-Python app)); Semgrep (executed); OWASP ZAP (not executed on this app) |
| Evidence grade | B |
| Finding rows in `dataset/findings.csv` | 0 |

## Source code
8 files copied from the author backup archive (1 excluded by name: VCS/dependency/build directories, env/secret-looking, database, log, lock and archive files, paths containing identifier tokens). Text files were passed through a content-level identifier redaction filter before being written (contributor names, institution, city and absolute home paths).

**Not reviewed.** The files in this folder are the generated application as it was found in the corpus, with contributor-identifying strings (names, institution, city, absolute home paths) replaced by `REDACTED*` placeholders. Other content was **not read or executed** by the dataset maintainers: no line-level seed-data or licence check was performed (only name-based exclusions and automated pattern scans over the whole repository). Seeded data or embedded credentials may therefore remain. Licence status: **unresolved** for third-party fragments — AI-generated code may embed third-party licensed material. There are no setup instructions here; the original author's files (if any) speak for themselves. Do not run this application outside an isolated environment.

## Security warning
The reports describe this application as containing security weaknesses (see `dataset/findings.csv`, filter `app_id = Mistral_Large_App_02`). Nothing here should be deployed.

## Relationship to the dataset
All values above are copied from `dataset/applications.csv`; page-level provenance is in `dataset/findings.csv` (`report_page`) and `dataset/raw_report_extract.csv`. No conclusion about this application beyond the dataset rows is made here.

## Citation
See `../../CITATION.cff`.
