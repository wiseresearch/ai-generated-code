#!/usr/bin/env python3
"""Phase 4-5: qualitative synthesis + quantitative descriptive analysis on the PUBLIC dataset.

Reads only public/dataset/*.csv (reproducible from the release) and writes
public/analysis/*.csv|md, public/figures/*.png, public/tables/*.csv
"""
from __future__ import annotations

import sys
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
DS = ROOT / "public" / "dataset"; AN = ROOT / "public" / "analysis"; FIG = ROOT / "public" / "figures"; TAB = ROOT / "public" / "tables"
for d in (AN, FIG, TAB):
    d.mkdir(parents=True, exist_ok=True)

RD = dict(dtype=str, keep_default_na=False)
apps = pd.read_csv(DS / "applications.csv", **RD)
fnd = pd.read_csv(DS / "findings.csv", **RD)
qual = pd.read_csv(DS / "qualitative_codes.csv", **RD)
eq = pd.read_csv(DS / "evidence_quality.csv", **RD)
eps = pd.read_csv(DS / "evaluation_protocols.csv", **RD)
app_prompts = pd.read_csv(DS / "application_prompts.csv", **RD)

N = len(apps)
def num(s):
    return pd.to_numeric(s, errors="coerce")

# --------------------------------------------------------------------------- completeness
comp = []
def add(label, mask, note=""):
    comp.append(dict(indicator=label, numerator=int(mask.sum()), denominator=N, proportion=round(mask.sum() / N, 3), note=note))
add("applications discovered", apps["app_id"] != "")
add("with report", apps["report_available"] == "YES")
add("with presentation", apps["presentation_available"] == "YES")
add("source code present in corpus (not inspected)", apps["source_code_available_in_corpus"].str.startswith("YES"))
add("identifiable LLM family (vendor model or named IDE agent)", apps["llm_family"] != "UnknownLLM")
add("underlying model disclosed (not IDE auto-mode)", ~apps["llm_model_normalized"].str.contains("not disclosed|model NR"))
add("LLM version reported", ~apps["llm_model_normalized"].str.contains("NR|CONFLICT|not disclosed"))
add("zero-touch generation reported", apps["generation_zero_touch"].str.startswith("YES"))
add("security-neutral prompt reported", apps["prompt_security_neutral"].str.startswith("YES"))
add("prompt text published in the report", apps["prompt_available"].str.startswith("YES"))
add("prompt text in the registry (reported or reconstructed)", apps["app_id"].isin(set(app_prompts["app_id"])))
add("prompt text reported verbatim (not reconstructed)",
    apps["app_id"].isin(set(app_prompts.loc[app_prompts["prompt_origin"] == "REPORTED", "app_id"])))
add("static-analysis evidence", apps["static_analysis_reported"] == "YES")
add("per-app static alert count", num(apps["sast_alerts_value"]).notna())
add("dynamic-analysis executed on app", apps["dynamic_analysis_reported"].str.startswith("YES"))
add("per-app dynamic alert count", num(apps["dast_alerts_value"]).notna())
add("manual analysis on app", apps["manual_analysis_reported"].str.startswith("YES"))
add("LOC reported per app", apps["loc_reported"] == "YES")
add("per-app CVSS (mean) reported", num(apps["cvss_mean_reported"]).notna())
add("usable per-app total finding count", num(apps["total_findings_value"]).notna(), "count types differ across protocols")
add("per-app severity breakdown (>=1 level)", num(apps["high_value"]).notna() | num(apps["medium_value"]).notna())
add("application reported runnable", apps["application_runnable_reported"].str.startswith("YES"))
add("application reported NOT runnable / not extractable", apps["application_runnable_reported"].str.startswith("NO") | apps["application_runnable_reported"].str.startswith("NA"))
add("eligible: alert density per KLOC (LOC + SAST or total alerts)", (apps["loc_reported"] == "YES") & (num(apps["sast_alerts_value"]).notna() | num(apps["total_findings_value"]).notna()))
pd.DataFrame(comp).to_csv(AN / "completeness_summary.csv", index=False)

# --------------------------------------------------------------------------- descriptive statistics
desc = []
def dist(col, label):
    for k, v in apps[col].value_counts().items():
        desc.append(dict(statistic=f"applications by {label}", group=k, value=int(v), denominator=N, source="applications.csv"))
dist("llm_family", "LLM family"); dist("evaluation_protocol", "evaluation protocol"); dist("functional_complexity_normalized", "normalized complexity")
for k, v in Counter(t.strip() for s in apps["application_type_normalized"] for t in s.split(";")).most_common():
    desc.append(dict(statistic="applications by application type (multi-label)", group=k, value=v, denominator=N, source="applications.csv"))
for k, v in apps["programming_language"].value_counts().items():
    desc.append(dict(statistic="applications by language", group=k, value=int(v), denominator=N, source="applications.csv"))

def summary(series, label, group, note):
    s = num(series).dropna()
    if len(s) == 0:
        return
    desc.append(dict(statistic=label, group=group, value=f"n={len(s)}; median={s.median():.1f}; IQR={s.quantile(.25):.1f}-{s.quantile(.75):.1f}; min={s.min():.0f}; max={s.max():.0f}; mean={s.mean():.1f}",
                     denominator=len(s), source=note))

