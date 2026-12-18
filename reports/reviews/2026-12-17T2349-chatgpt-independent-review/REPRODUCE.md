# Reproduction

The input directory in this ZIP contains the supplied request, schemas and repository snapshot. Extract the snapshot into a separate directory. Use Python 3.12, PARI/GP 2.19.1 via cypari2, SymPy, jsonschema, GCC and an x86-64 platform with 64-bit-mantissa long double. The independent C bound assumes round-to-nearest IEEE extended arithmetic. Large sums can require substantial time and memory.

Set REPO to the extracted snapshot directory and OUTPUT to the directory containing these scripts. Set REQUEST to the input review-request.json for audit.py. The scripts read the original CSV files and write outputs to OUTPUT. Run in this order:

```sh
python audit.py
python screen_check.py
python algebra_check.py
python padic_check.py
python e3_census_check.py
python full_exclusion_check.py
python zero_check.py
python lcheck.py core
python lcheck.py r016
python interval_check.py
python independent_l.py core
python independent_l.py e3all
python independent_l.py r016
```

Set REPO and OUTPUT in the environment for all commands except padic_check.py, which only needs OUTPUT. audit.py also uses cypari2. The original C rerun uses the supplied src/lcert/lcert.c. The independent C code is compiled automatically. For the supplied certificate verifier, run `python reports/reviews/2026-12-17-chatgpt-abc-and-descent/descent/verify_certificates.py reports/reviews/2026-12-17-chatgpt-abc-and-descent/descent/screen_m{151_200,201_250}_certificates.json` from REPO in Bash. To run the supplied tests, install pytest and use `PYTHONPATH=src python -m pytest -q tests/test_lcert.py tests/test_isogeny_rank.py` from REPO.

The lcheck.py e3all mode was an exploratory partial rerun. The independent_l.py e3all output is the complete independent rerun. Outputs are newline-delimited JSON where indicated. The random sample seed is 20261218, with R-013 stratified into 17 E3, 17 pair and 16 E2b fibers. R-015 and R-016 use simple random samples of 50 fibers from the incremental sets.

Also run `python input_manifest.py` with INPUT set to the extracted input directory, and `python triage_check.py` before `python independent_l.py extra-uw`. Run the provided symbolic script `python src/e2b_torsion.py` from REPO. Set INPUT to the input directory and run `python finalize.py` after all checks to assert the saved evidence and validate the response schema. The numerical runs may take tens of minutes or longer. The exploratory `lcheck.py e3all` run was partial and is not used in the verdicts.

After extracting this review ZIP, extract `input/repository-snapshot.zip` to a directory named `repo` and set the environment variables below from the review directory.

```sh
export REPO="$PWD/repo" OUTPUT="$PWD" INPUT="$PWD/input"
export REQUEST="$INPUT/review-request.json"
python input_manifest.py
python audit.py
python triage_check.py
```

Use the preceding commands for the remaining checks. The package script accepts `--input "$INPUT" --output /absolute/path/review.zip`. The SHA-256 manifest covers every ZIP member except the manifest itself. The original outer upload fingerprint is recorded when its original path is present. The original snapshot fingerprint is always recorded.

The archived complete E3 output combines an initial run of 1,020 rows with five disjoint slices. To use the same partition, run `python independent_l.py e3part START STOP` for 1020–1030, 1030–1060, 1060–1090, 1090–1120 and 1120–1150, and use `merge_e3.py` after saving the first 1,020 lines of a complete e3all run as `independent-e3-prefix.jsonl`. Running `e3all` directly also produces the complete file.

The numerical-zero checks were also partitioned for speed. `zero_check.py START STOP` runs a slice. The archived prefix has 163 rows, and slices 163–175, 175–190 and 190–205 are merged by `merge_zero.py`.

Run `python bound_inventory.py` to reproduce the recorded-tail inventory. The final ZIP contains the individual partition outputs and their merged results.
