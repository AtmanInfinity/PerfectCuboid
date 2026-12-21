# Formal review of R-017, R-018 and R-019

Started 2026-12-21T16:26-05:00. Reviewer: Claude (Anthropic), model Claude Opus 5.5, in claude.ai with
the Claude Science plugin (agent use of a Python/PARI/bash sandbox); reasoning setting not shown in the
interface. Custom instructions and conversation memory were active.

Target: the 53 files of `review-package-2026-12-20T0231Z.zip` (commit
7b5cb6de67613f27689ef81bda1d6f3be2c9c258, never pushed), overlaid on the public commit
2102b8f8428cf36ceb9b8d6072f41c8557f46856. All 53 files were opened. The mathematics in
`docs/math/covering-exclusions.md` and the code that implements it were read in full; the quadratic
Chabauty notes and code (`docs/math/covering-bielliptic-qc.md`, `src/covering_qc.py`, `src/t2_qc.py`)
were read in the parts used below. Every check was written for this review; no other agent's checking
scripts were run.

## Summary

| Result | Verdict | In one line |
| --- | --- | --- |
| R-017 | disputed | The trace curve in the code is a quadratic twist of the curve the proof needs. With the right curve, 292 fibers are excluded (251 of the 295 claimed, 44 claimed ones fall, 41 new ones). |
| R-018 | disputed | 20 of its 22 certified L-values are for the wrong (twisted) trace curve. The E₊ row (136,135) and the E₋ row (101,92) recompute exactly and stand. |
| R-019 | disputed | 4 of its 5 L-value rows have the same error; the E₋ row (145,48) recomputes and stands. The counterexample at q = 17 to the claimed local-height cancellation is confirmed, and the p-adic root step has no proof of completeness. Its 79 quadratic Chabauty exclusions are not established. |

With the corrections, the range 101 ≤ m ≤ 150 has **2,414 of 2,542 fibers excluded and 128 open**:
2,119 before R-017, 292 by the corrected R-017, and 3 by the E₊/E₋ L-values of R-018 and R-019. The total
happens to equal the earlier R-017 total, but the set of fibers differs. The count of 2,520 excluded and
22 open, and the list of 13 priority fibers built on it, should not be used.

## R-017

**What holds.** Checked with code written for this review:

- All polynomial identities of `covering-exclusions.md` §1, §3 and §4.1 used by the argument: the five
  half-points lie on their curves, the factorizations behind the 2-descent coordinates, the infinity
  identity S², the identity R², the C₊ quartic identity, and the map E± → C± (SymPy, exact).
- The five cross-curve relations and the C₋ square-class identity: tested at 2,232 and 666 random points
  over three finite fields; no failure. (A false square-class identity fails about half the time.)
- The local images at good primes (`good_prime_image`): 7,780 random 17-digit p-adic points on 25 random
  fibers, with T a unit, divisible by p and with a pole; every point's class lies in the computed image,
  and no class had odd valuation.
- The local images used for the Selmer groups are complete by construction: the routine stops only at
  the full dimension of E(Q_v)/2E(Q_v) (1 at R, 3 at 2, 2 at odd primes).
- E₊ and E₋ match the note. Recomputed with PARI over each isogeny class: torsion 8 on all 423 fibers,
  and the rank-zero flags agree with the stored ones on every fiber (0 disagreements).

**The error.** The proof (§4.2) needs the curve on which the Galois trace lands:

  E_tr : y² = (x + 8)(x − (8 − 8k))(x − (8 + 8k)),  k = W²/(UV).

I checked symbolically that the trace map lands exactly on this curve. The code
(`covering_curve_roots(..., "e_tr")`) uses instead Y² = X(X + (U − V)²)(X − (U + V)²). That curve has the
same j-invariant but is its quadratic twist by UV/8, which is never a square (it is a square times
2mn(m² − n²), excluded by Fermat). The note's claim that the two are isomorphic over Q is wrong.
For example on (101,4), the coded curve has rank 0 but the proof's curve has rank 1, so the exclusion
of (101,4) fails. Another agent's audit (cycle 22 of the off-repository runs) found the same twist.

**Corrected count.** Rerun on all 423 fibers with the proof's curve (`recheck_r017.py`, output
`r017_recheck.jsonl`, summary `r017_recheck_summary.csv`): all 423 fibers keep other_classes = 0;
E_tr has torsion 4 on all of them, rank 0 on 153, and an undecided rank on 69. A fiber is excluded when
E₊ or E₋ has rank 0 (torsion 8) or the proof's E_tr has rank 0 (torsion 4): **292 fibers**. Of the 295
claimed, 251 stand and 44 fall; 41 fibers not claimed are newly excluded.

