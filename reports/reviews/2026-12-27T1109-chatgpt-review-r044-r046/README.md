# Review package

Start with `REPORT.md` and `review-response.json`. The `earlier/` directory contains the response to the earlier supplied request. Both responses validate against their respective supplied schemas. The bibliography keys are collected in `references.bib`.

## Evidence

The `evidence/` directory contains logs, machine-readable results and the scripts used for the main checks. Paths beginning with `data/`, `src/`, `tools/` or `lean/` refer to the corresponding supplied repository checkout. The full source and toolchains are not duplicated here.

The reviewer unpacked the two supplied bundles into separate disposable checkouts, detached at their requested commits. The scripts in `evidence/scripts/` expect the scratch layout `work/repo` for the primary checkout, `work/oldrepo` for the earlier checkout, `work/lean-install/toolchain` for Lean, and `.venv` for Python. The scripts use relative paths and some use the original generated checkpoints. Run them from the scratch root after recreating that layout. The history script creates a separate `work/history` worktree. The synthetic remote ref used for the 27-commit check is described in the report.

The principal commands were `python tools/check_all.py --keep-going` in the primary checkout, `python work/history_audit.py` and `python work/axiom_audit.py` from the scratch root, and `python work/compare_batch.py` and `python work/local_batch.py` from the scratch root. For the exact settings and arguments, read the included scripts. Each saved comparison has the recorded row and replayed result in the final stdout line. Some checks take several minutes and allocate substantial PARI stacks. The project modules and pinned Lean and Mathlib versions are required.

For the Fisher boundary examples, run `PYTHONPATH=work/repo/src python work/fisher_helper_repro.py` with cypari2 and SymPy installed. The deliberate history failure was tested only in a disposable worktree and then restored. For the earlier targeted T2 checks, run `PYTHONPATH=work/oldrepo/src python work/old_selected_replay.py a 83 36` and the corresponding `b 100 59` command. The `cross 131 96` discovery attempt timed out at 120 seconds. The selected CrossQC run used `old_cross85.py`.

The source bibliography includes a reviewer-supplied key for Fisher's 2022 paper, which was identified by arXiv in the source code. The project bibliography was not changed. `SHA256SUMS.txt` covers the files in this package except itself.
