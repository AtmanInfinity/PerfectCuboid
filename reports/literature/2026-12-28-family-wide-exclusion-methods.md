---
kind: literature-review
title: Methods that could settle many fibers or curves at once, ranked for the 2-300 census
date: "2026-12-28"
baseline_commit: "a6723e3"
agents:
  - Claude (Anthropic), model Claude Opus 5.5 (claude-opus-5-5), reasoning setting not shown in its interface; literature search, two small PARI/GP checks and this report
status: COMPUTATIONAL
ledger_ids: []
search_log_updated: true
third_party_license_check: open-license-verified
---

# Methods that could settle many fibers or curves at once

- **Date:** 2026-12-28
- **Baseline commit:** `a6723e3` (`main` at `58ea256` plus the corrections of the same day)
- **Question:** which methods, from any field, could rule out many fibers `(m, n)` or many of their
  curves at once, by using structure the fibers or curves share, or by making the numbers smaller?
  The census covers `2 <= m <= 300`; at the start of the current cycle 662 fibers with
  `101 <= m <= 300` were open, besides `(32, 15)` (open) and `(65, 12)` (conditional) below 101.
- **Tools:** OpenAlex, alphaXiv and web search; Python 3.13 with cypari2 and PARI/GP 2.19.1
  [pari2191, cypari2] for the two checks in the last section.
- A selective review, not an exhaustive search. Every source below was read for what it is cited
  for; where only an abstract or an index record was read, the text says so.

## In plain words

Most of what can be shared across fibers is already used: one 2-descent per curve, the five curves
of a fiber tied together in one Selmer computation, the covering curves, and the root-number
triage. The census itself shows that four of the five curve families have no point that works
for every fiber at once; the fifth has one, which the project already knows, and it helps only by
making that curve's generator free.

