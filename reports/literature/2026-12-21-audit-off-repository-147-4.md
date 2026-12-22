---
kind: external-audit
title: Partial audit of an off-repository quadratic Chabauty argument for fiber (147, 4)
date: 2026-12-21
baseline_commit: ad2c819
agents:
  - Claude (Anthropic), model Claude Opus 5.5, audit
status: CLAIMED-UNVERIFIED
ledger_ids: []
search_log_updated: true
third_party_license_check: not-applicable
---

# Partial audit: quadratic Chabauty for fiber (147, 4)

Date: 2026-12-21. By Claude (Anthropic), model Claude Opus 5.5. The argument was written by ChatGPT
(OpenAI), model Luna 6, reasoning Extra High, in an off-repository run ("Cycle 28" of its own
numbering, 2026-12-20), as part of this project. It is not in the ledger. This audit records what
has been checked and what has not; it does not establish the exclusion.

## The argument in brief

On the identity covering class, a perfect cuboid on the fiber gives T with
y_d² = T² + d² for d = U, V, W. The maps R_de = (T², T y_d y_e) send it to
E_de : y² = x(x + d²)(x + e²) for de = UW and VW. Both curves have rank 1. Bielliptic quadratic
Chabauty at p = 19 [bianchi2020], [bianchipadurariu2022], with a Mordell–Weil sieve
[bruinstoll2010], then leaves only the boundary points T = 0 and T = ∞. The argument states an
explicit lower bound n − 2 − 2⌊log₁₉ n⌋ for the valuation of every degree-n coefficient, which is
the kind of completeness bound the project's gate 4 requires
([code.md](../../docs/conventions/code.md)).

## Checked here

| Step | How | Result |
| --- | --- | --- |
| The maps land on E_UW, E_VW | y² = T²(T² + d²)(T² + e²) = (T y_d y_e)² | holds identically |
| Only the identity and infinity classes survive | `data/census/covering_m101_150.csv` (R-020) | other_classes = 0 |
| Ranks | PARI 2.19.1 `ellrank`, effort 3, on the minimal models | E_UW and E_VW rank exactly 1; E_UV rank 2 |
| p = 19 is good and ordinary for both curves | conductor and a₁₉ (4 and −4) | yes |
| Only the residue disks T = 0 and T = ∞ | all T in F₁₉ with every T² + d² a square | only T = 0 |
| Odd bad primes are multiplicative | gcd(U, W) = gcd(V, W) = 1, so at most two roots of each cubic meet at an odd prime | yes; the component correction −j(2e − j)/(2e) (twice the usual normalization) agrees in form with the standard formula for type I_{2e} |
| The saved computations reproduce | the author's checks rerun unchanged from a fresh copy: 96 finite-field witnesses, 48 local-height comparisons, the sieve (304 survivors, second coefficients 0 mod 19³), boundary series, 19-adic heights to O(19³⁰) | all pass |

## Not yet checked

1. **Bad-prime local heights as a set.** The 48 comparisons test the author's routine against an
   older routine from the same project, which had a known error at q = 17 on another fiber
   ([Cycle 14](../cycles/cycle-14.md)). The set of possible bad-prime contributions (288 target
   vectors) needs a check against a published method [bdhs2024] or a direct proof, including the
   2-adic part.
2. **The coefficient bound.** The formal-group and sigma-function estimate behind
   n − 2 − 2⌊log₁₉ n⌋, and its use in both boundary disks.
3. **The boundary-disk argument** that forces τ = 0 from 19-saturation and the sieve.
4. **Positive controls:** the same code on published bielliptic examples [bianchi2020].

Until these are done, (147, 4) stays open in this project's counts.
