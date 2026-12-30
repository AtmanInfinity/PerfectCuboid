# Perfect Cuboid review

## Review record

ChatGPT Work Mode, agent with code execution. The user reported the selector as **6 Luna**, reasoning **Extra High**. No separate version or release date was shown. Custom instructions and conversation memory were active. Tools included local shell and file reading, Python, Git, GitHub connector, web search and the attached archives. Review started at 2026-12-27 11:09:49 EST (UTC−05:00). Finished at 2026-12-27 11:41 EST (UTC-0500).

The primary target is `77d93a0b94a9324f70e846a372e9937f2215a55b` [atmaninfinity2026]. The earlier request at `045a7a29857ff6e9afad915d9ad99da0fbc721ec` has a separate response in `earlier/`. Both input archive checksum lists passed. All 59 primary and 120 earlier requested file hashes matched the Git objects at their respective commits. The reviewer read the relevant code, proofs and documents in detail, but did not read every requested file line by line. Both JSON responses therefore set `read_all_files` to false.

## Findings

R-044 and R-045 reproduced on the supplied commit using the project implementation with its recorded inputs and settings. Both old and new comparison modes returned zero survivors for the seven fibers. All seven recorded comparisons matched. The independent local-set run found 48 rows for R-044 and 108 for R-045, with no outside values or unresolved q=2 cases. The covering-census rows have `other_classes=0`. The progression is 2,011/2,040 then 2,016/2,040, leaving 29 then 24. These checks use the repository's mathematical local-set and sieve arguments. They do not independently prove every premise or re-establish the earlier 2,009 exclusions.

R-045's three supplied rational points were checked on their stated curves in PARI, have infinite order and were unchanged by the 500-saturation check. This verifies the points, independently of how they were found. It does not reproduce the historical Magma 2.30-1 runs or establish provenance. A 500-saturation check alone does not establish a full Mordell–Weil basis.

For R-046 the reviewer checked the polynomial map and substitution identities in Lean, evaluated the visible torsion points and counted points over finite fields independently using PARI. The eight rank-zero certificates passed the project verifier and PARI returned rank bounds [0,0] for all eight. The two good-prime counts on each model have gcd 8 with the additional cross-divisibility checks used by the project. The eight distinct displayed points exhaust torsion. The point with 0 < Z < H² is consequently impossible on those eight models. For 32:255:257 and 15:8:17, PARI verified the supplied infinite-order points and saturation to 500. A separate mwrank run reported unconditional rank one and saturation, using eclib 20250627 rather than the recorded 20250122. The 256:16383:16385 case remains inconclusive for exclusion. These are transverse ratio exclusions and close zero whole canonical fibers. Peschmann [peschmann2026, §§3–4] uses torsion intersections for bounded master-tuple fibers. The bounded claim overlaps the broad finite-fiber result of Cipollini [cipollini2026, §§1–4]. The precise priority of the transverse ratios was not established.

## Commit and release audit

The live GitHub comparison of tag v0.7.0 to the requested commit contains 29 commits, while the range beginning at `9d81c45` contains 27. The tag resolves to `cd55f8074a0de32abbeef7bcc377776aeeb69cf5`. The two extra commits are `30858b1` and `9d81c45`. The latter is a DOI metadata commit after the tag. The archive contained no usable remote-tracking ref. For the 27-commit gate only, a local synthetic `origin/main` ref was set to `9d81c45`. This does not establish the historical remote branch state. The live main at review time was `fa72d74941c1f0e7bb9f5047e2738358e9fdc1ba`, four commits ahead of the target. No remote was changed.

All 29 historical trees passed REUSE 3.3, layout, ledger, and report checks. The 27-commit message check passed on the synthetic range. Including the tag-to-target range exposed a missing Assisted-by trailer on `9d81c45`. Eight historical commits failed `git diff --check` on CSV or SVG whitespace or trailing blank lines in tests. The per-commit results preserve the exact messages. This is a scoped convention audit, not a complete human review of every commit.

At the target, `python tools/check_all.py --keep-going` passed all 14 checks with 545 tests passed, 1 skipped and 3 warnings. Seven regenerated SVGs matched byte for byte. The status totals were 2,039/2,040, 5,967/6,116 and 9,612/10,125. The release notes, changelog, post and discovery checks passed. The figure counts reflect the repository's classification and do not themselves prove the mathematical exclusions.

Full checklist parity is **disputed**. In an isolated worktree, forcing `tools/fiber_history.py` to exit 7 still let `check_census_sync.py` return success. Its history comparison is guarded by `if fh.returncode == 0` and only compares band totals when present. Empty stdout with exit 0 instead raised a JSON error. The gate does not enforce a per-fiber diff. Neither the workflow nor `check_all.py` runs a full `lake build` or checks theorem axiom dependencies. The release gate checks several local items, including locks and YAML, and scans for `sorry` and `admit`. It does not establish remote fast-forward status, tag or release availability, the absence of orphaned workers, or the literature retraction check. YAML parsing is conditional on PyYAML. The SVG test depends on matplotlib. The live link and commit jobs in the workflow were inspected, not run as GitHub Actions. No actual push or release was performed.

