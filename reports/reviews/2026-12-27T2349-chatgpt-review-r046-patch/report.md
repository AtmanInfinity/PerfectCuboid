# Perfect Cuboid external patch review

Started (resumed) 2026-12-27 23:49:23 EST. Finished 2026-12-28T00:08:13-05:00.
ChatGPT (OpenAI), selector 6 Luna, Extra High, ChatGPT Work chat. Custom instructions and memory were active. An earlier attempt was interrupted by workspace unavailability. This report records the recovered run. Tools included local Git and Python execution, PARI/GP, eclib, Lean, Mathlib, web search and primary-source reading.

## Disposition

**R-046 confirmed within its stated scope.** Eight opposite-edge ratios have rank zero and torsion order eight. The two supplied rank-one generators match a fresh unconditional full-basis run of mwrank 20250122. The third ratio has a PARI rank interval [1,1] with no returned point in this run; the ledger's upper bound 1 remains valid and does not give an exclusion. The eight ratio exclusions close zero entire canonical master-tuple fibers.

The proposed patch is useful and all 14 local repository checks passed. Two points deserve attention before adoption. The bundle helper loses the main reference when only a remote-tracking main exists. The patch also adds trailing whitespace flagged by the project's release hygiene check. Neither changes the R-046 arithmetic. No project changes were pushed.

## Provenance and replay

- Input ZIP SHA-256 `d466b616c5cdf9c8e563e3edfe44771d8e3dc79b620698d5baaf92f90bf217f7`. All nine entries in its SHA256SUMS passed. All 61 requested file hashes matched the candidate checkout.
- The authenticated published main was `58ea256a7cde124e466df59245f7940d5d6d5869` [perfectcuboid2026]. The supplied complete-history bundle verified and cloned at `a6723e30813b701b2419047882f005186173f9f3`. Its main and release tags were present.
- Applied all 14 commits with `git am` in a disposable worktree at 58ea256. The replay and bundle HEAD both have tree `c8483bd6fb260e1240bced07cea4108ea1d4e6d1`. The patch changes 39 files. Git warned about whitespace.
- Every requested file was opened for hash verification. Source changes, certificate data, and relevant conventions were examined. Generated discovery documents and SVGs were checked using the repository validators and diffs. I did not read every generated file line by line, so `read_all_files` is false.

## Six corrections

| # | Baseline problem | Candidate result |
| --- | --- | --- |
| 1 | Fixed p-adic precision can turn a nonzero nonsquare into apparent zero. PARI reports 1 for `3*2^20+O(2^16)` and `2*3^20+O(3^16)`, and 0 at precision 60. | Exact valuation parity and unit squareclass fix both controls. 3,500 rational comparisons against high-precision PARI passed. |
| 2 | The real Hilbert-symbol call passed -1 as a prime. | The adapter's `"real"` convention gives the correct bit for (-1,-1); the old call raises a PARI error. |
| 3 | A failed history subprocess or absent band could be silently skipped. | The new gate rejects nonzero exits, invalid JSON and missing bands. Targeted regression tests and the full check suite passed. |
| 4 | The (32,15) overlay relied on an (e_minus,e2b) run without producing code. | The row remains historical evidence and is not counted as a project re-proof. Independent history runs give 2,039/2,040 at base and 2,038/2,040 after the patch. The other bands remain 5,967/6,116 and 9,612/10,125. This does not establish that (32,15) is mathematically open. |
| 5 | Program counts were stale and the tensor-geometry authors were missing. | Counts match the regenerated status. Bryant and Tupper match the preprint metadata [bryant2026]. |
| 6 | Fisher's pairing paper lacked a bibliography entry. | Title, author, DOI and arXiv ID match the primary paper [fisher2022]. No ledger record changes. |

The audit says the 256:16383:16385 rank-one result is “as recorded.” R-046 records only upper bound 1 for that ratio. PARI independently returned [1,1] with no point, so the audit should distinguish the new PARI observation from the ledger's existing statement.

