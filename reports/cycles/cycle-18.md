---
cycle: 18
title: Covering classes and certified L-values on 151 <= m <= 250 (R-026, R-027)
date: 2026-12-22
baseline_commit: 1e66470
agents:
  - Claude (Anthropic), model Claude Opus 5.5 (census, ledger)
status: COMPUTATIONAL
ledger_ids:
  - R-026
  - R-027
  - R-028
  - R-029
open_fibers_m101_150: 119
search_log_updated: true
prior_cycles_checked: 17
---

# Cycle 18: covering classes on the next range

- **Date:** 2026-12-22
- **Baseline commit:** `1e66470`
- **Agent:** Claude (Anthropic), model Claude Opus 5.5
- **Status:** `R-026` to `R-029` `COMPUTATIONAL`, novelty `extension`

## 1. Headline

Perfect cuboid problem: **OPEN**. In 151 ≤ m ≤ 250 the covering-class test settles 1,418 more fibers (7,431 of 8,125 excluded, 694
open), and two batches of certified L-values 97 and 20 more: **7,548 excluded, 577 open.** In 101 ≤ m ≤ 150
the six largest test curves exclude 2 more fibers without Magma: **2,423 excluded, 119 open** (109 if
the Magma results of `R-022` are accepted, unchanged; 10 exclusions now rest on Magma alone).

## 2. Covering classes (R-026)

A timed sample of 20 random open fibers took about 1.4 s per fiber and settled 14, so the whole
list of 2,112 was run with `src/covering_census.py` (47 minutes), then the trace curves again with
`--etr-only` (31 minutes). Neither run had a timeout or an error.

- Every fiber has other_classes = 0, so only the identity and infinity classes remain.
- 1,418 fibers have E_+, E_- (torsion 8) or E_tr (torsion 4) of rank 0 by 2-descent over the isogeny
  class: 669 via E_+, 640 via E_-, 673 via E_tr (322 only via E_tr). 887 are also certified
  PARI-free by `src/descent_cert.py`. The (-1)-twist of E_tr settles none, as in 101 ≤ m ≤ 150.
- The two runs agree on the trace curves for every fiber.

## 3. Certified L-values (R-027, first batch)

On the 694 open fibers, 496 test curves (on 356 fibers) have the required torsion, root number +1
and need at most 10⁹ terms; 416 need more, and 2,558 have root number −1, where L(E, 1) = 0 and this
test cannot help. The run goes smallest conductor first with two processes. The first 246 curves
(about two hours) give 101 certificates, mostly on E_UW (89), excluding 97 fibers; the other 145
sums are below 10⁻⁴. The batch is frozen in `data/lvalues/lcert_c18_batch1_m151_250.csv`; the
remaining 250 curves are larger and still running, and will be recorded as a second batch.

## 3a. Certified L-values (R-028, second batch)

The run went on with the remaining curves of the same list and then the curves that need more
than 10⁹ terms (142 on 151 ≤ m ≤ 250, now within the raised cap of 4 · 10⁹), cheapest first and
skipping curves of fibers already settled. The second batch, `data/lvalues/lcert_c18_batch2_m151_250.csv`,
is the 132 curves evaluated since the first (conductors up to 1.13 × 10¹⁷): 20 certificates (9 E_UV,
6 E₋, 5 E₊) exclude 20 more fibers: **7,548 excluded, 577 open.** Its rows were made by several
versions of the a_p counter, each with the same output as PARI on the 1,405,629 test primes.

