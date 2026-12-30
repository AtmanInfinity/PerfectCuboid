# Independent review of PerfectCuboid

**Finished:** 2026-12-27 01:18 EST (UTC-0500) (America/New_York)  
**Started:** 2026-12-27 00:38:33 EST (UTC−05:00)  
**Snapshot:** [AtmanInfinity/PerfectCuboid, 045a7a2](https://github.com/AtmanInfinity/PerfectCuboid/tree/045a7a29857ff6e9afad915d9ad99da0fbc721ec)

## Scope and conclusion

This review checks the supplied snapshot. The project does not claim a solution to the perfect cuboid problem. The formal reductions and the eight opposite-edge exclusions have substantial support. The release census is a record of the project's methods, with one explicitly conditional fiber. The missing reproducible implementation for (32,15) and the history tool's conflicting counts prevent an unqualified endorsement of the complete census.

The product was ChatGPT Work mode, acting as an agent. The selector reported **6 Luna**, with **Extra High** reasoning. A separate model release version was not shown. Custom instructions and memory were active. Tools included file reading, shell and Python execution, PARI/GP through cypari2, Lean and Mathlib, web search and primary-source reading. The supplied bundle was verified and checked out locally at the requested commit. No remote writes, branches, commits or pushes were made. All 120 request-listed files were opened for byte-level checksum comparison. I read the cited claims, relevant code, proofs, records and documentation, but did not read every file in full. Accordingly the JSON says `read_all_files: false`.

The checks below distinguish re-execution from inspection of stored results. The attached scripts and logs describe the independent runs. The verdicts concern the complete ledger statements, including their scope and qualifications.

## Ledger

### R-037 — unclear

The count tests and CSV joins give 79 previously open fibers, five certified L-values and 43 additional QC closures, leaving 31. The QC rows have zero final survivors and `other_classes=0`. The saved generator checks and local-set records pass the repository tests. The eight L-value jobs include three uncertified rows, which do not establish vanishing. I did not independently sum the multi-billion-term certificates or rerun all 43 QC computations. The counts therefore do not independently establish every closure. Peschmann [peschmann2026b, §§2–4, Appendix A] and Cipollini [cipollini2026, §§2–4] provide earlier fixed-face exclusions. Their results are prior work, with a different computational route.

### R-038 — unclear

The nine-row batch has exactly three certified rows, (228,109), (249,100) and (197,166). The count test reproduces 7,583/8,125 with 542 open. The exact-bound tests passed and the noncertified rows are inconclusive. I did not re-sum the three successful series, each exceeding two billion terms. The use of nonvanishing to infer rank zero follows the argument in `docs/math/certified-l-values.md`. The exact three-fiber computation was not found in the external works inspected.

### R-039 — confirmed

Built `MasterTupleReduction.lean` with the pinned toolchain. The printed axioms for the structural and uniqueness results and the Halcke witness are standard Lean axioms only. Uniqueness uses the fixed labeling of the two even edges. The scaling theorem reduces to the primitive case. Peschmann [peschmann2026b, §2] and Cipollini [cipollini2026, Proposition 1] give the underlying master-tuple reduction. The formalization is the project contribution.

### R-040 — confirmed

Built `FaceExclusion.lean` and `CurveEquivalences.lean`. The printed axioms for the maps, inverses, torsion statements and witness were standard. The exclusion is conditional on the relevant curve having no rational point with nonzero y. the algebra alone does not establish that condition for every fiber. Peschmann [peschmann2026b, §§3–4] and Cipollini [cipollini2026, §3] provide related quotient-curve reductions. I did not find these exact Lean statements in those sources.

### R-041 — confirmed

Built `CoveringExclusions.lean` and checked the seven printed axiom reports. The Gaussian-rational identities, cross-cover map and visible torsion statements compile. The infinity-class conclusion uses an explicit hypothesis about the Q(i) quartic. The separate rank/torsion assertion for that curve is an input to the theorem. The precise Lean algebra is project work. Earlier Peschmann [peschmann2026b, §4] and Cipollini [cipollini2026, §3] give related elliptic obstructions.

### R-042 — unclear

The row and open-list tests give 56 ready fibers, 49 new closures, 50 curve specifications, and 696 + 572 saved local-set rows with no outside values or errors. The final counts are 7,632/8,125 and 493 open. The test checks recorded local sets and eligibility, including `other_classes=0`. I did not rerun all 50 QC computations or their full local-set enumeration. The specific new counts were not found in the external works inspected.

### R-043 — confirmed

Built `TraceCurve.lean`. It has 14 public theorems and 21 axiom printouts, all using only standard Lean axioms. The algebra includes twist scaling and the four degeneracy cases. The checked statements formalize the algebraic core, with hypotheses as written. No independent source containing these exact project identities was identified in the inspected papers.

### R-044 — confirmed

The count test reproduces the two new fibers (64,49) and (67,66), with zero survivors and `other_classes=0`. I reran all 48 saved local-set rows and obtained identical JSON records. Both proved QC replays returned zero survivors. The original run times and the comparison to the withdrawn approximate finder were not independently reproduced. Related prior exclusions are in Cipollini [cipollini2026, §§3–4].

### R-045 — confirmed

The count test reproduces the five new fibers and the 2,016/2,040 baseline with 24 remaining. I reran all 108 local-set rows and obtained identical JSON records. All five proved QC replays returned zero survivors. I reran the q=2 class and tail checks for all seven curves. They resolved without outside values. All five Cycle 25 comparisons reproduced `same_as_old=True` and zero final survivors. The withdrawn approximate finder was used only for this comparison. Cipollini [cipollini2026, §§3–4] provides prior exclusions for the small band.

### R-046 — unclear

The 11 graph certificates passed the verifier. I also counted points by enumerating squares at both good primes for each of the eight rank-zero ratios and checked the visible torsion orders in PARI. Independent PARI primality checks covered all 14 distinct primes appearing in these records, maximum 257. The eight rank-zero ratios have eight visible torsion points, and independent finite-field counts bound torsion by eight. Their Z-coordinates avoid the open interval. For 32:255:257 and 15:8:17, the saved points are on curve, nontorsion, and unchanged up to sign after PARI saturation through 500. Their graph upper bound is 1, so the nontorsion points establish rank 1. The full-basis statement in the mwrank records was not independently proved by the bounded saturation check. The 256:16383:16385 upper bound is 1 and is inconclusive. The Lean module checks the polynomial identities and substitutions. These transverse ratios do not close complete master-tuple fibers. de Grey, Gibbs and Helm [degrey2024, §7] give earlier aspect-ratio restrictions, and Peschmann [peschmann2026b, §2] gives a different fixed-face reduction. I found no exact prior list of these eight certificates in the sources read.

## Cycle 27 and the conditional fiber

- **(32,15)** The saved CSV records two exclusions at p=19 and p=59. The commit message says W2 was exhaustively checked over odd T0 mod 128. I found no saved implementation or certificate for the `e_minus,e2b` pairing. `src/cross_qc.py` implements `CrossQC` for E± with E_ij and `DualT2QC` for E_ij with E_2b. `src/fiber_status.py` recognizes `cross` and `cross_2b`, while the CSV says `cross_e2b`. The release builder overlays it directly. Thus its reported exclusion cannot be independently reproduced from the supplied implementation. PARI gives split multiplicative I4 and I8 for E_minus and E_2b at both 3 and 5. The corresponding component values for the individual curves, including the identity, are {0, −3/4, −1} and {0, −7/8, −3/2, −15/8, −2}, in units of log(q). At 2 the minimal models have codes 16 and 44, corresponding to I12 and I40. The individual local tables give broad bounds. They do not verify the claimed tightened W2 or its combination with the other local targets. The recorded 4,320 targets and zero survivors remain unverified.
- **(67,20)** The saved uw point is on the minimal curve, has infinite order, rank bounds [1,1], and height 159.24677058144054. PARI `ellsaturation(...,500)` returned the same point up to sign. The T² QC replay gives 168 targets, 292 raw roots, 3,040 initial survivors and zero final survivors, matching the row.
- **(85,66)** Replayed CrossQC(e_minus,vw), p=59, saturation bound 100. It returned 57,600 targets, 113,256 raw roots, 109,984 initial survivors and zero final survivors. The sieve primes 13, 61, 491, 509 match the stored row.
- **(83,36)** and **(100,59)** Replayed the T² QC rows at p=11 and saturation bound 500. Their target counts were 216 and 1,620, respectively, and both final survivor counts were zero.
- **(136,135)** Recomputed the E_plus sum. N=187737071285310, B=34850685, S=9.329775870446667, tail=0.9999993007490435 and round=1.289520778131219e−7. The sum exceeds the error bound.
- **(131,96)** The first replay timed out after 480 seconds. A checkpointed retry reached its 540-second limit after completing three disk checkpoints. Generator construction succeeded. The stored 138,240 targets, 272,464 raw roots and zero final survivors remain unverified.
- **(65,12)** The saved Magma output records rank bounds `2 0 2` and the point (−6755089941600:0:1) for the trace curve. The zero is the upper bound at the later descent stage. The JSONL does not contain the claimed separate `selmer_dims` and `rank_bounds` arrays. I did not independently implement Fisher's algorithm or rerun Magma. The stored point satisfies the cubic exactly. The rebuilt tables contain 18,281 distinct fibers, 904 without an unconditional status. Of those, (65,12) is the sole conditional-only entry and 903 are open. Fisher [fisher2015, §§3–8] supplies methods for higher descents. The journal publication details are listed by Cambridge [cambridge2026]. These sources do not verify this particular run. The new side-development entry correctly marks an independent verifier open. The claim that no open-source implementation exists anywhere was not established by an exhaustive search.

## New batches and release checks

The 48 successful T² rows are unique and disjoint from the preceding canonical status table. Their CSV fields are populated and all recorded final survivor counts are zero. All 48 T² replays returned zero survivors and matched the stored targets and raw-root counts. Intermediate fields matched in 47/48 for `init_surv`, 45/48 for `final_M1` and 44/48 for `final_M2`. Four rows differed. The cause of each difference remains unverified. The table shows stored and replay values.

| Fiber | Field | Stored | Replay |
|---|---|---:|---:|
| (168,47) | `final_M1` | 1444 | 722 |
| (168,47) | `final_M2` | 2888 | 1444 |
| (168,155) | `final_M1` | 1936 | 2420 |
| (168,155) | `final_M2` | 1936 | 2420 |
| (170,39) | `init_surv` | 3072 | 1536 |
| (170,39) | `final_M2` | 36980 | 18490 |
| (176,41) | `final_M1` | 1444 | 722 |
| (176,41) | `final_M2` | 4332 | 2166 |

 The 75 L-value rows in `lcert_m251_300.csv` contain 74 certified, distinct fibers, disjoint from the preceding rank, isogeny and covering rows. For all 74, I recomputed exact tail bounds, conductors and torsion, and checked the stored nonvanishing margin. Three smallest sums were re-executed and matched the saved printed values. I did not recompute the other 71 sums. The certified rows contain 9,930,592,319 terms in total, with a largest row of 1,184,175,882. The bound test also passed on the repository's full set of stored certificates. These checks do not independently certify every stored sum's arithmetic.

The rebuilt status tables give 2,039 unconditional and 1 conditional in 2–100, 5,910 closed and 206 open in 101–200, and 9,428 closed and 697 open in 201–300. These are the counts in README, site index, census, release notes and release post. All seven regenerated SVGs were byte-identical with Matplotlib 3.11.2, using the full 300 upper limit. The release notes and checklist state the conditional case. The current repository tag `v0.6.0` points to an earlier commit than this snapshot, so the default live release check differs from the historical pre-push view. Comparing `v0.5.0..HEAD` identifies R-046 as an extension. Comparing against the live `v0.6.0` reports no further milestone. The historical and live comparisons should be labeled with their baselines.

**History tool discrepancy.** `tools/fiber_history.py --json` reports 5,943 unconditional and 173 open for 101–200. Comparing its per-fiber output with `tools/build_status.py` finds 35 extra closures and two omitted closures, a net difference of 33. Examples include (101,42) from the old `cross_qc_r020_m101_150.csv` and (103,2) from historical covering and T² files. The tool treats legacy `excluded=True` rows as successes without the corrected proof and twist guards used by the canonical status builder. It classifies `covering_lcert_*.csv` as covering census before the L-value branch, omitting (101,92) and (145,48). A working correction should apply the same eligibility, withdrawal and model guards as `src/fiber_status.py`, then compare exact sets in tests. The included regression test checks internal consistency only. The reported 2–100 total also inherits the unresolved (32,15) evidence issue.

**Program and literature.** `docs/program.md` W1 records the conditional fiber, and M5 remains open as described in the side-development table. W2 still says 5,861/6,116 and W3 says 4,268/4,551 through 250 with 251–300 unstarted. Those are older snapshots and disagree with the release table. Update those rows and their next actions. The ETG note correctly distinguishes tensor spectral geometry from a demonstrated cuboid obstruction. Bryant and Tupper [bryant2026, §§4–7] reformulate ETG using spectral diversities. Their names are directly available on the preprint, contrary to the note's statement that the author list was not retrieved. No direct cuboid application was found in the sections read. The note's older count of 12 open 2–100 fibers also needs updating. The repository links the history workflow from AGENTS rule 6 and the pre-push checklist from rule 13.

## Reproduction and limits

The code and compact logs under `checks/` record the commands and output. Unpack the supplied repository at the pinned commit beside the checks directory, set `PYTHONPATH=src`, and run the scripts from the repository root with the pinned dependencies. The six Lean modules were built individually with Lean 4.37.0 (8ace68f13a4e75a6379035dc8cb6366221ca8c1d) and Mathlib 863b4fa6ef1ceaa4cc239a10006b71955bb73dcd. The actual Lean commit is recorded in the JSON source record and tool log. Printed axioms were limited to `propext`, `Classical.choice` and `Quot.sound`, with some theorems using fewer. PARI/GP 2.19.1 [pari2026] and cypari2 2.2.9 [cypari2026] supported the curve checks. Python 3.13.5 [python2026], pytest 9.2.0 [pytest2026], SymPy 1.14.0 [sympy2026] and jsonschema 4.26.0 [jsonschema2026] supported the scripts and validation. The checks also used GCC 14.2.0 [gcc2026], Git 2.56.1 [git2026], Matplotlib 3.11.2 [matplotlib2026], Ruff 0.17.8 [ruff2026], Frictionless 5.21.0 [frictionless2026] and REUSE 6.3.0 [reuse2026]. The proof builds used Lean [lean2026] and Mathlib [mathlib2026].

The full `tools/check_all.py` run passed its first 11 checks and timed out while running pytest after 540 seconds. Commit checking against live origin/main covered zero commits because the snapshot was already an ancestor of live main. A separate `v0.5.0..HEAD` check passed 74 commit messages. Targeted tests and per-file runs are recorded separately. The original repository's full-suite success is not independently established by the timed-out run. The 64 per-file runs yielded 59 passes, four timeouts and one all-skipped file. All four timed-out files passed on retry. This establishes the per-file results, with one skipped file. It does not establish the full-suite result. Pytest exit 5 in a single file means all tests were skipped. The supplied ZIP and git bundle passed SHA-256 and bundle verification.

## Source notes

Project code, data and documentation are pinned by [atmaninfinity2026] at the commit above. External work was used only for the sections identified in the JSON source records. The project's own novelty claims are not evidence of priority. Software versions come from the installed distributions and executables. The local scripts and results in `checks/` provide the remaining evidence.
