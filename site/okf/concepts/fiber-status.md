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
  at: '2026-12-23'
verified:
- by: process:pytest/tests/test_covering_lcert.py
  at: '2026-12-23'
  x-pc-outcome: pass
runtime: python3.13
executor:
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/src/fiber_status.py
  command: PYTHONPATH=src python3 src/fiber_status.py 101 150 out.csv ...
  x-pc-sha256: ad4bb0a3bca9743e4576537b4c23dd2349859128a6ef81568340230be8a70699
attester:
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/tests/test_covering_lcert.py
  command: PYTHONPATH=src python3 -m pytest -q tests/test_covering_lcert.py
  x-pc-sha256: b34091e912e6eccc8f046b3d8c1128c856919c84f7058ee041144d3e00d9d99f
sources:
- id: fiber-status-py
  title: Canonical fiber status combiner
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/src/fiber_status.py
  x-pc-path: src/fiber_status.py
  x-pc-sha256: ad4bb0a3bca9743e4576537b4c23dd2349859128a6ef81568340230be8a70699
- id: reproduce
  title: Reproduction commands
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/docs/reproduce.md
  x-pc-path: docs/reproduce.md
  x-pc-sha256: 0148457c096141a0668f80446a729a90f6bc31896be3ccb703ed50fdae7b564f
x-pc-scientific-status: COMPUTATIONAL
---

# Canonical Fiber Status Combiner

All per-fiber settled/open counts in ledger entries and reports come from [`src/fiber_status.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/fiber_status.py).

Exact commands for reproducing `R-013`, `R-015`, `R-016`, `R-017`, and `R-018` are recorded in [`docs/reproduce.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/reproduce.md).

See also [Certified L-Values](certified-l-values.md), [Covering Exclusions](covering-exclusions.md), and [Bundle Index](../index.md).
