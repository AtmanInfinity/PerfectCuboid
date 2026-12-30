# Independent PerfectCuboid review

## Review record

ChatGPT (OpenAI), ChatGPT Work Mode, Codex agent. The user reported the selector as **6 Luna**, **Extra High**. The selector did not show a separate version or release date. The first recorded clock sample was 2026-12-28 21:11:28 EST (UTC−05:00), approximately the start of the review. Finished **2026-12-28 21:44:07 EST (UTC-0500)**.

Custom instructions, project context, and conversation memory were active. Tools included shell and Python execution, Git, file inspection, PARI through cypari2, SymPy, web search and primary-source reading, and the file Library. The review used the supplied package [atmaninfinity2026] at commit 231d5d3d9b78615ac9ec449de6f1a74be8f79c1f. No repository changes were pushed or requested.

All 208 request files were opened for SHA-256 verification. Selected source, tests, mathematical notes, data and reports were also read for their content. I did not read every file line by line, so `read_all_files` is false. The 1,126 append files were checked against their index by hash. This does not establish the meaning of every supporting file.

## Findings

### R-047

**Disputed as worded on provenance.** The computational exclusions for the newly checked cases agree using the supplied witnesses and the repository's stated mathematical assumptions. The rebuilt census contains 2,040 of 2,040 fibers for 2 ≤ m ≤ 100. The new QC tags cover 23 distinct fibers in this band, of which 22 are t² or cross cases and one is (32, 15). There is a duplicate t²/cross entry at (72, 37). The separate Θ₄ entry is (65, 12).

I replayed all 303 t² jobs, all 30 cross jobs and the H jobs at (32, 15) and (246, 161). See `comparison.json` for exact field comparisons and the replay CSVs for certificates. For (32, 15), p = 19, 43 and 59 yielded 3,436, 17,324 and 24,488 roots respectively and zero final sieve survivors. The H method uses the two rank-one elliptic factors and the Bianchi relation [bianchi2020, Thm 6.1 and Rem 6.2], then the Mordell–Weil sieve [bruinstoll2010, §§2–3]. The roots and sieve are checked by the supplied code, with independent inspection of its disk, target and tail arguments.

For (65, 12), I ran `src/fisher_theta4.py` on both supplied 4-coverings. Each produced Θ₄ = 1, rank bound 0 and torsion order 4. I independently evaluated the stored quadrics and pushout form with exact arithmetic, and recomputed each recorded Hilbert symbol using the elementary local formulas. Both sets of 48 local records agreed, and the parity taken once per prime was 1. This checks the supplied certificates, not a new independent implementation of the full descent. The rank deduction uses [fisher2015, Thm 2.1, Lemma 2.2 and §§5, 7, 9] and the earlier Selmer calculations tested by `tests/test_fisher_ct_pairing.py` and `tests/test_fisher_two_power_descent.py`.

The verification ran without invoking Magma. The phrase “no Magma computation” needs qualification if it describes the entire history of the witnesses. In particular, `data/census/generators_c30_32_15_m2_100.csv` and `docs/math/h-quotient-qc.md §6` say that a generator was originally found using Magma and checked and saturated in PARI. Several older witness searches also have external provenance. The census for the other fibers was rebuilt and the repository's tests passed. I did not independently rerun every earlier descent and L-value computation for all 2,040 fibers.

Peschmann [peschmann2026b, Corollary 4.10 and §5] claims 1,072 fibers. Cipollini [cipollini2026, Corollary 3 and §4] combines that result with the remaining 968. I checked the bounded scope and stated counts in those papers, not every proof or their external data. R-047 is therefore a reproduction of bounded prior claims. It does not establish the unrestricted perfect-cuboid conjecture.

### R-048

**Confirmed as a computational result for the stated finite list, subject to the shared implementation and mathematical assumptions below.** The overlays give 293 distinct t² fibers, 17 cross fibers and the H fiber (246, 161), for 311. Comparing the current tags with the status rebuilt at 4422551 gives 310 old t²/cross fibers and 290 without another surviving test after removal of old and new QC tags. The current counts are 6,019/6,116 for 101–200 and 9,829/10,125 for 201–300. The remaining 97 and 296 fibers are open.

