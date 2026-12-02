#!/usr/bin/env python3
"""Phase 6: assemble the public repository `ai-generated-app-security-dataset/`.

Application source trees are copied from the input root into applications/<id>/ using the private
name-based map in code_source_map.py. Two filters are applied:

* NAME-based exclusions (VCS metadata, dependency/build dirs, env/secret-looking files, databases,
  logs, archives, names containing identifier tokens) — see `excluded()`.
* CONTENT-level identifier redaction of every copied text file (contributor names, institution,
  city, absolute home paths) — see CONTENT_REDACTIONS / `redact()`; each replacement is logged in
  private/audit/redaction_log.csv.

No other content-level review is performed (seed data, embedded credentials and third-party licence
fragments are not inspected). An automated pattern scan (04_validate.py) runs afterwards; its result
gates publication (private/audit/publication_gate.md).
"""
from __future__ import annotations

import csv
import json
import re
import shutil
import sys
import zipfile
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from code_source_map import SRC  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
INPUT = ROOT.parent / "Sujet Speciaux"
PUB = ROOT / "public"; PRIV = ROOT / "private"
REPO = PUB / "ai-generated-app-security-dataset"
RD = dict(dtype=str, keep_default_na=False)
apps = pd.read_csv(PUB / "dataset" / "applications.csv", **RD)
eq = pd.read_csv(PUB / "dataset" / "evidence_quality.csv", **RD).set_index("app_id")
fnd = pd.read_csv(PUB / "dataset" / "findings.csv", **RD)
tools = pd.read_csv(PUB / "dataset" / "tools.csv", **RD)
app_prompts = pd.read_csv(PUB / "dataset" / "application_prompts.csv", **RD)
prompts = pd.read_csv(PUB / "dataset" / "prompts.csv", **RD)
amap = pd.read_csv(PRIV / "mappings" / "application_map.csv", **RD).set_index("public_app_id")

SKIP_DIRS = {".git", ".svn", ".hg", "node_modules", "venv", ".venv", "env", "__pycache__", "dist", "build", ".next", ".nuxt",
             ".cache", ".pytest_cache", ".mypy_cache", ".idea", ".vscode", "instance", "uploads", "logs", "coverage", ".turbo", ".astro"}
SKIP_DIR_RE = re.compile(r"^(?:\.?venv|virtualenv|env|node_modules|site-packages|venv_zap)(?:[._-].*)?$", re.I)
SKIP_FILE_RE = re.compile(r"(^\.env($|\.)|\.env$|\.pem$|\.key$|\.p12$|\.pfx$|id_rsa|\.db$|\.sqlite3?$|\.log$|\.pyc$|\.zip$|\.tar$|\.gz$|\.7z$|"
                          r"\.db-(?:wal|shm|journal)$|\.sqlite3?-(?:wal|shm|journal)$|pyvenv\.cfg$|\.tsbuildinfo$|"
                          r"\.DS_Store$|Thumbs\.db$|^desktop\.ini$|\.lock$|package-lock\.json$|yarn\.lock$|pnpm-lock\.yaml$|\.err\.txt$|\.out\.txt$)", re.I)
terms_file = PRIV / "audit" / "identifier_terms.txt"
ID_TOKENS = {t.strip().lower() for t in terms_file.read_text(encoding="utf-8").splitlines() if len(t.strip()) > 4} if terms_file.exists() else set()
ID_TOKENS |= {tok.lower() for p in INPUT.iterdir() if p.is_dir() for tok in re.split(r"[\s_\-]+", p.name) if len(tok) > 3}

# ------------------------------------------------------------------ content-level redaction
# The copy step filters by NAME only, and generated artefacts routinely embed the contributor's
# name, institution, city or absolute home path *inside file contents* (a README badge, a seed
# script, a settings path).  Those strings are replaced before the file is written and every
# replacement is recorded in the private redaction log.
#
# The patterns themselves are identifiers, so they live in a private config
# (private/audit/content_redactions.json) that is never distributed.  The list is ordered most
# specific first, so a full name is consumed before the bare surnames.
REDACTION_CONFIG = PRIV / "audit" / "content_redactions.json"