## R-046 mathematics

The cubic used was `R² = Z(Z² + (4K²+2H²)Z + H⁴)`. The ratio-to-cubic map and factor identity were checked against the report and exact polynomial identities. The project verifier replayed 11 certificates. A separate implementation using integer squareclasses, local witness independence, isogeny chains and binary linear algebra also reproduced their upper bounds. PARI/GP 2.19.1 [parigp2026] returned rank [0,0] and torsion 8 on all eight excluded ratios. All eleven curves had torsion 8. The eight ratios are 3:4:5, 4:3:5, 5:12:13, 12:5:13, 8:15:17, 16:63:65, 64:1023:1025 and 128:4095:4097.

For 15:8:17 and 32:255:257 the stated points lie on the correct curves and are non-torsion. Fresh eclib mwrank 20250122 [eclib2025], with `-q -v 2 -p 100 -S -1 -b 20`, reported rank 1, automatic saturation and an unconditional full basis. It returned exactly the supplied projective generators. PARI also checked membership and 100-saturation. The third ratio's rank bound gives no exclusion.

The local Lean target `PerfectCuboid/OppositeEdgeCertificates.lean` compiled with Lean 4.37.0 [lean2026] and Mathlib 863b4fa [mathlib2020]. Its five printed theorems use only propext, Classical.choice and Quot.sound. These are polynomial identities and point substitutions. The global descent and saturation arguments are computational. A later full-build retry is documented below.

Stoll and Testa [stolltesta2010] provide prior geometry for cuboid fibrations. Kloosterman [kloosterman2007, Theorem 2.4] states the Shioda–Tate formula used for the generic K3 argument. These sources establish general methods. I did not locate a source asserting these eight specific exclusions and make no priority claim.

## Packaging and CI

Commits 10–13 work on the supplied checkout. The bundle includes local main and tags, the pinned requirements are shared by setup and CI, the generated prompt includes the pins, and the patch-review instructions are present. The action lock for wagoid v6.2.1 pins commitlint 19.2.1 and config-conventional 19.1.0 [wagoid2026]. The lychee action v2.9.0 accepts the explicit version input [lychee2026]. I ran the checker commands locally, not on GitHub Actions. Direct Python dependencies are exact pins; transitive dependencies and the Python patch release remain resolver-dependent.

**Reproducible edge case** — `bundle_refs` checks only `refs/heads/main`. In a detached clone with `origin/main` present but no local main, it returns only `HEAD --tags`. A bundle and reclone then lack `origin/main`. The new no-main test accepts this behavior, while the documentation promises main. Require a usable main reference or clearly fail, or deliberately preserve the remote-tracking base in a staging bundle. Add a detached-checkout test. This affects future packages, not the supplied package.

## Local check results

- `python3 tools/check_all.py --keep-going` passed all 14 checks with `PYTEST_XDIST_AUTO_NUM_WORKERS=2`. Pytest reported 567 passed, 2 skipped, 25 warnings in 143.95 seconds. The package's 563/6 result came from a different environment. No inference about the four-test difference was made.
- Layout, reports/citations, 46 ledger entries, novelty gate, results page, census sync, release sync, discovery, semantic checks, REUSE 3.3, Frictionless, Ruff, commit messages and tests passed.
- The pinned commitlint 19.2.1 with conventional config 19.1.0 passed all 14 messages. Lychee 0.25.0 passed 411 links with 710 excluded. The official binary SHA-256 was verified.
- `git diff --check 58ea256 HEAD` flags 11 added trailing-whitespace lines in commit 82fb342. Ten occur in generated SVGs and one in the Markdown census footnote. The release checklist's whitespace step is not clean. Adjust the generator's serialization and the Markdown formatting, then regenerate and recheck, or document a deliberate exception. Avoid editing generated SVGs alone.
- The working tree remained clean after checks. No live CI run or remote publication was performed.

## Versions