The t² and cross code now use series envelopes for every omitted coefficient, Strassmann bounds and recursive isolation, with errors for finite precision. The zero and infinity disks treat known double roots separately and check the residual series. I inspected `src/bseries.py`, `src/covering_qc_series.py`, `src/t2_qc_series.py`, `src/cross_qc_series.py` and their mathematical notes and tests. The corrected t² target code includes even components at multiplicative I_n reduction. In particular, the prior {0} target can miss the −1 local contribution at q = 17 for (107, 84), T = 900054. The new branch includes it. I checked that all 26 guarded cross-mode rows have an `other_classes = 0` covering record. The four dual-t² rows use the unguarded route described in the source.

These counts rely on the correctness of the height normalization and PARI p-adic constants, the series bounds, complete local target sets, rank bounds, saturation at sieve-relevant primes, and the sieve implementation. Finite sampling alone cannot prove target completeness. The checked derivations and tests support the code's stated bound strategy, but I did not formally verify the implementation or independently implement all QC routines. The finite-field sieve follows the principle in [bruinstoll2010, §§2–3]. The extension label records the project's literature search and does not prove priority.

Prior method work includes [bianchi2020, Thm 6.1 and Rem 6.2] and [bruinstoll2010, §§2–3]. The 310 earlier project entries used unproved root counts. The supplied report and prior ledger identify those as earlier project work. I did not find an independent publication with the exact 311-fiber result in the material reviewed.

## Reproduction

The bundle and repository ZIP were supplied in the package. The outer ZIP SHA-256 was `fb4f290b65e2b1196f189621a6931fba9f00b00e56f13087f7643b767739eb11`. The base tree is `0e02c1481decd7fb0a09dd2068df06b2253d4538`. Applying `git am --keep-cr all-fixes.mbox` onto v0.8.0 produced that tree. The append verifier passed. Append 0001 is a supporting-file append without a new commit bundle, so there was no additional bundle to apply. The replay's commit IDs need not equal the originals because git am can change committer metadata.

The snapshot contains 52 commits after v0.8.0. The request names 208 changed files. The inventory `file-audit.tsv` records their hashes and relevant data flags. The 492 commit/path entries and per-commit flags are in `commit-paths.tsv` and `commits.tsv`. The files under `appends/*/files/`, the manifest, prompt, request, schemas, checks and state are supporting material. They are outside the patch and do not belong in the repository merely because they were shipped with it.

The verification ran `tools/build_status.py` on the supplied snapshot and at 4422551, `tools/append_review_package.py verify`, both Fisher checks, and the following repository programs with the supplied inputs.

- `src/t2_qc_proved.py` with both cycle-30 sources, the generator table and `--no-compare`
- `src/cross_qc_proved.py` with both cycle-30 sources, the generator table and `--no-compare`
- `src/h_qc.py` with the two job tables and corresponding generator tables

Full invocations are recorded in the `*.csv.log.jsonl` manifests. The t² and cross reruns omit the old approximate finder comparison. The comparison script checks the shared output fields and final exclusion, not equality of the complete p-adic candidate sets. The H run at (246, 161) initially exited with signal 9 while other jobs were active. Its automatic retry ran with the other jobs stopped. All 303 t² rows, 30 cross rows, three (32, 15) H rows and one (246, 161) H row matched the compared fields and ended with zero survivors. There were no missing or extra rows. At (246, 161), p = 43 gave 905,704 roots and zero final survivors. See `census-reconciliation.json` for the independent coprime, opposite-parity enumeration and tag counts.

Run `python tools/check_all.py --keep-going` with `PYTEST_XDIST_AUTO_NUM_WORKERS=4` in the pinned environment. All 14 checks passed. Pytest reported 641 passed, 4 skipped and 24 warnings. Three skips required ratpoints, and one module required sagebrush.ap. These optional checks were not executed. The reported 646 passes used a different environment. The targeted skip run confirmed the reasons.

Python 3.13.5 and PARI/GP 2.19.1 were used. I also generated a hash lock from the package index and installed all 83 resolved packages into a separate target with hash checking required. The pinned packages were cypari2 2.2.9, cysignals 1.13.1, pytest 9.1.1, pytest-xdist 3.9.0, ruff 0.17.7, reuse 6.3.0, jsonschema 4.26.0, frictionless 5.21.0, pyshacl 0.40.2, rdflib 7.6.0, roc-validator 0.14.0, PyYAML 6.0.3, matplotlib 3.11.2 and sympy 1.14.0. The installed versions were checked using package metadata and PARI's version function. Git 2.56.1, uv 0.13.15 and GCC 14.2.0 were used. No Lean files changed, and neither claim uses a new Lean proof. I did not install or rebuild Lean 4.37.0 or Mathlib at 863b4fa6ef1ceaa4cc239a10006b71955bb73dcd.

