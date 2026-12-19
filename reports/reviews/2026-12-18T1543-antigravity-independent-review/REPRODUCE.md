# Reproducing this independent review

Run from the repository root at commit `2102b8f8428cf36ceb9b8d6072f41c8557f46856` with the review folder `REV=reports/reviews/2026-12-18T1543-antigravity-independent-review`.

## Environment

- Python 3.13.18 with `pari=2.19.1`, `cypari2=2.2.9`, `cysignals`, `sympy=1.14.0`, `mpmath=1.4.1`, `jsonschema=4.26.0`, `frictionless=5.21.0`, `pytest=9.2.0`, `ruff=0.17.8` (conda-forge via micromamba)
- GCC 13.3.0 (x86-64, 80-bit `long double`)
- Lean 4.37.0 (`leanprover/lean4:v4.37.0`) and Mathlib commit `863b4fa6ef1ceaa4cc239a10006b71955bb73dcd`

## Commands

1. **Repository checks (`tools/check_all.py`):**

   ```bash
   python3 tools/check_all.py
   ```

2. **Manifest, ledger schema, and all 48 evidence file SHA-256s:**

   ```bash
   python3 "$REV/check_manifest.py"
   ```

3. **Lean 4.37.0 kernel verification (`R-001`–`R-006`, `R-014`):**

   ```bash
   cp -r lean /tmp/lean_check
   cd /tmp/lean_check && lake exe cache get && lake build
   ```

4. **Independent C enumeration of primitive Euler bricks (`R-007`):**

   ```bash
   gcc -O3 -o /tmp/enum_bricks "$REV/enum_bricks.c" -lm
   /tmp/enum_bricks > /tmp/enum_bricks.csv
   diff -u --strip-trailing-cr data/bricks/euler_bricks_primitive_oddedge_lt_1e6.csv /tmp/enum_bricks.csv
   ```

5. **Symbolic algebra (`face-exclusion.md`, `R-014`) and PARI `ellpadicheight` check:**

   ```bash
   python3 "$REV/check_algebra.py"
   python3 src/e2b_torsion.py
   ```

6. **Independent PARI verification of `R-008`, `R-009`, `R-012`, `R-013`, and `R-015` (recorded rows):**

   ```bash
   python3 "$REV/check_r008_r015.py"
   ```

7. **Independent check of the 121 fibers omitted from `R-015`:**

   ```bash
   python3 "$REV/check_r015_omitted.py"
   ```

8. **Independent hardware directed-interval L-value verification (`R-010`, `R-011`, `R-016`):**

   ```bash
   python3 "$REV/check_lvalues.py" init
   python3 "$REV/check_lvalues.py" zeros
   python3 "$REV/check_lvalues.py" e3
   python3 "$REV/check_lvalues.py" r016-small
   python3 "$REV/check_lvalues.py" r016-uv
   python3 "$REV/check_lvalues.py" finalize
   ```

9. **Validate `review-response.json` against `schemas/review-response.schema.json`:**

   ```bash
   python3 -c '
   import json, jsonschema
   s = json.loads(open("schemas/review-response.schema.json").read())
   r = json.loads(open("reports/reviews/2026-12-18T1543-antigravity-independent-review/review-response.json").read())
   jsonschema.Draft202012Validator(s, format_checker=jsonschema.FormatChecker()).validate(r)
   print("review-response.json VALID")
   '
   ```