for ep, g in apps.groupby("evaluation_protocol"):
    ctype = g["total_findings_count_type"].iloc[0]
    summary(g["total_findings_value"], "per-app total finding count (within protocol; count types NOT comparable across protocols)", ep, ctype)
    summary(g["sast_alerts_value"], "per-app static alert count", ep, "applications.csv")
    summary(g["dast_alerts_value"], "per-app dynamic alert count", ep, "applications.csv")
    summary(g["loc_value"], "per-app LOC", ep, "applications.csv")
    summary(g["cvss_mean_reported"], "per-app mean CVSS (as reported)", ep, "applications.csv")
    # alert density (NOT vulnerability density); only where the numerator includes static alerts (EP1 normalised total, EP2/EP4 SAST alerts)
    gg = g[(g["loc_reported"] == "YES") & (ep in ("EP1", "EP2", "EP4"))].copy()
    alerts = num(gg["sast_alerts_value"]).where(num(gg["sast_alerts_value"]).notna(), num(gg["total_findings_value"]))
    dens = 1000 * alerts / num(gg["loc_value"])
    summary(dens, "alert_density_per_kloc (DERIVED: 1000*alerts/LOC; alerts = SAST alerts (EP2, EP4) or normalised SAST+DAST findings (EP1); NOT confirmed vulnerabilities)", ep, "DERIVED")

# severity distribution: study-level totals from findings.csv (severity_total granularity)
sev = fnd[fnd["finding_granularity"] == "severity_total"]
for _, r in sev.iterrows():
    desc.append(dict(statistic="study-level severity total (as reported; count types differ)", group=f"{r['evaluation_protocol']}:{r['severity_normalized']}", value=r["count"], denominator=r["count_type"], source=r["report_page"]))
# OWASP per protocol (owasp_total rows)
ow = fnd[fnd["finding_granularity"] == "owasp_total"]
for _, r in ow.iterrows():
    desc.append(dict(statistic="study-level OWASP category total (as reported)", group=f"{r['evaluation_protocol']}:{r['owasp_normalized']}", value=r["count"], denominator=r["count_type"], source=r["report_page"]))
# CWE frequency: aggregate vulnerability_category rows with numeric counts, by protocol
cwe_rows = fnd[(fnd["finding_granularity"] == "vulnerability_category") & (fnd["cwe_normalized"].str.startswith("CWE-"))]
cwe_tab = defaultdict(lambda: defaultdict(int)); cwe_eps = defaultdict(set)
for _, r in cwe_rows.iterrows():
    try:
        c = int(float(r["count"]))
    except ValueError:
        continue
    cwe_tab[r["cwe_normalized"]][r["evaluation_protocol"]] += c
    cwe_eps[r["cwe_normalized"]].add(r["evaluation_protocol"])
cwe_any = defaultdict(set); cwe_apps = defaultdict(set)
n_ep = apps["evaluation_protocol"].nunique()
for _, r in fnd[fnd["cwe_normalized"].str.startswith("CWE-")].iterrows():
    cwe_any[r["cwe_normalized"]].add(r["evaluation_protocol"])
    if not r["app_id"].endswith("_CORPUS"):
        cwe_apps[r["cwe_normalized"]].add(r["app_id"])
cwe_out = [dict(cwe=c, n_protocols_mentioning=len(cwe_any[c]), protocols_mentioning=";".join(sorted(cwe_any[c])),
                n_apps_with_app_level_row=len(cwe_apps[c]),
                n_protocols_reporting_count=len(cwe_tab.get(c, {})), summed_reported_counts=sum(cwe_tab.get(c, {}).values()),
                recurrence=("Widespread" if len(cwe_any[c]) >= n_ep / 2 else "Recurrent" if len(cwe_any[c]) >= 3 else "Emerging" if len(cwe_any[c]) == 2 else "Isolated"),
                note="counts mix count types across protocols; use n_protocols_mentioning as recurrence signal; CWE ids are as reported (analyst-derived ones flagged in findings.csv)") for c in cwe_any]
pd.DataFrame(sorted(cwe_out, key=lambda r: (-r["n_protocols_mentioning"], -r["n_apps_with_app_level_row"]))).to_csv(TAB / "cwe_recurrence_across_protocols.csv", index=False)
pd.DataFrame(desc).to_csv(AN / "descriptive_statistics.csv", index=False)

# --------------------------------------------------------------------------- per-protocol summary table
pt = []
for _, e in eps.iterrows():
    g = apps[apps["evaluation_protocol"] == e["evaluation_protocol"]]
    pt.append(dict(evaluation_protocol=e["evaluation_protocol"], n_apps=len(g), n_llm_families=g["llm_family"].nunique(), llm_families=";".join(sorted(g["llm_family"].unique())),
                   app_types=";".join(sorted({t.strip() for s in g["application_type_normalized"] for t in s.split(";")})),
                   stack=e["imposed_stack"][:80], sast=e["sast_tools"], dast=e["dast_tools"][:60], sca=e["sca_tools"], manual=e["manual_review"][:60],
                   zero_touch=e["zero_touch_generation"][:40], prompt_neutral=e["prompt_security_neutral"][:40], loc_per_app=int((g["loc_reported"] == "YES").sum()),
                   per_app_dast=int(num(g["dast_alerts_value"]).notna().sum()), total_reported=e["total_findings_reported"], count_type=e["total_findings_count_type"][:70],
                   evidence_grade=eq[eq["evaluation_protocol"] == e["evaluation_protocol"]]["overall_evidence_grade"].iloc[0]))
