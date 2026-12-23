Contents
  review-response.json     Machine-readable review, validated against inputs/review-response.schema.json
  REPORT.md                Detailed review and source bibliography
  inputs/                  Original request, schemas and checksum list
  snapshot/                Verified requested files and audit dependencies
  evidence/                Scripts, logs, and compatibility/mutation patches

Reproduction
  export PYTHONPATH="$PWD/snapshot/src"
  python evidence/inventory.py
  python -m pytest -q snapshot/tests/test_bseries.py snapshot/tests/test_covering_qc_series.py
  python evidence/series_audit.py
  python evidence/counterexamples.py
  python evidence/independent_roots.py
  python evidence/weierstrass_limit.py
  python evidence/sieve.py
  python evidence/precision_audit.py
  python evidence/no_symmetry.py
  python evidence/generator_audit.py

The full original repository archive is not duplicated. The included snapshot is a subset. Its requested files match the request hashes.

These computations require PARI/GP 2.19.1, cypari2 2.2.4 with the
included local compatibility patch, Python and the packages in
evidence/versions.txt. Run from the extracted review directory.
The generator audit's raw old/new comparison is the result used in
the report. Its final exploratory change-of-basis output is not relied on.
