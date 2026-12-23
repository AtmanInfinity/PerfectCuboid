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
  - R-030
  - R-031
  - R-032
  - R-033
open_fibers_m101_150: 55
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
open), and three batches of certified L-values 97, 20 and 22 more: **7,570 excluded, 555 open.** In 101 ≤ m ≤ 150
the six largest test curves exclude 2 more fibers without Magma: **2,423 excluded, 119 open** (109 if
the Magma results of `R-022` are accepted, unchanged; 10 exclusions now rest on Magma alone). Then
certified L-values on the curve E_2b, not tried before, exclude 5 more: **2,428 excluded, 114 open**
(104 with Magma).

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

## 3c. Which open fibers a rank-0 argument can still close

`src/parity_triage.py` lists the eight test curves of each of the 119 open fibers with
101 ≤ m ≤ 150 ([`docs/math/parity-triage.md`](../../docs/math/parity-triage.md);
`data/census/parity_triage_m101_150.csv`). 673 of the 952 curves have root number −1. For such a
curve L(E, 1) = 0, and by the p-parity theorem [dokchitser2010] every descent bound is at least 1,
so neither method used so far can ever give it rank 0.

- **8 fibers**: every curve has root number −1, so neither certified L-values nor any finite
  descent can show rank 0 for them (a descent bound is at least the p^∞-Selmer corank, which is odd;
  p-parity alone does not rule out other rank-0 arguments):
  (101, 4), (107, 28), (113, 58), (113, 80), (116, 37), (127, 46), (134, 49), (139, 28).
  They need another method (for example quadratic Chabauty, `docs/math/covering-bielliptic-qc.md`).
- **24 fibers**: they have curves with root number +1 and the right torsion, but every such curve
  needs more than 4 · 10⁹ terms.
- **87 fibers**: at least one such curve is within reach. All 154 of these curves that have been
  summed gave |S| ≤ 7.5 · 10⁻⁶, at most 0.04% of the smallest value BSD allows for a rank-0 curve
  (its "floor" Ω ∏c_p / |T|², at least 0.005 here). So, if the BSD conjecture holds and the short
  sums are as accurate as measured, these curves have rank at least 2, and longer sums will not
  certify them. This is a hint for ordering the work, not a proof. PARI's numerical
  `ellanalyticrank` gave rank 2 on the 14 smallest-conductor ones checked. The accuracy of the
  short sum was measured on eight other pair curves (conductor 10⁸ to 10¹⁰): it was within
  3 · 10⁻⁷ to 3 · 10⁻⁵ of a sum with tail bound 10⁻⁹.
- **The exception: E_2b.** Rank 0 of E_2b alone excludes a fiber (`docs/math/face-exclusion.md`), but
  no certified L-value had been tried on it. Six open fibers have an E_2b with root number +1 that
  needs at most 4 · 10⁹ terms. All six were run (`src/lcert_census.py` and `src/fiber_status.py`
  now accept E_2b; required torsion Z/2 × Z/8); five certify (section 3d).

A check of Magma's results against parity: all 20 curves to which Magma's higher descent gave rank
bound 0 (`R-022`) have root number +1, as the theorem requires.

## 3d. Certified L-values on E_2b (R-030)

The six E_2b sums of section 3c took 58 minutes (conductors up to 6.9 × 10¹⁷, up to 2.66 × 10⁹
terms). Five certify L(E_2b, 1) ≠ 0, each already at the first stage, so E_2b has rank 0 and the
fibers (104, 31), (104, 81), (108, 37), (142, 65) and (147, 4) are excluded: **2,428 of 2,542
excluded, 114 open, 104 if the Magma results of `R-022` are accepted.** None of the five was
excluded by Magma before. The sixth, (112, 57), gave a sum of 7 · 10⁻¹⁰, too small to certify.
For 151 ≤ m ≤ 250 no open fiber has an E_2b with root number +1 within the 4 · 10⁹-term cap.

Spot check with the Lean checker (`lean/apcheck`, `wordCheck`) on the five certified E_2b curves,
5 windows of 3,000 integers each: 4,958 certificates accepted, none rejected, 121 small primes
without a certificate. A sample only, as in section 3a.

## 3e. Certified L-values (R-031, third batch)

