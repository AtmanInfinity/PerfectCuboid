---
cycle: 31
title: "Census 101-300: 117 more fibers closed, 105 open, none conditional (R-054)"
date: 2027-01-01
baseline_commit: "1abc7a6"
agents:
  - Claude (Anthropic), model Claude Opus 5.5 (claude-opus-5-5), reasoning setting not shown in its interface; Cycle 31 reconciliation and release preparation (gating, proved reruns, census, tooling, this report)
  - ChatGPT (OpenAI), model 6 Luna, reasoning Extra High; generator searches and the certified-sum extension to 8e9 terms
  - Google Antigravity, model Gemini Helium (Gemini), reasoning Medium Effort; generator searches, the clean-room C4 to C8 descent and proved QC runs
  - Claude Duet (Anthropic), model Claude Opus 5.5 (claude-opus-5-5), effort "default" as the owner reported it; proved cross and t2 QC runs
status: COMPUTATIONAL
ledger_ids:
  - R-054
open_fibers_m101_150: 7
search_log_updated: true
prior_cycles_checked: 30
---

# Cycle 31: census 101–300

- **Date:** 2026-12-30 to 2027-01-01
- **Baseline commit:** `1abc7a6` (after release `v0.9.0`)
- **Where it ran:** the project chat's cloud machine, the owner's machine (device-1), a ChatGPT
  session and a Google Antigravity session, sharing one branch through incremental bundles
  (`tools/sync_bundle.py`).
- **Goal set by the owner:** close every fiber with 101 ≤ m ≤ 200 and release. Not reached: 12
  fibers with 101 ≤ m ≤ 200 are open.

## 1. Headline

Perfect cuboid problem: **OPEN**.

| Band | Fibers | Settled (unconditional) | Open | Conditional |
| --- | ---: | ---: | ---: | ---: |
| 2–100 | 2,040 | 2,040 | 0 | 0 |
| 101–200 | 6,116 | 6,104 | 12 | 0 |
| 201–300 | 10,125 | 10,032 | 93 | 0 |

`R-054` (extension): 117 of the 222 fibers open after `R-052` are excluded by committed Cycle 31
rows, 29 with m ≤ 200 and 88 above: proved `t2_qc` 42, proved cross QC 42, proved covering QC 13
and certified L-values 22 (two fibers by two methods). Generators that PARI did not find were found
by the clean-room C4 descent, ratpoints or 4-descent through the Magma calculator, and each was
checked and saturated in PARI before use.

## 2. Tools and methods added

- `src/lcert`: certified sums up to 8 · 10⁹ terms (64-bit segment remainders, a PARI fallback above
  2³², error bound in `docs/math/certified-l-values.md`).
- The blind C4 to C8 descent solver (`src/fisher_c8_v4.py`) beside the clean-room C4 descent
  (`src/fisher_c4_descent.py`).
- `tools/curve_preflight.py` and `docs/math/curve-triage-order.md`: root number, catalog twist,
  `ellrank` over the isogeny class and the easiest class member before any long search; rules 7 to
  14 record the lessons each agent reported.
- `tools/catalog_twist_check.py`: every curve of every open fiber checked against Cremona's tables
  and the LMFDB through its minimal twist (none found).
- `tools/gate_patch.py`, `tools/intake_points.py`, `tools/sync_bundle.py`, `tools/check_all.py
  --changed` and `tools/hooks/pre-commit`: handbacks checked in a temporary worktree, points moved
  to minimal models and verified, one shared branch for agents that cannot push, and checks that
  rerun only what a change touches.

## 3. Corrections made in the cycle

- Nine local commit headers used types outside `docs/conventions/commits.md`, six trailers named a
  product with a space and four bodies had lines over 100 characters; all were reworded before any
  push (trees unchanged). The commit helper and
  the new hook now check every message before it is written.
- The census tests of R-047 to R-052 pinned the counts of their own time and failed as soon as
  later results closed more fibers; they now bound those counts from the side that later results
  cannot cross, and R-052's open lists are kept under `data/census/jobs/`.
- The certified-sum extension changed `tests/test_parity_triage.py`'s count (24 fibers beyond the
  term limit at 4 · 10⁹, 23 at 8 · 10⁹); the patch gate missed it because it ran only tests named
  after the changed module. It now also runs every test that imports one.
- The open lists, the census figures, `README.md` and the site pages were regenerated from the
  census.

## 4. Open items

- 105 open fibers: 7 in 101–150, 41 in 151–250, 57 in 251–300.
- Nine fibers with 101 ≤ m ≤ 200 have no route with the project's methods: on each, the curves
  that the routes need have rank 2 or 3, or a point where rank 0 is needed.
- `(190, 1)` and `(199, 138)` need one point on a rank-1 curve; searches of their easiest isogenous
  curves (`ellrank` to effort 40, mwrank, ratpoints on 2-covers, C4 to C8 descent, Heegner points)
  are running. `(140, 27)` has `L(e_minus, 1)` about `−4.5 · 10⁻⁹`, too close to zero for the
  certified sums.
- Two independent reviews (ChatGPT and Google Antigravity) confirmed `R-054`'s counts and reran
  all 13 covering exclusions and a sample of the others; a replay of every t2, cross and L-value
  row has not been done.

## 5. Checks

`python3 tools/check_all.py` passes before the release request; `tests/test_r054_counts.py` ties
each of the 117 closures to its committed row and the covering exclusions to `other_classes = 0`.
