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
  at: '2026-12-19'
verified:
- by: process:pytest/tests/test_covering_lcert.py
  at: '2026-12-19'
  x-pc-outcome: pass
runtime: python3.13
executor:
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/src/fiber_status.py
  command: PYTHONPATH=src python3 src/fiber_status.py 101 150 out.csv ...
  x-pc-sha256: 7750d70b2ad0bf54a5617c2367b77f5067e169f6983a4ea23f7da415ca1593ee
attester:
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/tests/test_covering_lcert.py
  command: PYTHONPATH=src python3 -m pytest -q tests/test_covering_lcert.py
  x-pc-sha256: 40f68dd661289e8b8b970764b609798f475a930bdffc2c5d95186b9cee888928
sources:
- id: fiber-status-py
  title: Canonical fiber status combiner
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/src/fiber_status.py
  x-pc-path: src/fiber_status.py
  x-pc-sha256: 7750d70b2ad0bf54a5617c2367b77f5067e169f6983a4ea23f7da415ca1593ee
- id: reproduce
  title: Reproduction commands
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/docs/reproduce.md
  x-pc-path: docs/reproduce.md
  x-pc-sha256: 756c71445533acda615d5b550c8311c1c6c4c8d2162fbdba2ce931ed2a5dd48f
x-pc-scientific-status: COMPUTATIONAL
---

# Canonical Fiber Status Combiner

All per-fiber settled/open counts in ledger entries and reports come from [`src/fiber_status.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/fiber_status.py).

Exact commands for reproducing `R-013`, `R-015`, `R-016`, `R-017`, and `R-018` are recorded in [`docs/reproduce.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/reproduce.md).

See also [Certified L-Values](certified-l-values.md), [Covering Exclusions](covering-exclusions.md), and [Bundle Index](../index.md).
