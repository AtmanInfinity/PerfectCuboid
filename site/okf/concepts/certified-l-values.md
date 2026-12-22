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
  at: '2026-12-21'
verified:
- by: process:pytest/tests/test_lcert.py
  at: '2026-12-21'
  x-pc-outcome: pass
- by: process:pytest/tests/test_covering_lcert.py
  at: '2026-12-21'
  x-pc-outcome: pass
runtime: python3.13+pari2.19.1+gcc
executor:
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/src/lcert_census.py
  command: PYTHONPATH=src python3 src/lcert_census.py JOBS.csv OUT.csv --processes 4
  x-pc-sha256: c333c9d1912e739f1125743bf9559919d9e43a48ad06b2a32f18892190bb2bdb
attester:
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/tests/test_lcert.py
  command: PYTHONPATH=src python3 -m pytest -q tests/test_lcert.py tests/test_covering_lcert.py
  x-pc-sha256: 305c1305a20f3bb667c7c54d4014684837b80182f143bd8c24c53297fdfcd579
sources:
- id: lcert-c
  title: C certified L-value evaluator
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/src/lcert/lcert.c
  x-pc-path: src/lcert/lcert.c
  x-pc-sha256: f3f297e999d2737e34b8a2d1e793159d4b84468a01c6efc3c3c01dfc5ccc7f9c
- id: lcert-math
  title: Certified L-value error bounds
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/docs/math/certified-l-values.md
  x-pc-path: docs/math/certified-l-values.md
  x-pc-sha256: 243ae947a958affb451a0d395ac4995671521e6edc97a5ac7e8474951a1733a4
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
