#!/usr/bin/env python3
"""Phase 8.6: check that numbers in manuscript.tex match the public dataset/analysis outputs
and that no identifier leaks into the paper sources or PDF metadata."""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
PUB = ROOT / "public"; PAPER = PUB / "paper"
RD = dict(dtype=str, keep_default_na=False)
apps = pd.read_csv(PUB / "dataset" / "applications.csv", **RD)
fnd = pd.read_csv(PUB / "dataset" / "findings.csv", **RD)
qual = pd.read_csv(PUB / "dataset" / "qualitative_codes.csv", **RD)
tools = pd.read_csv(PUB / "dataset" / "tools.csv", **RD)
prompts = pd.read_csv(PUB / "dataset" / "prompts.csv", **RD)
app_prompts = pd.read_csv(PUB / "dataset" / "application_prompts.csv", **RD)
conf = pd.read_csv(PUB / "dataset" / "evidence_conflicts.csv", **RD)
comp = pd.read_csv(PUB / "analysis" / "completeness_summary.csv", **RD).set_index("indicator")
tm = pd.read_csv(PUB / "analysis" / "theme_matrix.csv", **RD).set_index("theme")
sens = pd.read_csv(PUB / "analysis" / "sensitivity_analysis.csv", **RD).set_index("analysis")
tex = (PAPER / "manuscript.tex").read_text(encoding="utf-8")

checks = []
def chk(name, expected, pattern):
    ok = re.search(pattern.replace("{X}", re.escape(str(expected))), tex) is not None
    checks.append((name, expected, "PASS" if ok else "FAIL"))

chk("N apps", len(apps), r"\\newcommand\{\\NAPPS\}\{{X}\}")
chk("N protocols", apps["task"].nunique(), r"\\newcommand\{\\NEP\}\{{X}\}")
chk("N families", apps["llm_family"].nunique(), r"\\newcommand\{\\NFAM\}\{{X}\}")
chk("findings rows", f"{len(fnd):,}".replace(",", "\\,"), r"{X} finding rows|findings & {X}")
chk("qualitative rows", len(qual), r"{X} coded observations")
chk("tools rows", len(tools), r"{X} application--tool")
chk("prompts rows", len(prompts), r"\\newcommand\{\\NPROMPTS\}\{{X}\}")
chk("reported prompts", int((prompts["prompt_origin"] == "REPORTED").sum()), r"\\newcommand\{\\NREPORTED\}\{{X}\}")
chk("reconstructed prompts", int((prompts["prompt_origin"] == "RECONSTRUCTED").sum()), r"\\newcommand\{\\NRECON\}\{{X}\}")
chk("security-requesting prompts", int((prompts["security_requirements_present"] == "YES").sum()), r"\\newcommand\{\\NSECPROMPTS\}\{{X}\}")
_reported_apps = set(app_prompts.loc[app_prompts["prompt_origin"] == "REPORTED", "app_id"])
chk("apps with reported prompt text", len(_reported_apps), r"\\newcommand\{\\NREPORTEDAPPS\}\{{X}\}")
chk("apps with reconstructed prompt text", len(set(app_prompts["app_id"]) - _reported_apps), r"\\newcommand\{\\NRECONAPPS\}\{{X}\}")
chk("conflicts", len(conf), r"{X} logged conflicts|conflicts \({X}\)")
chk("DAST executed", comp.loc["dynamic-analysis executed on app", "numerator"], r"dynamic analysis was executed on {X}")
chk("manual audit", comp.loc["manual analysis on app", "numerator"], r"manual audit on {X}")
chk("LOC reported", comp.loc["LOC reported per app", "numerator"], r"LOC is reported for {X}")
chk("per-app total", comp.loc["usable per-app total finding count", "numerator"], r"per-application total exists for {X}")
chk("zero-touch", comp.loc["zero-touch generation reported", "numerator"], r"Zero-touch generation is reported for {X}")
chk("security-neutral", comp.loc["security-neutral prompt reported", "numerator"], r"security-neutral prompts for {X}")
for theme, k in {"hard-coded secrets / weak or fallback secret key": "secrets", "missing CSRF protection": "CSRF",
                 "debug mode / development configuration left on": "debug", "default or weak admin credentials": "default"}.items():
    n = tm.loc[theme, "n_protocols"]
    chk(f"theme {k} k/8", n, r"\(?{X}/8")
for label, key in [("grade-A", "only grade A protocols"), ("zero-touch subset", "zero-touch generation only"), ("neutral subset", "security-neutral prompts only")]:
    chk(f"sensitivity {label} n", sens.loc[key, "n_apps"], r"& {X} &")
for fam, n in apps["llm_family"].value_counts().items():
    chk(f"family {fam}", n, rf"{fam} {{X}}".replace("{{X}}", "{X}"))

# leak scan of paper sources + PDF metadata
terms_file = ROOT / "private" / "audit" / "identifier_terms.txt"
tokens = [t.strip().lower() for t in terms_file.read_text(encoding="utf-8").splitlines() if t.strip()] if terms_file.exists() else []
leaks = [t for t in tokens if t in tex.lower()]
leaks += re.findall(r"[\w.+-]+@[\w-]+\.[\w.]+", tex)
try:
    import pymupdf  # type: ignore
    md = pymupdf.open(PAPER / "paper.pdf").metadata
    leaks += [f"pdf:{k}={v}" for k, v in md.items() if v and k in ("author", "creator", "producer") and any(t in v.lower() for t in tokens)]
except Exception as exc:  # noqa: BLE001
    leaks.append(f"pdf metadata not checked: {exc}")
checks.append(("identifier leak scan (tex + pdf metadata)", "0 hits", "PASS" if not leaks else f"FAIL {leaks}"))
checks.append(("[CITATION REQUIRED] markers", tex.count("\\citereq"), "INFO"))

out = ["# Paper consistency report", "", "| check | expected | result |", "|---|---|---|"] + [f"| {n} | {e} | {r} |" for n, e, r in checks]
(ROOT / "private" / "audit" / "paper_consistency.md").write_text("\n".join(out), encoding="utf-8")
print("\n".join(f"{r:5s} {n} = {e}" for n, e, r in checks))
sys.exit(0 if all(r.startswith(("PASS", "INFO")) for _, _, r in checks) else 1)
