#!/usr/bin/env python3
"""Phase 5b: observability-scale classification (RQ2) and protocol-robustness analysis (RQ3).

Reads only public/dataset/*.csv and public/analysis/theme_matrix.csv, and writes
public/analysis/theme_scale_classification.csv and public/analysis/theme_robustness.csv.

Uses the standard library only so the analysis runs without pandas/matplotlib.
"""
from __future__ import annotations

import csv
from collections import Counter, defaultdict
from pathlib import Path

def find_public() -> Path:
    """Walk up from this script and return the outermost public dataset root."""
    matches = [p for p in Path(__file__).resolve().parents if (p / "dataset" / "qualitative_codes.csv").is_file()]
    if not matches:
        raise SystemExit("could not locate the public dataset root")
    return matches[-1]


PUB = find_public()
DS = PUB / "dataset"
AN = PUB / "analysis"
# The release ships a second, identical copy of analysis/ inside the dataset folder.
AN_COPIES = [AN] + [p for p in (PUB / "ai-generated-app-security-dataset" / "analysis",) if p.is_dir()]

RD = dict(encoding="utf-8", newline="")


def read(name: str) -> list[dict[str, str]]:
    with (DS / name).open(**RD) as fh:
        return list(csv.DictReader(fh))


def read_analysis(name: str) -> list[dict[str, str]]:
    with (AN / name).open(**RD) as fh:
        return list(csv.DictReader(fh))


