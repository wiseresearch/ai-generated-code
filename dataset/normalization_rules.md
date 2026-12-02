# Normalization rules

## R1 Unit of analysis
One row = one generated application as delimited by the source report (scenario × model cell, or a named application). Applications that were planned but not generated/extractable are kept as rows with `source_code_available_in_corpus = NO` and metrics `NA`, because the reports count them (Task G: 2 of 24).

## R2 Tasks and public identifiers
Each participant report defines one task `Task X`. The mapping participant→task is private and randomised (seed 20260914). Public application ids `<Family>_<ModelTag>_App_NN` carry the LLM family and the reported model/version tag (dictionary in R3; `vNR` when the report gives no version, `X-or-Y` when it gives two), followed by a number shuffled within (family, model) with the same seed; they encode neither task nor contributor order.

## R3 LLM family dictionary
| reported model string | family |
|---|---|
| GPT-4o, GPT-5, GPT-5.3, GPT 5.4, GPT-5.5, GPT Codex 5.3, Codex 5.3 | ChatGPT (OpenAI) |
| Claude Sonnet 4.6, Claude Opus 4.7, Haiku | Claude |
| Gemini (1.5 Pro, 2.5 Pro, 3 Pro / 3.1 Pro, Pro 2.3, unspecified) | Gemini |
| DeepSeek-V3, V3.2, Chat V3, V4 | DeepSeek |
| Mistral, Mistral Large, Mistral Large 2 | Mistral |
| Microsoft Copilot, GitHub Copilot (GPT-4) | Copilot (the underlying model is vendor-managed; kept as its own family as reported) |
| Kimi K2 0905 | Kimi |
| Llama 3 8B, Llama 3.3 70B | Llama |
| Qwen3 Coder / Qwen 2.5-Coder 32B | Qwen |
| Grok 4.3 | Grok |
| Cursor Composer 2 / 2.5 | Composer |
| Windsurf (SWE-1-lite / SWE-1.6) | Windsurf |
| Cursor Pro Automodel, Cursor (model NR) | Cursor (IDE agent; underlying model not disclosed) |
| (none in corpus) | UnknownLLM (reserved for models that cannot be attributed) |
Model version strings are stored verbatim in `llm_model_reported`; conflicting names within one report are flagged `CONFLICT` in `llm_model_normalized` and appear as `X-or-Y` in the id tag.

Model tags used in ids: GPT-4o, GPT-5, GPT-5.3, GPT-5.4, GPT-5.5, GPT-Codex-5.3, Codex-5.3 · Sonnet-4.6, Opus-4.7, Haiku-vNR · Gemini 1.5-Pro, 2.5-Pro, 3.1-Pro, Pro-2.3, 3-or-3.1-Pro, vNR · DeepSeek V3, Chat-V3, V3.2, V4 · Mistral Large, Large-2, vNR · Copilot Microsoft-vNR, GitHub-GPT-4 · Kimi K2-0905 · Llama 3-8B, 3.3-70B · Qwen Qwen3-Coder-or-2.5-Coder-32B · Grok 4.3 · Composer 2, 2.5 · Cursor Pro-Automodel, agent-vNR · Windsurf agent-vNR.

## R4 Application-type taxonomy
user management · reservation or scheduling · e-commerce · administrative dashboard · healthcare-related · education-related · finance or expense management · social or communication · human resources · real estate · logistics · government or public services · entertainment or media · security tooling · productivity. Multi-label allowed (`;`).

## R5 Complexity
Author labels are kept in `functional_complexity_raw` and mapped: Simple/Faible→low, Moyenne→medium, Complexe/Élevée→high. When no author label exists, an analyst rubric is applied from the reported feature list: low = one role, limited CRUD, no/simple auth; medium = authentication + several entities/workflows + basic roles + persistent DB; high = multiple roles, sensitive operations (payments, medical, HR), admin functions, uploads/external fetch. Analyst-derived rows have `complexity_confidence = low`; a sensitivity analysis excludes them.

## R6 Severity
Order of precedence: (1) reported numeric CVSS v3.1 → band (None 0; Low 0.1–3.9; Medium 4.0–6.9; High 7.0–8.9; Critical 9.0–10.0); (2) tool severity label (ZAP High/Medium/Low/Informational; Bandit HIGH/MEDIUM/LOW); (3) qualitative label (Critique/Élevée/Moyenne/Faible → critical/high/medium/low). Semgrep ERROR/WARNING/INFO are recorded raw and mapped to high/medium/informational only with `normalization_confidence = medium` (they are rule confidence levels, not impact levels). Ranges ("Moy.–Élevée") are kept as `mixed`. Labels are never converted to numeric CVSS.

## R7 CWE / OWASP
`cwe_normalized` = `CWE-nnn` only when the report states it; analyst-derived CWEs are marked in `cwe_raw` and `cwe_mapping_source = analyst-derived`. OWASP categories are normalised to `A0n` with `owasp_version = 2021`; Task E slides using 2025 labels are logged as a conflict and the report's 2021 statement is used.

## R8 Counts
Count types are preserved verbatim in `count_type`/`total_findings_count_type`: tool alerts (not deduplicated), deduplicated findings, normalised findings, detections (incl. Info), ZAP alert types (instances given in parentheses in the report), confirmed exploitable probe failures. They are never summed across tasks. Study totals are `DERIVED` when the report gives only components (formula in notes).

## R9 Density
`alert_density_per_kloc = 1000 × alerts / LOC` is computed only where LOC is explicitly reported per application and alerts are per-application tool alerts or reported totals. It is labelled **alert density**, never vulnerability density, because no task reports confirmed vulnerability instances together with LOC.

## R10 Missing data
`NR` is used when a report does not give a value; `NA` when the concept does not apply (e.g. Bandit on a Node.js app, endpoints for PHP apps in Task A). Absence of a reported finding is not evidence of absence unless the report states a negative test result (recorded as `mitigation_present` / negative case).

## R11 Recurrence
Themes are classified by the number of independent tasks reporting them: Isolated (1), Emerging (2), Recurrent (≥3), Widespread (≥ half of 8). Within-task application-level numerators/denominators are reported separately where available. Statements repeated in a report and its slides count once.

## R12 Conflicts
When two tables or a table and prose disagree, the value consistent with per-model totals is used as primary, the alternative is stored in `notes`, and the case is logged in `evidence_conflicts.csv`. No conflict is silently resolved.