## Lean audit

The seven new modules were built individually at Lean 4.37.0 with the pinned Mathlib revision. The reviewer appended `#print axioms` for 36 named theorems and compiled copies. The only reported axioms were subsets of `propext`, `Classical.choice`, and `Quot.sound`. No `sorryAx` or custom axiom appeared. The original source files were also scanned for `sorry`, `admit` and custom axiom declarations. The results establish the formal statements with their hypotheses. The modules do not kernel-check the entire Python sieve, all external computations, or a solution of the perfect cuboid problem.

## Fisher implementation

Fisher [fisher2015, §§2–4, 9–10] describes higher descent through the conic and quadric constructions. Fisher [fisher2022, Theorem 3.1 and Remarks 3.2–3.3] gives the binary-quartic pairing and its local support. The reviewer compared the implemented constructions with those passages and ran the repository tests, the Level-2 command and selected pairing matrices. The Level-1 bounds on (65,12) were 4 and the verified full 2-Selmer bound was 2. The tested pairing matrix for this case was zero. The tested E_17, E_73 and E_82 matrices had rank 2, while E_34 had rank 0. No full evaluation of Θ₄ for (65,12) was obtained. Its final rank-zero claim remains conditional.

Two helper issues prevent an unrestricted confirmation of the Fisher implementation.

- `fisher_ct_pairing._is_local_square` uses a fixed p-adic precision of 16. It returned true for 3·2²⁰ over Q₂ and 2·3²⁰ over Q₃. Both are nonsquares, by their unit residues. The zero ball at this precision loses the unit information. An exact valuation and unit-residue test would distinguish them. Instrumented runs on the selected project examples found no disagreement, so this does not show their recorded matrices are wrong.
- `fisher_2power_tower.ct_pairing_from_local_values` passes −1 to `hilbert_bit` for the real place. PARI rejected it with `not a prime number in hilbertii: -1`. Passing `"real"` to the adapter returned the correct bit 1 for (−1,−1). The real-place sampler also raises `NotImplementedError` for negative eta when enabled. The positive-eta case does not need that sampler for a nonzero real Hilbert symbol.

The examples and exception are in `evidence/fisher-helper-repro.log`. The observed bugs do not resolve Θ₄. A general correctness claim for all inputs needs further work and stronger boundary tests.

## Software and scope

Python 3.13.18, cypari2 2.2.9, PARI/GP 2.19.1, pytest 9.1.1, SymPy 1.14.0 and jsonschema 4.26.0 were installed. Lean 4.37.0 commit `8ace68f13a4e75a6379035dc8cb6366221ca8c1d` used Mathlib `863b4fa6ef1ceaa4cc239a10006b71955bb73dcd`. The Lean release archive SHA-256 was checked against the official GitHub asset digest, `7b808df6098591a7f3ce1d473e7a6d55043683fc9fb35242db744ce871f25a43`. PARI's official site returned 503 during installation. The repository-documented passagemath-pari 10.8.17 wheel supplied the exact PARI version. The eclib version differed from the historical one as noted above. Other check tools and their versions are in `evidence/software.json`. No project changes were made upstream.

The earlier report records the limits of the Cycle 27 review. Evidence files contain machine outputs, not independent mathematical proofs. All source keys resolve in the JSON response and refer to the bibliography below.

## Sources

- Fisher [fisher2015], *Higher descents on an elliptic curve with a rational 2-torsion point*. [arXiv:1509.03234](https://arxiv.org/abs/1509.03234), DOI 10.1090/mcom/3163, published in Mathematics of Computation in 2017. Read 2026-12-27.
- Fisher [fisher2022], *On binary quartics and the Cassels-Tate pairing*. [arXiv:2208.14977](https://arxiv.org/abs/2208.14977). Read 2026-12-27.
- Cipollini [cipollini2026], *Elimination of René Peschmann's 968 Remaining Hard Fibers for the Perfect Cuboid Problem*. [arXiv:2609.14526](https://arxiv.org/abs/2609.14526). Read 2026-12-27.
- Peschmann [peschmann2026], *A torsion-intersection proof of perfect-cuboid nonexistence on 1,072 explicit master-tuple fibers*. [arXiv:2604.28072](https://arxiv.org/abs/2604.28072). Read 2026-12-27.
- AtmanInfinity [atmaninfinity2026], [PerfectCuboid at 77d93a0](https://github.com/AtmanInfinity/PerfectCuboid/tree/77d93a0b94a9324f70e846a372e9937f2215a55b). Read 2026-12-27. The supplied bundle was used for the actual checkout.
- The software versions used for execution and validation are recorded in the JSON source list and `evidence/software.json`.