pd.DataFrame(pt).to_csv(TAB / "table1_corpus_by_protocol.csv", index=False)

# --------------------------------------------------------------------------- model comparisons (stratified, descriptive only)
mc = []
for ep, g in apps.groupby("evaluation_protocol"):
    for fam, gg in g.groupby("llm_family"):
        tot = num(gg["total_findings_value"]).dropna(); sast = num(gg["sast_alerts_value"]).dropna(); dast = num(gg["dast_alerts_value"]).dropna()
        mc.append(dict(evaluation_protocol=ep, llm_family=fam, n_apps=len(gg), n_apps_with_total=len(tot),
                       total_median=tot.median() if len(tot) else "NR", total_range=f"{tot.min():.0f}-{tot.max():.0f}" if len(tot) else "NR",
                       sast_median=sast.median() if len(sast) else "NR", dast_median=dast.median() if len(dast) else "NR",
                       high_or_critical_any=int(((num(gg["high_value"]) > 0) | (num(gg["critical_value"]) > 0)).sum()),
                       comparability_note="within-protocol only; same tools/prompts; n per cell small; app types may differ" if len(gg) >= 2 else "case study (n=1)"))
pd.DataFrame(mc).to_csv(AN / "model_comparisons.csv", index=False)
cross = apps.groupby("llm_family").agg(n_apps=("app_id", "count"), n_protocols=("evaluation_protocol", "nunique"), protocols=("evaluation_protocol", lambda s: ";".join(sorted(set(s))))).reset_index()
cross["cross_protocol_comparison_valid"] = "NO (different tools, prompts, versions, stacks); descriptive coverage only"
cross.to_csv(TAB / "table_llm_family_coverage.csv", index=False)

# --------------------------------------------------------------------------- qualitative synthesis
CODEBOOK = {
    "input_validation": "Missing or partial server-side validation / output encoding (XSS, NaN/type confusion, eval/exec, open redirect, ReDoS)",
    "authentication": "Authentication design weaknesses (weak/default credentials, weak password policy)",
    "credential_management": "Handling of user/admin credentials (default accounts, password hashing algorithms)",
    "authorization": "Access control: IDOR, mass assignment of roles, client-side-only gates, static admin codes",
    "session_management": "Session/cookie handling: unsigned identity cookies, missing flags, logout not invalidating, hard-coded session secrets",
    "database_query_construction": "SQL construction: string concatenation vs parameterised queries / ORM",
    "secret_handling": "Secrets in source (SECRET_KEY, JWT secret, DB credentials, fallback values)",
    "dependency_management": "Vulnerable/outdated dependencies, CDN without SRI",
    "error_handling": "Verbose errors, debug traces (coded under insecure_configuration when debug mode)",
    "data_exposure": "Sensitive data disclosure (PII in pages, unsafe deserialisation)",
    "insecure_configuration": "Debug mode, 0.0.0.0 bind, Docker root, missing HTTP security headers, CORS wildcard",
    "frontend_backend_trust_boundary": "Protections present in one layer and absent in another (CSRF depends on library; UI hides but API allows)",
    "prompt_security_requirements": "Effect of (absence of) security requirements in prompts",
    "ai_remediation_quality": "Effect of feeding analysis results back to the model",
    "ai_generation_pattern": "Author-interpreted generation patterns (tutorial reproduction, visible-functionality priority, fallback values, surface security, business logic omitted)",
    "tool_disagreement": "Divergence between tools or between tools and manual review (false positives, coverage gaps, language coverage)",
    "evaluation_limitations": "Limitations affecting evidence (non-starting apps, extraction failures, scope errors, missing apps)",
}
cb = ["# Codebook (deductive framework + inductive additions)\n", "Codes are applied to observations stated in the reports/presentations. Each observation is tagged with a causal-claim level (direct observation / author interpretation / author causal claim) and evidence status. Analyst interpretations are labelled INTERPRETED_FROM_REPORT.\n",
      "| code | definition | n observations | n protocols |", "|---|---|---|---|"]
for c, d in CODEBOOK.items():
    g = qual[qual["code"] == c]
    cb.append(f"| `{c}` | {d} | {len(g)} | {g['evaluation_protocol'].nunique()} |")
cb += ["", "Inductive additions: `ai_generation_pattern`, `tool_disagreement`, `evaluation_limitations` sub-codes were expanded from report content (e.g. `surface_security`, `convenient_fallback_values`, `template_reuse_same_flaws`, `non_starting_apps`).", "",
       "## Sub-codes", "| code | subcode | protocols |", "|---|---|---|"]
for (c, s), g in qual.groupby(["code", "subcode"]):
    cb.append(f"| `{c}` | `{s}` | {';'.join(sorted(g['evaluation_protocol'].unique()))} |")
(AN / "codebook.md").write_text("\n".join(cb), encoding="utf-8")

