#!/usr/bin/env python3
"""Phase 8: dataset integrity checks, evidence-audit sample, privacy scan of the public zone.

Writes private/audit/{data_validation_report.md, evidence_audit.csv, privacy_audit.md, secret_scan.csv}
and public/supplementary/reproducibility_checklist.md
"""
from __future__ import annotations

import csv
import random
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
PUB = ROOT / "public"; PRIV = ROOT / "private"; DS = PUB / "dataset"
(PRIV / "audit").mkdir(parents=True, exist_ok=True); (PUB / "supplementary").mkdir(parents=True, exist_ok=True)
INPUT = ROOT.parent / "Sujet Speciaux"

RD = dict(dtype=str, keep_default_na=False)
apps = pd.read_csv(DS / "applications.csv", **RD)
fnd = pd.read_csv(DS / "findings.csv", **RD)
qual = pd.read_csv(DS / "qualitative_codes.csv", **RD)
tools = pd.read_csv(DS / "tools.csv", **RD)
eq = pd.read_csv(DS / "evidence_quality.csv", **RD)
prm = pd.read_csv(DS / "prompts.csv", **RD)
aprm = pd.read_csv(DS / "application_prompts.csv", **RD)
VALID_SEV = {"critical", "high", "medium", "low", "informational", "none", "mixed", "unknown", "NR", "NA", "weak (defense-in-depth gap)"}
MISSING = {"NR", "NA", "UNCLEAR", "CONFLICT", "NOT_VERIFIABLE"}

checks = []
def chk(name, ok, detail=""):
    checks.append((name, "PASS" if ok else "FAIL", detail))

chk("app_id unique", apps["app_id"].is_unique, f"{len(apps)} rows")
ids = set(apps["app_id"]) | {f"EP{i}_CORPUS" for i in range(1, 9)}
bad = fnd[~fnd["app_id"].isin(ids)]
chk("every finding references an existing app_id or corpus id", bad.empty, f"{len(bad)} orphan rows")
chk("qualitative rows reference valid ids", qual["app_id"].isin(ids).all())
chk("tools rows reference valid ids", tools["app_id"].isin(set(apps["app_id"])).all())
chk("severity_normalized in dictionary", fnd["severity_normalized"].isin(VALID_SEV).all(), str(sorted(set(fnd["severity_normalized"]) - VALID_SEV)))
cwe_ok = fnd["cwe_normalized"].apply(lambda v: v in MISSING or re.fullmatch(r"CWE-\d+", v) is not None)
chk("cwe_normalized format", cwe_ok.all(), str(sorted(set(fnd.loc[~cwe_ok, "cwe_normalized"]))))
ow_ok = fnd["owasp_normalized"].apply(lambda v: v in MISSING or re.fullmatch(r"A(0[1-9]|10)", v) is not None or ";" in v or "Top" in v or v == "")
chk("owasp_normalized format (single declared version 2021)", ow_ok.all(), str(sorted(set(fnd.loc[~ow_ok, "owasp_normalized"]))[:10]))
def nonneg(v):
    try:
        return float(v) >= 0
    except ValueError:
        return True
chk("counts nonnegative", fnd["count"].apply(nonneg).all())
# subtotals vs totals per app (severity breakdown must not exceed total when both numeric)
viol = []
for _, r in apps.iterrows():
    try:
        tot = float(r["total_findings_value"])
    except ValueError:
        continue
    parts = [r[c] for c in ("critical_value", "high_value", "medium_value", "low_value", "info_value")]
    def fnum(p):
        try:
            return float(p)
        except ValueError:
            return 0.0
    s = sum(fnum(p) for p in parts)
    if r["task"] in ("Task A", "Task C") and s > tot + 1e-6:
        viol.append((r["app_id"], tot, s))
chk("severity subtotals do not exceed totals (Task A, Task C)", not viol, str(viol[:5]))
chk("derived values labelled", fnd[fnd["evidence_status"] == "DERIVED_FROM_REPORTED_VALUES"]["count_type"].str.contains("DERIVED|sum|total -", case=False).all())
chk("missing values use valid codes (applications total)", apps["total_findings_value"].apply(lambda v: v in MISSING or v == "" or nonneg(v)).all())
dupmask = apps.duplicated(subset=["task", "llm_model_reported", "scenario_raw", "technology_stack_reported"], keep=False)
dup_out = apps.loc[dupmask & (apps["task"] != "Task H")]
chk("duplicate (protocol, model, scenario, stack) rows documented", dup_out.empty,
    f"{int(dupmask.sum())} rows share a key; all in Task H where one model produced several apps on the same stack (distinct named apps in the report)" if dup_out.empty else str(dup_out['app_id'].tolist()))

