---
type: ResearchLedger
title: Perfect Cuboid Results Ledger
description: Authoritative ledger of 41 project results (R-001 through R-041) with status tags, dependencies,
  SHA-256 evidence bindings, and verification logs.
resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/results/ledger.json
status: stable
tags:
- perfect-cuboid
- ledger
- provenance
- number-theory
generated:
  by: perfect-cuboid/build_discovery.py
  at: '2026-12-25'
verified:
- by: process:tools/check_ledger.py
  at: '2026-12-25'
  x-pc-outcome: validated 41 results against schemas/result.schema.json
sources:
- id: ledger
  title: Perfect Cuboid Results Ledger
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/results/ledger.json
  x-pc-path: results/ledger.json
  x-pc-sha256: da557dd24a4c491707e3bef5961e77ab630f44fe5faeebef45145a67e95e1296
- id: result-schema
  title: Result Record JSON Schema
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/schemas/result.schema.json
  x-pc-path: schemas/result.schema.json
  x-pc-sha256: ed9882b836d33e6a2f3748da89c1074594eb640b51df4b82d10b9d86cc1aaa2d
x-pc-scientific-status: MIXED-TAGGED
x-pc-total-results: 41
x-pc-latest-id: R-041
x-pc-counts-by-status:
  COMPUTATIONAL: 28
  CONDITIONAL: 1
  GAP-FOUND: 3
  PROVED-LEAN: 9
x-pc-counts-by-novelty:
  extension: 26
  known: 10
  reproduction: 5
---

# Perfect Cuboid Results Ledger

Canonical source: [`results/ledger.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/results/ledger.json) (SHA-256 `da557dd24a4c4917...`, updated `2026-12-25`).

- **Total recorded results:** 41 (`R-001`–`R-041`)
- **By scientific status:** `COMPUTATIONAL`: 28, `CONDITIONAL`: 1, `GAP-FOUND`: 3, `PROVED-LEAN`: 9
- **By novelty:** `extension`: 26, `known`: 10, `reproduction`: 5

## Recent ledger entries

| ID | Title | Status | Novelty |
| --- | --- | --- | --- |
| `R-036` | 6 further fibers with 151 ≤ m ≤ 250 excluded by certified L-values (fifth batch) | `COMPUTATIONAL` | `extension` |
| `R-037` | 48 more fibers with m ≤ 100 re-proved by certified L-values and covering-curve QC (reproduction) | `COMPUTATIONAL` | `reproduction` |
| `R-038` | 3 further fibers with 151 ≤ m ≤ 250 excluded by certified L-values (sixth batch) | `COMPUTATIONAL` | `extension` |
| `R-039` | Master-tuple reduction for primitive Euler bricks and perfect cuboids (Theorem 2.4) | `PROVED-LEAN` | `known` |
| `R-040` | Algebraic face-exclusion reduction and curve equivalences (Q_AB ↔ E_AB, E_3 ≅ Q_VW, E_uV ~_2 E_2b) | `PROVED-LEAN` | `known` |
| `R-041` | Algebraic covering-class exclusions in Lean 4 (E_0(Q(i)) infinity class and E_pm -> C_pm) | `PROVED-LEAN` | `known` |

See also [Data Package](data-package.md), [Provenance and RO-Crate](provenance-and-rocrate.md), and [Bundle Index](../index.md).