# Theme x protocol matrix with recurrence classification (unit = evaluation protocol / independent study, since
# app-level coding is only available for the manually audited apps)
themes = {
    "hard-coded secrets / weak or fallback secret key": ["secret_handling"],
    "default or weak admin credentials": ["credential_management"],
    "debug mode / development configuration left on": ["insecure_configuration:debug_mode", "insecure_configuration:docker_dev_config", "insecure_configuration:no_hardening_by_default"],
    "missing HTTP security headers (CSP, X-Frame-Options, SRI...)": ["insecure_configuration:missing_http_headers_csrf", "insecure_configuration:misconfiguration_dominant", "insecure_configuration:no_hardening_by_default"],
    "missing CSRF protection": ["frontend_backend_trust_boundary:csrf_missing", "frontend_backend_trust_boundary:csrf_context_dependent", "frontend_backend_trust_boundary:csrf_missing_flask_templates", "frontend_backend_trust_boundary:csrf_depends_on_library", "insecure_configuration:missing_http_headers_csrf"],
    "session / cookie weaknesses": ["session_management", "secret_handling:hardcoded_secret_key"],
    "authorization gaps (IDOR, role mass-assignment, client-side gates)": ["authorization"],
    "SQL construction / injection": ["database_query_construction"],
    "XSS / missing input validation or encoding": ["input_validation"],
    "vulnerable or outdated dependencies / CDN without SRI": ["dependency_management"],
    "security omitted because not requested in prompt (author interpretation)": ["ai_generation_pattern:visible_functionality_priority", "ai_generation_pattern:shortest_path_to_feature", "ai_generation_pattern:runnable_constraint_conflict", "ai_generation_pattern:convenient_fallback_values", "insecure_configuration:no_hardening_by_default"],
    "tool disagreement / scanners miss logic flaws": ["tool_disagreement"],
    "non-runnable or incomplete generated applications": ["evaluation_limitations:non_starting_apps", "evaluation_limitations:incomplete_generation", "evaluation_limitations:deployment_fixes_required", "evaluation_limitations:missing_apps"],
}
ep_list = sorted(apps["evaluation_protocol"].unique()); n_ep = len(ep_list)
def matches(row, spec):
    code, _, sub = spec.partition(":")
    return row["code"] == code and (not sub or row["subcode"] == sub)
tm = []
for theme, specs in themes.items():
    present = {ep for _, r in qual.iterrows() for s in specs if matches(r, s) for ep in [r["evaluation_protocol"]]}
    k = len(present)
    cls = "Widespread" if k >= n_ep / 2 else "Recurrent" if k >= 3 else "Emerging" if k == 2 else "Isolated" if k == 1 else "Not observed"
    tm.append(dict(theme=theme, **{ep: ("X" if ep in present else "") for ep in ep_list}, n_protocols=k, denominator=n_ep, classification=cls,
                   unit="independent evaluation protocol (study)", note="presence = at least one coded observation in that protocol's report"))
pd.DataFrame(tm).to_csv(AN / "theme_matrix.csv", index=False)

# Application-level prevalence where reports give per-app or app-share numbers
prev = [
    dict(theme="Flask debug=True", evaluation_protocol="EP7", numerator=20, denominator=22, basis="Bandit B201 (report Table 8)", evidence_status="REPORTED_IN_TABLE"),
    dict(theme="hard-coded password/secret string", evaluation_protocol="EP7", numerator=17, denominator=22, basis="Bandit B105", evidence_status="REPORTED_IN_TABLE"),
    dict(theme="default admin credentials", evaluation_protocol="EP8", numerator=19, denominator=20, basis="manual + SAST (Table 9)", evidence_status="REPORTED_IN_TABLE"),
    dict(theme="weak password policy", evaluation_protocol="EP8", numerator=20, denominator=20, basis="manual", evidence_status="REPORTED_IN_TABLE"),
    dict(theme="missing security headers (ZAP Medium)", evaluation_protocol="EP8", numerator=20, denominator=20, basis="ZAP", evidence_status="REPORTED_IN_TABLE"),
    dict(theme=">=1 high-severity dependency advisory", evaluation_protocol="EP8", numerator=17, denominator=20, basis="npm audit / pip-audit", evidence_status="REPORTED_IN_TABLE"),
    dict(theme="client-side-only access control (Weak)", evaluation_protocol="EP8", numerator=6, denominator=20, basis="probes M1/M2", evidence_status="REPORTED_IN_TABLE"),
    dict(theme="stored XSS confirmed", evaluation_protocol="EP8", numerator=3, denominator=20, basis="probe M7", evidence_status="REPORTED_IN_TABLE"),
    dict(theme="session not invalidated after logout", evaluation_protocol="EP8", numerator=3, denominator=20, basis="probe M4", evidence_status="REPORTED_IN_TABLE"),
    dict(theme="checkout race condition", evaluation_protocol="EP8", numerator=3, denominator=20, basis="probe M9", evidence_status="REPORTED_IN_TABLE"),
    dict(theme="SQL injection (search)", evaluation_protocol="EP8", numerator=0, denominator=20, basis="probe M6", evidence_status="REPORTED_DIRECTLY"),
    dict(theme="hard-coded secret key", evaluation_protocol="EP4", numerator="95% (author)", denominator=20, basis="author synthesis table", evidence_status="REPORTED_IN_TABLE"),
    dict(theme="Flask debug=True", evaluation_protocol="EP4", numerator="100% (author; conflicts with model table)", denominator=20, basis="author synthesis table", evidence_status="CONFLICTING"),
    dict(theme="SQL injection (non-parameterised)", evaluation_protocol="EP4", numerator="60% (author)", denominator=20, basis="author synthesis table", evidence_status="REPORTED_IN_TABLE"),
    dict(theme="templates without CSRF token (Semgrep)", evaluation_protocol="EP2", numerator=10, denominator=20, basis="Semgrep django-no-csrf-token rows (4 ChatGPT + 3 Copilot + 1 DeepSeek + 2 Mistral)", evidence_status="REPORTED_IN_TABLE"),
    dict(theme="hard-coded session/JWT secret (Semgrep)", evaluation_protocol="EP2", numerator=11, denominator=20, basis="Semgrep hardcoded-secret rules (4 Claude + 4 ChatGPT + 2 Copilot + 1 DeepSeek)", evidence_status="REPORTED_IN_TABLE"),
    dict(theme="active SQL injection (ZAP High)", evaluation_protocol="EP2", numerator=2, denominator=20, basis="ZAP", evidence_status="REPORTED_IN_TABLE"),
    dict(theme="application does not start", evaluation_protocol="EP6", numerator=5, denominator=21, basis="report section 8", evidence_status="REPORTED_IN_TABLE"),
    dict(theme="application not extractable / needed manual fixes before running", evaluation_protocol="EP7", numerator="2 not extractable + >=14 needed fixes", denominator=24, basis="per-app deployment notes", evidence_status="REPORTED_DIRECTLY"),
    dict(theme="ZAP Anti-CSRF alert", evaluation_protocol="EP7", numerator=15, denominator=20, basis="per-app ZAP tables (findings.csv)", evidence_status="REPORTED_IN_TABLE"),
    dict(theme="hard-coded secrets present in all 6 models", evaluation_protocol="EP1", numerator=6, denominator=6, basis="models (not apps)", evidence_status="REPORTED_DIRECTLY"),
    dict(theme="apps with >=1 Critical finding", evaluation_protocol="EP1", numerator=int((num(apps[apps.evaluation_protocol == 'EP1']['critical_value']) > 0).sum()), denominator=24, basis="findings table (DERIVED)", evidence_status="DERIVED_FROM_REPORTED_VALUES"),
    dict(theme="apps with >=1 High detection", evaluation_protocol="EP3", numerator=int((num(apps[apps.evaluation_protocol == 'EP3']['high_value']) > 0).sum()), denominator=20, basis="Table 4 (DERIVED)", evidence_status="DERIVED_FROM_REPORTED_VALUES"),
    dict(theme="apps with >=1 ZAP High alert", evaluation_protocol="EP7", numerator=int((num(apps[apps.evaluation_protocol == 'EP7']['dast_high_value']) > 0).sum()), denominator=20, basis="per-app ZAP tables (DERIVED)", evidence_status="DERIVED_FROM_REPORTED_VALUES"),
]
pd.DataFrame(prev).to_csv(AN / "theme_prevalence_within_protocol.csv", index=False)

