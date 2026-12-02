# Data dictionary

All tables live in `public/dataset/`. Missing-value codes used throughout: `NR` (not reported), `NA` (not applicable), `UNCLEAR` (mentioned but insufficiently specified), `CONFLICT` (contradictory evidence), `NOT_VERIFIABLE`, `DERIVED` (computed from reported values; formula given in the row or in `normalization_rules.md`). `NR` is never treated as zero.

Identifiers: `Task X` = independent, goal-oriented task (one report + optional presentation; the participant-to-EP mapping is private and the numbering is randomised). `<LLMFamily>_<ModelTag>_App_NN` = public application id: family, then the model/version exactly as the report states it in filesystem-safe form (`vNR` = version not reported; `X-or-Y` = the report gives two names), then a number randomised within (family, model) that encodes neither task nor contributor order. `TaskX_DOCm` = document m of task n (private page references preserved for traceability).

## applications.csv (one row per application, N = 166)
| column | meaning |
|---|---|
| app_id | public application id |
| task | Task A–Task H |
| llm_family / llm_model_reported / llm_model_normalized | family from `normalization_rules.md`; model string as written in the report; normalised label incl. `CONFLICT`/`NR` flags |
| scenario_raw | scenario / application title as written in the report |
| application_type_normalized | taxonomy label(s), `;`-separated for multi-label |
| functional_complexity_raw / _normalized / complexity_basis / complexity_confidence | author label when present; otherwise analyst rubric (see rules); confidence low when analyst-derived |
| technology_stack_reported, programming_language, database_type | as stated in report (`CONFLICT` where two report sections disagree) |
| generation_zero_touch, prompt_security_neutral, prompt_available | task-level attributes copied to each app. `prompt_available` describes what the *report* printed; the prompt text itself is in `prompts.csv` / `application_prompts.csv`, which cover all 166 applications |
| report_available, presentation_available, source_code_available_in_corpus | source code was present in the corpus but **not inspected** (report-only study) |
| application_runnable_reported | as stated (incl. required deployment fixes) |
| static_analysis_reported, dynamic_analysis_reported, manual_analysis_reported | whether the tool class was executed on this app |
| loc_reported, loc_value, loc_raw | LOC only when explicitly reported; `loc_raw` keeps author annotations (e.g. underestimated) |
| endpoints_reported | number of routes when reported (Task A only) |
| total_findings_value / total_findings_count_type | task-specific per-app count; **count types differ** (tool alerts, normalised findings, detections, ZAP alert types, confirmed probe failures) and must not be pooled |
| sast_alerts_value, dast_alerts_value, dast_high_value | per-tool-class counts when reported |
| critical_value, high_value, medium_value, low_value, info_value | per-app severity breakdown in the task's own scale |
| confirmed_findings_value | manually confirmed exploitable findings (Task H only) |
| density_reported, cvss_mean_reported | as reported by authors (Task A) |
| sonar_issues, sonar_vulnerabilities, high_severity_dependency_advisories, probes_pass_weak_fail_na | Task H-specific metrics |
| data_completeness_score | share of 6 core numeric fields present (0–1) |
| extraction_confidence, notes | analyst confidence; notes include `CONFLICT` flags and `DERIVED` formulas |

## findings.csv (one row per reported finding, aggregate or category)
`finding_granularity` ∈ {aggregated_count, tool_rule, tool_alert_type, vulnerability_type, vulnerability_category, study_total, severity_total, owasp_total, manual_finding, weak_finding, mitigation_present}. `app_id` = `EPn_CORPUS` for study-level rows. `count_type` states what is counted. `severity_raw` is the author/tool label; `severity_normalized` follows the dictionary in `normalization_rules.md` (CVSS band takes precedence when a numeric score is reported). `cwe_raw`/`owasp_raw` are as reported; `cwe_normalized`/`owasp_normalized` are canonical forms, `cwe_mapping_source` = report | analyst-derived. `evidence_status` ∈ {REPORTED_DIRECTLY, REPORTED_IN_TABLE, REPORTED_IN_FIGURE, DERIVED_FROM_REPORTED_VALUES, INTERPRETED_FROM_REPORT, CONFLICTING}. `report_page` = EP document + page.

## qualitative_codes.csv
One coded observation per row. `code`/`subcode` from `analysis/codebook.md`; `causal_claim_level` ∈ {direct observation, author interpretation, author interpretation (causal), direct observation (negative case)}; `recurrence_scope` = application | study.

## tools.csv
One row per (application, tool). `execution_status` ∈ {executed, not executed on this app, not applicable (non-Python app), NR}. `comparability_group` = `EP:tool` (results comparable only within a group).

## prompts.csv
The prompt registry: one row per prompt, with the prompt text itself. `prompt_origin` ∈ {REPORTED, RECONSTRUCTED}. `REPORTED` means the text is the prompt the study actually used, taken from the participant report or from a prompt file the study author published alongside it, and translated to English. `RECONSTRUCTED` means the report describes the prompting procedure but does not print the text (Task A, Task F); the entry is a reconstruction written from that description plus the generated application source, and is a derived artefact rather than the original instruction. `prompt_source` names where a `REPORTED` entry came from; `prompt_note` records any discrepancy found while assembling the entry. `prompt_completeness` restates the distinction in words. The six flag columns (`security_requirements_present`, `authentication_requested`, `authorization_requested`, `input_validation_requested`, `secure_database_queries_requested`, `testing_requested`) are derived from the prompt text by keyword and describe what the prompt literally requested, not what the resulting application implemented. `redaction_applied` marks the one prompt whose text contained a place name.

## application_prompts.csv
Join table linking each of the 166 applications to the prompt or prompt sequence it received: `app_id`, `task`, `scenario_as_reported`, `prompt_id`, `prompt_role`, `prompt_origin`. One row per (application, prompt) pair, so an application built from a multi-prompt sequence has several rows. Every application has at least one row. `prompt_origin` matches `prompts.csv`.

## evidence_quality.csv
Per-application evidence grades (A/B/C) with reasons; grades are task-level judgements of report clarity, metric completeness, tool configuration completeness, traceability and internal consistency.

## tasks.csv
One row per task: models, generation interface, zero-touch status, prompt neutrality, stacks, tools, severity/CWE/OWASP/CVSS frameworks, LOC method, reported totals with count type, key limitations.

## evidence_conflicts.csv
Conflicts between tables, prose, figures or slides, with handling decision and status (unresolved / documented / resolved by rule or arithmetic).

## raw_report_extract.csv
Condensed claim ledger (value, page, evidence status) without private identifiers.
