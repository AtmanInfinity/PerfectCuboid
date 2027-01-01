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
  at: '2027-01-01'
verified:
- by: process:pytest/tests/test_covering_lcert.py
  at: '2027-01-01'
  x-pc-outcome: pass
runtime: python3.13
executor:
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/src/fiber_status.py
  command: PYTHONPATH=src python3 src/fiber_status.py 101 150 out.csv ...
  x-pc-sha256: 6c8ed69e289836b6ceee7bdcb9e015459c30e03fd4a505239570124499ecaa71
attester:
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/tests/test_covering_lcert.py
  command: PYTHONPATH=src python3 -m pytest -q tests/test_covering_lcert.py
  x-pc-sha256: b34091e912e6eccc8f046b3d8c1128c856919c84f7058ee041144d3e00d9d99f
sources:
- id: fiber-status-py
  title: Canonical fiber status combiner
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/src/fiber_status.py
  x-pc-path: src/fiber_status.py
  x-pc-sha256: 6c8ed69e289836b6ceee7bdcb9e015459c30e03fd4a505239570124499ecaa71
- id: reproduce
  title: Reproduction commands
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/docs/reproduce.md
  x-pc-path: docs/reproduce.md
  x-pc-sha256: 528aa36bc901e9605935a7a8a41d95b93de48af8333e00ec37ee762e62a58647
x-pc-scientific-status: COMPUTATIONAL
---

# Canonical Fiber Status Combiner

All per-fiber settled/open counts in ledger entries and reports come from [`src/fiber_status.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/fiber_status.py).

Exact commands for reproducing `R-013`, `R-015`, `R-016`, `R-017`, and `R-018` are recorded in [`docs/reproduce.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/reproduce.md).

See also [Certified L-Values](certified-l-values.md), [Covering Exclusions](covering-exclusions.md), and [Bundle Index](../index.md).
