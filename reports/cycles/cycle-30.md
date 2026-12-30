---
cycle: 30
title: "Census 2-300 (interim): 2-100 complete, 278 open in 101-300, none conditional (R-047 to R-051)"
date: 2026-12-30
baseline_commit: "58ea256"
agents:
  - Claude (Anthropic), model Claude Opus 5.5 (claude-opus-5-5), effort "default" as the owner reported it for the Claude Duet sessions; cycle-30 main run (census, gating, Magma queue) and workers A to G (generator searches, covering QC, H-QC, the E_VW isogeny run, tooling and audits)
  - Claude (Anthropic), model Claude Opus 5.5 (claude-opus-5-5), reasoning setting not shown in its interface; reconciliation session of 2026-12-30 (ledger records R-049 to R-051, filing of returned reviews, data-package and open-list corrections, this report)
status: COMPUTATIONAL
ledger_ids:
  - R-047
  - R-048
  - R-049
  - R-050
  - R-051
open_fibers_m101_150: 13
search_log_updated: true
prior_cycles_checked: 25
---

# Cycle 30: census 2–300 (interim)

- **Date:** 2026-12-28 to 2026-12-30 (provisional; interim until the owner promotes it)
- **Baseline commit:** `58ea256` (public `main`; release `v0.8.0` at `fa72d74`)
- **Where it ran:** eight Claude Duet sessions in Anthropic's cloud (4 cores each), then this
  reconciliation; the large L-value run of 2026-12-25 for `R-051` ran in the project chat's cloud
  machine.
- **Goal set by the owner (2026-12-28):** settle every fiber with 2 ≤ m ≤ 300, with no conditional
  fiber and all pre-push checks passing. Not reached: 278 fibers are open.

## 1. Headline

Perfect cuboid problem: **OPEN**.

| Band | Fibers | Settled (unconditional) | Open | Conditional |
| --- | ---: | ---: | ---: | ---: |
| 2–100 | 2,040 | 2,040 | 0 | 0 |
| 101–200 | 6,116 | 6,049 | 67 | 0 |
| 201–300 | 10,125 | 9,914 | 211 | 0 |

Compared with `v0.8.0`, 385 fibers that were open or conditional there are now settled: `(65, 12)`
(`R-047`), `(246, 161)` (`R-048`), 268 by covering QC (`R-049`), 113 through `E_VW` (`R-050`), and
`(248, 153)` and `(199, 44)` (`R-051`). The results:

- `R-047` (reproduction): every fiber with m ≤ 100 re-proved with the project's own code; the last
  two, `(32, 15)` by QC on the genus-2 quotient H and `(65, 12)` by Fisher's Θ₄ pairing (replacing a
  Magma-conditional re-proof).
- `R-048` (extension): the 310 fibers with m > 100 that cycles 26–29 had counted through unproved
  root counts, rerun with proved root counts (none reopened), and `(246, 161)` by H-QC.
- `R-049` (extension): 269 fibers by the cycle-30 covering-QC batches (268 settled by no other test).
- `R-050` (extension): 113 fibers by rank 0 of `E_VW` through its isogeny class (109) or a certified
  `L(E_VW, 1) ≠ 0` (4). `src/isogeny_rank.py` had never tried `E_VW` before this cycle.
- `R-051` (extension): `(248, 153)` by certified `L(E_UV, 1) ≠ 0` and `(199, 44)` by H-QC.

## 2. Corrections made in the cycle

- Cycles 26–29 left no reports and no ledger records, and 312 counted fibers rested on root counts
  that were not proved (`reports/literature/2026-12-28-cycle-26-29-governance.md`). All 312 were
  rerun with proved root counts; none reopened.
- The 2-isogeny Selmer classes at p = 2 used an inexact local test (counterexample `(217, 76)`
  `E_UV`); fixed in `583010e`. An audit showed that no counted exclusion depended on it.
- The Fisher helpers' local-square test and real-place Hilbert symbol were wrong at some inputs;
  fixed with regression tests (`22d5f73`, `345ef30`).
- `(131, 96)`'s census row did not reproduce; it was reopened and settled again by covering QC.
- In this reconciliation: the current open lists (`data/census/open_fibers_*.csv`,
  `not_reproved_m2_100.csv`) had not been updated since `R-034`, `R-042` and `R-045`; they are
  rebuilt, the old ones kept as `data/census/jobs/undecided_after_*.csv`, and a list for 251–300
  added. 62 tracked data files had no entry in `data/datapackage.json`; all are added. `R-047`'s
  wording on Magma was corrected after review. A README footnote's 101–200 covering-QC count (51)
  was corrected to 52.

## 3. Reviews filed

Five returned reviews were filed under `reports/reviews/` with responses: of `045a7a2` (R-037 to
R-046), of `77d93a0` (R-044 to R-046), of the corrections at `a6723e3` (R-046), the Claude cross-review
of the other model's package at `58ea256` (R-005, R-035, R-037, R-044 to R-046), and of the cycle-30
handoff at `231d5d3` (R-047 disputed on wording, R-048 confirmed). Their verdicts are in the
ledger's `checked_by`.

## 4. Open items

- 278 open fibers (13 in 101–150, 54 in 151–200, 74 in 201–250, 137 in 251–300).
- The owner's decisions needed: whether the review package should carry the agents' model and
  effort lines; how to reconcile the layout rule (no `*.log.jsonl`) with the practice of tracking
  logs that are ledger evidence.
- Not merged and still to review: worker G's quadric-intersection generator module (no point found
  in 44 curves); the reviewer's `Div37.lean` memory split (the full `lake build` was killed on
  `Div37.lean` in that reviewer's environment); the main run's uncommitted
  `src/covering_qc_combine.py`, which is not in this branch.
- The R-005 source (Kraitchik 1945) has no bibliography entry yet.
- The handoff `handoff-package-2026-12-30T0345Z.zip` in the owner's Drive is over the connector's
  download limit and was not reviewed.

## 5. Checks

`python3 tools/check_all.py` passes (twice, see the release request); `tests/test_r049_r051_counts.py`
replays the census tags of R-049 to R-051 and checks the open lists.