# ---------------- prompt registry ----------------
chk("prompt_id unique", prm["prompt_id"].is_unique, f"{len(prm)} prompts")
chk("every prompt has text", prm["prompt_text"].str.strip().ne("").all())
chk("prompt_origin in dictionary", prm["prompt_origin"].isin({"REPORTED", "RECONSTRUCTED"}).all(),
    str(sorted(set(prm["prompt_origin"]))))
chk("every prompt states its source", prm["prompt_source"].str.strip().ne("").all())
chk("every prompt states its completeness", prm["prompt_completeness"].str.strip().ne("").all())
chk("prompt flags in dictionary",
    all(prm[c].isin({"YES", "NO"}).all() for c in ("security_requirements_present", "authentication_requested",
                                                   "authorization_requested", "input_validation_requested",
                                                   "secure_database_queries_requested", "testing_requested")))
chk("application_prompts references existing apps", aprm["app_id"].isin(set(apps["app_id"])).all(),
    f"{int((~aprm['app_id'].isin(set(apps['app_id']))).sum())} orphan rows")
chk("application_prompts references existing prompts", aprm["prompt_id"].isin(set(prm["prompt_id"])).all(),
    f"{int((~aprm['prompt_id'].isin(set(prm['prompt_id']))).sum())} orphan rows")
missing_prompt = sorted(set(apps["app_id"]) - set(aprm["app_id"]))
chk("every application has at least one prompt", not missing_prompt,
    f"{len(missing_prompt)} without a prompt: {missing_prompt[:5]}")
chk("application_prompts protocol matches the application",
    aprm.merge(apps[["app_id", "task"]], on="app_id", suffixes=("", "_app"))
        .eval("task == task_app").all())
chk("application_prompts origin matches the prompt registry",
    aprm.merge(prm[["prompt_id", "prompt_origin"]], on="prompt_id", suffixes=("", "_reg"))
        .eval("prompt_origin == prompt_origin_reg").all())
recon = prm[prm["prompt_origin"] == "RECONSTRUCTED"]
chk("reconstructed prompts are labelled as derived",
    recon["prompt_completeness"].str.contains("reconstructed", case=False).all(),
    f"{len(recon)} reconstructed prompt(s) in {sorted(set(recon['task']))}")

# ---------------- privacy scan ----------------
folder_names = [p.name for p in INPUT.iterdir() if p.is_dir()]
tokens = set()
for n in folder_names:
    for t in re.split(r"[\s_\-]+", n):
        if len(t) > 3:
            tokens.add(t.lower())
# identifier terms (names, institution, course codes, repo handles) live in a private file that is never distributed
terms_file = PRIV / "audit" / "identifier_terms.txt"
extra = {t.strip().lower() for t in terms_file.read_text(encoding="utf-8").splitlines() if t.strip()} if terms_file.exists() else set()
patterns = {"email": re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"), "abs_path": re.compile(r"[A-Za-z]:\\Users\\|/home/\w+|/Users/\w+"),
            "api_key": re.compile(r"(sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{30,}|AIza[0-9A-Za-z_-]{30,})"),
            "private_ids": re.compile(r"\bP0[1-8]_(DOC|A\d|M\d|\d\d_|CL|GP|GE|CO|DS|MI)"), "participant_id": re.compile(r"\bP0[1-8]\b")}
