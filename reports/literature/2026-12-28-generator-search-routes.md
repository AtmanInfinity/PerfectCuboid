---
kind: literature-review
title: Routes to generators of E_2b beyond the 4-descent the queue runs, without Magma
date: "2026-12-28"
baseline_commit: "33e618c"
agents:
  - Claude (Anthropic), model Claude Opus 5.5 (claude-opus-5-5), reasoning setting not shown in its interface; reading of two papers, generator searches in PARI/GP and ratpoints, and this report
status: COMPUTATIONAL
ledger_ids: []
search_log_updated: true
third_party_license_check: not-applicable
---

# Routes to generators of E_2b beyond 4-descent, without Magma

- **Date:** 2026-12-28
- **Baseline commit:** `33e618c` (census branch of cycle 30)
- **Question:** quadratic Chabauty on the genus-2 quotient H of the fiber curve
  (`docs/math/h-quotient-qc.md`) needs one generator of `E_2b` for each open fiber where `E_2a` and
  `E_2b` both have rank 1. Which routes could find those generators when the searches the project
  already runs miss them, and which of them work without Magma?
- **Sources read:** Fisher, "Higher descents on an elliptic curve with a rational 2-torsion point"
  [fisher2015], full text of arXiv `1509.03234v1`, Sections 1, 8, 9 and 10 (Sections 5 to 7 only through the outline in
  Section 1 and the summary at the end of Section 9); Fisher, "Finding rational
  points on elliptic curves using 6-descent and 12-descent" [fisher2008], full text of arXiv
  `0711.3774`, Section 1; the family-wide methods review of the same day
  (`2026-12-28-family-wide-exclusion-methods.md`, item 2).
- **Tools:** PARI/GP 2.19.1 [pari2191] through cypari2 [cypari2]; ratpoints 3.2.0 [ratpoints2026].
- A selective review of two papers, not a literature search.

## What the searches meet

The agents found 106 open fibers with `154 <= m <= 300` where the rank bounds of `E_2a` and `E_2b` are
both 1. `E_2a`'s generator comes from the known section `(0, UVW)`; `E_2b` needs a search. Its
conductor is large: 8.5e12 for `(32, 15)` and 6.0e23 for `(246, 161)`. Every such `E_2b` checked has
torsion `Z/8 x Z/2`, so full rational 2-torsion.

On these 106 curves, the PARI routes the agents ran first (ellrank at effort 1; ratpoints on reduced
second 2-isogeny descent quartics and on pruned 2-isogeny quartics, height bound 10^5) found one
generator, on `(246, 161)`, of canonical height 57.06; the other 105 went to the Magma queue. For
comparison, the generator of `(32, 15)`'s `E_2b` has height 44.80 and came from Magma. A second pass (ellrank at effort 3, the same quartics at 10^6,
two-coverings of the curve and its isogenous curves) is running; it had finished 2 curves at the
time of writing.

## Routes

1. **Magma 4-descent through the main run's queue.** In place (job `magma_job_01`, 105 curves).
   One generator per fiber completes an input to quadratic Chabauty on H.
2. **4-descent through 2-isogenies, in PARI.** Fisher [fisher2015, Sections 1 and 9] describes how to compute
   4-coverings of a curve with a rational 2-torsion point as intersections of two quadrics in P^3,
   using only conics over Q and quadric surfaces over Q, solved by Simon's algorithm, with no class
   group of a quartic field. PARI's `qfsolve` solves both. The repository already follows this
   tower in `src/fisher_2power_tower.py` (stages 1 to 3, the Section 9 quadric-surface step and a
   start on `C_4`). What is missing in PARI is the minimisation and reduction of the intersections
   of two quadrics, which Fisher takes from Cremona, Fisher and Stoll [fisher2015, Section 10], and a
   point search on them. Fisher's heuristic [fisher2008, Section 1] is that a point of logarithmic
   height `h` on E comes from a point of height about `h/(2n)` on an n-covering with small
   coefficients ("not a precise statement"), so on a reduced 4-covering `h/8`. This would repeat
   Magma's 4-descent without Magma; it is not a higher descent.
3. **8-descent.** For full rational 2-torsion, Fisher's sixth descent [fisher2015, Section 8] gives
   the rank bound of an 8-descent, through the Cassels-Tate pairing on 4-coverings. It produces no
   8-covering curve: Fisher states that `C_4` is the limit of the method, because going further needs
   conics over a degree-4 field [fisher2015, Section 9]. So 8-descent does not help the generator
   search here; the rank bounds of these curves are already 1.
4. **6- and 12-descent.** Fisher's method [fisher2008] needs a 3-descent, with the class group and
   units of the degree-8 algebra of the 3-division polynomial. At conductors of 1e13 to 1e24 that is
   out of reach of PARI's `bnfinit` in this run.
5. **Heegner points.** The cost grows with the square root of the conductor; out of reach at these
   conductors (the cycle-19 note in `src/generator_search.py` already dropped it as slower).

## Suggestion

Keep route 1. Route 2 is the one route that removes the dependence on Magma. It needs new code for
the reduction of quadric intersections and for a point search on them, and it should first be
checked on curves whose generators are known, such as `(32, 15)`'s `E_2b`.

## Limits

- Counts of the searches are interim and come from runs outside the repository; they change no
  fiber status.
- The search part of Fisher's examples (Section 10) and the reduction algorithm it cites were not
  read here; the claim that PARI lacks that reduction rests on PARI's function list, not on a search
  of other packages.
