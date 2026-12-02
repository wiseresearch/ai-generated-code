# Inclusion and exclusion criteria

## Included
- All eight tasks (reports) discovered in the corpus.
- All applications enumerated by a report, including those that did not start (Task F: 5/21) or could not be extracted (Task G: 2/24), so that denominators match the reports.
- Study-level totals, per-application counts, per-category counts, manual audit results and author interpretations, each labelled with its evidence status.

## Excluded / not used as evidence
- Source-code content (out of scope by design; only file metadata was inventoried).
- Values visible only in un-labelled bar charts (recorded as `NR`).
- Slide-only figures without numbers.
- The image-only slide deck of one task (no text layer; report used instead).
- Personal, institutional and course identifiers, repository URLs, author metadata.

## Analysis eligibility (subsets)
| analysis | eligibility rule | n apps |
|---|---|---|
| per-app count summaries | numeric `total_findings_value` | 141 |
| alert density per KLOC | LOC reported **and** static or normalised alert count (Task A, Task B, Task D) | 55 |
| severity per app | ≥1 numeric severity level | 131 |
| manual/confirmed evidence | manual audit on the app | 30 |
| model comparison | within one task, ≥2 apps per model | see `analysis/model_comparisons.csv` |
Cross-task pooling of counts is never performed (different tools, count types, prompts, stacks).
