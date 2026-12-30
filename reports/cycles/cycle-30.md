---
cycle: 30
title: "Census 2-300 (interim): 2-100 complete, 222 open in 101-300, none conditional (R-047 to R-052)"
date: 2026-12-30
baseline_commit: "58ea256"
agents:
  - Claude (Anthropic), model Claude Opus 5.5 (claude-opus-5-5), effort "default" as the owner reported it for the Claude Duet sessions; cycle-30 main run (census, gating, Magma queue) and workers A to G (generator searches, covering QC, H-QC, the E_VW isogeny run, tooling and audits)
  - Claude (Anthropic), model Claude Opus 5.5 (claude-opus-5-5), reasoning setting not shown in its interface; reconciliation session of 2026-12-30 (ledger records R-049 to R-052, filing of returned reviews, joining the two branches, data-package and open-list corrections, this report)
  - "Google Antigravity, model orchestrator-gemini-neon (Gemini), on the second cycle-30 branch (b265f9f): generator search through the Magma calculator, the R-052 QC runs, the Div37 memory split and side developments"
status: COMPUTATIONAL
ledger_ids:
  - R-047
  - R-048
  - R-049
  - R-050
  - R-051
  - R-052
open_fibers_m101_150: 13
search_log_updated: true
prior_cycles_checked: 25
---

# Cycle 30: census 2–300 (interim)

- **Date:** 2026-12-28 to 2026-12-30 (provisional; interim until the owner promotes it)
- **Baseline commit:** `58ea256` (public `main`; release `v0.8.0` at `fa72d74`)
- **Where it ran:** eight Claude Duet sessions in Anthropic's cloud (4 cores each); a Google
  Antigravity session on its own machine (4 cores), on a second branch from `231d5d3`; then this
  reconciliation, which joined the two branches. The large L-value run of 2026-12-25 for `R-051`
  ran in the project chat's cloud machine.
- **Goal set by the owner (2026-12-28):** settle every fiber with 2 ≤ m ≤ 300, with no conditional
  fiber and all pre-push checks passing. Not reached: 222 fibers are open.

## 1. Headline

Perfect cuboid problem: **OPEN**.

| Band | Fibers | Settled (unconditional) | Open | Conditional |
| --- | ---: | ---: | ---: | ---: |
| 2–100 | 2,040 | 2,040 | 0 | 0 |
| 101–200 | 6,116 | 6,075 | 41 | 0 |
| 201–300 | 10,125 | 9,944 | 181 | 0 |

Compared with `v0.8.0`, 441 fibers that were open or conditional there are now settled: `(65, 12)`
(`R-047`), `(246, 161)` (`R-048`), 268 by covering QC (`R-049`), 113 through `E_VW` (`R-050`),
`(248, 153)` and `(199, 44)` (`R-051`), and 56 by covering and cross QC (`R-052`). The results:

- `R-047` (reproduction): every fiber with m ≤ 100 re-proved with the project's own code; the last
  two, `(32, 15)` by QC on the genus-2 quotient H and `(65, 12)` by Fisher's Θ₄ pairing (replacing a
  Magma-conditional re-proof).
- `R-048` (extension): the 310 fibers with m > 100 that cycles 26–29 had counted through unproved
  root counts, rerun with proved root counts (none reopened), and `(246, 161)` by H-QC.
- `R-049` (extension): 269 fibers by the cycle-30 covering-QC batches (268 settled by no other test).
- `R-050` (extension): 113 fibers by rank 0 of `E_VW` through its isogeny class (109) or a certified
  `L(E_VW, 1) ≠ 0` (4). `src/isogeny_rank.py` had never tried `E_VW` before this cycle.
- `R-051` (extension): `(248, 153)` by certified `L(E_UV, 1) ≠ 0` and `(199, 44)` by H-QC.
- `R-052` (extension): 56 fibers with 151 ≤ m ≤ 300 by proved covering QC (53) and cross QC (3),
  where 37 quotient curves needed points that PARI did not find; those were found by 4-descent or
  ratpoints through the Magma calculator and checked and saturated in PARI before use.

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
- Two branches. The Claude Duet main run (`5fbccf7`) and Google Antigravity (`b265f9f`) both grew
  from `231d5d3` without either knowing the other's later state, so each counted closures the other
  lacked (278 open against 227). They were joined here. The other branch had folded its 56 closures
  without committing the generators they need, without a ledger record, without data-package
  entries, and without the bad-prime local-set and q = 2 checks that every covering-QC exclusion
  needs; all were added, and all 56 were rerun from the committed inputs alone with the same
  verdicts. It also held back the four E_VW fibers settled here by certified L-values, calling them
  "GRH-pending"; its supplement confirms that it had run no L-value computation for them, so the
  label was imprecise, not a finding. Its README gave two different open counts for 101–200 (41 and
  56). Its commit headers did not pass `tools/check_commits.py`; they were reworded (each keeps the
  old header in its body). A machine path in `src/fisher_four_descent_search.py` was replaced by a
  lookup on `RATPOINTS` or `PATH`. Its duplicate filings of two reviews were dropped.
- Its `(199, 44)` H-QC rows and the census-cycle line's agree exactly apart from timings, an
  independent confirmation.

## 3. Reviews filed

Five returned reviews were filed under `reports/reviews/` with responses: of `045a7a2` (R-037 to
R-046), of `77d93a0` (R-044 to R-046), of the corrections at `a6723e3` (R-046), the Claude cross-review
of the other model's package at `58ea256` (R-005, R-035, R-037, R-044 to R-046), and of the cycle-30
handoff at `231d5d3` (R-047 disputed on wording, R-048 confirmed). Their verdicts are in the
ledger's `checked_by`.

## 4. Open items

- 222 open fibers (13 in 101–150, 28 in 151–200, 51 in 201–250, 130 in 251–300).
- Settled by the owner on 2026-12-30: review requests and handoffs name the agent that built them
  (`prepared_by`); run logs paired with committed census CSVs are tracked (`layout.md`).
- Merged in this reconciliation: worker G's quadric-intersection module (no point found yet in the
  44 census curves tried) and the `Div37.lean` memory split (63 s and 0.8 GB here, standard axioms
  only). Still outside the branch: the main run's uncommitted `src/covering_qc_combine.py`.
- `kraitchik1945` (the R-005 source) was added on the other branch, from second-hand records; `rathbun2001`'s title was wrong and is corrected.
- `src/generator_search.py` named another agent's ratpoints path as a fallback (also on `main`);
  the line is removed with the owner's approval and its checksum updated in the ledger. Nothing
  else in the file changes.

## 5. Checks

`python3 tools/check_all.py` passes (twice, see the release request); `tests/test_r049_r051_counts.py`
replays the census tags of R-049 to R-051, and `tests/test_r052_counts.py` those of R-052, its
reruns and the current open lists. `lake build` in `lean/` (Lean v4.37.0, the pinned Mathlib)
completes (4,241 jobs) with no `sorry` and only the standard axioms (`propext`, `Classical.choice`,
`Quot.sound`) in every `#print axioms`.