The rest of the open list and four more of the 142 large curves, 81 curves in all
(`data/lvalues/lcert_c18_batch3_m151_250.csv`; conductors up to 1.16 × 10¹⁷, up to 1.04 × 10⁹ terms):
22 certificates (10 E_UV, 7 E₋, 5 E₊) exclude 22 more fibers: **7,570 excluded, 555 open**
(`data/census/open_fibers_m151_250.csv`; R-028's list is kept as
`data/census/jobs/undecided_after_r028_m151_250.csv`). The 43 curves of the open list with no row were
skipped because their fibers were already excluded. The other 59 sums are too small to certify, which
does not show that L(E, 1) = 0. The rest of the large curves is still running.

## 3f. Covering-curve quadratic Chabauty with proved steps (R-032)

The two steps for which `R-019` was withdrawn are repaired: the p-adic root counts are proved on every
residue disk ([`covering-qc-root-counts.md`](../../docs/math/covering-qc-root-counts.md)), and the
bad-prime target sets are checked by complete enumeration
([`covering-qc-local-sets.md`](../../docs/math/covering-qc-local-sets.md)); each repair was disputed in
review and corrected (section 5). [`src/covering_qc_proved.py`](../../src/covering_qc_proved.py)
reruns, with each row's own settings, the 59 old covering-QC exclusions whose fibers were still open.
All 59 end with no sieve survivor (31 X_pm, 16 X_puv, 12 X_muv; 14 minutes of computing): **2,487 of
2,542 excluded, 55 open, 50 if the Magma results of `R-022` are accepted.** Seven of the eight fibers
with no root-number +1 curve are among them; (127, 46) remains. On four fibers the proved candidates
differ from the old ones, which had put k₂ ≡ 0 (mod p²) on one quotient; only the proved ones are
used. The batch was run twice from scratch with identical rows. ChatGPT (model 6 Luna, Extra High)
reviewed `R-032` on 2026-12-23 and confirmed it, rerunning all 59 rows
([response](../reviews/2026-12-23T1624-chatgpt-review-r032/response.md)).

## 3g. Certified L-values (R-033, fourth batch)

23 more of the 142 large curves (`data/lvalues/lcert_c18_batch4_m151_250.csv`; conductors up to
1.73 × 10¹⁷, up to 1.66 × 10⁹ terms): 4 certificates (2 E₋, 1 E₊, 1 E_UV) exclude (174, 103),
(248, 67), (248, 225) and (249, 248): **7,574 of 8,125 excluded, 551 open** (R-031's list is kept as
`data/census/jobs/undecided_after_r031_m151_250.csv`). The other 19 sums are too small to certify.
The run on the remaining large curves was stopped when the cloud machine was replaced and has been
restarted; it resumes where it stopped.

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

A third mistake: a census started from a shell that ended at once left an empty results file. The
next run took the empty file as already started and wrote no header line, so its rows had no
column names; after two rows its `--skip-settled` check failed and the run stopped starting new
jobs. No value was lost or changed: the header was added to the two rows (both certified) and the
run resumed. `run_resumable` now writes the header to an empty file too
(`tests/test_run_resumable.py`).

One mistake to record: during the second round, the counter's source began to need the maths
library while running census processes still used the old build command, so 176 jobs failed to
compile one after another (no row was written for them, and no wrong value can come from this). They
were rerun. Each run now compiles one snapshot of the source in the parent process, and a run stops
after ten failures in a row. Full certificates
from both paths were identical on four curves. A `--skip-settled` option also skips curves of
fibers that already have a certificate.

## 4b. Checkpoints and cross-checks

- **Checkpoints.** apgen now counts the primes in chunks of 1.25 · 10⁸ integers, and each finished
  chunk is kept on disk until the sum is done, so a sum that is stopped (the machine sleeps or
  restarts) resumes from its finished chunks. The same a_p reach `lcert.c` in the same order, so
  the output is unchanged (`tests/test_lcert.py` compares one chunk, six chunks, two counting
  processes and a resumed run). This replaces the two-way split of section 4a.
- **An independent a_p program.** Sagebrush's `sagebrush-ap` [sagebrush2026], a separate
  implementation of smalljac's method in Rust (MIT or Apache licence), was built in a scratch
  folder outside the repository and run through its baby-step giant-step path on the 21 curves
  certified in R-028 and R-029 (primes 10³ to 2 · 10⁵, and 3,000 primes from 10⁸, 10⁹ and
  4.2 · 10⁹). It agreed with apgen on all 589,920 primes compared. On these curves it was much
  slower than apgen (about 3.7 ms against 23 µs per prime near 10⁹, with other runs on the machine).
  Like the Lean spot check of section 3a, this is a check of a sample, recorded here and not as
  evidence of a result.
