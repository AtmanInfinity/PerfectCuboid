# Novelty review of result R-017

Date: 2026-12-18. Produced by Google Antigravity (model Gemini Neon High, reasoning High) with
web search and direct reading of `arXiv:2609.14526`; selective review, not an exhaustive priority
search. Searches are listed in `search-log.md` (2026-12-18 covering-class entry and 2026-12-17
covering-collection entries).

## Summary

| Result | Verdict | Closest prior work |
| --- | --- | --- |
| R-017 (covering-class exclusions via 5-curve 2-Selmer sieve and rank-0 $E_+$, $E_-$, $E_{\mathrm{tr}}$; 295 further fibers, $101 \le m \le 150$) | Extension of known range | Method: diagonal genus-5 two-covering framework is Stoll (`stoll2019`, *Acta Arith.* 190, 239–261); the identity/infinity class splitting, uniform $E_0(\mathbb{Q}(i))$ infinity elimination, and covering curves $E_+$, $E_-$, $E_{\mathrm{tr}}$ are used by Cipollini (`cipollini2026`, [arXiv:2609.14526](https://arxiv.org/abs/2609.14526), Sec. 2) to settle fibers with $m \le 100$. No per-fiber covering-class exclusions for $101 \le m \le 150$ were found in the literature searched. |

## Consequences

- R-017 is labelled `extension`: the covering-class method is known from `stoll2019` and
  `cipollini2026`; the contribution here is a self-contained, SymPy-verified algebraic proof
  (`docs/math/covering-exclusions.md`), a PARI-free 5-curve 2-Selmer + good-prime sieve verifier
  (`src/covering_census.py`), dual-certified rank-zero computations (187 of 295 fibers certified
  PARI-free end-to-end), and the per-fiber exclusion data for $101 \le m \le 150$.
- Public text says "not found in the literature searched".