def write(name: str, rows: list[dict[str, object]], fields: list[str]) -> None:
    for target in AN_COPIES:
        with (target / name).open("w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=fields)
            w.writeheader()
            w.writerows(rows)


# --------------------------------------------------------------------------- inputs
qual = read("qualitative_codes.csv")
eps = read("tasks.csv")
themes = read_analysis("theme_matrix.csv")
themes_by_name = {r["theme"]: r for r in themes}

PROTOCOLS = [r["task"] for r in eps]
N_EP = len(PROTOCOLS)

# --------------------------------------------------------------------------- scale model
# Four observability scales plus a meta level for codes that describe the evaluation
# rather than a property of the generated application.
SCALES = {
    "file_local": "Visible in a single file or expression; a pattern-matching analyser can report it without running the application.",
    "cross_file_config": "Requires reading configuration, launch scripts, dependency manifests, or several files together; no single expression carries the weakness.",
    "runtime_stateful": "Requires executing the application and exercising state, request sequences, or concurrency.",
    "runnability": "Concerns whether the application can be built, extracted, and started at all.",
    "evaluation_meta": "Describes the evaluation process or generation behaviour, not a property of the generated application.",
}

# Subcode -> scale. Every subcode present in qualitative_codes.csv must appear here.
SUBCODE_SCALE = {
    # input validation / output encoding
    "dangerous_eval_exec": "file_local",
    "open_redirect_all_models": "file_local",
    "validation_despite_prompt": "file_local",
    "xss_template_patterns": "file_local",
    "xss_unescaped_markup": "file_local",
    "stored_xss_reviews": "runtime_stateful",
    "stored_xss_rich_text": "runtime_stateful",
    # credential management
    "weak_password_hashing": "file_local",
    "default_admin_accounts": "cross_file_config",
    "default_credentials": "cross_file_config",
    # authorization
    "static_admin_code": "file_local",
    "spa_client_side_only_gate": "cross_file_config",
    "spa_frontend_authorization": "cross_file_config",
    "cookie_based_admin_flag": "runtime_stateful",
    "idor_order_lookup": "runtime_stateful",
    "mass_assignment_role": "runtime_stateful",
    # session management
    "cookie_flags_missing": "cross_file_config",
    "template_reuse_same_flaws": "cross_file_config",
    "logout_not_invalidating": "runtime_stateful",
    "plaintext_identity_cookie": "runtime_stateful",
    "server_side_session_present": "runtime_stateful",
    # query construction
    "formatted_sql_strings": "file_local",
    "injection_rare_framework_defaults": "file_local",
    "parameterised_orm_everywhere": "file_local",
    "string_concatenation_sql": "file_local",
    "sql_injection_dynamic": "runtime_stateful",
    # secret handling
    "hardcoded_secret": "file_local",
    "hardcoded_secret_key": "file_local",
    "hardcoded_secrets_seed_scripts": "file_local",
    "secrets_as_details": "file_local",
    "weak_default_secret_key": "file_local",
    # dependencies
    "cdn_without_sri": "cross_file_config",
    "few_known_cves": "cross_file_config",
    "outdated_transitive_deps": "cross_file_config",
    "vulnerable_dependencies": "cross_file_config",
    # data exposure
    "unsafe_deserialisation": "file_local",
    # configuration
    "debug_mode": "cross_file_config",
    "docker_dev_config": "cross_file_config",
    "misconfiguration_dominant": "cross_file_config",
    "missing_http_headers_csrf": "cross_file_config",
    "no_hardening_by_default": "cross_file_config",
    # cross-layer trust boundary
    "csrf_context_dependent": "cross_file_config",
    "csrf_depends_on_library": "cross_file_config",
    "csrf_missing": "cross_file_config",
    "csrf_missing_flask_templates": "cross_file_config",
    # evaluation / generation meta
    "app_specific_not_stack": "evaluation_meta",
    "business_logic_omitted": "evaluation_meta",
    "convenient_fallback_values": "evaluation_meta",
    "domain_insensitivity": "evaluation_meta",
    "knowledge_action_gap": "evaluation_meta",
    "runnable_constraint_conflict": "evaluation_meta",
    "security_mental_model": "evaluation_meta",
    "shortest_path_to_feature": "evaluation_meta",
    "surface_security": "evaluation_meta",
    "visible_functionality_priority": "evaluation_meta",
    "feedback_loop_reduces_detections": "evaluation_meta",
    "count_vs_real_risk": "evaluation_meta",
    "sast_dast_complementarity": "evaluation_meta",
    "scanners_miss_logic_flaws": "evaluation_meta",
    "tool_language_coverage": "evaluation_meta",
    "zap_false_positive_sqli": "evaluation_meta",
    "cvss_estimated": "evaluation_meta",
    "deployment_fixes_required": "runnability",
    "incomplete_generation": "runnability",
    "missing_apps": "runnability",
    "non_starting_apps": "runnability",
    "scan_scope_error": "evaluation_meta",
    "prompt_defines_attack_surface": "evaluation_meta",
    "security_prompt_increases_detections": "evaluation_meta",
}

# Theme -> the codebook subcodes that support it. Protocols are taken from
# theme_matrix.csv so that both new tables agree with the published recurrence.
THEME_SUBCODES = {
    "hard-coded secrets / weak or fallback secret key": [
        "hardcoded_secret",
        "hardcoded_secret_key",
        "hardcoded_secrets_seed_scripts",
        "secrets_as_details",
        "weak_default_secret_key",
    ],
    "default or weak admin credentials": [
        "default_admin_accounts",
        "default_credentials",
        "weak_password_hashing",
    ],
    "debug mode / development configuration left on": ["debug_mode", "docker_dev_config"],
    "missing HTTP security headers (CSP, X-Frame-Options, SRI...)": [
        "missing_http_headers_csrf",
        "no_hardening_by_default",
    ],
    "missing CSRF protection": [
        "csrf_context_dependent",
        "csrf_depends_on_library",
        "csrf_missing",
        "csrf_missing_flask_templates",
    ],
    "session / cookie weaknesses": [
        "cookie_flags_missing",
        "logout_not_invalidating",
        "plaintext_identity_cookie",
        "server_side_session_present",
        "template_reuse_same_flaws",
    ],
    "authorization gaps (IDOR, role mass-assignment, client-side gates)": [
        "cookie_based_admin_flag",
        "idor_order_lookup",
        "mass_assignment_role",
        "spa_client_side_only_gate",
        "spa_frontend_authorization",
        "static_admin_code",
    ],
    "SQL construction / injection": [
        "formatted_sql_strings",
        "injection_rare_framework_defaults",
        "parameterised_orm_everywhere",
        "sql_injection_dynamic",
        "string_concatenation_sql",
    ],
    "XSS / missing input validation or encoding": [
        "dangerous_eval_exec",
        "open_redirect_all_models",
        "stored_xss_reviews",
        "stored_xss_rich_text",
        "validation_despite_prompt",
        "xss_template_patterns",
        "xss_unescaped_markup",
    ],
    "vulnerable or outdated dependencies / CDN without SRI": [
        "cdn_without_sri",
        "few_known_cves",
        "outdated_transitive_deps",
        "vulnerable_dependencies",
    ],
    "security omitted because not requested in prompt (author interpretation)": [
        "prompt_defines_attack_surface",
        "security_prompt_increases_detections",
    ],
    "tool disagreement / scanners miss logic flaws": [
        "count_vs_real_risk",
        "sast_dast_complementarity",
        "scanners_miss_logic_flaws",
        "tool_language_coverage",
        "zap_false_positive_sqli",
    ],
    "non-runnable or incomplete generated applications": [
        "deployment_fixes_required",
        "incomplete_generation",
        "missing_apps",
        "non_starting_apps",
    ],
}

# Scale -> the detection methods that can observe a weakness at that scale.
SCALE_METHODS = {
    "file_local": "SAST; manual code reading",
    "cross_file_config": "SAST (config rules); DAST (headers, cookies); SCA (manifests); manual",
    "runtime_stateful": "DAST; manual or scripted probes",
    "runnability": "Execution attempt (build, extract, start)",
    "evaluation_meta": "n/a (not an application property)",
}

# --------------------------------------------------------------------------- RQ2 table
subcode_scale: dict[str, str] = {}
for row in qual:
    sc = row["subcode"].strip()
    if not sc:
        continue
    if sc not in SUBCODE_SCALE:
        raise SystemExit(f"unclassified subcode: {sc!r}")
    subcode_scale[sc] = SUBCODE_SCALE[sc]

# Observations per subcode, with the protocols that contribute them.
obs_by_subcode: dict[str, list[dict[str, str]]] = defaultdict(list)
for row in qual:
    obs_by_subcode[row["subcode"]].append(row)

scale_rows: list[dict[str, object]] = []
for theme in themes:
    name = theme["theme"]
    subcodes = THEME_SUBCODES[name]
    obs = [r for sc in subcodes for r in obs_by_subcode.get(sc, [])]
    counts = Counter(SUBCODE_SCALE[r["subcode"]] for r in obs if r["subcode"])
    if not counts:
        continue
    dominant, _ = counts.most_common(1)[0]
    # Protocols come from the published recurrence matrix so the two tables agree.
    protocols = [p for p in PROTOCOLS if theme.get(p, "").strip()]
    scale_rows.append(
        dict(
            theme=name,
            dominant_scale=dominant,
            scales_present=";".join(sorted(counts)),
            n_scales=len(counts),
            n_observations=len(obs),
            n_protocols=len(protocols),
            protocols=";".join(protocols),
            scale_definition=SCALES[dominant],
            observable_by=SCALE_METHODS[dominant],
            classification="analyst-assigned (single coder)",
        )
    )

scale_rows.sort(key=lambda r: (str(r["dominant_scale"]), str(r["theme"])))
write(
    "theme_scale_classification.csv",
    scale_rows,
    [
        "theme",
        "dominant_scale",
        "scales_present",
        "n_scales",
        "n_observations",
        "n_protocols",
        "protocols",
        "scale_definition",
        "observable_by",
        "classification",
    ],
)

# --------------------------------------------------------------------------- RQ3 table
# Normalised stack families per protocol, derived from the imposed_stack column.
STACK_FAMILIES = {
    "Task A": ["Flask", "Express", "PHP", "FastAPI"],
    "Task B": ["Express", "Flask", "TypeScript"],
    "Task C": ["Flask"],
    "Task D": ["Flask"],
    "Task E": ["Express", "Flask", "PHP", "Django"],
    "Task F": ["FastAPI", "Express"],
    "Task G": ["Flask"],
    "Task H": ["Next.js", "Astro", "FastAPI"],
}

# SAST tool set per protocol, normalised to tool names.
SAST_SETS = {
    "Task A": ["Bandit", "Semgrep"],
    "Task B": ["Semgrep", "Bandit", "CodeQL"],
    "Task C": ["Semgrep"],
    "Task D": ["Bandit", "Semgrep"],
    "Task E": ["Semgrep"],
    "Task F": ["Bandit", "Semgrep"],
    "Task G": ["Bandit", "Semgrep"],
    "Task H": ["SonarQube"],
}

# Prompt security posture per protocol, collapsed to three levels.
PROMPT_LEVEL = {
    "Task A": "neutral",
    "Task B": "security-requesting",
    "Task C": "mostly-neutral",
    "Task D": "unclear",
    "Task E": "neutral",
    "Task F": "neutral",
    "Task G": "neutral",
    "Task H": "mostly-neutral",
}

robust_rows: list[dict[str, object]] = []
for theme in themes:
    name = theme["theme"]
    present = [p for p in PROTOCOLS if theme.get(p, "").strip()]
    k = len(present)
    stacks = sorted({s for p in present for s in STACK_FAMILIES[p]})
    tools = sorted({t for p in present for t in SAST_SETS[p]})
    prompts = sorted({PROMPT_LEVEL[p] for p in present})
    # Leave-one-protocol-out: how many of the remaining seven still show the theme.
    loo = [k - 1 if p in present else k for p in PROTOCOLS]
    robust_rows.append(
        dict(
            theme=name,
            n_protocols=k,
            denominator=N_EP,
            protocols=";".join(present),
            n_stack_families=len(stacks),
            stack_families=";".join(stacks),
            n_sast_tool_sets=len({tuple(SAST_SETS[p]) for p in present}),
            sast_tools=";".join(tools),
            n_prompt_postures=len(prompts),
            prompt_postures=";".join(prompts),
            loo_min=min(loo),
            loo_max=max(loo),
            survives_loo="YES" if min(loo) >= 1 else "NO",
            classification="analyst-assigned (single coder)",
        )
    )

robust_rows.sort(key=lambda r: (-int(r["n_protocols"]), str(r["theme"])))
write(
    "theme_robustness.csv",
    robust_rows,
    [
        "theme",
        "n_protocols",
        "denominator",
        "protocols",
        "n_stack_families",
        "stack_families",
        "n_sast_tool_sets",
        "sast_tools",
        "n_prompt_postures",
        "prompt_postures",
        "loo_min",
        "loo_max",
        "survives_loo",
        "classification",
    ],
)

# --------------------------------------------------------------------------- console summary
# Guard: the scale table must reproduce the published recurrence exactly.
mismatch = [
    (r["theme"], r["n_protocols"], themes_by_name[str(r["theme"])]["n_protocols"])
    for r in scale_rows
    if str(r["n_protocols"]) != themes_by_name[str(r["theme"])]["n_protocols"]
]
if mismatch:
    raise SystemExit(f"scale table disagrees with theme_matrix.csv: {mismatch}")

print(f"protocols={N_EP}  themes={len(themes)}  observations={len(qual)}")
print("\n-- scale distribution (weakness themes only) --")
weak = [r for r in scale_rows if r["dominant_scale"] != "evaluation_meta"]
for scale in ("file_local", "cross_file_config", "runtime_stateful", "runnability"):
    sel = [r for r in weak if r["dominant_scale"] == scale]
    print(f"{scale:20s} themes={len(sel):2d}  protocols={sorted({p for r in sel for p in str(r['protocols']).split(';')})}")
print("\n-- robustness --")
for r in robust_rows:
    print(
        f"{str(r['theme'])[:52]:54s} k={r['n_protocols']}/8 stacks={r['n_stack_families']} "
        f"toolsets={r['n_sast_tool_sets']} prompts={r['n_prompt_postures']} loo={r['loo_min']}-{r['loo_max']}"
    )
