# Reproducing the review

The original review package is required. Its SHA-256 is recorded in REPORT.md. The scripts and outputs here are review artifacts and are not changes to the project.

## Layout

Extract the supplied ZIP next to these scripts. Clone its `repository-231d5d3.bundle` as `checkout`. Generate `status` from the checkout and `status-442` from a detached checkout of 4422551. The audit scripts expect the resulting directories and the supplied package directory beside the scripts. Use Python 3.13, the repository's pinned requirements and PARI/GP 2.19.1.

## Checks

- Run `git am --keep-cr all-fixes.mbox` on a separate clone at v0.8.0 and compare `HEAD^{tree}` with the supplied HEAD tree.
- Run `python tools/append_review_package.py verify <original.zip> --repo .` in the supplied clone.
- Run `python tools/build_status.py <review-dir>/status` and repeat at 4422551 into `status-442`.
- Run `python tools/check_all.py --keep-going` with `PYTEST_XDIST_AUTO_NUM_WORKERS=4`.
- Run `src/fisher_theta4.py` for each of the two certificate JSON files in `data/census`, writing `theta4-a.csv` and `theta4-b.csv` next to the scripts.
- The `t2-replay`, `cross-replay`, `h32-replay` and `h246-replay` CSVs are the results of the commands recorded in their JSON-lines logs. The cross replay was resumed after interruption. Commands use supplied generator files and skip the old approximate root finder comparison.
- Run `python audit.py`, `python census_reconcile.py` and `python compare_replays.py` from this directory. The audit recomputes the stored Hilbert symbols and evaluates the certificate polynomials. The comparison ignores elapsed time and old-finder-only fields.
- Run `python governance_audit.py` and `python commit_whitespace.py` to regenerate the path and commit inventories. Flags in these inventories identify literal policy issues for review. They do not replace a full mathematical or editorial review.

The hash lock was generated using `uv pip compile --generate-hashes` and checked by a separate `uv pip install --require-hashes --no-deps --target ...` of the 83 resolved packages. It includes transitive dependencies and platform distributions. The original test environment used the same pinned direct versions.