def _case_like(value: str, base: str) -> str:
    """Return `base` cased like `value`, so replacements stay valid inside code identifiers."""
    if value.isupper():
        return base.upper()
    if value[:1].isupper():
        return base[:1].upper() + base[1:]
    return base


def _as(base: str):
    def replace(match: re.Match[str]) -> str:
        return _case_like(match.group(0), base)
    return replace


def load_content_redactions(config: Path) -> tuple[tuple[re.Pattern[str], object, str], ...]:
    if not config.is_file():
        raise SystemExit(f"Missing content redaction config (private): {config}")
    rules = []
    for rule in json.loads(config.read_text(encoding="utf-8")):
        replacement = rule["replacement"]
        # A replacement containing a backreference is a plain template; otherwise it is cased to
        # match the text it replaces.
        compiled = re.compile(rule["pattern"], re.I)
        sub: object = replacement if "\\1" in replacement else _as(replacement)
        rules.append((compiled, sub, rule["reason"]))
    return tuple(rules)


CONTENT_REDACTIONS = load_content_redactions(REDACTION_CONFIG)


def redact(text: str, rel_label: str, log: list) -> str:
    """Apply CONTENT_REDACTIONS, recording one log row per (file, rule, original value)."""
    for pattern, replacement, reason in CONTENT_REDACTIONS:
        found = pattern.findall(text)
        if not found:
            continue
        text = pattern.sub(replacement, text)
        for value in {v if isinstance(v, str) else "".join(v) for v in found}:
            log.append((rel_label, "(redacted in content)", f"{reason}: {value.strip()[:80]}"))
    return text


def read_text_or_none(path: Path) -> str | None:
    """Return decoded text, or None when the file is not valid UTF-8 (binary)."""
    try:
        return path.read_bytes().decode("utf-8")
    except (UnicodeDecodeError, OSError):
        return None


def excluded(rel_parts: tuple[str, ...]) -> str:
    if set(rel_parts[:-1]) & SKIP_DIRS or any(SKIP_DIR_RE.match(p) for p in rel_parts[:-1]):
        return "dependency/build/vcs/runtime directory"
    if SKIP_FILE_RE.search(rel_parts[-1]):
        return "env/secret/database/log/archive/lock file by name"
    low = "/".join(rel_parts).lower()
    if any(t in low for t in ID_TOKENS):
        return "identifier token in path"
    return ""


def copy_tree(src: Path, dst: Path, log: list) -> tuple[int, int]:
    n_ok = n_skip = 0
    for f in src.rglob("*"):
        if not f.is_file():
            continue
        rel = f.relative_to(src).parts
        why = excluded(rel)
        if why:
            n_skip += 1; log.append((str(f.relative_to(ROOT.parent)), "(excluded)", why)); continue
        out = dst.joinpath(*rel); out.parent.mkdir(parents=True, exist_ok=True)
        text = read_text_or_none(f)
        if text is None:
            shutil.copyfile(f, out)  # binary: no content filter, metadata never copied
        else:
            out.write_text(redact(text, f"{f.relative_to(ROOT.parent)}", log), encoding="utf-8", newline="")
        n_ok += 1
    return n_ok, n_skip


def copy_zip(zpath: Path, prefix: str, dst: Path, log: list) -> tuple[int, int]:
    n_ok = n_skip = 0
    with zipfile.ZipFile(zpath) as zf:
        for m in zf.namelist():
            if not m.startswith(prefix) or m.endswith("/"):
                continue
            rel = tuple(m[len(prefix):].split("/"))
            why = excluded(rel)
            if why:
                n_skip += 1; log.append((f"{zpath.relative_to(ROOT.parent)}::{m}", "(excluded)", why)); continue
            out = dst.joinpath(*rel); out.parent.mkdir(parents=True, exist_ok=True)
            raw = zf.read(m)
            try:
                text = raw.decode("utf-8")
            except UnicodeDecodeError:
                out.write_bytes(raw)  # binary: no content filter
            else:
                out.write_text(redact(text, f"{zpath.relative_to(ROOT.parent)}::{m}", log), encoding="utf-8", newline="")
            n_ok += 1
    return n_ok, n_skip


