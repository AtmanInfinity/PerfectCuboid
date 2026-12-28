---
kind: reconciliation
title: The t2 and cross qc exclusions counted in cycles 26 to 29 rerun with proved root counts
date: "2026-12-28"
baseline_commit: "1205aee"
agents:
  - Claude (Anthropic), model Claude Opus 5.5 (claude-opus-5-5), reasoning setting not shown in its interface; cycle-30 main session (gating, reruns, census) and worker sessions C and G (code and reruns)
status: COMPUTATIONAL
ledger_ids: []
search_log_updated: true
third_party_license_check: not-applicable
---

# The t2 and cross qc exclusions counted in cycles 26 to 29 rerun with proved root counts

- **Date:** 2026-12-28 (cycle 30, provisional, interim)
- **Baseline commit:** `1205aee` on the local `census-cycle` branch (not pushed)
- **Follows:** [the cycle 26 to 29 governance report](2026-12-28-cycle-26-29-governance.md), which
  found 312 counted fibers resting only on the unproved root counts of `src/t2_qc.py` and
  `src/cross_qc.py`. The owner's decision there was to keep them counted, flagged, until a proved rerun.

## 1. What was rerun

1. **t2 qc.** `src/t2_qc_proved.py` reruns every excluding row of the t2 files the census counted
   (303 rows), each with its own settings, counting roots with the proved bounds of
   [t2-qc-root-counts.md](../../docs/math/t2-qc-root-counts.md). All 303 stay excluded; 302 give the
   same candidates as before, and (288, 35) gives the same count with different candidates.
2. **cross qc.** `src/cross_qc_proved.py` does the same for the 31 excluding cross rows
   ([cross-qc-root-counts.md](../../docs/math/cross-qc-root-counts.md)). 29 stay excluded at their own
   settings. (131, 96) leaves 192 sieve labels at `ell_max` 4000; with `--ell-max 60000` the prime
   7019 removes them and the row is excluded. (32, 15) `cross_2b` is not excluded (304 labels); that
   fiber is settled by §3 instead.

The rows are in `data/census/t2_qc_proved_c30_m2_300.csv`, `t2_qc_proved_c30fix_m2_300.csv`,
`cross_qc_proved_c30_m2_300.csv` and `cross_qc_proved_c30_131_96_m101_150.csv`;
`tools/build_status.py` tags these fibers `t2_qc_proved` and `cross_qc_proved`, and no counted fiber
now rests only on the old root counts.

## 2. A hole in the t2 target sets

A sampled check (q-adic points of $C_{U,V,W}$ at every bad prime, local heights computed directly and
compared with the exact sets) found one value outside: (107, 84), pair uv/vw, $q = 17$,
$T = 900054$, value $-1$ against the claimed set $\{0\}$, the case that
[cycle 14](../cycles/cycle-14.md) recorded. At an odd $q \mid U^2 - V^2$ the old code assumed
$R_A = 2Q + T_0$ lies on the identity component; on an $I_n$ fibre with $n \ge 4$ it need only lie on
an even component. `src/t2_targets.py` corrects that branch (`src/t2_qc.py` is pinned by `R-019`
and unchanged) and `t2_qc_series` uses it.

- The corrected and old sets agree at every prime for 281 of the 303 rows (checked row by row), so
  those reruns stand. The other 22 rows were rerun with the corrected sets: all stay excluded, three
  of them ((198, 125), (275, 258), (285, 164)) with `--ell-max 60000`.
- With the corrected sets the sampled check finds nothing outside on the 22 rows; on all 303 rows
  it covered 3,711 (row, prime) pairs.

## 3. New methods gated in cycle 30

- **QC on the genus-2 quotient $H$ of $E_{2a} \times E_{2b}$** (`src/h_qc.py`,
  [h-quotient-qc.md](../../docs/math/h-quotient-qc.md); worker C). Settles (32, 15) at $p = 19, 43, 59$
  and (246, 161) at $p = 43$. The sampled check computes $w_{q,1}$ and $w_{q,2}$ directly from local
  heights at 150 points per prime and finds every value in the claimed set (at $q = 2$ only $w_{q,1}$
  could be computed to the working precision).
- **Fisher's Θ₄ pairing** (`src/fisher_theta4.py`): `e_tr` of (65, 12) has rank 0, checked exactly
  from a certificate and replayed with a second 4-covering, which replaces the Magma-conditional
  re-proof. With §3 the band 2–100 is re-proved in full.
- The sampled check on all 31 cross rows (353 (row, prime) pairs) finds nothing outside the exact sets
  of `src/cross_qc.py`; six pairs had no usable sample: (28, 27), (37, 28), (104, 23), (72, 61) at
  $q = 3$, (138, 113) at $q = 5$ and (131, 96) at $q = 2$.

The sampled checks test the target sets, they do not prove them; the sets rest on the arguments in
the notes above. The scripts are in the cycle-30 run folder (`gate/t2_sample.py`,
`gate/t2_target_equal.py`, `gate/cross_sample.py`, `gate/hqc_sample.py`).

## 4. Still to do

Ledger records, with novelty reviews where needed, for the proved t2 and cross reruns, H-QC and the
Θ₄ re-proof; `docs/methods.md` marks each as "Needs a ledger record".
