# Folder layout and file names

## The root folder

The root holds only files that tools require to be there, and the top-level folders.

| Allowed in the root | Why it must be there |
| --- | --- |
| `README.md` | Shown on the repository's front page |
| `LICENSE` | Detected by GitHub as the code license |
| `CITATION.cff` | Detected by GitHub for "Cite this repository" |
| `.zenodo.json` | Read by Zenodo when a release is archived |
| `.gitignore`, `.editorconfig` | Read by Git and by editors |

`tools/check_layout.py` fails if anything else appears in the root.

## Top-level folders

| Folder | Holds | Does not hold |
| --- | --- | --- |
| `.github/` | contribution guide, workflows | project documentation |
| `data/` | data files and `datapackage.json` | scripts, results summaries |
| `docs/` | project description; `conventions/`; `math/` (short mathematical notes behind results) | website pages |
| `lean/` | the Lean 4 project | other code |
| `reports/` | `cycles/` (one report per cycle); `reviews/` (reviews of this project by others, kept unchanged, each with a `response.md`); `literature/` (literature reviews and novelty searches, with every source cited) | drafts |
| `results/` | `ledger.json` | data files |
| `schemas/` | JSON schemas | data |
| `site/` | website pages and posts | project documentation |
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
  `e3_census.py`) and by `-` for documents (`cycle-06.md`).
- No spaces or special characters.
- Ranges in names: `m2_100` means 2 ≤ m ≤ 100.
- Dates as `YYYY-MM-DD` at the start of a name (`2026-12-16-chatgpt-novelty-audit`).
- Exceptions: names that a tool requires (`README.md`, `LICENSE`, `CITATION.cff`, Python's `__init__.py`), Lean
  module names, which follow Lean's `UpperCamelCase` convention, and files inside a review in
  `reports/reviews/<review>/` and vendored third-party code in `src/vendor/<name>/`, which keep the
  names their authors gave them.

## What never enters the repository

Drafts, plans, private notes, credentials, personal names of the project's own people, and
generated files that can be rebuilt (`.lake/`, `_site/`, caches).
