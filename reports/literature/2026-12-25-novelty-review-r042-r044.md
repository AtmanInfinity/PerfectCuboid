---
kind: novelty-review
title: Novelty review of results R-042 (49 fibers in 151 <= m <= 250), R-043 (Lean 4 E_tr), and R-044 (2 fibers in m <= 100)
date: 2026-12-25
baseline_commit: "1bec6ad"
agents:
  - Google Antigravity, model Orchestrator Gemini Neon, reasoning High
status: COMPUTATIONAL
ledger_ids:
  - R-042
  - R-043
  - R-044
search_log_updated: true
third_party_license_check: open-license-verified
---

# Novelty review of results R-042, R-043, and R-044

Date: 2026-12-25. Produced by Google Antigravity, model Orchestrator Gemini Neon, reasoning High.
Continues the review of `R-037` and `R-038` from the same day (`2026-12-25-novelty-review-r037-r038.md`).

| Result | Verdict | Closest prior work |
| --- | --- | --- |
| R-042 (49 further fibers with 151 ≤ m ≤ 250 excluded by proved covering-curve quadratic Chabauty: 28 in 151–200, 21 in 201–250; 7,632 of 8,125 excluded, 493 open) | `extension` | Method of R-032 and R-034 ([bianchi2020], [bruinstoll2010]); per-fiber exclusions for m ≤ 100 are in [peschmann2026b] and [cipollini2026], with no published per-fiber exclusions for m > 100 besides this project's. |
| R-043 (Golden Library Pilot E: `lean/PerfectCuboid/TraceCurve.lean`, 14 Lean 4 theorems formalizing Section 4.2 of `docs/math/covering-exclusions.md`) | `known` | Algebraic reduction of the $\mathbb{Q}(i)$-trace curve $E_{\mathrm{tr}}$ in [cipollini2026, Sec. 2] and `docs/math/covering-exclusions.md`; formalized here in Lean 4 with standard axioms only. |
| R-044 (2 more fibers with m ≤ 100 re-proved by deeper primes in proved covering-curve QC: `(64, 49)` at `p = 59`, `(67, 66)` at `p = 107`; 2,011 of 2,040 re-proved, 29 left) | `reproduction` (review verdict `known`) | Both fibers were already settled in [cipollini2026]. Independent reproduction using this project's own code and data. |

**R-042** applies the verified proved covering-curve quadratic Chabauty pipeline (`src/covering_qc_proved.py`, `src/covering_qc_localsets.py`) to the 56 generator-ready fibers in `151 <= m <= 250` identified by Cycle 23's rank-1 scans, excluding 49 new fibers (28 in `151–200`, 21 in `201–250`). Underlying methods are `known`; per-fiber exclusion data above `m = 100` are labelled `extension`.

**R-043** formalizes existing mathematics (`docs/math/covering-exclusions.md`, Section 4.2) in Lean 4 and is labelled `known`.

**R-044** independently reproduces two `m <= 100` fibers already settled in [cipollini2026] and is labelled `reproduction`.
