# Review of six ledger claims at `58ea256`, and of the review package that asked for it

- **Package reviewed:** `review-package-2026-12-28T0312Z.zip` [atmaninfinity2026] (SHA-256
  `d22c10eca8ac80ebe2591cfae269eb1335a27157c1ee3e16c00391e2e6b49baf`), repository
  https://github.com/AtmanInfinity/PerfectCuboid at commit `58ea256a7cde124e466df59245f7940d5d6d5869`.
- **Claims:** R-005, R-035, R-037, R-044, R-045 and R-046.
- **Started:** 2026-12-28 03:28 UTC. **Finished:** 2026-12-28 03:53 UTC (the same time as in the ZIP's name).

## 1. How this review was run

- **Product and mode:** Claude (Anthropic), in Claude Duet, as an agent: a task thread with a
  cloud shell.
- **Model:** Claude Opus 5.5, identifier `claude-opus-5-5[1m]` (the session's model setting). The
  model's release date is not shown.
- **Reasoning or effort setting:** "high", the effort level that the session settings show.
- **Tools:** code execution (bash, Python, git, Lean's `lake`), file reading, one web search and
  one web page read, and the OpenAlex reference resolver.
- **Outside context:** project instructions and memory were active. The reviewer also had its own
  earlier work on this repository in context: an audit of `58ea256` and a patch on top of it, both
  made before this package arrived. That earlier audit is mentioned below only where it bears on a
  claim, and is labelled as such. The package's author had no access to that work.
- **Versions used:** Python 3.13.18; cypari2 2.2.9 with PARI/GP 2.19.1 [pari2026, cypari2-2026];
  pytest 9.1.1, SymPy 1.14.0 [sympy2026] and jsonschema 4.26.0; Lean 4.37.0 (commit `8ace68f`,
  as `lean/lean-toolchain` pins it) and Mathlib at `863b4fa`, as `lean/lakefile.toml` pins it
  [lean2026, mathlib2026]. These are the versions the repository pins.
- **What was run from where:** every program ran from a checkout of `58ea256` made from the
  repository's own history (a Git worktree), after checking that the package's bundle has the same
  commit and tree (section 3). Nothing was run from the package's own files.
- **Independence:** the scripts in `scripts/` were written for this review and use their own curve
  models. The reruns of `src/covering_qc_proved.py` and `src/verify_ratio_certificates.py` use the
  repository's code: they are reproductions, not independent checks, and are marked so.

## 2. Verdicts

| Claim | Verdict | In short |
| --- | --- | --- |
| R-005 | confirmed | Lean statements match; kernel-checked with standard axioms; a residue count reproduces each prime's conclusion and shows it is the most the mod-p method gives |
| R-035 | confirmed | Fiber counts and lists add up; samples of the E_2b, pair and isogeny stages agree; 18 of 37 modelled L-values agree numerically |
| R-037 | confirmed | The 48 removed fibers are the ones named; all 43 QC rows reproduce identically; all 39 generators are on their curves with infinite order |
| R-044 | confirmed | Both excluding rows reproduce identically |
| R-045 | confirmed | All five excluding rows reproduce identically; its 24 remaining fibers include `(32, 15)` |
| R-046 | confirmed | Rank 0 and torsion of order 8 recomputed independently on all eight ratios; the reduction checked symbolically |

### R-005: divisibility by 7, 13, 17, 19, 29 and 37

- **Lean statements, read in full:** `lean/PerfectCuboid/Div7.lean`, `Div13.lean`, `Div17.lean`,
  `Div19.lean`, `Div29.lean` and `Div37.lean` (also `Div3`, `Div5` and `Div11`). Each defines
  `IsPerfectCuboid a b c d e f g` over `Nat` as `0 < a ∧ 0 < b ∧ 0 < c` together with the four
  equations `a²+b²=d²`, `a²+c²=e²`, `b²+c²=f²` and `a²+b²+c²=g²`. The definition is the same in all
  nine files. The conclusions are:
  - `cuboid_dvd_7` and `cuboid_dvd_19`: `p ∣ a ∨ p ∣ b ∨ p ∣ c`;
  - `cuboid_dvd_13`: `13 ∣ a ∨ 13 ∣ b ∨ 13 ∣ c ∨ 13 ∣ g`;
  - `cuboid_dvd_17`, `cuboid_dvd_29` and `cuboid_dvd_37`: `p` divides one of `a, b, c, d, e, f, g`.

  These are exactly the claim. The only assumptions are positive edges and the four equations, with
  no primitivity.
- **Kernel check:** `lake build` of `lean/` with the pinned toolchain and Mathlib: 4,241 jobs, no
  errors. Every `cuboid_dvd_*` theorem depends only on `propext`, `Classical.choice` and
  `Quot.sound` (`outputs/lean_axioms.txt`). The build ran on a tree whose `lean/` folder has the
  same Git tree id as `58ea256` (`52f0808`).
- **Independent check:** `scripts/r005_residues.py` lists every residue triple `(a, b, c)` mod p for
  which the four sums are squares mod p. The results are in `outputs/r005_residues.json`.
  - For 7 and 19, every such triple has an edge `≡ 0`.
  - For 13, every triple has an edge or `g ≡ 0`, but `(1, 3, 4)` has no edge `≡ 0`.
  - For 17, 29 and 37, every triple has one of the seven lengths `≡ 0`, but `(1, 1, 4)`,
    `(1, 8, 9)` and `(1, 6, 8)` have neither an edge nor `g ≡ 0`.
  - For 23, 31, 41 and 43, no such statement holds.

  So the claim states what the mod-p argument gives for each prime, and no more.
- **Prior work:** the list "one edge divisible by 7, … 19; one edge or the space diagonal by 13;
  one edge, face diagonal or space diagonal by 17, 29 and 37" is in [wikipedia2026] (page
  "Euler brick", section on perfect cuboids). That page attributes it to [kraitchik1945]. This
  attribution is second-hand: Kraitchik's paper was not read. Only its record was checked in
  OpenAlex (W7248240452, zbMATH Open). The ledger's scope note names Lean formalizations in
  [yachi2026]. These were not read either, so this too is second-hand.
- **Citation finding:** the ledger's source for R-005 is the free text "M. Kraitchik, Scripta Math.
  11 (1945)". `reports/literature/references.bib` has no entry for it, although an earlier review
  in `reports/reviews/` cites it as `[kraitchik1945]`. Under `docs/conventions/writing.md` it
  should be a keyed entry.

### R-035: 1,134 more fibers with m ≤ 100 re-proved

- **Counts and lists:** recomputed in `scripts/census_sets.py` (`outputs/census_sets.txt`).
  - The fibers with `m ≤ 100`, `gcd(m, n) = 1` and `m − n` odd number exactly 2,040.
  - Each job list is a subset of the one before it: `e3` (1,213) ⊂ `isogeny` (351) ⊂ `r035` (79).
  - The removals are 827, then 862, then 272 = 234 + 38. That gives 862 + 234 + 38 = 1,134 and
    2,040 − 79 = 1,961, as stated.
- **E_2b stage, own model:** the model is `Y² = (X + V²W²)(X + U²W²)(X + U²V²)`. On a random sample
  of 40 fibers marked `excluded_by = e2b` in `data/census/e2_census_m2_100.csv` (seed 1),
  torsion, conductor and `ellrank` bounds equal the stored values in every row. Every row has rank
  0, with torsion `Z/2 × Z/8`. On 15 fibers not marked, the values also equal the stored ones, and
  none has rank upper bound 0 (`outputs/census_pari.jsonl`).
- **Pair stage, own model:** the model is `Y² = X(X − (A+B)²)(X − (A−B)²)`. It was checked to be
  isomorphic over Q to PARI's Jacobian of `z² = (t²+A²)(t²+B²)` on three cases. On a random sample
  of 30 excluded rows of `data/census/pair_census_m2_100.csv` (seed 2), the excluding pair has rank
  upper bound 0, and its stored torsion and conductor agree (30 of 30).
- **Isogeny stage, own model:** on a random sample of 20 rows with `rank0 = True` in
  `data/census/isogeny_rank_m2_100.csv`, `ellisomat` gives the stored class size in all 20. Some
  curve in each class has `ellrank` upper bound 0 (`outputs/pair_iso.jsonl`).
- **Certified L-values:** 39 certified curves in `data/lvalues/lcert_r035_batch1_m2_100.csv` (and
  5 in `lcert_r037_batch2_m2_100.csv`).
  - Own models exist for 37 of them. All 37 have the stored conductor and root number +1, and
    2-descent alone leaves them undecided (`ellrank` = `[0, 2]`), which is why L-values are needed.
  - For the 18 with the smallest conductors, PARI's `ellL1` agrees with the stored partial sums S
    to a relative difference of at most 2 × 10⁻⁶ (`outputs/lvals.jsonl`). This is a numerical
    cross-check, not a certificate.
  - The other 19 have conductors from 3 × 10¹⁴ to 7 × 10¹⁷, too large for `ellL1` in the time
    here. For them, only the repository's own exact-bound recheck was run:
    `tests/test_lcert_exact_bounds.py`, which passes. That is a reproduction.
  - Seven certified curves are covering curves (`e_plus`, `e_minus`), which these scripts do not
    model.
- **Repository tests (reproduction):** `tests/test_r035_counts.py`, `test_r037_counts.py`,
  `test_r044_counts.py`, `test_r045_counts.py` and `test_lcert_exact_bounds.py`: 22 passed.
- **Not checked:** the E3 stage (R-008, R-010), the covering-census stage, and the statement that
  the stages were run on two machines with identical tables.
- **Prior work:** the ledger says that every one of these fibers is settled in [peschmann2026a],
  [peschmann2026b], [peschmann2026c] and [cipollini2026]. Their records were checked in OpenAlex
  (all four exist, with the titles cited). Their contents were not read: second-hand.

### R-037: 48 more fibers by certified L-values and covering-curve QC

- **The removed fibers:** the 48 fibers that R-037 removes from `undecided_after_r035` are listed
  in `outputs/census_sets.txt`. They include the five L-value fibers that R-037 names: `(65, 48)`,
  `(69, 22)`, `(74, 3)`, `(86, 9)` and `(97, 24)`.
- **Those five E_2b curves:** conductor and root number +1 agree with the stored values. 2-descent
  is undecided, as above.
- **Reproduction:** all 43 excluding rows of `data/census/covering_qc_proved_m2_100.csv` were rerun
  with `src/covering_qc_proved.py --candidates` and the inputs that `docs/reproduce.md` lists. All 43
  are excluded with `final_surv = 0`, and every field equals the stored row except the run time
  (`outputs/cqp_r037_rerun.csv`).
- **Generators, own script:** all 39 points in `data/census/generators_m2_100.csv` lie on their
  stated curves, have infinite order, and have the stored canonical height
  (`outputs/gens.jsonl`).
- **Not checked:** the bad-prime local sets (`covering_qc_localsets_m2_100.jsonl`) and the
  `other_classes = 0` guard, which were checked only by the repository's own test.
- **Prior work:** [peschmann2026a]–[peschmann2026c] and [cipollini2026], second-hand, as for R-035.

### R-044: (64, 49) and (67, 66) by deeper primes

- **Reproduction:** both excluding rows were rerun:
  - `(64, 49)`, `X_puv`, `p = 59`;
  - `(67, 66)`, `X_muv`, `p = 107`.

  Both have `final_surv = 0`, and every field except run time equals
  `data/census/covering_qc_proved_c24_m2_100.csv` (`outputs/cqp_c24_rerun.csv`). The job and
  open-fiber lists `docs/reproduce.md` names were used, restricted to these two rows.
- **Count:** 31 − 2 = 29, with the two named fibers removed.
- **Prior work:** [cipollini2026], second-hand.

### R-045: five fibers by covering-curve QC

- **Reproduction:** all five rows were rerun exactly as `docs/reproduce.md` gives the command. All
  are excluded with `final_surv = 0`, and every field except run time equals
  `data/census/covering_qc_proved_c25_m2_100.csv` (`outputs/cqp_c25_rerun.csv`), including
  `ell_max = 20001` for `(83, 54)`.
- **Generators:** the three Magma-derived points in `generators_c25_m2_100.csv` are on their curves
  with infinite order (own script).
- **Count:** 29 − 5 = 24. The 24 are exactly `data/census/not_reproved_m2_100.csv`.
- **Context, outside the claim:** at `58ea256`, `tools/build_status.py` marks 23 of those 24 as
  settled by later Cycle 27 runs (`cross_qc_c27`, `t2_qc_c27`, `cross_2b_qc_c27`), and only
  `(65, 12)` as open. No ledger record of the request covers those runs.
  - `(32, 15)` is counted through `cross_2b_qc_c27`, which reads
    `data/census/cross_qc_e2b_c27_32_15_m2_100.csv`.
  - The reviewer's earlier audit of `58ea256` found that no code in `src/` writes that mode:
    `src/cross_qc.py` pairs `e2b` only with `uw`, `vw` and `uv`.
  - So the public `2,039 / 2,040` at `58ea256` counts one fiber that no code reproduces. R-045
    itself counts `(32, 15)` as not reproved, and is correct.
  - `(65, 12)` has only a Magma-conditional re-proof: the `_magma` tests in `src/fiber_status.py`
    are marked CONDITIONAL.
- **Prior work:** [cipollini2026], second-hand.

### R-046: eight opposite-edge ratios

- **Reduction, checked symbolically with SymPy:**
  - `Z(Z+(L−K)²)(Z+(L+K)²) = Z(Z² + (4K²+2H²)Z + H⁴)` when `H² + K² = L²`.
  - With `Z = H²s²` and `R = K·H²·s·Y_b`, the face condition `Y_b² = 4s² + (H/K)²(1+s²)²` becomes
    `R² = Z(Z² + (4K²+2H²)Z + H⁴)`.
  - So `0 < s < 1` gives `0 < Z < H²` with `Z/H²` a square. The parametrization of
    `reports/literature/2026-12-26-opposite-edge-certificates.md`
    was read for this.
- **Independent PARI checks on the eight ratios** (`scripts/r046_pari.py`,
  `outputs/r046_pari.jsonl`):
  - `ellrank` gives `[0, 0]`, an unconditional 2-descent upper bound of 0. `ellanalyticrank`
    gives 0.
  - `elltors` gives `Z/4 × Z/2`, of order 8.
  - Two good-prime point counts, computed here, have gcd 8.
  - The eight listed torsion points are on the curve, and none has `0 < Z < H²`.
  - So no positive perfect cuboid has any of these eight ratios `c : d : g`, as claimed.
- **Reproduction:** `src/verify_ratio_certificates.py --directory data/opposite_edge` verifies all
  11 certificates. Its output equals `data/opposite_edge/verifier_summary.json` byte for byte, and
  `tests/test_opposite_edge_certificates.py` passes.
- **Lean:** `opposite_identity`, `factor`, `family_identity`, `generator_15` and `generator_32`
  depend only on the standard axioms.
- **Rank-one ratios:** for 15:8:17 and 32:255:257, `ellrank` gives `[1, 1]`. The stored generators
  are on the curve, and `ellsaturation` at bound 1,000 leaves each unchanged, so each has index 1
  there (`outputs/r046_saturation.txt`).
- **Observation, consistent with the claim:** for 32:255:257, the point `P + (0, 0)` has
  `Z = 92416/169`. That lies in `(0, H²)` and gives `s = 19/26`, where the face condition `Y_b`
  holds but `Y_a` does not. This is why the rank-one ratios are not excluded, as the ledger says.
- **256:16383:16385:** PARI 2.19.1 `ellrank` returns `[1, 1, 0, []]`, with root number −1. That is
  an upper bound of 1 and no point found. Read as a proved lower bound, it would make the rank
  exactly 1. Since PARI returned no point, the reviewer reads it as parity only (a guess, marked as
  such). This agrees with the ledger's "upper bound 1 (inconclusive)".
- **Not checked:** the twist and isogeny relations to `E_KL` and `E_UW` in the scope note, and the
  K3 statements of the reconciliation report.
- **Prior work:**
  - The ledger cites [stolltesta2026] for the opposite-edge projection, which was checked only as
    an OpenAlex record (DOI `10.1090/mcom/4238`). The repository's key for it is `stolltesta2010`.
  - One web search found no earlier source for these eight exclusions. That search was not
    thorough. The repository's novelty review of 2026-12-26 reports the same, second-hand.

## 3. The package itself

- **Built by the repository's tool, and accurate:**
  - With the same claim ids, questions and extra files, `tools/make_review_package.py` at
    `58ea256` produces a byte-identical `PROMPT.txt` and identical schemas.
  - It produces a `review-request.json` equal to the package's in every field except `date`.
  - The request's 89 SHA-256 values all match the files at `58ea256`. Each claim's statement and
    evidence list equal the ledger's.
  - The extra files (`docs/conventions/reviews.md`, `docs/reproduce.md`, `src/cross_qc.py`,
    `tools/check_census_sync.py`) are sensible context.
- **Checksums:** every entry of `SHA256SUMS.txt` matches, and it covers every file in the package.
- **Snapshots:**
  - `repository-58ea256.zip` has the same 815 entries and contents as `git archive` of `58ea256`.
    Its ZIP timestamps are 5 hours behind UTC.
  - `repository-58ea256.bundle` has `HEAD` at `58ea256`, tree `bc45a7a`, and 331 commits, all equal
    to the repository's history. `git fsck` is clean.
- **Name and date:**
  - The name `review-package-2026-12-28T0312Z` follows the convention.
  - The request's `date` is `2026-12-27`, because the tool takes the date from the local clock
    and the name's time from UTC. The ZIP timestamps confirm the builder's clock ran 5 hours
    behind UTC.
  - This is the tool's behaviour at `58ea256`, not an error of the builder. The tool could use UTC
    for both.
- **Bundle limit:** the bundle holds `HEAD` only, so a clone has no tags and no `origin/main`. In
  such a clone, `tools/check_commits.py` (run by `tools/check_all.py`) fails with
  `git rev-list origin/main..HEAD` exit 128. `docs/conventions/reviews.md` says that
  `tools/check_all.py` runs offline from the bundle, and at this commit it cannot, fully. This is
  the tool's behaviour at `58ea256`.
- **Prompt:** current for `58ea256`. It names PARI/GP 2.19.1 and the Lean pins, but no versions for
  the Python packages ("Python 3 with pytest, SymPy and jsonschema"), although `tools/setup_cloud.sh`
  pins them. That is the convention's own text at `58ea256`.
- **Claim selection:** the six claims make a coherent set, and the questions are specific.
  - None of them covers the Cycle 27 closures that set the current public `2–100` count, so a
    review of these claims cannot confirm that count.
  - The `(32, 15)` issue above is in that gap.
  - The Fisher helpers that the reviewer's earlier audit found faulty at `58ea256`
    (`src/fisher_ct_pairing.py`, `src/fisher_2power_tower.py`) are not used by any file of these
    claims. A search of the request's `src/` files finds no import of them.
- **Compared with the reviewer's own package (2026-12-28T0307Z),** which was built for a patch on
  top of `58ea256`:
  - That package carries a manifest, the patch as an mbox and a check record.
  - Its prompt names every pinned Python version and has a section for checking patches.
  - Its bundle carries the tags and `main`.

  This package was built for claims at `58ea256` and needs none of those under the convention at
  that commit, so their absence is not a fault.

## 4. Files

- **Read in full:** the six claims' ledger records, the nine `lean/PerfectCuboid/Div*.lean` files,
  `docs/conventions/reviews.md`, and the R-045 and R-044 sections of `docs/reproduce.md`.
- **Read in part:** `lean/PerfectCuboid/OppositeEdgeCertificates.lean` (theorem statements) and the
  first 80 lines of `reports/literature/2026-12-26-opposite-edge-certificates.md`.
- **Read by the scripts here:** the data files named above.
- **Not opened:**
  - the `*.log.jsonl` run logs;
  - `src/lcert/*.c` and `src/lcert/__init__.py`;
  - `reports/cycles/cycle-20.md`, `cycle-24.md` and `cycle-25.md`;
  - `docs/math/certified-l-values.md`;
  - most of the `src/*.py` files, which were run but not read.

So not every file in the request was read: `read_all_files` is false.

## Sources

Every source cited above is listed with the same id in `review-response.json`, `sources`.
