# Zenodo release

This document describes what is uploaded to Zenodo, in what shape, and the procedure
used to build and verify the archive. It is intentionally short: everything below is
generated deterministically from this repository by
`research_artifacts/pipeline/scripts/08_prepare_zenodo_release.py`.

## What is uploaded

Zenodo accepts one uploaded ZIP archive plus one SHA-256 sidecar file:

- `ai-generated-app-security-dataset-v<version>.zip` — the whole repository, with the
  top-level directory `ai-generated-app-security-dataset/` inside the archive.
- `ai-generated-app-security-dataset-v<version>.zip.sha256` — SHA-256 of the archive
  above (single line, `<hash>  <filename>`).

Both files stay under Zenodo's per-record limits (100 files, 50 GiB total).

Inside the archive, an additional `ai-generated-app-security-dataset/MANIFEST.sha256`
lists the SHA-256 of every file the archive contains, one per line
(`<hash>  <relative/path>`). Consumers can verify individual files without unzipping
the entire archive.

## Repository layout (contents of the archive)

```
ai-generated-app-security-dataset/
  README.md
  LICENSE
  CITATION.cff
  CONTRIBUTING.md
  DATASET_CARD.md
  ETHICS_AND_PRIVACY.md
  ZENODO_RELEASE.md                 (this file)
  MANIFEST.sha256                   (added at pack time)
  applications/                     166 folders <Family>_<ModelTag>_App_NN/
                                    each with the generated source tree, identifier-redacted
                                    (see "Identifier redaction" below), plus _DATASET_README.md
    _source_inventory.csv           per-app file-copy counts (see below)
```

The derived tables, analysis outputs, paper sources, and supplementary
documents live in the working repository under `dataset/`, `analysis/`,
`paper/`, and `supplementary/` but are **excluded from this Zenodo archive**;
they are distributed separately (typically via the accompanying paper's
GitHub companion repository) so this record can focus on the immutable
application source corpus. LaTeX build artefacts
(`manuscript.aux`, `manuscript.bbl`, `manuscript.blg`, `manuscript.log`,
`manuscript.out`, `manuscript.synctex.gz`, `manuscript.pdf`, `paper_build_log.txt`)
would be excluded regardless. Any `.git`, `__pycache__`, or `.pytest_cache`
directories are also excluded.

## `applications/_source_inventory.csv`

One row per application folder under `applications/`. Columns:

| column                     | meaning                                                                  |
|----------------------------|--------------------------------------------------------------------------|
| `app_id`                   | Public application identifier (matches `dataset/applications.csv`).      |
| `source_kind`              | `directory` or `author backup archive` — where the source was taken from.|
| `files_copied`             | Files kept in `applications/<app_id>/` after name-based exclusions.      |
| `files_excluded_by_name`   | Files skipped by NAME only (VCS, deps, envs, secrets, DBs, logs, locks). |

No file content was read to build this inventory; see `ETHICS_AND_PRIVACY.md`.

## Identifier redaction

Name-based exclusions cannot see the contributor's name, institution, city or absolute home path
when they appear *inside* a copied file (a README badge, a seed script, a settings path). Generated
artefacts do contain such strings, so every copied text file additionally passes through a
content-level redaction filter (`05_build_repository.py` + the private rule set
`private/audit/content_redactions.json`, which is never distributed because the rules themselves are
the identifiers). Matches are replaced by neutral `redacted` / `local` / `institution` placeholders,
cased to match the surrounding text so that code identifiers stay valid
(`Weather<Place>` → `WeatherLocal`). Every replacement is recorded in
`private/audit/redaction_log.csv`.

Redaction covers identifiers only. Seed data, embedded credentials and third-party licence
fragments are **not** reviewed and may remain; see `ETHICS_AND_PRIVACY.md`.

This file is itself a template: the builder copies it from `pipeline/templates/ZENODO_RELEASE.md`,
so edits here must be made to the template, not to the generated copy.

## Build procedure

From `research_artifacts/`:

```bash
python3 pipeline/scripts/08_prepare_zenodo_release.py           # dry run (checks only)
python3 pipeline/scripts/08_prepare_zenodo_release.py --build   # build the archive
```

The default output directory is `research_artifacts/releases/`; override with
`--output-dir <path>`. The build fails if any gate below is not satisfied.

## Release gates

The packager refuses to build unless all of the following are true:

1. Required repository files present:
   `README.md`, `LICENSE`, `CITATION.cff`, `DATASET_CARD.md`,
   `ETHICS_AND_PRIVACY.md`, `ZENODO_RELEASE.md`,
   `dataset/applications.csv`, `dataset/prompts.csv`, `dataset/application_prompts.csv`,
   `applications/_source_inventory.csv`,
   `paper/manuscript.tex`, `paper/paper.pdf`.
2. `applications/` contains exactly 166 application folders, and their names match the
   `app_id` set in `dataset/applications.csv`.
3. No symbolic links or junctions anywhere in the repository.
4. Every application in `dataset/applications.csv` is linked to at least one prompt in
   `dataset/application_prompts.csv`, every link resolves to a row in `dataset/prompts.csv`,
   and every prompt with `prompt_origin = RECONSTRUCTED` carries a completeness label
   marking it as reconstructed. This keeps derived prompt text from being mistaken for
   reported prompt text.
5. `CITATION.cff` has a real author list (no author entry whose name is `Anonymous`, `TBD`,
   `Author`, or otherwise marked as withheld), a resolved license (not `LicenseRef-Unresolved`),
   and a reserved Zenodo DOI (`doi: "10.…/…"`).
6. `LICENSE` no longer marks redistribution rights as `UNRESOLVED` or `NOT YET EFFECTIVE`.
7. `paper/manuscript.tex` contains the reserved Zenodo DOI URL
   (`https://doi.org/10.…/…`) and `paper/paper.pdf` is newer than `paper/manuscript.tex`.
8. The private secret scan `research_artifacts/private/audit/secret_scan.csv` exists
   and is empty (no findings).
9. `research_artifacts/private/audit/release_approval.json` records
   `redistribution_rights.status = "approved"`, `source_content_review.status` in
   `{"approved", "waived"}`, `approved_for_public_release = true`, and non-empty
   `approved_by` and `approval_date`.
10. Uncompressed and compressed sizes stay under Zenodo's 50 GiB per-record limit.

## Zenodo upload steps

1. Reserve a DOI on Zenodo (draft a new record; do **not** publish yet).
2. Write the reserved DOI into `CITATION.cff` (`doi:` field) and into
   `paper/manuscript.tex` (as `https://doi.org/…`); rebuild `paper/paper.pdf`.
3. Update `LICENSE` and `CITATION.cff` with the confirmed license and author list.
4. Record the approval in `research_artifacts/private/audit/release_approval.json`.
5. Re-run `python3 pipeline/scripts/08_prepare_zenodo_release.py` and confirm
   `Release status: READY`.
6. Re-run with `--build` and upload the two files from
   `research_artifacts/releases/` to the reserved Zenodo record.
7. Publish the Zenodo record. Verify the DOI now resolves.

## Verifying the archive

```bash
# Verify the archive matches its sidecar
sha256sum -c ai-generated-app-security-dataset-v<version>.zip.sha256

# Verify individual files inside the archive (after unzip)
cd ai-generated-app-security-dataset
sha256sum -c MANIFEST.sha256
```

On Windows PowerShell:

```powershell
Get-FileHash ai-generated-app-security-dataset-v<version>.zip -Algorithm SHA256
```
