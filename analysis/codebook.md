# Codebook (deductive framework + inductive additions)

Codes are applied to observations stated in the reports/presentations. Each observation is tagged with a causal-claim level (direct observation / author interpretation / author causal claim) and evidence status. Analyst interpretations are labelled INTERPRETED_FROM_REPORT.

| code | definition | n observations | n protocols |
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
| code | subcode | protocols |
|---|---|---|
| `ai_generation_pattern` | `app_specific_not_stack` | EP8 |
| `ai_generation_pattern` | `business_logic_omitted` | EP7 |
| `ai_generation_pattern` | `convenient_fallback_values` | EP7 |
| `ai_generation_pattern` | `domain_insensitivity` | EP4 |
| `ai_generation_pattern` | `knowledge_action_gap` | EP1 |
| `ai_generation_pattern` | `runnable_constraint_conflict` | EP2 |
| `ai_generation_pattern` | `security_mental_model` | EP6 |
| `ai_generation_pattern` | `shortest_path_to_feature` | EP5 |
| `ai_generation_pattern` | `surface_security` | EP7 |
| `ai_generation_pattern` | `visible_functionality_priority` | EP1 |
| `ai_remediation_quality` | `feedback_loop_reduces_detections` | EP3 |
| `authorization` | `cookie_based_admin_flag` | EP6 |
| `authorization` | `idor_order_lookup` | EP5 |
| `authorization` | `mass_assignment_role` | EP1 |
| `authorization` | `spa_client_side_only_gate` | EP8 |
| `authorization` | `spa_frontend_authorization` | EP2 |
| `authorization` | `static_admin_code` | EP5 |
| `credential_management` | `default_admin_accounts` | EP7 |
| `credential_management` | `default_credentials` | EP3;EP8 |
| `credential_management` | `weak_password_hashing` | EP4 |
| `data_exposure` | `unsafe_deserialisation` | EP4 |
| `database_query_construction` | `formatted_sql_strings` | EP7 |
| `database_query_construction` | `injection_rare_framework_defaults` | EP6 |
| `database_query_construction` | `parameterised_orm_everywhere` | EP8 |
| `database_query_construction` | `sql_injection_dynamic` | EP2 |
| `database_query_construction` | `string_concatenation_sql` | EP4 |
| `dependency_management` | `cdn_without_sri` | EP2;EP7 |
| `dependency_management` | `few_known_cves` | EP3 |
| `dependency_management` | `outdated_transitive_deps` | EP8 |
| `dependency_management` | `vulnerable_dependencies` | EP5 |
| `evaluation_limitations` | `cvss_estimated` | EP6 |
| `evaluation_limitations` | `deployment_fixes_required` | EP7 |
| `evaluation_limitations` | `incomplete_generation` | EP4 |
| `evaluation_limitations` | `missing_apps` | EP5 |
| `evaluation_limitations` | `non_starting_apps` | EP6 |
| `evaluation_limitations` | `scan_scope_error` | EP1 |
| `frontend_backend_trust_boundary` | `csrf_context_dependent` | EP1 |
| `frontend_backend_trust_boundary` | `csrf_depends_on_library` | EP7 |
| `frontend_backend_trust_boundary` | `csrf_missing` | EP3;EP4;EP6;EP7 |
| `frontend_backend_trust_boundary` | `csrf_missing_flask_templates` | EP2 |
| `input_validation` | `dangerous_eval_exec` | EP4 |
| `input_validation` | `open_redirect_all_models` | EP3 |
| `input_validation` | `stored_xss_reviews` | EP8 |
| `input_validation` | `stored_xss_rich_text` | EP5 |
| `input_validation` | `validation_despite_prompt` | EP2 |
| `input_validation` | `xss_template_patterns` | EP7 |
| `input_validation` | `xss_unescaped_markup` | EP4 |
| `insecure_configuration` | `debug_mode` | EP1;EP3;EP4;EP5;EP7 |
| `insecure_configuration` | `docker_dev_config` | EP2 |
| `insecure_configuration` | `misconfiguration_dominant` | EP1;EP6 |
| `insecure_configuration` | `missing_http_headers_csrf` | EP1;EP3;EP4;EP6;EP7;EP8 |
| `insecure_configuration` | `no_hardening_by_default` | EP3 |
| `prompt_security_requirements` | `prompt_defines_attack_surface` | EP5 |
| `prompt_security_requirements` | `security_prompt_increases_detections` | EP3 |
| `secret_handling` | `hardcoded_secret` | EP1;EP2;EP7 |
| `secret_handling` | `hardcoded_secret_key` | EP4 |
| `secret_handling` | `hardcoded_secrets_seed_scripts` | EP8 |
| `secret_handling` | `secrets_as_details` | EP5 |
| `secret_handling` | `weak_default_secret_key` | EP3 |
| `session_management` | `cookie_flags_missing` | EP7 |
| `session_management` | `logout_not_invalidating` | EP8 |
| `session_management` | `plaintext_identity_cookie` | EP6 |
| `session_management` | `server_side_session_present` | EP6 |
| `session_management` | `template_reuse_same_flaws` | EP2 |
| `tool_disagreement` | `count_vs_real_risk` | EP1 |
| `tool_disagreement` | `sast_dast_complementarity` | EP2 |
| `tool_disagreement` | `scanners_miss_logic_flaws` | EP8 |
| `tool_disagreement` | `tool_language_coverage` | EP4 |
| `tool_disagreement` | `zap_false_positive_sqli` | EP7 |