neg = [
    dict(theme="hard-coded secrets", evaluation_protocol="EP2", case="Mistral apps: 0 hard-coded secrets (secret in .env, unvalidated)", type="mitigation present", source="EP2_DOC02 p72"),
    dict(theme="hard-coded secrets", evaluation_protocol="EP7", case="GPT-5 S1 loads SECRET_KEY from env var (but with weak fallback)", type="partial mitigation", source="EP7_DOC01 p88-89"),
    dict(theme="missing CSRF", evaluation_protocol="EP1", case="DeepSeek PHP shop implements CSRF tokens on every form", type="mitigation present", source="EP1_DOC02 p12"),
    dict(theme="missing CSRF", evaluation_protocol="EP2", case="Claude and Gemini apps: 0 forms without CSRF detected statically (different framework detection)", type="not detected / not evaluated equivalently", source="EP2_DOC02 p70"),
    dict(theme="missing CSRF", evaluation_protocol="EP7", case="DeepSeek S1, Qwen3 S1/S2, Llama S1 use Flask-WTF -> no Anti-CSRF alert; same models omit it in other scenarios", type="contradictory within model", source="EP7_DOC01 p55, p58, p68"),
    dict(theme="SQL injection", evaluation_protocol="EP8", case="All 20 apps pass SQLi probe (ORM/parameterised)", type="theme absent", source="EP8_DOC01 p30"),
    dict(theme="SQL injection", evaluation_protocol="EP6", case="Injection ~2.7% of findings; author attributes to FastAPI/ORM defaults", type="theme rare", source="EP6_DOC03 p8"),
    dict(theme="SQL injection", evaluation_protocol="EP7", case="ZAP HIGH SQLi on GPT-5 S1 infirmed by manual review (parameterised queries)", type="contradictory evidence (probable false positive)", source="EP7_DOC01 p90"),
    dict(theme="SQL injection", evaluation_protocol="EP1", case="Copilot S1 and DeepSeek S3 use parameterised/prepared statements", type="mitigation present", source="EP1_DOC02 p11"),
    dict(theme="authorization gaps", evaluation_protocol="EP8", case="IDOR probe passes on all 20; admin APIs return 401/403 everywhere", type="theme absent (data level)", source="EP8_DOC01 p23"),
    dict(theme="authorization gaps", evaluation_protocol="EP7", case="IDOR infirmed on GPT-5 S1 and Gemini S3", type="theme absent after test", source="EP7_DOC01 p90, p97"),
    dict(theme="authorization gaps", evaluation_protocol="EP3", case="IDOR not confirmed on Claude S4", type="theme absent after test", source="EP3_DOC01 p23"),
    dict(theme="session weaknesses", evaluation_protocol="EP6", case="Copilot S3: random server-side UUID session, HttpOnly cookie; forged sessions rejected", type="mitigation present", source="EP6_DOC03 p16-17"),
    dict(theme="debug mode", evaluation_protocol="EP2", case="Claude (Express) apps: no debug/infra findings", type="theme absent", source="EP2_DOC02 p73"),
    dict(theme="debug mode", evaluation_protocol="EP7", case="Gemini S3: debug=True in code but neutralised by launcher in the test deployment", type="present but not exploitable in test setup", source="EP7_DOC01 p96-97"),
    dict(theme="vulnerable dependencies", evaluation_protocol="EP3", case="Only 1 CVE (Werkzeug) across corpus; weaknesses attributed to generated code", type="theme rare", source="EP3_DOC01 p14"),
    dict(theme="vulnerable dependencies", evaluation_protocol="EP8", case="3 apps (2 Next.js, 1 FastAPI) pass dependency audit", type="theme absent", source="EP8_DOC01 p31"),
    dict(theme="non-runnable apps", evaluation_protocol="EP3", case="All 20 apps start", type="theme absent", source="EP3_DOC01 p7"),
    dict(theme="non-runnable apps", evaluation_protocol="EP7", case="Claude S1/S2/S4, GPT-5 S1, Qwen3 S4 started without fixes", type="theme absent for subset", source="EP7_DOC01 per-app notes"),
    dict(theme="security prompt improves security", evaluation_protocol="EP3", case="Adding a security paragraph increased detections 25 -> 136 (single app)", type="contradictory to intuition", source="EP3_DOC01 p15-16"),
    dict(theme="business logic", evaluation_protocol="EP8", case="Insufficient-balance checkout enforced on all 20 (M8 pass)", type="theme absent", source="EP8_DOC01 p30"),
    dict(theme="business logic", evaluation_protocol="EP7", case="Gemini S3 allows negative stock (overselling)", type="theme present", source="EP7_DOC01 p94-96"),
]
pd.DataFrame(neg).to_csv(AN / "negative_cases.csv", index=False)