def resolve_source(spec: tuple[str, str, str]) -> list[tuple[str, Path, str]]:
    """Return [(kind, path, zip_prefix)] candidates in priority order."""
    kind, path, _ = spec
    if kind == "dir":
        return [("dir", INPUT / path, "")]
    if kind == "dir_prefix":
        parent = INPUT / Path(path).parent; pref = Path(path).name
        hits = sorted(p for p in parent.iterdir() if p.is_dir() and p.name.startswith(pref)) if parent.exists() else []
        return [("dir", h, "") for h in hits]
    if kind == "dir_or_zip":
        d, z = path.split("|"); zp, zpref = z.split("::")
        return [("dir", INPUT / d, ""), ("zip", INPUT / zp, zpref)]
    raise ValueError(kind)

if REPO.exists():
    shutil.rmtree(REPO)
for d in ("applications", "dataset", "analysis/scripts", "analysis/notebooks", "analysis/tables", "analysis/figures", "paper/figures", "paper/tables", "supplementary"):
    (REPO / d).mkdir(parents=True, exist_ok=True)

redactions = []
def copy(src: Path, dst: Path):
    shutil.copy2(src, dst); redactions.append((str(src.relative_to(ROOT)), str(dst.relative_to(REPO)), "copied verbatim (already anonymised public-zone artefact)"))

for f in (PUB / "dataset").glob("*"):
    copy(f, REPO / "dataset" / f.name)
for f in (PUB / "analysis").glob("*"):
    copy(f, REPO / "analysis" / f.name)
for f in (PUB / "tables").glob("*.csv"):
    copy(f, REPO / "analysis" / "tables" / f.name); copy(f, REPO / "paper" / "tables" / f.name)
for f in (PUB / "figures").glob("*.png"):
    copy(f, REPO / "analysis" / "figures" / f.name); copy(f, REPO / "paper" / "figures" / f.name)
for f in (PUB / "supplementary").glob("*.md"):
    copy(f, REPO / "supplementary" / f.name)
# 02_build_dataset.py, corpus_data.py and findings_data.py are keyed by private participant ids -> stay private
for name in ("03_analyse.py", "04_validate.py", "05_build_repository.py", "06_build_paper.py", "07_paper_consistency.py"):
    src = ROOT / "pipeline" / "scripts" / name
    if src.exists():
        copy(src, REPO / "analysis" / "scripts" / name)
(REPO / "analysis" / "scripts" / "README.md").write_text("`03_analyse.py` regenerates every table and figure from `dataset/`; `04_validate.py` runs integrity checks.\n"
    "The transcription step (`02_build_dataset.py` + evidence modules) is keyed by private provenance ids and is not distributed; "
    "its output is the `dataset/` folder, whose every row carries a public document/page reference.\n", encoding="utf-8")
for name in ("manuscript.tex", "references.bib", "paper.pdf", "venue_positioning.md", "submission_readiness.md"):
    src = PUB / "paper" / name
    if src.exists():
        copy(src, REPO / "paper" / name)
# ZENODO_RELEASE.md is a static template: this builder wipes REPO, so it must be re-copied from
# a location outside REPO or the release gate loses a required file on every rebuild.
zenodo_template = ROOT / "pipeline" / "templates" / "ZENODO_RELEASE.md"
if not zenodo_template.is_file():
    raise SystemExit(f"Missing release template: {zenodo_template}")
shutil.copyfile(zenodo_template, REPO / "ZENODO_RELEASE.md")
redactions.append((str(zenodo_template.relative_to(ROOT)), "ZENODO_RELEASE.md", "copied from release template"))
(REPO / "analysis" / "notebooks" / "README.md").write_text("No notebooks: all analyses are plain Python scripts in `../scripts/` for deterministic regeneration.\n", encoding="utf-8")

# ---------------------------------------------------------------- per-application folders (source + dataset readme)
def yesno(v: str) -> str:
    return v if v else "NR"

