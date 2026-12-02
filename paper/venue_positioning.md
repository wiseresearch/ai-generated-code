# Venue positioning

## Contribution type
Empirical dataset + evidence synthesis (mixed-method), not a benchmark or a controlled experiment. Strengths: 166 whole applications from 13 LLM families, page-level traceability, explicit count types and conflict register, negative cases, reproducible pipeline, strict anonymisation. Weaknesses: report-only evidence, one academic setting, single analyst, heterogeneous tooling that prevents pooled estimates.

## Candidate venue categories (ordered by fit)
| category | example venues | fit | why |
|---|---|---|---|
| Mining / data-showcase tracks | MSR Data and Tool Showcase; ESEM/EMSE dataset papers; PROMISE | high | dataset-first framing, schema, provenance and reuse guidance are the core contribution |
| Empirical software engineering | ESEM, EMSE journal, ICSE/FSE (SEIP or short/registered-report tracks) | medium–high | mixed-method synthesis with explicit threats; would need a comparison baseline for a main-track paper |
| Software security / secure development | SecDev, ACSAC (workshops), EuroS&P workshops, LLM security workshops (e.g. co-located with CCS/USENIX) | medium | recurrent-weakness catalogue is relevant; lack of independent exploitation by the authors limits security-venue expectations |
| AI for software engineering | AIware, FORGE, LLM4Code, workshops at ICSE/ASE | medium | relevance high; novelty modest versus benchmark papers unless the harmonisation schema is emphasised |

## Gap analysis for a highly selective main track (ICSE/FSE/CCS/USENIX)
1. **Evidence independence.** Authors did not re-run tools or exploits; a selective venue will ask for at least a subsample re-analysed on the actual source trees (requires access, licensing and privacy clearance).
2. **Scale and balance.** 166 apps but ≤4 per model×task cell and n=1 per model×scenario; a benchmark-grade study needs repeated generations per cell.
3. **Baselines.** No human-written or template-generated control applications evaluated with the same pipeline.
4. **Inter-rater reliability.** Second coder and agreement statistics for the qualitative codes and the severity/CWE normalisation.
5. **Literature grounding.** Related-work section carries `[CITATION REQUIRED]` markers for 2025–2026 whole-application benchmarks; a systematic search is needed.
6. **Digitisation of missing values.** One task's per-application counts exist only in a bar chart; another's per-application SAST counts were not reported.
7. **Publication rights.** Redistribution consent for the underlying reports and a licence for derived data must be recorded before release.

## Recommended path
Submit first as a dataset/showcase paper (4–6 pages + repository), then extend with a re-analysis subsample and a second coder for an empirical-track journal version.