**Limits of this check.** The covering-class reduction itself (the linear algebra of the sieve and
its Selmer groups) was checked by the tests above and by reading, not reimplemented. Rank upper bounds
are PARI's 2-descent bounds (`ellrank`), which are unconditional.

**Prior work.** The method is that of Cipollini [cipollini2026, §2], applied here to 101 ≤ m ≤ 150; the
diagonal genus-5 framework is Stoll's [stoll2019].

## R-018

The 22 certified rows are 20 on E_tr, one on E₊ ((136,135)) and one on E₋ ((101,92)). The 20 E_tr rows
compute L(E,1) for the twisted curve, so they say nothing about the proof's curve, whose conductor is
far larger. Their certificates are arithmetic facts about the wrong curve and must not be counted.
The E₊ and E₋ rows use the right curves. Recomputed on independently built curves
(`recheck_lvalues.py`, `lvalue_recheck.jsonl`): torsion 8, root number +1, and the same certified sums
(9.3298 on (136,135) and 4.0237 on (101,92), each far above tail plus rounding bounds below 1). Neither
fiber is excluded by the corrected R-017, so each adds one exclusion.

## R-019

- **L-values.** Of the five certified rows, four are on the twisted E_tr and fall. The E₋ row on
  (145,48) recomputes with the same sum (71.369, torsion 8, root number +1) and stands.
- **Local-height cancellation.** Recomputed independently (`counterexample_q17.py`): on (107,84), with
  q = 17 and T = 975, v₁₇(U² − V²) = 2, and T² + U², T² + V², T² + W² have even valuation and square unit
  part, so C(Q₁₇) has a point. On the minimal model of E_UV (Kodaira type I₄ at 17, Tamagawa number 4)
  the point (T², T·y_U·y_V) reduces to the singular point, so its local height has a nonzero component
  term. On E_VW (good reduction at 17) the corresponding height is 0. The cancellation asserted in
  Theorem 3.1(1) and coded in `src/t2_qc.py` therefore fails at primes dividing U² − V². This confirms
  the counterexample in the external review of 2026-12-20.
- **p-adic roots.** `roots_of_series` decides the roots of the truncated series after checking only its
  last three coefficients. Without a bound on all later coefficients, Strassmann's theorem does not
  apply, so the root set (and with it every exclusion) is not proved complete.
- **Verdict.** The 53 covering and 26 unified quadratic Chabauty exclusions are not established. The
  14 unified rows that use E_UV or E_A meet the failed case directly. The others rely on unproved steps.
  Cipollini's treatment [cipollini2026, §3] keeps every possible bad-prime correction instead of
  cancelling them; a rerun on that basis is the way to recover these fibers.

## The 13 priority fibers

The list of 13 fibers comes from off-repository work that starts from the claimed 22 open fibers and
adds conditional arguments of its own. Since the 22 rest on the errors above, the list is not a
statement about the census. None of the 13 is excluded by the corrected R-017; all 13 remain among the
128 open fibers.

## Files

- `recheck_r017.py`, `r017_recheck.jsonl`, `r017_recheck_summary.csv`: corrected R-017.
- `recheck_lvalues.py`, `lvalue_recheck.jsonl`: the three E₊/E₋ L-values.
- `counterexample_q17.py`: the q = 17 counterexample.
- `open_m101_150_after_review.csv`: the 128 fibers left open after the corrections.
- `review-response.json`: verdicts in the project's review schema.
- `identities.py`, `finite_field_checks.py`, `local_image_sampling.py`: the checks of R-017's algebra
  and local images.

## Software

PARI/GP 2.19.1 [pari2191] through cypari2 2.2.9 [cypari2], Python 3.13, SymPy 1.14.0.

## Sources

- [cipollini2026] Ricky Cipollini, Elimination of René Peschmann's 968 Remaining Hard Fibers for the
  Perfect Cuboid Problem, 2026, arXiv:2609.14526v1, §§2–3, read 2026-12-21.
- [stoll2019] Michael Stoll, Diagonal genus 5 curves, elliptic curves over Q(t), and rational
  diophantine quintuples, Acta Arith. 190 (2019), DOI 10.4064/aa180416-4-10; abstract only.
- [pari2191] The PARI Group, PARI/GP version 2.19.1, Univ. Bordeaux.
- [cypari2] cypari2 2.2.9, https://github.com/sagemath/cypari2.
