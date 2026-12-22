# Review package

The response is `response.json`. Read `report.md` for the evidence and limitations. The original request, schema, and unmodified repository archive are under `inputs/`. The scripts and recorded outputs are under `evidence/`. `references.bib` mirrors the sources in the response.

## Reproduce the local checks

Use Python 3.12, SymPy 1.14.0, GCC with a 64-bit-significand long double, and jsonschema 4.26.0. These were the versions used for the local checks. The commands write fresh outputs to a separate directory.

```bash
mkdir -p replay/repo replay/results
unzip -q inputs/repository-02af237.zip -d replay/repo
export PYTHONDONTWRITEBYTECODE=1
python3 evidence/audit.py replay/repo replay/results inputs/review-request.json
python3 evidence/extended.py replay/repo replay/results
python3 evidence/count_tests.py replay/repo replay/results
python3 evidence/model_check.py replay/repo replay/results
python3 evidence/torsion_check.py replay/repo replay/results
python3 evidence/pf_replay.py replay/repo replay/results
python3 evidence/lcheck.py replay/repo replay/results
python3 evidence/metadata_check.py replay/repo replay/results
python3 evidence/pari_bound_check.py replay/repo replay/results
python3 evidence/verify_magma_records.py replay/repo replay/results
python3 validate.py
```

The scripts import the supplied project code where indicated. The full-descent replay is not a separate implementation. The sampling seed is 230023. The local L-value check computes only 2,000 terms and bounds the tail formula. It does not reproduce the full L-values. The C comparison needs the stated long-double format.

## Repeat the online checks

Open the [Magma calculator](https://magma-maths.org/calc/). Paste the `input` strings from `evidence/magma-rerun.json` and `evidence/magma-sample-r023.json` individually. Compare the point and bound outputs with the recorded results. The calculator may time out. The recorded version was V2.30-1. The online L-series evaluations failed, as recorded in `evidence/magma-lvalue-log.json`.

The repository archive has the requested SHA as its ZIP comment. This checks consistency with the request and does not authenticate the Git object. The supplied SHA-256 manifest is preserved under `inputs/`. The response and report were validated and packaged without changing the repository.
