# Reproduce this review

The included inputs are the supplied review package contents. The repository is a git archive, with the requested commit in its ZIP comment. The commit was not authenticated against a public Git object.

Use Python 3.12, GCC with 64-bit-significand x86 extended long double, GMP and PARI/GP 2.19.1 with its development headers. The original run used Python 3.12.16 and GCC 14.2.0. Install the Python packages in tool-provenance.json. The official cypari2 2.2.4 wheel used here bundles PARI 2.17.2. The independent GP and libPARI computations use 2.19.1.

The long computations need several GB of RAM and can take many minutes. The direct ellL1 attempts have a 300-second limit per curve. The independent sums have a 1200-second limit per curve. A timeout carries no numerical result.

From the extracted review directory, with PARI installed at /path/to/pari and its gp on the path

~~~bash
mkdir -p repo
unzip -q inputs/repository-e4de306.zip -d repo
python3 -m venv .venv
.venv/bin/python -m pip install cypari2==2.2.4 pytest==9.2.0 sympy==1.14.0 jsonschema==4.26.0
export PATH="/path/to/pari/bin:$PATH"
export PYTHONPATH="$PWD/repo/src"
P=.venv/bin/python
GP=/path/to/pari/bin/gp

$P evidence/audit_counts.py inputs repo evidence/counts.json
$P evidence/invariants.py repo/data/census/open_invariants_m101_150.csv "$GP" evidence/invariants.jsonl 90
$P evidence/proven_metadata.py inputs/lcert-certificates-sample.csv "$GP" evidence/proven-metadata.json
$P evidence/cert_bounds.py inputs/lcert-certificates-sample.csv evidence/cert-bounds.json
$P evidence/rounding_check.py evidence/rounding-check.json
$P evidence/check_sum_kernel.py repo inputs/lcert-certificates-sample.csv "$GP" evidence/cert-bounds.json evidence/sum-kernel.json
$P evidence/period_checks.py inputs/lcert-certificates-sample.csv "$GP" evidence/periods.json
$P -m pytest -q repo/tests/test_lcert.py repo/tests/test_covering_lcert.py
$P evidence/independent_lvalues.py inputs/lcert-certificates-sample.csv "$GP" evidence/pari-lvalues 300
$P evidence/run_independent_sum.py inputs/lcert-certificates-sample.csv evidence/cert-bounds.json /path/to/pari evidence/sums-ledger 1200 first
$P evidence/run_independent_sum.py inputs/lcert-certificates-sample.csv evidence/cert-bounds.json /path/to/pari evidence/sums-rest 1200 rest
$P evidence/tight_sums.py inputs/lcert-certificates-sample.csv evidence/cert-bounds.json /path/to/pari evidence/tight-sums 1200
$P evidence/compare.py inputs/lcert-certificates-sample.csv evidence/cert-bounds.json evidence evidence/comparison.json
$P - <<'PYTHON'
import json, jsonschema
schema = json.load(open("inputs/review-response.schema.json"))
response = json.load(open("review-response.json"))
jsonschema.Draft202012Validator(schema, format_checker=jsonschema.FormatChecker()).validate(response)
print("Response validates")
PYTHON
~~~

For the covering replay

~~~bash
.venv/bin/python - <<'PYTHON'
from covering_census import verify_covering_classes
print(verify_covering_classes(109, 84))
PYTHON
~~~

The invariant script resumes successful rows already present in its output file. Use a new output path to force a fresh run. The scripts write result files and may overwrite files with the same names, so reproduce in a separate copy.

The supplied full-sum JSON files record the actual commands, paths, outputs and times. The independent C program shares PARI's elliptic-curve routines while using its own coefficient sieve and summation. The direct ellL1 attempts and the finite-series estimates are distinct checks.