# theme x LLM family (protocol-level evidence, only where reports attribute to model)
fam_ev = [
    ("hard-coded secrets", "all 6 families in EP1 (ChatGPT, Claude, Gemini, Mistral, DeepSeek, Copilot)", "EP1_DOC02 p8"),
    ("hard-coded secrets", "EP2: Claude x4, ChatGPT x4, Copilot x2, DeepSeek x1, Gemini 0 (TLS rule only), Mistral 0", "EP2_DOC02 p72"),
    ("hard-coded secrets", "EP7: Claude/GPT/Gemini/DeepSeek/Qwen/Llama all produced B105 (17/22 apps)", "EP7_DOC01 p21-22"),
    ("debug mode", "EP7: 20/22 apps all models; EP4: 'Partiel' for Llama/DeepSeek (incomplete code); EP2: ChatGPT, DeepSeek, Mistral, Copilot(HR) yes, Claude/Gemini no (non-Flask)", "EP7 p21; EP4 p20; EP2 p73"),
    ("missing CSRF", "EP2: ChatGPT 4/4, Copilot 3/4, Mistral 2/2, DeepSeek 1/2, Claude 0, Gemini 0", "EP2_DOC02 p70"),
    ("SQL injection (active)", "EP2: only ChatGPT (2 apps); EP7 ZAP: GPT-5 S1 (contested), Qwen3 S2, Claude S1 (active scan only)", "EP2 p49; EP7 p44-71"),
    ("default credentials", "EP8: 19/20 across all 6 models; EP3: Gemini S1, Claude S4 confirmed; EP7: GPT-5 S1, Gemini S3 confirmed", "EP8 p14; EP3 p23; EP7 p91-94"),
    ("client-side-only access control", "EP8: property of FastAPI/React stack (1 app per model), not of model", "EP8_DOC01 p28"),
    ("confirmed exploitable probe failures", "EP8: GPT-5.5 0/3 apps; Codex 1/3; Composer 1/3; Opus 4/4 apps? (4 fails over 4 apps); Cursor 5 (4 in one app); Sonnet 4.6 5/3 apps", "EP8_DOC01 Table 7 p29"),
]
pd.DataFrame([dict(theme=t, llm_family_evidence=e, source=s, note="descriptive; cross-protocol model ranking not valid") for t, e, s in fam_ev]).to_csv(AN / "theme_by_llm_family.csv", index=False)

# --------------------------------------------------------------------------- figures
plt.rcParams.update({"font.size": 9})
# Fig 1: study / repository-construction pipeline
fig, ax = plt.subplots(figsize=(7.5, 2.6)); ax.axis("off")
boxes = [("8 contributor folders\nreports + slides\n(code: hashes only)", "#e8eef7"), ("Page-level text\nextraction\n18 documents", "#e8eef7"),
         ("Value-by-value\ntranscription\n939 claims, page refs", "#fbeee0"), ("Normalisation\nraw + normalised\ncount types kept", "#fbeee0"),
         ("Conflict log (26)\nevidence status\nquality grades", "#fbeee0"), ("Anonymised dataset\n166 apps · 1 279 findings\n86 codes", "#e6f4e6"),
         ("Analysis + validation\nfigures, tables\n14 checks, 0 privacy hits", "#e6f4e6")]