A spot check with the project's own tools: on the 21 curves certified in this cycle's late runs
(the 20 of R-028 and the one of R-029), 5 windows of about 3,000 integers each, spread over each
sum's range, were recomputed with `src/lcert/apgen.c`, turned into certificates by
`src/lcert/apcert.c`, and passed to the Lean checker of
[`docs/math/ap-certificates.md`](../../docs/math/ap-certificates.md) (`wordCheck`, proved equal to
verified-lcalc's sound check [wilson2026]). It accepted all 18,707 a_p and rejected none; one prime
had no certificate. This checks a sample only, and the Lean checker is not yet in the repository,
so it is recorded here and not as evidence of a result.

## 3b. The largest curves with 101 ≤ m ≤ 150 (R-029)

R-025 left six curves that needed more than 10⁹ terms. With the cap at 4 · 10⁹ they took about 40
minutes together (two at a time, up to 1.79 × 10⁹ terms). E₋ on (127, 106) and E₊ on (149, 142)
certify; the other four sums are too small. Both fibers were excluded before only if Magma's
higher descent is correct (`R-022`), so the open count falls from 121 to 119 while the count with
Magma stays 109; the two methods agree on these fibers.

## 4. Lower memory for certified L-values

The program that sums the L-series now builds the coefficients a_n segment by segment and keeps
a_p only for the large primes, and the driver sends a_p in ranges instead of one block of text. A
sum of 10⁹ terms needs about 1.1 GB instead of about 6 GB, so two large curves run at once, and the
program is about 40% faster. On 63 test inputs, and end to end on six curves, the output is
byte-for-byte the same as before.

With less memory per term, the cap on the number of terms was raised from 10⁹ to 4 · 10⁹: the
rounding proof needs only that (B + 2)u stays tiny, and for n ≤ 4 · 10⁹ the index still fits an
unsigned 32-bit integer and |a_n| ≤ d(n)√n < 1.3 · 10⁸ (d(n) ≤ 1,920) a signed one. This brings 6
more curves within reach in 101 ≤ m ≤ 150, on (122, 83), (127, 106), (129, 58), (130, 71),
(137, 30) and (149, 142), and 142 in 151 ≤ m ≤ 250. They are running.

The open-source program mwrank (eclib 20261210, with its second 2-descent) was tried as an
alternative to Magma on the 19 curves of `R-022`: it gives 0 ≤ rank ≤ 2 on every curve tried, the
same as PARI, so it cannot replace Magma's higher descent there. Certified L-values remain the
project's own independent check of those curves.

## 4a. A faster a_p

Almost all of the L-value time was PARI's `ellap`, one prime at a time, and above 2³¹ it slows to
5–15 ms per prime. `src/lcert/apgen.c` computes a_p by baby-step giant-step, using that the torsion
order divides #E(F_p) and that the quadratic twist has full 2-torsion; it lists every candidate for
each random point and keeps a value only when exactly one candidate survives, which is then proved
by the Hasse bound and the injectivity of torsion. On the first test it refused some primes (never
returning a wrong value): a point of order 2 among the multiples made it miss one of two matches.
After the fix it agreed with PARI on all 1,405,629 primes compared (all p ≤ 2 · 10⁶ for nine curves,
and ranges near 10⁸, 2 · 10⁹ and 4 · 10⁹), at about 0.1 ms per prime near 2–4 · 10⁹ (PARI: 5–15 ms).
A second round of small changes (mixed affine–Jacobian additions, random points without a square
root, an exact ⌊2√p⌋, faster reduction of c₄ and c₆, a search table reused without clearing, and
`-O3`) made it about 2 to 2.7 times faster again, with the same output on the same 1,405,629
primes. On one test curve, timed side by side in one run, the old and new programs took 15.4 and 8.0,
37.6 and 15.9, 71.7 and 32.9 µs per prime near 10⁸, 10⁹ and 3 · 10⁹ before the last two changes,
which then gave 7.5, 13.8 and 28.1 (other jobs shared the two cores, so the times are rough).
A third round uses #E(F_p) modulo 8 when the 2-torsion is rational (docs/math/certified-l-values.md,
after [zarhin2016]), 8–20% faster on torsion-4 curves, again with the same output on those primes.
Counting a_p is now about 92% of a sum's time (17.4 of 19.0 s for 5 · 10⁷ terms on one curve).
For the largest sums, which run one at a time, two counting processes now share the primes:
1.7 to 1.8 times faster on an idle machine, with the same output.
If it ever cannot settle a prime, the driver recomputes the sum from PARI's a_p.

Measured and not adopted: profile-guided optimisation (`gcc -fprofile-use`, trained on two
curves) gave the same output but used 1.31 times the processor time on four test ranges (2.72 s
against 2.08 s). A research review's top suggestion, the smallest 2-descent bound over each
isogeny class, was already in use for every test curve (R-015, R-024, and the `*_iso_upper` columns
of the covering censuses); a second descent with eclib's mwrank gave no bound below 2 on the R-022
curves.

A second mistake: a census run that was thought to have stopped was still running when another was
started, and the two together exhausted the machine's memory; the machine restarted. No row was
damaged (checked: no malformed rows, no duplicate keys). The census now takes a machine-wide lock
and refuses to start while another run holds it.

One mistake to record: during the second round, the counter's source began to need the maths
library while running census processes still used the old build command, so 176 jobs failed to
compile one after another (no row was written for them, and no wrong value can come from this). They
were rerun. Each run now compiles one snapshot of the source in the parent process, and a run stops
after ten failures in a row. Full certificates
from both paths were identical on four curves. A `--skip-settled` option also skips curves of
fibers that already have a certificate.

## 5. Reviews

ChatGPT (model 6 Luna, Extra High) reviewed `R-024`, `R-025` and the L-value code changes of Cycle 17
at commit `1e66470` ([response](../reviews/2026-12-22T1401-chatgpt-review-r024-r025/response.md)):
`R-025` confirmed; `R-024` reproduced in full, "unclear" only because run logs are not stored. It
found that stored bounds could round below the exact bound by about 10⁻¹⁶; they now round upward.
Reviews are not gates.

## 6. Next

- A secondary task while long runs go on: machine-checked a_p, specified in
  [`docs/math/ap-certificates.md`](../../docs/math/ap-certificates.md). An existing Lean proof
  [wilson2026] already covers the core check; the work is speed, coverage and the prime list.

- Record the rest of the large-curve run for 151 ≤ m ≤ 250 as a further batch.
- For 101 ≤ m ≤ 150: the queued methods in `docs/methods.md`.