Three ideas look worth trying for the open fibers. First, each fiber's curve has three
genus-3 quotients, each built from three of its five elliptic curves at once; a newer form of
quadratic Chabauty works on them in cases where the pair method now in use cannot. Second, the
search for generators, which is what currently holds most open fibers back, can use higher
descents that shrink the numbers to be searched; their author tested them on curves of exactly the
shape this census uses. Third, for fibers where two of the curves turn out to be the same up to
isogeny, an older and much cheaper method (Dem'yanenko–Manin) bounds every point directly.

For ruling out infinitely many fibers at once, the best route found is the matrix form of
2-descent (Monsky matrices), which turns the descents this project already runs into theorems about
whole families of fibers.

## What the project already has (not researched again)

Read first: `references.bib`, `search-log.md`, the novelty reviews, `results/ledger.json`,
`docs/methods.md`, `docs/math/` and the current cycle's hand-off notes.

| Shared structure | How the project already uses it | Where |
| --- | --- | --- |
| All curves have full rational 2-torsion | 2-descent, PARI `ellrank` with the Cassels–Tate pairing of [fisher2022] | R-013, R-023 |
| The five curves of one fiber | One coupled F2-affine 2-Selmer system across the five curves | `docs/math/covering-exclusions.md` §1–2, R-020 |
| Isogenous curves | Rank on the smallest descent bound in the isogeny class | R-015, R-024 |
| Covering curves over a fixed field | `E_0` over Q(i) and the trace curve, the same for every fiber | `src/covering_census.py`, [cipollini2026] |
| Pairs of rank-1 quotients | Bielliptic genus-2 quadratic Chabauty with sieve | R-032, R-034, R-042 |
| Root numbers | Parity triage by p-parity [dokchitser2010] | `docs/math/parity-triage.md` |
| Higher 2-power descent | Fisher's descents [fisher2015] for `(65, 12)` | current cycle |

Also already known and recorded: uniform finiteness bounds do not settle a fiber
(`2026-12-24-conditional-finiteness-and-atg.md`); `Br_1(S)/Br(Q) = 0` for the cuboid surface
(`2026-12-26-block-universe-and-lorentz-geometry.md`).

## Ranked methods

Ranked by expected payoff for this census (open fibers first, then infinite families).

| Rank | Method | Settles | Cost | Used here? |
| --- | --- | --- | --- | --- |
| 1 | Geometric quadratic Chabauty on the three genus-3 quotients of the fiber curve | open fibers where three quotients have total rank at most 4 | high: new code, generators, Magma or a port | no |
| 2 | 6-, 8- and 12-descent to find generators of large height | unblocks covering QC and method 1 | medium: Magma, class groups of degree-8 fields | no (2-covers and 4-descent only) |
| 3 | Dem'yanenko–Manin on fibers whose curves coincide up to isogeny | those fibers, cheaply | low | no |
| 4 | Monsky-matrix 2-descent in families | infinitely many fibers (no census change) | medium: mathematics, then Lean | no |
| 5 | Root-number formulas in families | triage of whole residue classes | low | per curve only |
| 6 | Average polynomial time Frobenius traces | faster large L-value jobs, if any | low to try | no |
| 7 | Rank prediction by machine learning | ordering only | low | no |

### 1. Geometric quadratic Chabauty on the genus-3 quotients

- **What it is.** Quadratic Chabauty finds a finite set of p-adic points containing all rational
  points of a curve of genus g whose Jacobian has Mordell–Weil rank r and Néron–Severi rank ρ, when
  `r < g + ρ − 1`. Edixhoven and Lido give a geometric form that uses only line bundles on the
  Jacobian and integral models [edixhovenlido2023]; Duque-Rosero, Hashimoto and Spelier turn it into
  algorithms with p-adic heights and Coleman integrals, prove that its point set is contained in the
  set of the cohomological method, and state that the heights are at present algorithmic only for
  hyperelliptic curves [duquerosero2023, Thm A, Alg. 7.1, Rem. 7.3]. Their Magma code is public under
  the MIT licence (`github.com/sachihashimoto/geo-quad-chab`, read 2026-12-28; it needs a full
  Magma installation and an endomorphisms package).
- **How it applies here.** The fiber curve `C_{U,V,W}` (`docs/math/covering-exclusions.md` §1) has
  the involutions that change the signs of `y_U`, `y_V`, `y_W`. The product of two of these sign
  changes has no fixed points, so by Riemann–Hurwitz its quotient has genus 3. Keeping `y_W` gives
  `D_W: y_W^2 = T^2 + W^2, z^2 = (T^2 + U^2)(T^2 + V^2)`, a double cover of a conic branched at 8
  points, hence hyperelliptic of genus 3; `D_U` and `D_V` are defined the same way. The check in
  the last section found, on five fibers, `Jac(D_W) ~ E_UV × E_A × E_B`, `Jac(D_U) ~ E_VW × E_A × E_B`
  and `Jac(D_V) ~ E_UW × E_A × E_B`. `D_U` has the same three factors as Peschmann's curve `H_{m,n}`
  [peschmann2026b] (see `2026-12-25-peschmann-2604-28072-audit.md` §3), which he used only with
  torsion arguments. With three factors that are not isogenous over Q, ρ = 3 and the condition is
  `r <= 4`, so one curve with rank 2 can be carried, which the bielliptic genus-2 method in use
  (`r = 2`, both quotients rank 1) cannot do. Where two factors are isogenous over Q, ρ is larger
  and the condition is weaker. A rational point on `C` gives one on each `D_X`, so finding all
  rational points of one `D_X` settles the fiber.
- **Which fibers.** Among the 662 open fibers with `m > 100`, 184 have some `D_X` whose three rank upper bounds sum
  to at most 4 (68 to 3, 116 to 4); 317 lack a recorded bound for at least one of the five curves,
  so the true count is at least 184 (last section).
- **Cost and obstacle.** New code: the cohomological form on hyperelliptic curves is closer to what
  `src/covering_qc_proved.py` and the bad-prime local heights [bdhs2024] already do than the
  geometric form is. Generators are needed for all three factors (the same generators serve all
  three `D_X` and the covering QC); for `E_A` the section `(0, UVW)` gives one after saturation
  when its rank is 1 (see "Methods screened out"). The published code needs full Magma, which this project cannot
  run (the free calculator stops at 300 s).
- **Not used here.** No use of quadratic Chabauty on genus-3 quotients of cuboid fibers was found.

### 2. Higher descents to find generators

- **What it is.** Fisher combines 3- and 4-coverings into 12-coverings (and 2- and 3-coverings
  into 6-coverings); a point of logarithmic height h on E is expected at about `h/(2n)` on an
  n-covering, and with 12-descent he expects to reach height about 600 [fisher2008, §1, §6]. Only
  the found point matters, so the class-group step of 3-descent need not be rigorous [fisher2008,
  §1]. His first example is `y^2 = x(x + (N+2)^2)(x + (N−2)^2)`, the same shape as this project's
  curves, where 6-descent found a generator of height 308.94 for `N = 809` after 4-descent and
  Heegner points had failed [fisher2008, §7.1].
- **How it applies here.** The generator search of the current cycle (2-covers with `ratpoints`,
  4-descent when Magma answers) is the main thing holding the covering QC back. One generator of
  `E_A` or `E_B` is used by every route that involves that curve.
- **Cost and obstacle.** Magma (`ThreeDescent`, `FourDescent`, the 6- and 12-descent code of the
  paper); the 3-descent needs the class group of a degree-8 field, which took "a couple of hours"
  in Fisher's example [fisher2008, §7.1], beyond the calculator's 300 s. `src/generator_search.py`
  records that `ThreeDescent` was dropped in cycle 19 for this reason. 8-descent (Stamminger's
  thesis, as reported in [fisher2008, §1]) is a 2-power descent, so it should need no cubic
  fields (an inference, not checked) and may fit better.
- **Used here.** No; 2-covers and 4-descent only.

### 3. Dem'yanenko–Manin where curves coincide

- **What it is.** If a curve has m independent maps to one elliptic curve E with rank E(Q) < m,
  the heights of its rational points are bounded effectively and the points are found by a finite
  search. Hernandez applies it to genus-3 hyperelliptic curves with Jacobian `E_a × E_a × E'` and
  rank `E_a` = 1, where Chabauty–Coleman does not apply; the final search took under 3 seconds on
  the free Magma calculator [hernandez2026, Thm 2.3, §5]. (The method's original sources are cited
  there; they were not read for this report.)
- **How it applies here.** Only where two of a fiber's curves are isogenous over Q, so that `C`
  (or a `D_X`) has two independent maps to the same curve. The current cycle is counting such
  coincidences; this method is the natural use of that count. When the common curve has rank 1, no
  p-adic work is needed.
- **Cost and obstacle.** Low, but it applies to few fibers; a height-difference bound like
  [hernandez2026, Thm 5.5] has to be worked out for the cuboid maps.
- **Used here.** No.

### 4. Monsky matrices: theorems for infinite families

- **What it is.** For curves with full 2-torsion, the local conditions of 2-descent are Legendre
  symbols among the primes dividing the coefficients, so the 2-Selmer rank is the corank of an F2
  matrix. Das, De and Mondal prove rank 0 for infinite families of `y^2 = x^3 + Dx` by such
  matrices [das2026, Thms A–E]; Das and Mondal do the same for congruent numbers (abstract read)
  [dasmondal2026]; Mokrani's thesis generalises Monsky matrices to every elliptic curve with a
  Legendre form over Q (abstract read; the thesis itself could not be opened here) [mokrani2020].
  A Zenodo preprint written with AI assistance and not refereed certifies rank 0 on a dense family
  of fibers of the rational-distance problem for the unit square with two binary matrices
  (abstract read) [chou2026].
- **How it applies here.** Every factor curve `Y^2 = X(X + A^2)(X + B^2)` has a Legendre form, and
  its matrix is built from the primes of `m`, `n`, `m ± n`, `m^2 + n^2` and the other factors of
  `U ± V`. The five-curve coupled system of R-020 is already an F2-linear system, so a matrix
  version of it would be specific to cuboids. The result would be statements of the form "no
  perfect cuboid lies on any fiber whose prime factors satisfy P", which is direction 2 of
  `docs/program.md`. The census data (fibers settled by 2-descent) gives the patterns to try,
  and `tools/pattern_scan.py` already looks for them. Legendre symbols and F2 rank suit Lean.
- **Cost and obstacle.** It settles no open fiber of the census, because the fibers it covers are
  the ones 2-descent already settles; the work is mathematics, not computation.
- **Used here.** No family theorem yet; [das2026] is in the bibliography but treats another family.

### 5. Root numbers in families

Results on how the root number varies across a family of elliptic curves (abstract read)
[desjardins2019], made explicit for these families, would give the parity triage of `docs/math/parity-triage.md` for whole residue classes of `(m, n)`
in one step, and statements such as "on these classes this curve has odd rank". Speed and
insight only; the per-curve triage already gives the same answers in the census.

### 6. Frobenius traces in average polynomial time

The curves `y^2 = −x(x − 1)(x − t)` are the hypergeometric motive with parameters
`(1/2, 1/2), (0, 0)` [costa2020, Ex. 2.15], and Costa, Kedlaya and Roe compute the traces mod p for
all `p <= X` in time `O(X log^3 X)` for one parameter value [costa2020, Thm 5.26], with code at
`github.com/edgarcosta/amortizedHGM` (licence not checked). Their timing table (857 s at
`X = 2^25` for a degree-4 motive) does not suggest a gain over `smalljac` for the remaining large
L-value jobs; worth one benchmark at most. The physics link (hypergeometric motives in mirror
symmetry, [costa2020, §1]) is the only connection to another field found that bears on the census.

### 7. Rank prediction

Neural networks trained on Frobenius traces classify ranks of elliptic curves (from the title and
index record) [kazalicki2023]. They could order the work queue, never settle a fiber; parked with
the other heuristics in `docs/methods.md`.

## Methods screened out

- **Sections of the elliptic surfaces.** Each factor family is an elliptic surface over the
  line of `t = n/m`; a section of infinite order would give a point on every fiber at once. The
  census has members with rank bound 0 for `E_UV`, `E_UW`, `E_VW` and `E_2b` (3,418, 3,747, 1,368
  and 2,779 fiber rows in `pair_census` and `e2_census`), so by the specialization theorem these
  four families have generic rank 0. `E_A` (`E_2a`) is the exception: it has the section `(0, UVW)`,
  of infinite order on every fiber checked (`docs/math/face-exclusion.md`; again on ten fibers up to
  `m = 300` here), and none of its rank bounds is 0. That section cannot exclude anything, but it
  makes `E_A`'s generator free (saturate `(0, UVW)`) wherever method 1 or the covering QC needs it.
  Other sections can exist only on thin sub-families.
- **Uniform bounds.** Uniform and quantitative bounds on the number of points (used for example in
  [asiryan2026f]) do not show that a fiber has no cuboid.
- **Statistics of Selmer groups and murmurations.** Density results, not exclusions.
- **Brauer–Manin on the surface.** Already recorded as giving nothing.
- **Coding theory, combinatorics, physics, computer science.** No method found that bears on the
  problem beyond the F2 linear algebra already used (R-020), remainder trees (item 6) and
  machine-learning ordering (item 7).

## Access and tools

- The published geometric QC code and higher descents need full Magma; the free calculator's 300 s
  limit is the obstacle, not the network.
- `umontreal.scholaris.ca` (Mokrani's thesis) refused the fetch; adding it would allow reading it.
- The GitHub API is limited to attached repositories here; licences of other repositories were
  read from their web pages.

## The two checks

Both are one-off checks, not repository code; their scripts are kept with the patch.

1. **Factors of the genus-3 quotients.** For `(m, n)` in (2, 1), (3, 2), (4, 1), (5, 2), (101, 10),
   PARI's `ellfromeqn` gave the Jacobians of the three genus-1 quotients of each `D_X`; their `a_p`
   for primes below 300 of good reduction were compared with those of the five factor curves.
   Equal traces up to 300 show the isogeny only heuristically; the pattern held for all three `D_X`
   on all five fibers. The same check showed `E_A` with the traces of `E_UV^(−1)`: the shift
   `X -> X − W^2` takes `E_A` to `Y^2 = X(X − U^2)(X − V^2)`, the (−1)-twist of `E_UV`.
2. **Which open fibers qualify for method 1.** For each fiber in the current cycle's open lists,
   the rank upper bounds of `E_UV`, `E_UW`, `E_VW` (`data/census/pair_census_*.csv`) and of
   `E_2a`, `E_2b` (`data/census/e2_census*.csv`) were summed for each `D_X`; the smallest sum was
   at most 4 for 184 of the 662 fibers.

## Limits

- No fiber is settled by anything in this report; no ledger result changes.
- The genus-3 decompositions rest on matching traces, not on a proof; a proof (explicit maps and
  Kani–Rosen) is the first step of method 1.
- Payoff estimates are judgements. Sources marked "abstract read" were not checked further.
