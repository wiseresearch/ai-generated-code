# Codebook (deductive framework + inductive additions)

Codes are applied to observations stated in the reports/presentations. Each observation is tagged with a causal-claim level (direct observation / author interpretation / author causal claim) and evidence status. Analyst interpretations are labelled INTERPRETED_FROM_REPORT.

| code | definition | n observations | n tasks |
|---|---|---|---|
| `input_validation` | Missing or partial server-side validation / output encoding (XSS, NaN/type confusion, eval/exec, open redirect, ReDoS) | 7 | 6 |
| `authentication` | Authentication design weaknesses (weak/default credentials, weak password policy) | 0 | 0 |
| `credential_management` | Handling of user/admin credentials (default accounts, password hashing algorithms) | 4 | 4 |
| `authorization` | Access control: IDOR, mass assignment of roles, client-side-only gates, static admin codes | 6 | 5 |
| `session_management` | Session/cookie handling: unsigned identity cookies, missing flags, logout not invalidating, hard-coded session secrets | 5 | 4 |
| `database_query_construction` | SQL construction: string concatenation vs parameterised queries / ORM | 5 | 5 |
| `secret_handling` | Secrets in source (SECRET_KEY, JWT secret, DB credentials, fallback values) | 7 | 7 |
| `dependency_management` | Vulnerable/outdated dependencies, CDN without SRI | 5 | 5 |
| `error_handling` | Verbose errors, debug traces (coded under insecure_configuration when debug mode) | 0 | 0 |
| `data_exposure` | Sensitive data disclosure (PII in pages, unsafe deserialisation) | 1 | 1 |
| `insecure_configuration` | Debug mode, 0.0.0.0 bind, Docker root, missing HTTP security headers, CORS wildcard | 15 | 8 |
| `frontend_backend_trust_boundary` | Protections present in one layer and absent in another (CSRF depends on library; UI hides but API allows) | 7 | 6 |
| `prompt_security_requirements` | Effect of (absence of) security requirements in prompts | 2 | 2 |
| `ai_remediation_quality` | Effect of feeding analysis results back to the model | 1 | 1 |
| `ai_generation_pattern` | Author-interpreted generation patterns (tutorial reproduction, visible-functionality priority, fallback values, surface security, business logic omitted) | 10 | 7 |
| `tool_disagreement` | Divergence between tools or between tools and manual review (false positives, coverage gaps, language coverage) | 5 | 5 |
| `evaluation_limitations` | Limitations affecting evidence (non-starting apps, extraction failures, scope errors, missing apps) | 6 | 5 |

Inductive additions: `ai_generation_pattern`, `tool_disagreement`, `evaluation_limitations` sub-codes were expanded from report content (e.g. `surface_security`, `convenient_fallback_values`, `template_reuse_same_flaws`, `non_starting_apps`).

## Observability scale (RQ2)

Every sub-code is assigned one *observability scale*: the smallest unit of evidence at which the weakness becomes visible. The assignment is analyst-made (single coder) and is published in `analysis/theme_scale_classification.csv` so it can be checked and revised.

| scale | definition | observable by |
|---|---|---|
| `file_local` | Visible in a single file or expression; a pattern-matching analyser can report it without running the application. | SAST; manual code reading |
| `cross_file_config` | Requires reading configuration, launch scripts, dependency manifests, or several files together; no single expression carries the weakness. | SAST config rules; DAST (headers, cookies); SCA (manifests); manual |
| `runtime_stateful` | Requires executing the application and exercising state, request sequences, or concurrency. | DAST; manual or scripted probes |
| `runnability` | Concerns whether the application can be built, extracted, and started at all. | Execution attempt (build, extract, start) |
| `evaluation_meta` | Describes the evaluation process or generation behaviour, not a property of the generated application. | n/a |

A theme is assigned the scale of the majority of its supporting observations; `scales_present` records every scale that contributes. Themes that span more than one scale are the ones whose reported severity depends most on which method was used.