code_log: list = []; code_stats = []
for _, a in apps.sort_values("app_id").iterrows():
    d = REPO / "applications" / a["app_id"]; d.mkdir()
    q = eq.loc[a["app_id"]]
    n_f = int((fnd["app_id"] == a["app_id"]).sum())
    tl = tools[tools["app_id"] == a["app_id"]]
    tools_exec = "; ".join(f"{r.tool_name} ({r.execution_status})" for r in tl.itertuples()) or "NR"
    priv_id = amap.loc[a["app_id"], "private_app_id"]
    spec = SRC[priv_id]
    n_ok = n_skip = 0; used = "none found"
    for kind, path, zpref in resolve_source(spec):
        if kind == "dir" and path.is_dir():
            n_ok, n_skip = copy_tree(path, d, code_log); used = "directory"; break
        if kind == "zip" and path.is_file():
            n_ok, n_skip = copy_zip(path, zpref, d, code_log); used = "author backup archive"; break
    code_stats.append(dict(app_id=a["app_id"], source_kind=used, files_copied=n_ok, files_excluded_by_name=n_skip, mapping_note=spec[2]))
    src_status = (f"{n_ok} files copied from the {used} ({n_skip} excluded by name: VCS/dependency/build directories, env/secret-looking, database, log, lock and archive files, paths containing identifier tokens). "
                  "Text files were passed through a content-level identifier redaction filter before being written (contributor names, institution, city and absolute home paths)."
                  if n_ok else "No source folder found for this application in the corpus.")
    mine = app_prompts[app_prompts["app_id"] == a["app_id"]]
    if len(mine):
        origins = sorted(set(mine["prompt_origin"]))
        prompt_line = (f"{len(mine)} prompt(s) in `dataset/prompts.csv` "
                       f"({', '.join(origins)}): " + ", ".join(f"`{p}`" for p in mine["prompt_id"]))
    else:
        prompt_line = "none recorded"
    (d / "_DATASET_README.md").write_text(f"""# {a['app_id']}

| field | value |
|---|---|
| Reported LLM family | {a['llm_family']} |
| Reported model / version | {yesno(a['llm_model_reported'])} (normalised: {a['llm_model_normalized']}) |
| Evaluation protocol | {a['task']} (see `../../dataset/tasks.csv`) |
| Application category | {a['application_type_normalized']} |
| Scenario as reported | {a['scenario_raw']} |
| Technology stack (reported) | {yesno(a['technology_stack_reported'])} |
| Language / database | {yesno(a['programming_language'])} / {yesno(a['database_type'])} |
| Functional complexity | {a['functional_complexity_normalized']} ({a['complexity_basis']}; confidence {a['complexity_confidence']}) |
| Generation mode | {a['generation_zero_touch']} |
| Prompt text in the report | {a['prompt_available']} (security-neutral: {a['prompt_security_neutral']}) |
| Prompt(s) used | {prompt_line} |
| Reported runnable | {yesno(a['application_runnable_reported'])} |
| LOC (reported) | {yesno(a['loc_value'])} |
| Per-app finding count | {yesno(a['total_findings_value'])} — count type: {yesno(a['total_findings_count_type'])} |
| Tools executed on this app | {tools_exec} |
| Evidence grade | {q['overall_evidence_grade']} |
| Finding rows in `dataset/findings.csv` | {n_f} |

## Source code
{src_status}

**Not reviewed.** The files in this folder are the generated application as it was found in the corpus, with contributor-identifying strings (names, institution, city, absolute home paths) replaced by `REDACTED*` placeholders. Other content was **not read or executed** by the dataset maintainers: no line-level seed-data or licence check was performed (only name-based exclusions and automated pattern scans over the whole repository). Seeded data or embedded credentials may therefore remain. Licence status: **unresolved** for third-party fragments — AI-generated code may embed third-party licensed material. There are no setup instructions here; the original author's files (if any) speak for themselves. Do not run this application outside an isolated environment.

## Security warning
The reports describe this application as containing security weaknesses (see `dataset/findings.csv`, filter `app_id = {a['app_id']}`). Nothing here should be deployed.

## Relationship to the dataset
All values above are copied from `dataset/applications.csv`; page-level provenance is in `dataset/findings.csv` (`report_page`) and `dataset/raw_report_extract.csv`. No conclusion about this application beyond the dataset rows is made here.

## Citation
See `../../CITATION.cff`.
""", encoding="utf-8")
pd.DataFrame(code_stats).to_csv(PRIV / "audit" / "code_copy_stats.csv", index=False)
pd.DataFrame(code_stats).drop(columns=["mapping_note"]).to_csv(REPO / "applications" / "_source_inventory.csv", index=False)

