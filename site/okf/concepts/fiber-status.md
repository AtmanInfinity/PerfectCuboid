---
type: Attested Computation
title: Canonical Fiber Status Combiner
description: Single authoritative script combining E3, pair-curve, E_2b, isogeny-class, covering-class,
  and certified L-value exclusions into per-fiber settled/open counts.
resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/src/fiber_status.py
status: stable
tags:
- attested-computation
- fiber-census
- reproducibility
generated:
  by: perfect-cuboid/build_discovery.py
  at: '2026-12-21'
verified:
- by: process:pytest/tests/test_covering_lcert.py
  at: '2026-12-21'
  x-pc-outcome: pass
runtime: python3.13
executor:
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/src/fiber_status.py
  command: PYTHONPATH=src python3 src/fiber_status.py 101 150 out.csv ...
  x-pc-sha256: 44236ac7bff738b4ffaba72dd3f65a5e715b2753c87ab3e9c3f19d926eebb8ae
attester:
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/tests/test_covering_lcert.py
  command: PYTHONPATH=src python3 -m pytest -q tests/test_covering_lcert.py
  x-pc-sha256: c5abbc20af3f7ee0d02f5f09b483900be0d27fc21663a5d076acdfacb6a3f8e9
sources:
- id: fiber-status-py
  title: Canonical fiber status combiner
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/src/fiber_status.py
  x-pc-path: src/fiber_status.py
  x-pc-sha256: 44236ac7bff738b4ffaba72dd3f65a5e715b2753c87ab3e9c3f19d926eebb8ae
- id: reproduce
  title: Reproduction commands
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/docs/reproduce.md
  x-pc-path: docs/reproduce.md
  x-pc-sha256: d429531ef772d6dbdc51f5b9def7f820a2f07877c12761087bf35ab415a42c28
x-pc-scientific-status: COMPUTATIONAL
---

# Canonical Fiber Status Combiner

All per-fiber settled/open counts in ledger entries and reports come from [`src/fiber_status.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/fiber_status.py).

Exact commands for reproducing `R-013`, `R-015`, `R-016`, `R-017`, and `R-018` are recorded in [`docs/reproduce.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/reproduce.md).

See also [Certified L-Values](certified-l-values.md), [Covering Exclusions](covering-exclusions.md), and [Bundle Index](../index.md).
