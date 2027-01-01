---
kind: novelty-review
title: Novelty review of R-054 (117 Cycle 31 closures)
date: "2027-01-01"
baseline_commit: "2b68f8c"
agents:
  - Claude (Anthropic), model Claude Opus 5.5 (claude-opus-5-5), reasoning setting not shown in its interface; Cycle 31 reconciliation session of 2026-12-31 to 2027-01-01
status: COMPUTATIONAL
ledger_ids:
  - R-054
search_log_updated: true
third_party_license_check: not-applicable
---

# Novelty review of R-054

Date: 2027-01-01 (Cycle 31). Continues [the review of R-052](2026-12-30-novelty-review-r052.md) and
searches only for work that appeared after it.

| Result | Verdict | Closest prior work |
| --- | --- | --- |
| R-054: 117 fibers with 101 ≤ m ≤ 300 excluded by proved `t2_qc` (42), proved cross QC (42), proved covering-curve QC (13) and certified L-values (22), two of them by two methods | `extension` | Methods [bianchi2020], [bruinstoll2010] and the project's R-048 to R-052; no per-fiber exclusions with m > 100 other than this project's were found. |

## Searches (2027-01-01)

- OpenAlex, works of 2026 newest first, the five wordings of the R-052 review ("perfect cuboid";
  "Euler brick" with elliptic, Chabauty, fiber or fibre; "perfect Euler brick"; "rational cuboid" with
  elliptic, descent or Chabauty; perfect box or perfect cuboid with census, fiber, fibre or master
  tuple): 87 works, the newest 15 read by title and the one new to the project's record by its
  abstract.
- arXiv, bioRxiv and alphaXiv through alphaXiv's search, "perfect cuboid" and "Euler brick", first
  published on or after 2026-12-29: one work.

## What is new since the R-052 review

- [kong2026] (Zenodo, 2026-12-30; preprint, not peer reviewed; read through its abstract only). It
  studies one face shape U:V at a time and gives a determinant test that, when it applies, shows the
  face curve has rank 0, so no Euler brick has that face. It works with face ratios, not with this
  project's fibers (m, n), and it excludes none of the fibers of R-054. Its central step awaits
  specialist review, by its own account.
- A note on alphaXiv of 2026-12-30 (ID 2612.euler-brick-pythagorean-face-completions, seen only as a
  search result, not read) on primitive Euler-brick completions of Pythagorean faces below
  hypotenuse 150; by its summary it treats Euler bricks, not perfect cuboid fibers.

The other recent hits were already noted in earlier reviews, are general essays or Zenodo notes
without fiber results, or are this project's own record.

## Verdict

The 117 exclusions were not found in the literature searched: `extension`, with no priority claimed.
The methods are those of R-048 to R-052; what is new is which fibers they reach. Where a generator
was first found by 4-descent through the Magma calculator [bosma1997], by the project's clean-room
C4 descent or by ratpoints, it is checked on its curve, shown to have infinite order and saturated in
PARI before use, so no step of an exclusion depends on Magma or on GRH.