- **Property tests** (`tests/test_apgen_properties.py`): the Hasse bound, |T| dividing #E(F_p), equal
  a_p on isogenous curves, and the twist rule a_p(E^d) = (d/p) a_p(E), on curves chosen with a fixed
  seed, near 10⁶ and 10⁹.
- **Known answers** (`tests/test_lcert.py`): 571a1 and 960d1, rank 0 with a Tate–Shafarevich group of
  order 4. The certified sums agree with PARI and L(E, 1) divided by the BSD floor is 4.
- **The Lean check** of a_p certificates is now in the repository as its own package with its own
  pins, `lean/apcheck/` (`docs/conventions/lean.md`).

## 5. Reviews

ChatGPT (model 6 Luna, Extra High) reviewed `R-024`, `R-025` and the L-value code changes of Cycle 17
at commit `1e66470` ([response](../reviews/2026-12-22T1401-chatgpt-review-r024-r025/response.md)):
`R-025` confirmed; `R-024` reproduced in full, "unclear" only because run logs are not stored. It
found that stored bounds could round below the exact bound by about 10⁻¹⁶; they now round upward.
ChatGPT (model 6 Luna, Extra High) then reviewed `R-028`, `R-029`, the congruence modulo 8, the
two-process sum and the hashed build at commit `4078237`
([response](../reviews/2026-12-22T2223-chatgpt-review-r028-r029/response.md)): `R-029` confirmed;
`R-028` disputed only because its statement said "the first two" of the large curves where it was
the first and the third (the second stopped on a build error before its sum began); the statement
is corrected and the counts are unchanged.
ChatGPT (model 6 Luna, Extra High) reviewed the two `R-019` repairs on 2026-12-23: the local sets
([response](../reviews/2026-12-23T0903-chatgpt-review-r019-local-sets/response.md)), the root counts
([response](../reviews/2026-12-23T0939-chatgpt-review-r019-root-counts/response.md)) and both again
([response](../reviews/2026-12-23T1029-chatgpt-review-r019-rereview/response.md)). Each time it
disputed specific steps, each now corrected, and confirmed the rest; `R-032` rests on the corrected
versions.

Reviews are not gates.

## 6. Next

- A secondary task while long runs go on: machine-checked a_p, specified in
  [`docs/math/ap-certificates.md`](../../docs/math/ap-certificates.md). An existing Lean proof
  [wilson2026] already covers the core check; the work is speed, coverage and the prime list.

- Record the rest of the large-curve run for 151 ≤ m ≤ 250 as a further batch.
- For 101 ≤ m ≤ 150: the 8 fibers with no root-number +1 curve, and probably most of the 87 whose
  summed curves look like rank 2, need a method other than rank 0: quadratic Chabauty on the
  covering curves (`docs/math/covering-bielliptic-qc.md`). The withdrawn runs of `R-019` had reached a
  conclusion on 7 of the 8 ((127, 46) has no pair of rank-1 quotients), so the code exists; what it
  lacks is proof of its two weak steps, found when `R-019` was withdrawn:
  1. the number of p-adic roots: the series is cut after a fixed number of terms with no bound on
     the rest. Needed: a proved lower bound on the valuations of all later coefficients (from a
     proved radius of convergence), so that Strassmann's theorem counts the roots exactly;
  2. local heights at bad primes where the point reduces to the singular point (as at q = 17 on
     (107, 84)). The standard repair is to work with a multiple of the point that lies in the
     identity component at every bad prime, where the closed formula holds, and divide by its square.
  Then rerun those 7 fibers first, with known-answer tests on curves with known rational points.
  First step done for the covering curves: `tests/test_covering_qc_local_heights.py` samples q-adic
  points of X and computes each local-height difference independently (through a multiple in the
  identity component); on the covering curves of the 7 fibers (X_pm, and X_muv or X_puv where used,
  every bad prime) no sampled value fell outside the claimed sets, and the test does catch a set
  that is too small. The counterexample of the 2026-12-20 review was in `src/t2_qc.py`, a different
  routine. This is evidence only; step 2 still needs a proof, and step 1 is untouched.
- Lean checker: point operations on 64-bit words without the generic ring layer, and the shorter
  standard formulas, each proved equal to the current ones.
