---
kind: literature-review
title: Literature update for the open fibers (methods, new preprints, citation fixes)
date: 2026-12-21
baseline_commit: 0ccbced
agents:
  - Claude (Anthropic), model Claude Opus 5.5, literature check
status: COMPUTATIONAL
ledger_ids:
  - R-020
search_log_updated: true
third_party_license_check: unlicensed-cite-only-no-import
---

# Literature update for the open fibers

Date: 2026-12-21. Produced by Claude (Anthropic), model Claude Opus 5.5. A selective review made to
plan the next steps for the 128 open fibers with 101 ≤ m ≤ 150. It is not an exhaustive search.
Sources are cited by key from [`references.bib`](references.bib).

## Methods for the open fibers

- **Certified L-values.** A curve whose root number is +1 and whose L(E, 1) is proved non-zero has
  rank 0 by modularity [bcdt2001], Gross–Zagier [grosszagier1986] and Kolyvagin [kolyvagin1988].
  This project's evaluator (`src/lcert`, [certified L-values](../../docs/math/certified-l-values.md))
  bounds the whole series directly, so it does not depend on the Manin constant. A new preprint
  [chiliunie2026] claims to prove that the Manin constant of every optimal elliptic curve over Q is
  ±1; it is not peer reviewed, and its authors state that the proof was first obtained with AI
  assistance. It would matter only for the modular-symbols route to L(E, 1)/Ω, which this project
  does not use.
- **Higher descent.** PARI's `ellrank` already combines 2-descent with the 2-part of the Cassels
  pairing; by its documentation it cannot decide the rank when the Tate–Shafarevich group has
  elements of order 4. Fisher's higher descents on curves with a rational 2-torsion point
  [fisher2015] go further; Cipollini [cipollini2026] used them on his hardest fibers. The free Magma
  calculator, the only way to run them here, was offline on 2026-12-21 (cite [bosma1997] when it is
  used, and cross-check as `docs/conventions` requires).
- **Mordell–Weil sieve.** The sieve is Bruin and Stoll [bruinstoll2010] (LMS J. Comput. Math. 13,
  2010). Earlier project files cited their two-cover descent paper [bruinstoll2009] for it; the
  citations are corrected in this cycle.
- **Quadratic Chabauty with proved completeness.** Balakrishnan, Dogra, Müller, Tuitman and Vonk
  [bdmtv2023, §4] show how to find all roots of the quadratic Chabauty function from finitely many
  coefficients, given lower bounds on the valuations of all coefficients; local heights at bad
  primes are computed by Betts, Duque-Rosero, Hashimoto and Spelier [bdhs2024]. Cipollini
  [cipollini2026] states an explicit lower bound for all omitted coefficients of his series. These
  are the standards any future Chabauty result here must meet ([code.md](../../docs/conventions/code.md),
  "Gates before a fiber counts as excluded").

## New and recent preprints on perfect cuboids

- Asiryan [asiryan2026b] (arXiv:2610.10643) repairs a gap in a rank condition for perfect cuboids.
  It does not settle existence.
- Asiryan [asiryan2026c] (arXiv:2612.17510) gives a height bound for perfect cuboids that is
  conditional on unpublished and unreviewed results. It is far too large for a search and is cited
  only as conditional.
- In the literature searched we found no per-fiber results for m > 100 other than this project's.
  The results for m ≤ 100 [peschmann2026b], [cipollini2026] are preprints.

## Software licences

Bianchi's bielliptic quadratic Chabauty code and Cipollini's package [cipollinipkg2026] are cited
only: no code from them is used. Any reuse of other quadratic Chabauty code needs its licence
checked first.
