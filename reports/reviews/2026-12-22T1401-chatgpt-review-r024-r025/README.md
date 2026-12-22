# PerfectCuboid external review

Read `report.md` and the schema-valid `review-response.json`. Source records
are in `references.bib`. The supplied archive is preserved in `inputs/`.
The report distinguishes independently recomputed results from archived
review evidence and identifies the missing Git history.

## Reproduction

Extract `inputs/repository-1e66470.zip` into a fresh directory and set
`REPO` to its root. Use Python 3.12, PARI/GP 2.19.1, cypari2 2.2.4,
pytest 9.2.0, SymPy 1.14.0, jsonschema 4.26.0 and GCC with a 64-bit
long-double significand. The C checks also require PARI and GMP headers
and libraries. The included cypari compatibility patch is described in
the report. Set `PARI` to the PARI installation prefix and `PY` to
the Python executable. Set `LD_LIBRARY_PATH` to include `$PARI/lib`.

Run in a copy of this review directory. These commands overwrite evidence.

```bash
"$PY" evidence/check_inputs.py
"$PY" evidence/reproduce_rank.py "$REPO" "$PARI/bin/gp" /tmp/pc-rank-new
"$PY" evidence/audit_counts.py "$REPO" "$PARI"
"$PY" evidence/audit_stored.py "$REPO"
"$PY" evidence/audit_serialization.py "$REPO"
"$PY" evidence/check_coefficients.py "$REPO" "$PARI"
"$PY" evidence/check_segment.py "$PARI"
"$PY" evidence/check_tail_controls.py "$PARI"
"$PY" evidence/check_preflight.py "$REPO"
"$PY" evidence/check_sixth.py "$PARI" 529573709
gcc -O3 -std=c11 -D_DEFAULT_SOURCE -fno-fast-math \
  -I"$PARI/include" evidence/independent_segment_tail.c \
  -L"$PARI/lib" -Wl,-rpath,"$PARI/lib" -lpari -lgmp -lm -o /tmp/pc-tail
START_N=529573710 /tmp/pc-tail 32164244885763480 950000000 \
  9223371713720589121 '[0,1,0,-17145554294872900,862334193250959022700000]' \
  > evidence/sixth-tail.out 2> evidence/sixth-tail.log
echo "$?" > evidence/sixth-tail.exit
"$PY" evidence/combine_sixth.py
PYTHONPATH="$REPO/src:$REPO" "$PY" -m pytest -q \
  "$REPO/tests/test_lcert.py" "$REPO/tests/test_lcert_exact_bounds.py" \
  "$REPO/tests/test_r020_counts.py" "$REPO/tests/test_r024_counts.py"
```

The full sum is expensive. The first and second ranges were run
separately. `SHA256SUMS.txt` covers all files except itself.