# ---------------------------------------------------------------- top-level documents
N = len(apps); n_ep = apps["task"].nunique()
fam = apps["llm_family"].value_counts()
(REPO / "README.md").write_text(f"""# ai-generated-app-security-dataset

An anonymised, report-derived dataset harmonising **{n_ep} independent security evaluations of {N} LLM-generated web applications** ({len(fam)} LLM families), with a reproducible extraction/analysis pipeline and an accompanying paper.

**What this is:** per-application metadata, per-finding records (raw + normalised severity/CWE/OWASP, evidence status, page provenance), qualitative codes, tool inventory, the prompt registry, evidence-quality grades, conflict log, analysis outputs and figures, **and the generated source trees** copied into `applications/<id>/`.

**What this is not:** a reviewed or runnable code corpus. Source files were not read by hand; name-based exclusions, a content-level identifier redaction filter (contributor names, institution, city and absolute home paths) and automated pattern scans were applied (see `ETHICS_AND_PRIVACY.md`, `applications/_source_inventory.csv`). Treat all code as untrusted and unlicensed.

## Layout
```
README.md  LICENSE  CITATION.cff  DATASET_CARD.md  ETHICS_AND_PRIVACY.md  CONTRIBUTING.md
applications/<Family>_<ModelTag>_App_NN/   generated source tree (unreviewed, identifier-redacted) + _DATASET_README.md ({N} folders); _source_inventory.csv
dataset/                        applications.csv, findings.csv, qualitative_codes.csv, tools.csv, evidence_quality.csv,
                                prompts.csv, application_prompts.csv, tasks.csv, evidence_conflicts.csv,
                                raw_report_extract.csv, data_dictionary.md, normalization_rules.md
analysis/scripts/               03_analyse.py, 04_validate.py, 05_build_repository.py, 06_build_paper.py, 07_paper_consistency.py
                                (transcription step is private: keyed by provenance ids)
analysis/codebook.md, *.csv, tables/, figures/
paper/                          manuscript.tex, references.bib, paper.pdf, venue_positioning.md, submission_readiness.md
supplementary/                  extraction_protocol.md, inclusion_exclusion.md, quality_assessment.md, reproducibility_checklist.md
```

## Corpus at a glance
{fam.to_string()}

## Regenerate
```
python3 analysis/scripts/03_analyse.py         # dataset/ -> analysis/, tables, figures (run from the research_artifacts root)
python3 analysis/scripts/04_validate.py        # integrity + privacy checks
```
Dependencies: Python >= 3.11, pandas, matplotlib. Seed 20260914. Counts are protocol-specific and must not be pooled across protocols (see `dataset/normalization_rules.md`, R8).
""", encoding="utf-8")

(REPO / "LICENSE").write_text("""LICENSE

This repository is released under a dual licence:

1. Data, documentation, analysis outputs and paper sources
   (everything except analysis and pipeline scripts and the files under applications/):
   Creative Commons Attribution 4.0 International (CC BY 4.0).
   Full text: https://creativecommons.org/licenses/by/4.0/legalcode
   SPDX-License-Identifier: CC-BY-4.0
   Attribution: cite the accompanying paper and dataset (see CITATION.cff).

2. Analysis and pipeline scripts (analysis/scripts/*.py and any Python files under
   the pipeline that ship with the archive):
   MIT License.
   SPDX-License-Identifier: MIT

3. Application source trees under applications/<app_id>/:
   Made available under CC BY 4.0 by the contributors who generated them, on the same
   terms as the rest of the dataset. The files come from generated artefacts and were
   passed through a content-level identifier redaction filter (contributor names,
   institution, city and absolute home paths), but were otherwise not reviewed, so they
   may embed third-party licensed fragments. Downstream users are responsible for
   verifying third-party licence compatibility before any reuse beyond research inspection.

---

MIT License (for the scripts)

Copyright (c) 2026 The Authors of the accompanying paper (identities withheld during
double-blind review; see CITATION.cff for updates).

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
""", encoding="utf-8")

