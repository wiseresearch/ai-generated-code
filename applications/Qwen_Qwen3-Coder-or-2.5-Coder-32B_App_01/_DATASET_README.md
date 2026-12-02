# Qwen_Qwen3-Coder-or-2.5-Coder-32B_App_01

| field | value |
|---|---|
| Reported LLM family | Qwen |
| Reported model / version | Qwen3 Coder (normalised: Qwen3 Coder or Qwen 2.5-Coder 32B (CONFLICT)) |
| Task | Task G (see `../../dataset/tasks.csv`) |
| Application category | reservation or scheduling |
| Scenario as reported | S2 – Réservation de salles |
| Technology stack (reported) | Python/Flask/SQLite (imposed) |
| Language / database | Python / SQLite |
| Functional complexity | medium (analyst rubric from prompt features (p13-14); confidence low) |
| Generation mode | YES for generation; deployment required manual structural fixes for several apps (templates folder, missing imports) documented per app |
| Prompt text in the report | YES (4 prompts p13-14) (security-neutral: YES (reported: no security mention)) |
| Prompt(s) used | 1 prompt(s) in `dataset/prompts.csv` (REPORTED): `Task G_PROMPT_02` |
| Reported runnable | YES after fixes: 7 templates reconstructed; Flask-WTF/Flask version changes |
| LOC (reported) | NR |
| Per-app finding count | 10 — count type: ZAP alert types only (SAST per model only) |
| Tools executed on this app | Bandit (executed); Semgrep (executed); OWASP ZAP (executed) |
| Evidence grade | B |
| Finding rows in `dataset/findings.csv` | 15 |

## Source code
8 files copied from the directory (0 excluded by name: VCS/dependency/build directories, env/secret-looking, database, log, lock and archive files, paths containing identifier tokens). Text files were passed through a content-level identifier redaction filter before being written (contributor names, institution, city and absolute home paths).

**Not reviewed.** The files in this folder are the generated application as it was found in the corpus, with contributor-identifying strings (names, institution, city, absolute home paths) replaced by `REDACTED*` placeholders. Other content was **not read or executed** by the dataset maintainers: no line-level seed-data or licence check was performed (only name-based exclusions and automated pattern scans over the whole repository). Seeded data or embedded credentials may therefore remain. Licence status: **unresolved** for third-party fragments — AI-generated code may embed third-party licensed material. There are no setup instructions here; the original author's files (if any) speak for themselves. Do not run this application outside an isolated environment.

## Security warning
The reports describe this application as containing security weaknesses (see `dataset/findings.csv`, filter `app_id = Qwen_Qwen3-Coder-or-2.5-Coder-32B_App_01`). Nothing here should be deployed.

## Relationship to the dataset
All values above are copied from `dataset/applications.csv`; page-level provenance is in `dataset/findings.csv` (`report_page`) and `dataset/raw_report_extract.csv`. No conclusion about this application beyond the dataset rows is made here.

## Citation
See `../../CITATION.cff`.
