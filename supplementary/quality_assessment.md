# Quality assessment of the evidence

Grades are assigned per evaluation protocol (all applications of a protocol inherit the grade) on five criteria: report clarity, metric completeness, tool-configuration completeness, result traceability (per-application tables), internal consistency.

| protocol | grade | main reasons |
|---|---|---|
| EP1 | B | Complete per-app table (LOC, endpoints, severity, mean CVSS); tool configuration and dedup method not reported; no per-tool breakdown |
| EP2 | B | Per-app tables for four tools and LOC; author CVSS table with unclear base set; a few internal count mismatches |
| EP3 | A | Named rulesets and Docker-pinned tools; per-app SAST/DAST/severity table; harmonised severity; explicit hypotheses tests; no LOC |
| EP4 | C | Two conflicting per-app tables; '100 %' claims contradicted by the model table; Python-only tools on Node apps; ZAP on half the corpus |
| EP5 | C | Only per-app totals (no severity per app, no CWE); slides/report taxonomy mismatch; 3 planned apps missing; not zero-touch |
| EP6 | B | Deduplicated totals, per-model table, statistical tests, exploitation case; per-app counts only in a figure; CVSS estimated |
| EP7 | B | Rich per-app ZAP alert tables with CWE/OWASP and documented deployment fixes; SAST only per model; naming conflicts; ZAP/manual contradiction documented by the author |
| EP8 | A | Per-app SonarQube/CVE/ZAP/probe table; Pass/Weak/Fail reclassification with API verification; explicit threats to validity; not zero-touch (10 prompts) |

Intra-coder consistency: qualitative coding was performed by a single analyst; a second pass re-read the coded observations against the extracted text after the codebook was frozen (see `private/audit/evidence_audit.csv` for the 20 % claim re-check; 0 of 186 numeric values failed).