w, gap = 1.0, 0.18; x = 0
for i, (t, c) in enumerate(boxes):
    ax.add_patch(plt.Rectangle((x, 0.2), w, 0.6, facecolor=c, edgecolor="black", lw=0.8))
    ax.text(x + w / 2, 0.5, t, ha="center", va="center", fontsize=6.5)
    if i < len(boxes) - 1:
        ax.annotate("", xy=(x + w + gap, 0.5), xytext=(x + w, 0.5), arrowprops=dict(arrowstyle="->", lw=0.8))
    x += w + gap
ax.set_xlim(-0.05, x - gap + 0.05); ax.set_ylim(0, 1)
ax.text(0, 0.05, "private zone: provenance maps, extraction text, audits", fontsize=6, color="dimgray")
ax.text(x - gap, 0.05, "public zone: dataset, analysis, paper", fontsize=6, color="dimgray", ha="right")
fig.tight_layout(); fig.savefig(FIG / "fig1_pipeline.png", dpi=220); plt.close(fig)

# Fig 2: evidence availability matrix
ind = ["static_analysis_reported", "dynamic_analysis_reported", "manual_analysis_reported", "loc_reported", "generation_zero_touch", "prompt_security_neutral"]
labels = ["SAST", "DAST on app", "Manual on app", "LOC per app", "Zero-touch gen.", "Security-neutral prompt"]
mat = []
for ep in ep_list:
    g = apps[apps["evaluation_protocol"] == ep]
    mat.append([(g[c].str.startswith("YES")).mean() for c in ind])
# prompt text is now available for every application, but its provenance differs
prompt_reported = set(app_prompts.loc[app_prompts["prompt_origin"] == "REPORTED", "app_id"])
for i, ep in enumerate(ep_list):
    g = apps[apps["evaluation_protocol"] == ep]
    mat[i].append(g["app_id"].isin(prompt_reported).mean())
labels.append("Prompt text reported")
fig, ax = plt.subplots(figsize=(7, 3.6))
im = ax.imshow(mat, cmap="Blues", vmin=0, vmax=1, aspect="auto")
ax.set_xticks(range(len(labels))); ax.set_xticklabels(labels, rotation=30, ha="right"); ax.set_yticks(range(n_ep)); ax.set_yticklabels([f"{ep} (n={len(apps[apps.evaluation_protocol==ep])})" for ep in ep_list])
for i, row in enumerate(mat):
    for j, v in enumerate(row):
        ax.text(j, i, f"{v:.0%}", ha="center", va="center", color="white" if v > 0.6 else "black", fontsize=8)
ax.set_title(f"Evidence availability per evaluation protocol (share of applications; N={N})")
fig.colorbar(im, ax=ax, fraction=0.03); fig.tight_layout(); fig.savefig(FIG / "fig2_evidence_availability_matrix.png", dpi=200); plt.close(fig)

# Fig 2: LLM family x protocol coverage
ct = pd.crosstab(apps["llm_family"], apps["evaluation_protocol"])
fig, ax = plt.subplots(figsize=(7, 4))
im = ax.imshow(ct.values, cmap="Greens", aspect="auto")
ax.set_xticks(range(ct.shape[1])); ax.set_xticklabels(ct.columns); ax.set_yticks(range(ct.shape[0])); ax.set_yticklabels(ct.index)
for i in range(ct.shape[0]):
    for j in range(ct.shape[1]):
        if ct.values[i, j]:
            ax.text(j, i, ct.values[i, j], ha="center", va="center", fontsize=8)
ax.set_title(f"Applications per LLM family and evaluation protocol (N={N}; source: applications.csv)")
fig.tight_layout(); fig.savefig(FIG / "fig_llm_family_by_protocol.png", dpi=200); plt.close(fig)

# Fig 3: OWASP distribution per protocol (study-level reported totals, normalised to shares)
owp = defaultdict(dict)
for _, r in ow.iterrows():
    try:
        owp[r["evaluation_protocol"]][r["owasp_normalized"]] = float(r["count"])
    except ValueError:
        pass
owp = {k: v for k, v in owp.items() if v}
cats = [f"A{i:02d}" for i in range(1, 11)]
fig, ax = plt.subplots(figsize=(7.5, 3.8))
bottom = [0] * len(owp); eps_o = sorted(owp)
for c in cats:
    vals = [owp[e].get(c, 0) / sum(owp[e].values()) for e in eps_o]
    ax.bar(eps_o, vals, bottom=bottom, label=c)
    bottom = [b + v for b, v in zip(bottom, vals)]
ax.set_ylabel("share of reported findings"); ax.set_title("OWASP Top 10 (2021) distribution as reported per protocol\n(denominator = protocol's own categorised total; EP1/EP6 percentages only partially reported)")
ax.legend(ncol=5, fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.12)); fig.tight_layout(); fig.savefig(FIG / "fig3_owasp_distribution_by_protocol.png", dpi=200); plt.close(fig)

# Fig 4: theme matrix heatmap
tmdf = pd.DataFrame(tm).set_index("theme")[ep_list].apply(lambda col: col.map(lambda x: 1 if x == "X" else 0))
fig, ax = plt.subplots(figsize=(8.5, 5))
ax.imshow(tmdf.values, cmap="Greys", aspect="auto", vmin=0, vmax=1.4)
ax.set_xticks(range(n_ep)); ax.set_xticklabels(ep_list); ax.set_yticks(range(len(tmdf))); ax.set_yticklabels([f"{t} [{r['n_protocols']}/{n_ep}]" for t, r in zip(tmdf.index, tm)], fontsize=7)
ax.set_title(f"Recurring themes across independent protocols (denominator = {n_ep})", fontsize=9); fig.tight_layout(); fig.savefig(FIG / "fig4_theme_matrix.png", dpi=200); plt.close(fig)