Python 3.13.5, cypari2 2.2.9, cysignals 1.13.1, PARI/GP 2.19.1, pytest 9.1.1, pytest-xdist 3.9.0, Ruff 0.17.7, REUSE 6.3.0, jsonschema 4.26.0, frictionless 5.21.0, pyshacl 0.40.2, rdflib 7.6.0, roc-validator 0.14.0, PyYAML 6.0.3, matplotlib 3.11.2, SymPy 1.14.0. All direct package pins matched. Lean 4.37.0, Mathlib `863b4fa6ef1ceaa4cc239a10006b71955bb73dcd`, eclib 20250122. The Python patch differs from the author's 3.13.18 and is not pinned by the workflow.

## File placement

I agree that the 39 changed files belong in the patch under the listed conventions, subject to the whitespace issue above. The source fixes belong in `src/`, their regression tests in `tests/`, repository checks and packaging in `tools/`, the single requirements file with the checks, and the workflow under `.github/`. The dated audit, corrected literature note, bibliography and search log belong in `reports/literature/`. Counts and policy belong in `docs/` and the public pages and generated discovery surfaces in `site/`. CHANGELOG records unreleased changes. The candidate patch changes no ledger, data or Lean file. The separate scratch-only Lean patch described below is included for consideration.

The package-only patch, request, prompt, manifest, checks record, schema copies, repository snapshots and checksums remain supporting material. Keeping complete run logs out of the patch while recording the results in the audit follows the layout rules. The extra files in this response ZIP likewise serve as review evidence.

## Reproduction

From the candidate checkout, with its pinned Python packages and mwrank on PATH, run `PYTHONPATH=src python3 verify_arithmetic.py`. The attached script verifies square controls, all 11 PARI ranks and torsion orders, generator membership and full mwrank saturation, and polynomial and finite-field identities. The output is in `arithmetic.txt`. The local check log is `checks.txt` and the targeted Lean output is `lean.txt`.


## Independent verifier

Run `node verify_certificates.cjs data/opposite_edge` from the candidate checkout, using the attached script path. It checks the 11 certificates with a separate integer implementation of local squareclasses, isogeny chains and binary linear algebra. The result is recorded in `certificates.json`. Node 24.24.0 was used.

## Commit and file audit

The following lists cover every patch commit and every changed file. The numbered entries refer to the manifest. All are appropriately placed, with the hygiene and bundle caveats above.

1. 22d5f73 fix(descent): test local squares exactly at any valuation
2. 345ef30 fix(descent): pass the real place to the hilbert symbol
3. 18978d8 ci(checks): fail census sync when the history tool fails
4. 6937932 docs(literature): add fisher2022 and bryant2026 to the bibliography
5. 91d3687 docs(program): update band 101-300 counts and correct the etg note
6. 0ce2e09 review(literature): audit agent packages against main at 58ea256
7. 4db51d9 ci(checks): compare release notes only before the release is tagged
8. 82fb342 fix(census): count (32,15) as settled by earlier work only
9. 6868462 docs(changelog): record unreleased fixes
10. 17e88bc fix(review): include tags and main in review package bundles
11. ba291da ci(checks): pin every check tool in one requirements file
12. 46b8e9b docs(review): name every pinned version in the review prompt
13. 95bc60f docs(review): check patches against the repository's rules
14. a6723e3 review(literature): record the checks run on the corrections