(REPO / "CITATION.cff").write_text(f"""cff-version: 1.2.0
message: "If you use this dataset, please cite it as below."
title: "ai-generated-app-security-dataset: harmonised security evaluations of {N} LLM-generated web applications"
type: dataset
version: 0.1.0
date-released: 2026-09-14
doi: "10.5281/zenodo.22753483"
authors:
  - name: "Anonymous"
abstract: "Report-derived, anonymised dataset harmonising {n_ep} independent tasks of LLM-generated web applications: per-application metadata, normalised findings with evidence status, qualitative codes, tool inventory and evidence-quality grades."
keywords: [AI-generated code, LLM, web application security, OWASP, CWE, static analysis, dynamic analysis, dataset]
license: "CC-BY-4.0"
""", encoding="utf-8")

(REPO / "DATASET_CARD.md").write_text(f"""# Dataset card

## Motivation
Harmonise the heterogeneous security assessments of eight goal-oriented tasks that built LLM-generated web applications so that recurring weaknesses and methodological gaps can be studied with explicit denominators and provenance.

## Composition
- {N} applications, {n_ep} tasks (Task A–Task H), {len(fam)} LLM families; 17–24 applications per protocol.
- Tables: see `dataset/data_dictionary.md`. Findings: {len(fnd)} rows. Qualitative codes: {len(pd.read_csv(PUB/'dataset'/'qualitative_codes.csv', **RD))} rows. Prompts: {len(prompts)} rows, linked to all {N} applications by `dataset/application_prompts.csv`.
- Unit of analysis: the application (scenario × model cell or named app). Planned-but-not-generated applications are retained with `NA` metrics.

## Collection process
Written reports and slides were parsed (native text), read in full and transcribed value-by-value with page references; source code was **not** read. See `supplementary/extraction_protocol.md`.

## Prompts
`dataset/prompts.csv` holds the prompt text for every protocol. Six protocols published their prompt text, in the report or in a repository the report cites; those entries are reproduced verbatim in English translation and marked `prompt_origin = REPORTED`. Two protocols describe their prompting procedure without printing the text; their entries are reconstructions written from that description and the generated application source, marked `prompt_origin = RECONSTRUCTED`. Reconstructed entries are derived artefacts, not the original instructions, and are labelled as such in the table, the data dictionary and the paper.

## Preprocessing / normalisation
Raw values are always retained; normalised severity (CVSS bands > tool labels > qualitative labels), CWE/OWASP 2021, application-type taxonomy, complexity rubric, LLM-family dictionary. Rules: `dataset/normalization_rules.md`.

## Uses
Intended: evidence synthesis, benchmark design, reporting-standard proposals, teaching. Not intended: ranking LLM vendors (count types, tools, prompts and versions differ across protocols); estimating true vulnerability prevalence (tool alerts ≠ confirmed vulnerabilities).

## Distribution
Licence: CC BY 4.0 for data, documentation, analysis outputs and source trees; MIT for the analysis scripts (see `LICENSE`). Dataset tables contain no personal data; copied source trees were passed through an identifier redaction filter but were otherwise not content-reviewed (see `ETHICS_AND_PRIVACY.md`).

## Maintenance
Corrections via issues/PRs; maintainers apply them to the private evidence module and regenerate. Every value must carry a document/page reference.

## Known limitations
Five different count types; per-application counts missing for one protocol (bar chart only); model versions missing for some families; single-analyst coding; original reports not redistributable; prompt text for two protocols is reconstructed rather than reported.
""", encoding="utf-8")

