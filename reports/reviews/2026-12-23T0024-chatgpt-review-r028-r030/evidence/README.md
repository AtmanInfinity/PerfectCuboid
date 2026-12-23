# Evidence and reproduction

The review-scope repository snapshot is in `../inputs/repository-review-scope.tar.xz`. Extract it with `tar -xJf` into the working repository directory. The original full ZIP was supplied with the request. Its hash and the per-file scope hashes are in `../inputs/snapshot-provenance.json`. Extract the review ZIP into `$ROOT/out/` and the repository ZIP into a separate working directory. Set `ROOT` to the parent of `out/` and create `$ROOT/tmp/`. The original commands used the repository root as the current directory and set `PYTHONPATH` to its `src/`. Supply PARI/GP 2.19.1, cypari2 2.2.4 (see the included compatibility patch), Python 3.12, pytest, SymPy and jsonschema. A 64-bit long double significand is required for the C sums. The build and tool versions are recorded in `../execution.json`.

Example commands, from the extracted repository root, with ROOT set as above.

```bash
export PYTHONPATH="$PWD/src"
cc -O3 -std=c11 "$ROOT/out/evidence/independent_sum.c" -o "$ROOT/out/evidence/independent_sum" -lm
python "$ROOT/out/evidence/check_census.py"
python "$ROOT/out/evidence/check_batch2.py"
python "$ROOT/out/evidence/check_triage.py"
python "$ROOT/out/evidence/check_covering.py"
python "$ROOT/out/evidence/check_exact_tail.py"
python "$ROOT/out/evidence/summarize_sums.py"
pytest -q tests/test_lcert.py tests/test_run_resumable.py tests/test_apgen_properties.py
```

The independent sum drivers stream freshly generated prime traces into the alternate C summation. They are expensive and should be run in a disposable copy. The full drivers append to JSONL files, so remove or move old output before a fresh run. The resume driver skips completed E₂b pairs. They require an existing `tmp/` directory under ROOT. The partial 112-row driver was stopped after the recorded sample. The complete 20 certified second-batch rows and six E₂b rows were scheduled for full recomputation.

For the Lean build, use the exact toolchain in `lean/apcheck/lean-toolchain`, then follow `lean/apcheck/README.md`. The output of the build and the separate axiom check are in `lean-build.log` and `lean-axioms.txt`. No Git history was reconstructed from the archive.
