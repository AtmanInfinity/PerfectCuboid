# Folder layout and file names

## The root folder

The root holds only files that tools require to be there, and the top-level folders.

| Allowed in the root | Why it must be there |
| --- | --- |
| `README.md` | Shown on the repository's front page |
| `AGENTS.md` | Read first by coding agents ([AGENTS.md](https://agents.md/) convention) |
| `LICENSE` | Detected by GitHub as the code license |
| `CITATION.cff` | Detected by GitHub for "Cite this repository" |
| `codemeta.json` | CodeMeta 2.0 software metadata crosswalk (generated from `CITATION.cff`) |
| `REUSE.toml` | REUSE 3.3 SPDX license and copyright mapping (`reuse lint`) |
| `CHANGELOG.md` | Keep a Changelog release history |
| `.zenodo.json` | Read by Zenodo when a release is archived |
| `.gitignore`, `.editorconfig` | Read by Git and by editors |

`tools/check_layout.py` fails if anything else appears in the root.

## Top-level folders

| Folder | Holds | Does not hold |
| --- | --- | --- |
| `.github/` | contribution guide, `SECURITY.md`, `CODE_OF_CONDUCT.md`, issue/PR templates, workflows | project documentation |
| `LICENSES/` | SPDX full license texts required by REUSE 3.3 (`Apache-2.0.txt`, `CC-BY-4.0.txt`, `CC-BY-SA-4.0.txt`, `CC0-1.0.txt`, `GPL-2.0-or-later.txt`) | project files |
| `data/` | data files and `datapackage.json` | scripts, results summaries |
| `docs/` | project description; `conventions/`; `math/` (short mathematical notes behind results) | website pages |
| `lean/` | the Lean 4 project | other code |
| `reports/` | `cycles/` (one report per cycle); `reviews/` (reviews of this project by others, kept unchanged, each with a `response.md`); `literature/` (literature reviews and novelty searches, with every source cited) | drafts |
| `results/` | `ledger.json` | data files |
| `schemas/` | JSON schemas and SHACL shapes (`prov-shapes.ttl`) | data |
| `site/` | website pages, posts, and generated interoperability surfaces (`.well-known/ard.json`, `integration-surface.json`, `okf/`, `provenance/prov.jsonld`, `ro-crate-metadata.json`, `sbom.cdx.json`) | project documentation |
| `src/` | research code that produces data | repository tooling |
| `tools/` | checks and generators for the repository itself | research code |

A new top-level folder needs a reason that no existing folder covers, and is added to this
table and to `tools/check_layout.py` in the same change.

## Subfolders

- Group files by topic once a folder holds more than about ten files or two kinds of file
  (for example `data/census/`, `data/lvalues/`).
- One topic per subfolder; no empty folders.

## File names

- Lowercase only, words separated by `_` for data and code (`fiber_census_m2_100.json`,
  `e3_census.py`) and by `-` for documents (`cycle-06.md`). JSON Schemas in `schemas/` and files of
  the website in `site/` are named as web files are, with `-` (`review-response.schema.json`,
  `ro-crate-metadata.json`, which RO-Crate requires).
- No spaces or special characters.
- Ranges in names: `m2_100` means 2 ≤ m ≤ 100.
- Dates as `YYYY-MM-DD` at the start of a name (`2026-12-16-chatgpt-novelty-audit`).
- Exceptions: names that a tool requires (`README.md`, `LICENSE`, `LICENSES/<SPDX-ID>.txt`,
  `CITATION.cff`, `REUSE.toml`, `CHANGELOG.md`, `.github/` community health files and
  `ISSUE_TEMPLATE/`, Python's `__init__.py`), Lean
  module names, which follow Lean's `UpperCamelCase` convention, and files inside a review in
  `reports/reviews/<review>/` and vendored third-party code in `src/vendor/<name>/`, which keep the
  names their authors gave them.

## Side developments

Tools and findings that are useful beyond this project stay in this repository, filed by kind,
and are listed in one index, [`docs/side-developments.md`](../side-developments.md).

| Kind | Where | With |
| --- | --- | --- |
| A reusable tool | `src/<tool>/` (a package: `__init__.py`, any C or other sources, `README.md`) | tests in `tests/test_<tool>.py`; the mathematics in `docs/math/<topic>.md` |
| A finding about other software (a bug, an undocumented behaviour) | `docs/notes/software/<software>-<topic>.md` | versions, a minimal example anyone can run, expected and observed output, our workaround, and its status (not reported, or reported with a link) |
| A method note that is not tied to one result | `docs/math/<topic>.md` | sources cited |

Each entry in the index says what it is, where it lives, its status, and where it could be shared
and why. No separate repositories, and nothing in the root.

## What never enters the repository

Drafts, plans, private notes, credentials, personal names of the project's own people, generated
files that can be rebuilt (`.lake/`, `_site/`, caches, scratch/unattached `*.log.jsonl`; run logs
paired with committed census CSVs are tracked provenance records per [`code.md`](code.md)), stray `.bib` files outside
`reports/literature/references.bib`, and code or data copied from unlicensed external repositories
(see [`reports.md`](reports.md) for cycle/literature report naming, front-matter schemas, and
third-party licensing rules).
