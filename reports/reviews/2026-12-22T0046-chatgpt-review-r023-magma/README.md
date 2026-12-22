# R-023 review package

The response is [review-response.json](review-response.json), with the detailed [report](report.md) and [bibliography](references.bib). The original request, schemas, sample, checksums and repository snapshot are in `inputs/`. The `evidence/` directory contains the review scripts and recorded outputs.

## Reproduce

Use Linux x86-64 with a C compiler, make, GMP development headers, curl, tar, zstd and Python 3. The included installation recipe uses the locally observed archive hashes. These hashes were not verified against independently signed releases.

From the extracted package root, run

```bash
bash evidence/install-tools.sh "$PWD/cuboid-tools"
export CUBOID_TOOLS="$PWD/cuboid-tools"
source evidence/activate.sh
python3 -m venv venv
source venv/bin/activate
python -m pip install sympy==1.14.0 pytest==9.2.0 jsonschema==4.26.0 cypari2==2.2.4
mkdir -p repo
unzip -q inputs/repository-3e73b9c.zip -d repo
python evidence/audit_results.py inputs repo evidence
python evidence/torsion_identity.py
python evidence/compare_pari.py repo evidence
python evidence/summarize_sample.py evidence
python evidence/pari_check.py inputs/r023-magma-sample.csv "$(command -v gp)" evidence/pari-sample.jsonl
python evidence/pari_census.py "$(command -v gp)" evidence
python evidence/compare_pari.py repo evidence
lean evidence/lean-smoke.lean
PYTHONPATH=repo/src python -m pytest -q repo/tests/test_r023_counts.py repo/tests/test_curve_models.py
```

The GP census resumes from the included successful JSONL records. To rerun every GP job, first copy the evidence directory to a separate working directory and remove only the two census JSONL files in that copy, then point the census at it. The sample script overwrites its output. The Magma scripts were run through the online calculator. The saved UI snapshots and input strings document the attempts, including retries. Replaying them requires Magma access. The Python test dependency wheel used here linked PARI 2.17.2, whereas the independent census and sample used the separately installed GP 2.19.1 executable. Installing cypari2 from source may require additional system dependencies. The project pins 2.2.9, which was unavailable in the package index used here.

To check the response schema, run

```bash
python - <<'PY'
import json, jsonschema
s=json.load(open('inputs/review-response.schema.json'))
r=json.load(open('review-response.json'))
jsonschema.Draft202012Validator(s,format_checker=jsonschema.FormatChecker()).validate(r)
print('schema valid')
PY
```

The included Lean smoke test checks the installation only. No Mathlib installation or formalization of R-023 was used.