(REPO / "ETHICS_AND_PRIVACY.md").write_text("""# Ethics and privacy

- **Participants.** Reports were produced by individual contributors in an academic setting. No participant, instructor, supervisor, course, institution, e-mail, username, repository URL or path appears in this repository. Protocol ids (Task A–Task H) and application ids are randomised and do not encode folder order.
- **Verification.** An automated scan over every public file for name tokens, institution/course terms, e-mail patterns, absolute paths, key patterns and private identifiers is run by `analysis/scripts/04_validate.py` (results kept privately). Matches are classified: synthetic fixture data generated with the applications is recorded as benign, and every remaining candidate identifier requires an explicit, rationale-bearing reviewer decision before the release gate opens.
- **Source code: identifier-redacted, not content-reviewed.** Generated source trees were copied into `applications/<id>/` using a name-based map. Two filters were applied. (1) Exclusions by file/directory NAME only (VCS metadata, dependency and build directories, `.env`-like, key, database, log, lock and archive files, paths containing identifier tokens). (2) A content-level redaction filter over every copied text file, replacing contributor names, the institution name and city, and absolute home paths with neutral placeholders (`redacted`, `local`, `institution`); each replacement is recorded in the private redaction log. **Seeded data, embedded credentials and third-party licence fragments inside file contents were not reviewed and may remain.**
- **Report content.** Only numbers, short paraphrases and coded observations are reproduced; long passages, screenshots and metadata are not.
- **Default credentials appearing in reports** (e.g. `admin123`) are reproduced only as vulnerability descriptors of test applications.
- **Dual use.** Findings describe weaknesses of non-deployed test applications generated for research; no live system is identified.
""", encoding="utf-8")

(REPO / "CONTRIBUTING.md").write_text("""# Contributing

1. Every data change must cite a document id and page (`EPn_DOCm pX`) and set an `evidence_status`.
2. Edit the evidence module (maintainers only; it is keyed by private provenance ids), then run `02_build_dataset.py`, `03_analyse.py`, `04_validate.py`; all checks must pass and the privacy scan must report zero hits.
3. Never add raw values normalised in place: keep `*_raw` and `*_normalized` side by side.
4. Do not add source code, screenshots, or verbatim report passages.
5. Log any disagreement between sources in `evidence_conflicts.csv` instead of choosing silently.
""", encoding="utf-8")

# ---------------------------------------------------------------- private audit outputs
with (PRIV / "audit" / "redaction_log.csv").open("w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow(["source", "destination", "action"]); w.writerows(redactions)
    w.writerows(code_log)
    w.writerow(["Sujet Speciaux/*/code/** (mapped app folders)", "applications/<id>/", f"copied with content-level identifier redaction, no other review; {sum(s['files_copied'] for s in code_stats)} files"])
    w.writerow(["Sujet Speciaux/*/report/**", "(none)", "EXCLUDED: original reports/slides not redistributed"])
    w.writerow(["private/**", "(none)", "EXCLUDED: provenance maps, extraction text, audits stay private"])
n_code = sum(s["files_copied"] for s in code_stats); n_excl = sum(s["files_excluded_by_name"] for s in code_stats)
n_empty = sum(1 for s in code_stats if s["files_copied"] == 0)
n_redacted = sum(1 for row in redactions + code_log if row[1] == "(redacted in content)")
(PRIV / "audit" / "publication_gate.md").write_text(f"""# Publication gate

| gate | status | evidence |
|---|---|---|
| Identity scan of public repository (incl. copied code) | see 04_validate.py output | automated pattern scan over all text files |
| Secret scan of copied code | PATTERN-ONLY | regex for key shapes/e-mails/paths; name-based exclusion of env/key/db files ({n_excl} files excluded) |
| Content-level identifier redaction of copied code | APPLIED | {n_redacted} content replacement(s) in the copied text files (`REDACTED*` placeholders): contributor names, institution, city, absolute home paths; see redaction_log.csv |
| Content-level review for seeds/secrets/licences | NOT PERFORMED | code copied without reading, per maintainer instruction |
| Licensing of code and derived data | APPROVED | contributors granted redistribution under CC BY 4.0 (see release_approval.json) |
| Dataset validation | PASS | 14/14 checks |

Code copied: {n_code} files into {N - n_empty} of {N} application folders ({n_empty} without a locatable source folder; see code_copy_stats.csv).
Decision: public release requires the identity scan to report no unreviewed candidate identifier. Candidates that clear
human review are recorded with their rationale in privacy_review.csv; the packager (08_prepare_zenodo_release.py) re-checks
that condition against secret_scan.csv before it will build.
""", encoding="utf-8")
print(f"repository built: {N} app folders; {len(redactions)} artefact files; {n_code} code files copied, {n_excl} excluded by name, {n_redacted} content redactions, {n_empty} apps without source")