| Changed file | Commits | Placement |
| --- | --- | --- |
| `.github/workflows/checks.yml` | 11 | CI workflow |
| `CHANGELOG.md` | 9, 10, 11, 12, 13 | Unreleased change record |
| `README.md` | 8 | Project overview |
| `docs/conventions/reviews.md` | 10, 12, 13 | Project documentation |
| `docs/program.md` | 5, 8 | Project documentation |
| `docs/reproduce.md` | 11 | Project documentation |
| `reports/literature/2026-12-27-euclidean-tensor-geometry.md` | 5 | Literature record and sources |
| `reports/literature/2026-12-28-external-package-audit.md` | 6, 8, 14 | Literature record and sources |
| `reports/literature/references.bib` | 4 | Literature record and sources |
| `reports/literature/search-log.md` | 6, 8 | Literature record and sources |
| `site/.well-known/ard.json` | 5, 8, 10, 11, 12, 13 | Public page or generated discovery surface |
| `site/assets/img/fibers-bands.svg` | 8 | Public page or generated discovery surface |
| `site/assets/img/fibers-map-m2-100.svg` | 8 | Public page or generated discovery surface |
| `site/assets/img/fibers-methods-m2-100.svg` | 8 | Public page or generated discovery surface |
| `site/census.md` | 8 | Public page or generated discovery surface |
| `site/index.md` | 8 | Public page or generated discovery surface |
| `site/integration-surface.json` | 5, 8, 10, 11, 12, 13 | Public page or generated discovery surface |
| `site/okf/bundle.json` | 10, 11, 12, 13 | Public page or generated discovery surface |
| `site/okf/concepts/fiber-status.md` | 11 | Public page or generated discovery surface |
| `site/okf/concepts/provenance-and-rocrate.md` | 11 | Public page or generated discovery surface |
| `site/okf/concepts/review-protocol.md` | 10, 12, 13 | Public page or generated discovery surface |
| `site/okf/concepts/verification-suite.md` | 11 | Public page or generated discovery surface |
| `site/ro-crate-metadata.json` | 10, 11, 12, 13 | Public page or generated discovery surface |
| `site/sbom.cdx.json` | 11 | Public page or generated discovery surface |
| `src/fisher_2power_tower.py` | 2 | Research code |
| `src/fisher_ct_pairing.py` | 1, 4 | Research code |
| `tests/test_check_sync_gates.py` | 3, 7 | Regression tests |
| `tests/test_fisher_2power_tower.py` | 2 | Regression tests |
| `tests/test_fisher_ct_pairing.py` | 1 | Regression tests |
| `tests/test_make_review_package.py` | 10, 12, 13 | Regression tests |
| `tests/test_pins.py` | 11 | Regression tests |
| `tools/build_discovery.py` | 11 | Repository tooling and pins |
| `tools/build_status.py` | 8 | Repository tooling and pins |
| `tools/check_census_sync.py` | 3, 7 | Repository tooling and pins |
| `tools/check_release_sync.py` | 7 | Repository tooling and pins |
| `tools/fiber_history.py` | 8 | Repository tooling and pins |
| `tools/make_review_package.py` | 10, 12, 13 | Repository tooling and pins |
| `tools/requirements.txt` | 11 | Repository tooling and pins |
| `tools/setup_cloud.sh` | 11 | Repository tooling and pins |

## Full Lean build retry

Revision completed 2026-12-28T00:39:42-05:00.

The unmodified candidate at `a6723e30813b701b2419047882f005186173f9f3` did not complete the full build. Lean exited with code 137 on `Div37`. A measured standalone attempt reached 4,984,912 KiB maximum resident memory before signal 9. Memory pressure is the likely cause. `Div29` compiled after reducing temporary resource use.

A separate scratch-only patch splits the finite check in `Div37` into 37 kernel-checked cases. It preserves the theorem statement. The patched project passed `lake build` with 4,241 jobs and produced object files for all 28 project modules. `lake --no-build build` then reported all targets up to date. The reported axioms were limited to propext, Classical.choice and Quot.sound. No sorry warning or sorryAx appeared in the successful log.

The build used staged compilation and reused the resulting artifacts in the final full build. Only the project's Mathlib import closure was cached. The workspace had 27 MB free, so temporary memory-backed locations were used and later cleaned up. The storage quota was not changed.

- `lean-full-build-2026-12-28.txt` contains the full successful build log, input pins, failure context and reproduction steps.
- `div37-memory-split-2026-12-28.patch` applies cleanly to the supplied candidate and reproduces the scratch change.

The candidate and remote repository were left unchanged. The successful build applies to the scratch variant. It does not establish the perfect cuboid conjecture.