## Repository rules and pre-push checks

| Rule or check | Result |
| --- | --- |
| Layout and names | Automated layout passed. The seven newly tracked `*.log.jsonl` files conflict with the explicit exclusion of rebuildable logs in `docs/conventions/layout.md`. The reliability rule in `code.md` also requires logs, so the two conventions need reconciliation. |
| Reports and citations | `check_reports.py` passed, including front matter, bibliography keys, search-log coverage and local links. New literature reports are in the prescribed folder. I inspected the relevant notes and citations. No full independent literature-priority or retraction audit was possible. |
| Commit messages | `check_commits.py v0.8.0..HEAD` flags eea893d for a missing Assisted-by trailer. It is a DOI bot commit and predates the 50 commits checked by the default origin/main range. The documented rule gives no explicit bot exception. The other 51 passed this checker. |
| Code and tests | Ruff and the full test suite passed. New script docstrings were checked in the per-commit inventory. The code and mathematical notes for the claims were inspected as described above. |
| Data and ledger | Four new log files are absent from `data/datapackage.json`, contrary to the every-new-file rule in `data.md`. Of 109 changed data files excluding the datapackage, 89 are not directly listed in final ledger evidence. Some are intermediate or supporting records and the covering-QC batch ledger entry is explicitly pending in STATE.md. The literal provenance rule requires direct evidence and checksums for every data file. Per-commit flags distinguish temporary absence from final absence. `check_ledger.py` passed for the evidence actually listed. |
| Lean | No changed Lean files. The conditional build gate was not triggered. |
| Website and discovery | Census sync, results page, release sync, discovery and semantic checks passed. Visual rendering of every changed figure was not independently checked. |
| Releases | `release_check.py` identifies R-048 as an extension and R-047 as a reproduction. The current tagged release remains v0.8.0. Changelog and release metadata sync passed. |
| Licensing | `reuse lint` passed REUSE 3.3. |
| Git hygiene | The checkout was clean. `git diff --check v0.8.0 HEAD` returned 2 with 107 diagnostics. Most are CRLF CSV lines or generated SVG/Markdown whitespace. `src/t2_qc_series.py:336` also has a new blank line at EOF. Per-commit whitespace diagnostics are attached. |
| Remote and tags | The GitHub read-only connector returned main at 58ea256a7cde124e466df59245f7940d5d6d5869, which is an ancestor of the supplied HEAD. The connector resolved v0.8.0 to fa72d74941c1f0e7bb9f5047e2738358e9fdc1ba, matching the bundle. A v0.9.0 lookup returned not found. The supplied HEAD was also not found on GitHub. The connector returned no commit for those two lookups. I could not verify the release list or fetch every remote tag. No push was attempted. |
| CI parity | The changed workflow installs the pinned requirements on Python 3.13 and checks the PARI version. Workflow YAML and repository sync checks passed. The local run used the pinned dependencies. I did not run GitHub Actions or independently reproduce the hosted environment. |
| Retractions | Targeted web searches and arXiv metadata checks were performed for newly added bibliography entries. They are not a comprehensive withdrawal or supersession check. |

The patch's code, tests, data, reports, ledger and generated site changes are repository material in their respective folders, subject to the exceptions above. A clean follow-up should add the missing datapackage entries, resolve the log policy and record the outstanding evidence. Any correction to published history should use new commits under the repository's rules.

## Sources

Keys below identify the sources used for the mathematical and bibliographic checks. The JSON response supplies full identifiers. [atmaninfinity2026] is the supplied commit, not a live branch inspection. [parigroup2026] is the online reference for `ellsaturation`, `ellpadicheight` and `ellpadics2`. Other bibliography entries checked only for metadata are labelled as such in the JSON. No claim of having read their full proofs is made.

The following arXiv landing pages were checked for title and author metadata only, with no proof reliance [fisher2022], [bryant2026], [edixhovenlido2023], [duquerosero2023], [fisher2008], [hernandez2026], [dasmondal2026], [desjardins2019], [costa2020], [kazalicki2023]. The remaining new bibliography entries were not independently checked in full.
