---
kind: reconciliation
title: Cycles 26 to 29 left no reports or ledger records, and 312 counted fibers rest on unproved root counts
date: "2026-12-28"
baseline_commit: "84e6c52"
agents:
  - Claude (Anthropic), model Claude Opus 5.5 (claude-opus-5-5), reasoning setting not shown in its interface; cycle-30 reconciliation of tools/build_status.py against the ledger and the code
status: GAP-FOUND
ledger_ids: []
search_log_updated: true
third_party_license_check: not-applicable
---

# Cycles 26 to 29 left no reports or ledger records, and 312 counted fibers rest on unproved root counts

- **Date:** 2026-12-28 (cycle 30, provisional)
- **Baseline commit:** `84e6c52` on the local `census-cycle` branch (not pushed)
- **Scope:** the census overlays that `tools/build_status.py` applies after the last ledger result
  (`R-046`), the commits that added them, and the code that produced their rows.

## 1. Findings

1. **No cycle reports and no ledger records for cycles 26 to 29.** `reports/cycles/` ends at
   `cycle-25.md` and `results/ledger.json` at `R-046`, while commits from 2026-12-26 to 2026-12-27
   (for example `a4f0518`, `66b1b2e`, `6500f84`, `e0d243e`, `4f7d2b5`) add closures from
   `src/t2_qc.py` and `src/cross_qc.py` to the counts through overlays in `tools/build_status.py`
   (`t2_qc_c27_*`, `cross_qc_c27_*`, `*_c28_untried_m2_300.csv`, `*_c29_*`). The release notes of
   `v0.7.0` and `v0.8.0` say these runs await independent review before a ledger entry.
2. **The root counts behind those closures are not proved.** Both programs count the $p$-adic roots
   of the truncated series $\rho - \tau$ with `pari.polrootspadic` and check only the last three
   stored coefficients; the Strassmann bound they compute is not used to confirm that every root was
   found. This is item 2 of `reports/cycles/cycle-14.md`. The fix in
   [`docs/math/covering-qc-root-counts.md`](../../docs/math/covering-qc-root-counts.md) (proved tail
   envelopes, `verify_roots`, `refine_for_k`) was made for `src/covering_qc_proved.py` only, and
   [`docs/methods.md`](../../docs/methods.md) still lists `t2_qc` as withdrawn and `cross_qc` as not
   counted.
3. **312 counted fibers rest only on these programs:** 22 in `2–100`, 106 in `101–200` and 184 in
   `201–300` (285 by `t2_qc` alone, 26 by `cross_qc` alone, 1 by both), taken from the status tables
   that `tools/build_status.py` writes, as those fibers whose every settling test is a `t2_qc`,
   `cross_qc`, `dual_t2_qc` or `cross_2b_qc` tag.

## 2. Decision and plan

- The owner's decision (2026-12-28 20:51 UTC): the 312 fibers stay counted and are reported as flagged,
  awaiting the proved-root-count rerun, as the releases already show them.
- Cycle 30 does not add to this set: the new `cross_2b` exclusion of `(32, 15)`
  (`data/census/cross_qc_e2b_c30_32_15_m2_100.csv`,
  [`docs/math/cross-2b-qc.md`](../../docs/math/cross-2b-qc.md)) is recorded and not counted.
- A worker session is rebuilding the root counts of `src/t2_qc.py` (first) and `src/cross_qc.py` on
  the `src/bseries.py` envelopes. The 312 fibers and `(32, 15)` will then be rerun with the proved
  code, gated, and given ledger records; any fiber the rerun does not settle goes back to open.
