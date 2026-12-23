---
type: Attested Computation
title: Certified Central L-Value Enclosures (src/lcert)
description: C partial-sum evaluator and Python wrapper certifying L(E, 1) != 0 with explicit proved tail
  and IEEE-754 rounding bounds on pair curves and covering curves.
resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/src/lcert_census.py
status: stable
tags:
- attested-computation
- l-values
- kolyvagin
- elliptic-curves
generated:
  by: perfect-cuboid/build_discovery.py
  at: '2026-12-22'
verified:
- by: process:pytest/tests/test_lcert.py
  at: '2026-12-22'
  x-pc-outcome: pass
- by: process:pytest/tests/test_covering_lcert.py
  at: '2026-12-22'
  x-pc-outcome: pass
runtime: python3.13+pari2.19.1+gcc
executor:
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/src/lcert_census.py
  command: PYTHONPATH=src python3 src/lcert_census.py JOBS.csv OUT.csv --processes 4
  x-pc-sha256: 42fd9b5ed4e4039c157a579bfb75615eb58ac6f827477a74d81f22c18929c3de
attester:
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/tests/test_lcert.py
  command: PYTHONPATH=src python3 -m pytest -q tests/test_lcert.py tests/test_covering_lcert.py
  x-pc-sha256: 532d9e772dffd1c11e3126c1e56723a79f1a0fee115d822c72ff791ea7b8b9c8
sources:
- id: lcert-c
  title: C certified L-value evaluator
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/src/lcert/lcert.c
  x-pc-path: src/lcert/lcert.c
  x-pc-sha256: 79dbe96d1474aeda8cab2fce95f500bd2a36bec8a51df809092720a4da8fa46f
- id: lcert-math
  title: Certified L-value error bounds
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/docs/math/certified-l-values.md
  x-pc-path: docs/math/certified-l-values.md
  x-pc-sha256: c283c7faa3f9f9b8c88a7cd460a0759691b12770df6c9475e0241ce03f30035c
- id: r018-csv
  title: R-018 covering-curve certified L-values
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/data/lvalues/covering_lcert_m101_150.csv
  x-pc-path: data/lvalues/covering_lcert_m101_150.csv
  x-pc-sha256: 096410127d66952ba9b8ca9c0dff0dc56bf6004eeb1ccb42f2e904a07916f03e
x-pc-scientific-status: COMPUTATIONAL
x-pc-ledger-ids:
- R-010
- R-011
- R-016
- R-018
---

# Certified Central L-Value Enclosures (`src/lcert`)

Mathematical bounds: [`docs/math/certified-l-values.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/math/certified-l-values.md). C engine: [`src/lcert/lcert.c`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/lcert.c). Runner: [`src/lcert_census.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert_census.py).

Certifies `|S| > tail_bound + round_bound`, proving `L(E, 1) != 0` and hence rank 0 by modularity and Gross–Zagier / Kolyvagin.

See also [Covering Exclusions](covering-exclusions.md) and [Bundle Index](../index.md).