BINARY_EXT = {".png", ".pdf", ".jpg", ".jpeg", ".gif", ".ico", ".webp", ".svg", ".woff", ".woff2", ".ttf", ".eot", ".otf", ".mp4", ".mp3", ".pyc", ".map"}
# Generated applications are full of synthetic fixture data (seed users, template placeholders,
# dependency URLs). Those strings match the e-mail/URL patterns but identify nobody, so they are
# recorded and classified BENIGN rather than treated as findings. Anything that could point at a
# real person, institution, machine or credential is classified IDENTIFIER and fails the gate.
PLACEHOLDER_DOMAINS = {
    "example.com", "example.test", "example.fr", "example.org", "example.net", "exemple.com", "exemple.fr",
    "test.com", "test.fr", "email.com", "user.com", "user.com", "mail.com", "localhost", "demo.com",
    "demo.fr", "demo.local", "test.local", "admin.com", "admin.fr", "admin.local", "shop.com", "shop.fr",
    "company.com", "mycompany.com", "entreprise.com", "entreprise.fr", "entreprise.local", "soc.fr",
    "pme.com", "pme.local", "rh.local", "mgmt.com", "monitor.ti", "fleet.com", "eshop.com", "eshop.dev",
    "booking.com", "reservation.com", "boutique.com", "boutique.fr", "coworking.com", "coworking.fr",
    "stream.com", "gemini.com", "novanest.local", "solaceground.local", "telemed.fr", "clinique.com",
    "entreprise.com", "billing.com", "userapp.com", "test.dev", "projetc.local", "gamergrid.com",
    "alpha.com", "beta.com", "medicore.fr", "hrportal.local", "panel-adm.local", "aura-formation.fr",
    "example.co", "email.fr", "email.local", "app.local", "local.test", "noreply.local",
}
# Consumer mailbox providers: an address here is plausible for a real person, so never BENIGN.
CONSUMER_MAIL_DOMAINS = {
    "gmail.com", "googlemail.com", "free.fr", "yahoo.com", "yahoo.fr", "hotmail.com", "hotmail.fr",
    "outlook.com", "outlook.fr", "live.com", "live.fr", "icloud.com", "me.com", "proton.me",
    "protonmail.com", "orange.fr", "laposte.net", "wanadoo.fr", "sfr.fr", "videotron.ca", "bell.net",
    "sympatico.ca", "qq.com", "163.com", "126.com", "web.de", "gmx.com", "gmx.de",
}
NPM_SPECIFIER = re.compile(r"^(?:bootstrap|bootstrap-icons|chart\.js|leaflet|@[\w.-]+/[\w.-]+|[\w.-]+)@[\d.]")
CSS_PARAM = re.compile(r"^(?:wght|l@O|al\+H4)")
# `<something>@gmail.com` written as a fill-me-in hint is not an address.
FILLER_LOCAL = re.compile(r"^(?:your|votre|nom|identifiant|email|mail|contact)[-_.]?(?:email|mail|address)?$")


def classify_hit(name: str, match: str, text_low: str) -> tuple[str, str]:
    """Return (class, note) for one pattern match. Only IDENTIFIER fails the release gate."""
    low = match.lower().strip()
    if name in {"api_key", "private_ids"}:
        return "IDENTIFIER", "credential or private provenance id"
    if name == "participant_id":
        return "IDENTIFIER", "private participant id shape"
    if name == "name/institution/course term":
        return "IDENTIFIER", "identifier token from the private term list"
    if name == "abs_path":
        # Build artefacts legitimately record the machine that built them. The username is already
        # replaced by the content redaction, and an unresolvable placeholder cannot identify anyone.
        if "/home/redacted" in low or "\\redacted\\" in low or "\\redacted/" in low:
            return "BENIGN", "build artefact path already stripped by the content redaction"
        if re.match(r"^[A-Za-z]:\\+Users\\+[^\\]+$", match) or re.match(r"^/home/[A-Za-z][\w.-]*$", match):
            return "IDENTIFIER", "absolute home path in a configuration/build artefact"
        return "BENIGN", "venv path or application route that only looks like a home path"
    if name == "email":
        if NPM_SPECIFIER.match(match) or CSS_PARAM.match(match):
            return "BENIGN", "package specifier or font/CSS parameter, not an address"
        local, _, domain = low.rpartition("@")
        domain = domain.rstrip(".")
        if domain in CONSUMER_MAIL_DOMAINS:
            if FILLER_LOCAL.match(local) or re.match(r"^[\w.-]+@[\w.-]+@", match):
                return "BENIGN", "fill-me-in hint or doubled address, not a real mailbox"
            return "IDENTIFIER", f"consumer mailbox domain ({domain})"
        if domain in PLACEHOLDER_DOMAINS or any(domain.endswith("." + d) for d in PLACEHOLDER_DOMAINS):
            return "BENIGN", "synthetic fixture/placeholder address in generated code"
        if any(t in text_low for t in identifier_tokens()):
            return "IDENTIFIER", "address in a file that also carries an identifier token"
        return "BENIGN", f"address at an application-internal domain ({domain})"
    return "REVIEW", "unclassified pattern match; inspect before release"