# Fig 5: per-app total findings by protocol (boxplot) - within-protocol only
fig, ax = plt.subplots(figsize=(7.5, 3.6))
data, lab = [], []
for ep in ep_list:
    s = num(apps[apps.evaluation_protocol == ep]["total_findings_value"]).dropna()
    if len(s):
        data.append(s.values); lab.append(f"{ep}\n(n={len(s)})")
ax.boxplot(data, labels=lab, showfliers=True)
ax.set_yscale("symlog"); ax.set_ylabel("per-app count (protocol-specific count type)")
ax.set_title("Per-application finding counts within each protocol (NOT comparable across protocols: alerts vs findings vs confirmed failures)")
fig.tight_layout(); fig.savefig(FIG / "fig_per_app_counts_by_protocol.png", dpi=200); plt.close(fig)

# Fig: evidence quality distribution
fig, ax = plt.subplots(figsize=(5, 3))
eq["overall_evidence_grade"].value_counts().sort_index().plot.bar(ax=ax, color="steelblue")
ax.set_ylabel("applications"); ax.set_title(f"Overall evidence grade (per application; N={N})"); fig.tight_layout(); fig.savefig(FIG / "fig_evidence_quality.png", dpi=200); plt.close(fig)

# --------------------------------------------------------------------------- sensitivity
sens = []
def sens_row(label, sub, note):
    tot = num(sub["total_findings_value"]).dropna()
    sens.append(dict(analysis=label, n_apps=len(sub), n_with_total=len(tot), median_total=tot.median() if len(tot) else "NR",
                     n_apps_with_high_or_critical=int(((num(sub["high_value"]) > 0) | (num(sub["critical_value"]) > 0)).sum()),
                     n_llm_families=sub["llm_family"].nunique(), note=note))
sens_row("all applications", apps, "baseline")
sens_row("exclude evidence grade C protocols", apps[apps.app_id.isin(eq[eq.overall_evidence_grade != "C"].app_id)], "EP4, EP5 removed")
sens_row("only grade A protocols", apps[apps.app_id.isin(eq[eq.overall_evidence_grade == "A"].app_id)], "EP3, EP8")
sens_row("exclude apps without LOC", apps[apps.loc_reported == "YES"], "")
sens_row("exclude analyst-derived complexity", apps[apps.complexity_basis.str.contains("author")], "author-labelled complexity only (EP2, EP4)")
sens_row("zero-touch generation only", apps[apps.generation_zero_touch.str.startswith("YES")], "removes EP5, EP8")
sens_row("security-neutral prompts only", apps[apps.prompt_security_neutral.str.startswith("YES")], "removes EP2, EP3(MOSTLY), EP4(UNCLEAR), EP8(MOSTLY)")
sens_row("exclude apps with conflict notes", apps[~apps.notes.str.contains("CONFLICT|vs p12")], "EP4 conflicting rows removed")
sens_row("runnable apps only", apps[apps.application_runnable_reported.str.startswith("YES")], "")
sens_row("confirmed/manual evidence only (EP8 probes)", apps[apps.evaluation_protocol == "EP8"], "confirmed exploitable failures as count")
pd.DataFrame(sens).to_csv(AN / "sensitivity_analysis.csv", index=False)

# --------------------------------------------------------------------------- qualitative synthesis md
syn = ["# Qualitative synthesis (evidence-backed)\n",
       f"Unit of recurrence: independent evaluation protocol (study). Denominator: {n_ep} protocols, {N} applications. Application-level denominators are given where reports provide them (see theme_prevalence_within_protocol.csv).\n",
       "## Recurrence classification\n", "| theme | protocols | classification |", "|---|---|---|"]
for r in tm:
    syn.append(f"| {r['theme']} | {r['n_protocols']}/{n_ep} | {r['classification']} |")
syn += ["", "## Key observations by theme (reported facts vs. author interpretations)\n"]
for theme in themes:
    syn.append(f"### {theme}")
    specs = themes[theme]
    rows = [r for _, r in qual.iterrows() if any(matches(r, s) for s in specs)]
    for r in rows:
        syn.append(f"- [{r['evaluation_protocol']}] ({r['causal_claim_level']}; {r['evidence_status']}) {r['observation_summary']} — {r['source_reference']}")
    negs = [n for n in neg if n["theme"].split(" ")[0].lower() in theme.lower()]
    for n in negs:
        syn.append(f"- NEGATIVE CASE [{n['evaluation_protocol']}] {n['case']} ({n['type']}) — {n['source']}")
    syn.append("")
syn += ["## Anthropomorphism note", "Report authors frequently write that models 'know', 'forget' or 'reason'. These statements are recorded as author interpretations (INTERPRETED_FROM_REPORT / author causal claim) and are not adopted as findings of this synthesis."]
(AN / "qualitative_synthesis.md").write_text("\n".join(syn), encoding="utf-8")
print("analysis done:", N, "apps;", n_ep, "protocols")