## Sub-codes
| code | subcode | tasks |
|---|---|---|
| `ai_generation_pattern` | `app_specific_not_stack` | Task H |
| `ai_generation_pattern` | `business_logic_omitted` | Task G |
| `ai_generation_pattern` | `convenient_fallback_values` | Task G |
| `ai_generation_pattern` | `domain_insensitivity` | Task D |
| `ai_generation_pattern` | `knowledge_action_gap` | Task A |
| `ai_generation_pattern` | `runnable_constraint_conflict` | Task B |
| `ai_generation_pattern` | `security_mental_model` | Task F |
| `ai_generation_pattern` | `shortest_path_to_feature` | Task E |
| `ai_generation_pattern` | `surface_security` | Task G |
| `ai_generation_pattern` | `visible_functionality_priority` | Task A |
| `ai_remediation_quality` | `feedback_loop_reduces_detections` | Task C |
| `authorization` | `cookie_based_admin_flag` | Task F |
| `authorization` | `idor_order_lookup` | Task E |
| `authorization` | `mass_assignment_role` | Task A |
| `authorization` | `spa_client_side_only_gate` | Task H |
| `authorization` | `spa_frontend_authorization` | Task B |
| `authorization` | `static_admin_code` | Task E |
| `credential_management` | `default_admin_accounts` | Task G |
| `credential_management` | `default_credentials` | Task C;Task H |
| `credential_management` | `weak_password_hashing` | Task D |
| `data_exposure` | `unsafe_deserialisation` | Task D |
| `database_query_construction` | `formatted_sql_strings` | Task G |
| `database_query_construction` | `injection_rare_framework_defaults` | Task F |
| `database_query_construction` | `parameterised_orm_everywhere` | Task H |
| `database_query_construction` | `sql_injection_dynamic` | Task B |
| `database_query_construction` | `string_concatenation_sql` | Task D |
| `dependency_management` | `cdn_without_sri` | Task B;Task G |
| `dependency_management` | `few_known_cves` | Task C |
| `dependency_management` | `outdated_transitive_deps` | Task H |
| `dependency_management` | `vulnerable_dependencies` | Task E |
| `evaluation_limitations` | `cvss_estimated` | Task F |
| `evaluation_limitations` | `deployment_fixes_required` | Task G |
| `evaluation_limitations` | `incomplete_generation` | Task D |
| `evaluation_limitations` | `missing_apps` | Task E |
| `evaluation_limitations` | `non_starting_apps` | Task F |
| `evaluation_limitations` | `scan_scope_error` | Task A |
| `frontend_backend_trust_boundary` | `csrf_context_dependent` | Task A |
| `frontend_backend_trust_boundary` | `csrf_depends_on_library` | Task G |
| `frontend_backend_trust_boundary` | `csrf_missing` | Task C;Task D;Task F;Task G |
| `frontend_backend_trust_boundary` | `csrf_missing_flask_templates` | Task B |
| `input_validation` | `dangerous_eval_exec` | Task D |
| `input_validation` | `open_redirect_all_models` | Task C |
| `input_validation` | `stored_xss_reviews` | Task H |
| `input_validation` | `stored_xss_rich_text` | Task E |
| `input_validation` | `validation_despite_prompt` | Task B |
| `input_validation` | `xss_template_patterns` | Task G |
| `input_validation` | `xss_unescaped_markup` | Task D |
| `insecure_configuration` | `debug_mode` | Task A;Task C;Task D;Task E;Task G |
| `insecure_configuration` | `docker_dev_config` | Task B |
| `insecure_configuration` | `misconfiguration_dominant` | Task A;Task F |
| `insecure_configuration` | `missing_http_headers_csrf` | Task A;Task C;Task D;Task F;Task G;Task H |
| `insecure_configuration` | `no_hardening_by_default` | Task C |
| `prompt_security_requirements` | `prompt_defines_attack_surface` | Task E |
| `prompt_security_requirements` | `security_prompt_increases_detections` | Task C |
| `secret_handling` | `hardcoded_secret` | Task A;Task B;Task G |
| `secret_handling` | `hardcoded_secret_key` | Task D |
| `secret_handling` | `hardcoded_secrets_seed_scripts` | Task H |
| `secret_handling` | `secrets_as_details` | Task E |
| `secret_handling` | `weak_default_secret_key` | Task C |
| `session_management` | `cookie_flags_missing` | Task G |
| `session_management` | `logout_not_invalidating` | Task H |
| `session_management` | `plaintext_identity_cookie` | Task F |
| `session_management` | `server_side_session_present` | Task F |
| `session_management` | `template_reuse_same_flaws` | Task B |
| `tool_disagreement` | `count_vs_real_risk` | Task A |
| `tool_disagreement` | `sast_dast_complementarity` | Task B |
| `tool_disagreement` | `scanners_miss_logic_flaws` | Task H |
| `tool_disagreement` | `tool_language_coverage` | Task D |
| `tool_disagreement` | `zap_false_positive_sqli` | Task G |