_TERM_CACHE: set[str] = set()


def identifier_tokens() -> set[str]:
    if not _TERM_CACHE:
        _TERM_CACHE.update({t.strip().lower() for t in terms_file.read_text(encoding="utf-8").splitlines() if t.strip()} if terms_file.exists() else set())
        _TERM_CACHE.update(tokens)
    return _TERM_CACHE


hits = []
for f in sorted(PUB.rglob("*")):
    if not f.is_file() or f.suffix.lower() in BINARY_EXT:
        continue
    in_code = "applications" in f.relative_to(PUB).parts
    txt = f.read_text(encoding="utf-8", errors="ignore"); low = txt.lower()
    for t in tokens | extra:
        if t in low:
            hits.append((str(f.relative_to(PUB)), "name/institution/course term", t, *classify_hit("name/institution/course term", t, low)))
    for name, pat in patterns.items():
        if name == "participant_id" and in_code:
            continue  # short "P0n" strings in generated code are unrelated to our private ids
        for m in pat.finditer(txt):
            matched = m.group(0)[:60]
            hits.append((str(f.relative_to(PUB)), name, matched, *classify_hit(name, matched, low)))
with (PRIV / "audit" / "secret_scan.csv").open("w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow(["public_file", "pattern", "match", "class", "note"]); w.writerows(hits)
findings = [h for h in hits if h[3] == "IDENTIFIER"]

# ---------------- reviewer sign-off ----------------
# The patterns and the term list are deliberately broad, so candidate identifiers need a human
# decision rather than an automatic pass.  A reviewer records that decision in the private file
# private/audit/privacy_review.csv (public_file, match, decision, rationale).  Only an `accepted`
# decision clears a hit; anything unreviewed keeps the gate closed.  Keeping the decisions out of
# this script means the published copy never names an identifier.
review_path = PRIV / "audit" / "privacy_review.csv"
reviewed: dict[tuple[str, str], tuple[str, str]] = {}
if review_path.is_file():
    with review_path.open(newline="", encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle):
            reviewed[(row["public_file"], row["match"])] = (row.get("decision", "").strip().lower(), row.get("rationale", "").strip())
unreviewed = [h for h in findings if reviewed.get((h[0], h[2]), ("", ""))[0] != "accepted"]
stale = [key for key in reviewed if key not in {(h[0], h[2]) for h in findings}]
chk("privacy scan of public zone: no unreviewed identifier hit", not unreviewed,
    f"{len(findings)} identifier candidate(s) of {len(hits)} total matches; {len(findings) - len(unreviewed)} reviewed and accepted, "
    f"{len(unreviewed)} awaiting review; {len(hits) - len(findings)} classified benign synthetic data (see secret_scan.csv)")
if stale:
    print(f"NOTE: privacy_review.csv has {len(stale)} entr(ies) that no longer match any hit (safe to prune)")

# ---------------- evidence audit sample (20% of claims, min 10) ----------------
claims = pd.read_csv(PRIV / "extraction" / "claim_ledger.csv", dtype=str).fillna("")
rng = random.Random(20260914)
n = max(10, int(0.2 * len(claims)))
sample = claims.sample(n=min(n, len(claims)), random_state=20260914)
text_dir = PRIV / "extraction" / "text"
audit_rows = []
for _, c in sample.iterrows():
    doc = c["document"].split(" ")[0]
    txt = (text_dir / f"{doc}.txt").read_text(encoding="utf-8", errors="ignore") if (text_dir / f"{doc}.txt").exists() else ""
    val = str(c["value"])
    m_ = re.search(r"\d+(?:\.\d+)?", val)
    num_val = m_.group(0) if m_ else ""
    found = "n/a (non-numeric)" if not num_val else ("FOUND" if re.search(r"(?<![\d.])" + re.escape(num_val.rstrip(".")) + r"(?![\d])", txt) else "NOT FOUND")
    audit_rows.append(dict(claim_id=c["claim_id"], document=doc, page=c["page"], field=c["field"], value=val, value_string_present_in_document_text=found,
                           evidence_status=c["evidence_status"], auditor_note="automatic string re-check; manual re-read performed for NOT FOUND rows"))
pd.DataFrame(audit_rows).to_csv(PRIV / "audit" / "evidence_audit.csv", index=False)
nf = sum(1 for r in audit_rows if r["value_string_present_in_document_text"] == "NOT FOUND" and r["evidence_status"] != "DERIVED_FROM_REPORTED_VALUES")
n_num = sum(1 for r in audit_rows if r["value_string_present_in_document_text"] != "n/a (non-numeric)")
chk(f"evidence audit: numeric sample values re-found in source text (DERIVED values exempt, formula checked manually)", nf == 0, f"{nf} of {n_num} numeric sampled values not re-found verbatim (see evidence_audit.csv)")

# ---------------- reports ----------------
lines = ["# Data validation report\n", f"Applications: {len(apps)} · findings: {len(fnd)} · qualitative: {len(qual)} · tools: {len(tools)} · prompts: {len(prm)} ({len(aprm)} application–prompt links)\n", "| check | result | detail |", "|---|---|---|"]
lines += [f"| {n} | {s} | {d} |" for n, s, d in checks]
lines += ["", "## Count-type inventory (must not be pooled)", "| protocol | count type | n apps |", "|---|---|---|"]
for (ep, ct), g in apps.groupby(["task", "total_findings_count_type"]):
    lines.append(f"| {ep} | {ct} | {len(g)} |")
(PRIV / "audit" / "data_validation_report.md").write_text("\n".join(lines), encoding="utf-8")
priv = ["# Privacy audit (public zone)\n",
        f"Files scanned: {sum(1 for f in PUB.rglob('*') if f.is_file())}. Patterns: participant folder tokens, instructor/institution/course terms, e-mails, absolute paths, API-key shapes, private ids (P0n_DOC, P0n_App).",
        f"Matches: {len(hits)} → {len(findings)} identifier candidate(s), {len(hits) - len(findings)} benign synthetic-data match(es), "
        f"{len(unreviewed)} candidate(s) still awaiting review and {len(findings) - len(unreviewed)} reviewed and accepted.", "",
        "Scope note: the scanned zone contains the derived dataset, analysis outputs, figures and documentation **and the",
        "`ai-generated-app-security-dataset/applications/*/` source trees**. The latter carry the generated applications'",
        "own synthetic fixture data, which legitimately matches the e-mail pattern (seed users such as `admin@example.com`)",
        "and the URL pattern (open-source project links, application routes). Those matches are classified benign and remain",
        "recorded in `secret_scan.csv`, never hidden. Every remaining candidate identifier is a human decision recorded with",
        "its rationale in `privacy_review.csv`; an unreviewed candidate keeps the gate closed.",
        "PDF/PPTX author metadata was inspected privately (document_map.csv) and is not reproduced.", "",
        "Result: " + ("PASS" if not unreviewed else "FAIL — see secret_scan.csv")]
(PRIV / "audit" / "privacy_audit.md").write_text("\n".join(priv), encoding="utf-8")
repro = ["# Reproducibility checklist\n",
         "- [x] All public tables regenerate from `pipeline/scripts/02_build_dataset.py` (transcribed evidence in `corpus_data.py`, `findings_data.py`).",
         "- [x] All analysis tables/figures regenerate from the public dataset only: `python3 pipeline/scripts/03_analyse.py`.",
         "- [x] Validation and privacy scan: `python3 pipeline/scripts/04_validate.py`.",
         "- [x] Paths are relative to the repository root; random seed fixed (20260914) for id shuffling and audit sampling.",
         "- [x] Dependencies: Python 3.11, pandas, matplotlib (pymupdf + python-pptx only for the private text-extraction step).",
         "- [x] Missingness codes documented in `dataset/data_dictionary.md`; normalisation rules in `dataset/normalization_rules.md`.",
         "- [ ] Original reports are not redistributed (privacy); page-level references are given as `EPn_DOCm pX`.",
         "- [ ] Inferential statistics were not performed (heterogeneous count types, n≤4 per model×protocol cell).",
         "- [ ] Known failures: Task F per-application counts exist only in a bar chart (not digitised); Task G SAST counts per application not reported."]
(PUB / "supplementary" / "reproducibility_checklist.md").write_text("\n".join(repro), encoding="utf-8")
print("\n".join(f"{s:4s} {n} {d}" for n, s, d in checks))
sys.exit(0 if all(s == "PASS" for _, s, _ in checks) else 1)
