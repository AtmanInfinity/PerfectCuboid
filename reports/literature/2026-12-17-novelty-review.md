# Novelty review of results R-001 to R-011

Date: 2026-12-17. Produced by Claude (Anthropic) with a web research tool; one claim (the
isogeny below) was checked by computation. This is a selective review, not an exhaustive
priority search.

## Summary

None of the results R-001 to R-011 is new in the sense of a first result. Most are
reproductions or independent re-formalizations of published work. The per-fiber table of
L(E3, 1) values for 101 ≤ m ≤ 150 (R-011) partly overlaps earlier aggregate computations; no
published per-fiber L-value table for that range was found.

| Results | Verdict | Earlier work |
| --- | --- | --- |
| R-001 to R-006 (Lean proofs of classical conditions) | Known; independent formalization | The conditions are classical (Kraitchik 1945; Sierpiński 1962; Korec 1992; Roberts 2010). Comparable Lean 4 formalizations: [yachi/lean-playground PR #3](https://github.com/yachi/lean-playground/pull/3) and [PR #5](https://github.com/yachi/lean-playground/pull/5) (October 2026). |
| R-007 (416 primitive Euler bricks, odd edge below 10⁶) | Reproduction | R. L. Rathbun, [arXiv:math/0111229](https://arxiv.org/abs/math/0111229) (2001). |
| R-008, R-010 (m ≤ 100: 359 and 468 fibers) | Reproduction | Peschmann, [arXiv:2604.28072](https://arxiv.org/abs/2604.28072); also reproduced in [drew2apps/perfect-cuboid-census](https://github.com/drew2apps/perfect-cuboid-census). |
| R-009, R-011 (101 ≤ m ≤ 150) | Partly overlapping | See below. |

## R-009 and R-011 in detail

- **Same curve as earlier work.** E3 is 2-isogenous over Q to the face-cuboid curve
  y² = x(x + (2mn)²)(x + (m² + n²)²), so the two have the same rank. This was checked here on
  200 random fibers: in every case the 2-isogenous image of E3 through (0, 0) is isomorphic to
  the face curve.
- **Same parameters as earlier work.** A fiber (m, n) corresponds to a face with edge ratio
  (m² − n²) : 2mn, the parametrization used by de Grey, Gibbs and Helm,
  [arXiv:2401.06784](https://arxiv.org/abs/2401.06784) (Geombinatorics, 2024). They applied a
  rank-zero exclusion test to all such ratios with p ≤ 1000 and report aggregate counts. Their
  printed curves EF3 and EF4 appear to contain a misprint, noted by the next source.
- **An unreviewed public audit** ([carrotRakko/perfect-cuboid-playground](https://github.com/carrotRakko/perfect-cuboid-playground),
  2026) ran 2-descent on this curve and four related curves for every face with p ≤ 200,
  reporting aggregate rates only.
- **Not found:** a published per-fiber list for 101 ≤ m ≤ 150, or any computation of
  L(E3, 1) for fibers with m > 100.

## Recent literature consulted

| Date | Work | Status |
| --- | --- | --- |
| Jan 2024 | de Grey, Gibbs, Helm, arXiv:2401.06784 | Peer reviewed (Geombinatorics) |
| Apr 2026 | Peschmann, arXiv:2604.09328 and arXiv:2604.28072 | Preprints |
| May 2026 | Peschmann, arXiv:2605.00573 | Preprint |
| Sep 2026 | Cipollini, arXiv:2609.14526 (all fibers with m ≤ 100) | Preprint |
| Oct 2026 | Asiryan, arXiv:2610.10643 | Preprint |
| Oct–Nov 2026 | yachi/lean-playground; drew2apps/perfect-cuboid-census | Unreviewed code |
| Dec 2026 | carrotRakko/perfect-cuboid-playground; Asiryan arXiv:2612.17510 | Unreviewed code; preprint |

## Searched

arXiv (math.NT, math.GM), the papers and repositories listed above, google-deepmind/formal-conjectures,
and public GitHub repositories found by searching "perfect cuboid", "Euler brick", "master tuple".

## Not checked

Mathlib, Isabelle AFP, Coq/Rocq, Metamath and HOL libraries; Lean Zulip and MathOverflow;
citation databases; the repositories renpe/euler-brick-obstructions, mrricky22/968-fibers and
nkc-daiki/perfect-cuboid-chabauty (not opened); the journal version of de Grey et al.
