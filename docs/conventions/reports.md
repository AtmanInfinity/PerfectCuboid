# Cycle and literature reports

This convention governs reports filed under `reports/cycles/` and `reports/literature/`, and
ensures any agent starting a new cycle or reconciling off-repository work can detect numbering,
baseline-commit, citation, or licensing mismatches automatically via `python3 tools/check_reports.py`.
For broader multi-agent stewardship rules and discovery surfaces, see
[`agent-citizenship.md`](agent-citizenship.md).

## Choosing the right folder

| Kind of work | Target folder and filename | Schema |
| --- | --- | --- |
| A repository research cycle (new computation, proof, or structured method screen on current `main`) | `reports/cycles/cycle-NN.md` (zero-padded sequential integer, e.g. `cycle-12.md`) | [`schemas/cycle-report.schema.json`](../../schemas/cycle-report.schema.json) |
| A literature review, novelty review, research census, external-package audit, or reconciliation of off-repository exploratory runs | `reports/literature/YYYY-MM-DD-<topic>.md` | [`schemas/literature-report.schema.json`](../../schemas/literature-report.schema.json) |
| A formal external review of this repository's ledger claims against `review-request.schema.json` | `reports/reviews/YYYY-MM-DDTHHMM-<reviewer>-<topic>/` (kept unchanged + `response.md`) | [`schemas/review-response.schema.json`](../../schemas/review-response.schema.json) |
| A reusable mathematical derivation or method note | `docs/math/<topic>.md` | None (must cite `[key]` in `references.bib`) |
| A website post announcing a verified result | `site/_posts/YYYY-MM-DD-<short-title>.md` | [`schemas/post.schema.json`](../../schemas/post.schema.json) |

Never file date-prefixed names (`YYYY-MM-DD-*.md`) inside `reports/cycles/`, and never file
`cycle-NN.md` reports for off-repository exploratory runs that did not advance the current
repository state.

## Cycle numbering and baseline reconciliation

1. **Check `HEAD` and existing cycles first.** Before starting a cycle, record the current `main`
   commit SHA (`git rev-parse --short HEAD`) and inspect the highest existing file in
   `reports/cycles/` (for example `cycle-11.md` -> next cycle is `cycle-12.md`).
2. **Never renumber or overwrite existing repository cycles.** Historical cycle numbers are permanent
   identifiers (`cycle-01.md`..`cycle-11.md`; gaps from early unfiled cycles are preserved).
3. **Off-repository / multi-agent exploratory runs are a separate namespace.** If an agent performs
   exploratory passes outside the repository or against an older commit, those local run numbers
   must **never** be copied into `reports/cycles/cycle-NN.md`. Instead:
   - Reconcile them against current `main` (`git rev-parse HEAD`) and `results/ledger.json`.
   - If they establish **no** new ledger result or repository artifact, summarize the audit and
     reconciliation in a single standalone report in `reports/literature/YYYY-MM-DD-<topic>.md`.
   - Only if a specific verified method, computation, or proof actually extends current `main`
     should it be promoted cleanly as the **next** repository cycle (`cycle-NN.md`) with clean-room
     code, tests, and ledger/data entries.
4. **Machine-checkable front matter.** Every cycle report from `cycle-12.md` onward, and every
   literature report dated `2026-12-19` or later, must begin with a YAML front-matter block
   (`--- ... ---`) that validates against its JSON Schema in `schemas/`. In particular,
   `baseline_commit` must be a valid commit in repository history so any next agent can immediately
   verify whether a report was written against current or stale state.

## Single bibliography and search log

- **One bibliography:** Every source is entered once in `reports/literature/references.bib`. Do not
  add per-cycle `.bib` files (such as `references-addition.bib`) anywhere in the repository.
- **No dangling citations:** Every `[key]` citation in `reports/cycles/*.md`,
  `reports/literature/*.md`, and `docs/math/*.md` must exist in `reports/literature/references.bib`,
  and `references.bib` must have no duplicate keys.
- **Search log:** Every `reports/literature/YYYY-MM-DD-*.md` report must be indexed by filename in
  `reports/literature/search-log.md`.

## Third-party licensing and clean-room rule

Before referencing or reusing anything from an external repository or archive, check its license:

- **Open-source license verified:** Third-party code may only be vendored under `src/vendor/<name>/`
  if its license is compatible with this repository's Apache 2.0 / CC BY 4.0 licenses and its
  license text is preserved.
- **No license declared (`license: null` / all rights reserved):** Never copy, vendor, or
  redistribute code, scripts, data tables, or verbatim proof text from an unlicensed external
  repository (for example `mrricky22/968-fibers`). Record `third_party_license_check: unlicensed-cite-only-no-import`
  in the report's front matter, cite the source by URL, commit SHA, and archive SHA-256, and
  implement any mathematical methods independently (clean-room) in this repository.

## Automated enforcement

`python3 tools/check_reports.py` (invoked by `tools/check_all.py` and `.github/workflows/checks.yml`)
enforces:

- strict filename conventions for `reports/cycles/` and `reports/literature/`;
- YAML front-matter schema validation for cycle reports (`cycle >= 12`), literature reports
  (`date >= 2026-12-19`), and all website posts (`site/_posts/*.md`);
- git-commit validity of `baseline_commit` when present;
- single bibliography, unique BibTeX keys, and zero unresolved `[key]` citations, in every
  Markdown file outside `reports/reviews/` (README, site pages and posts, docs, release notes);
- bibliography entries: an article has author, title, journal and year, a DOI has the form
  `10.x/y`, and no DOI is entered twice;
- every image has alt text and every `<figure>` a `<figcaption>`;
- every `reports/reviews/*/review-response.json` validates against its schema (a response filed
  before a field it lacks was required is listed, with the reason, in `REVIEW_RESPONSE_EXEMPT`);
- `search-log.md` coverage of all `reports/literature/YYYY-MM-DD-*.md` reports;
- offline local Markdown link checks and `lychee` math-link trap detection (avoid writing torsion
  brackets immediately followed by parenthesized math, such as `E[2]` followed by `(\mathbb{Q})`;
  write `E(\mathbb{Q})[2]` instead).
