---
type: ResearchLedger
title: Perfect Cuboid Results Ledger
description: Authoritative ledger of 38 project results (R-001 through R-038) with status tags, dependencies,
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
  x-pc-outcome: validated 38 results against schemas/result.schema.json
sources:
- id: ledger
  title: Perfect Cuboid Results Ledger
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/results/ledger.json
  x-pc-path: results/ledger.json
  x-pc-sha256: 5a41ba52791e03d8ffb7f755fbe1a5373ddcaf6f8de7c8326248cd2fbd960262
- id: result-schema
  title: Result Record JSON Schema
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/schemas/result.schema.json
  x-pc-path: schemas/result.schema.json
  x-pc-sha256: ed9882b836d33e6a2f3748da89c1074594eb640b51df4b82d10b9d86cc1aaa2d
x-pc-scientific-status: MIXED-TAGGED
x-pc-total-results: 38
x-pc-latest-id: R-038
x-pc-counts-by-status:
  COMPUTATIONAL: 28
  CONDITIONAL: 1
  GAP-FOUND: 3
  PROVED-LEAN: 6
x-pc-counts-by-novelty:
  extension: 26
  known: 7
  reproduction: 5
---

# Perfect Cuboid Results Ledger

Canonical source: [`results/ledger.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/results/ledger.json) (SHA-256 `5a41ba52791e03d8...`, updated `2026-12-25`).

- **Total recorded results:** 38 (`R-001`–`R-038`)
- **By scientific status:** `COMPUTATIONAL`: 28, `CONDITIONAL`: 1, `GAP-FOUND`: 3, `PROVED-LEAN`: 6
- **By novelty:** `extension`: 26, `known`: 7, `reproduction`: 5

## Recent ledger entries

| ID | Title | Status | Novelty |
| --- | --- | --- | --- |
| `R-033` | 4 further fibers with 151 ≤ m ≤ 250 excluded by certified L-values (fourth batch) | `COMPUTATIONAL` | `extension` |
| `R-034` | 10 more fibers with 101 ≤ m ≤ 150 excluded by covering-curve QC with new generators | `COMPUTATIONAL` | `extension` |
| `R-035` | 1,134 more fibers with m ≤ 100 re-proved with this project's own tests (reproduction) | `COMPUTATIONAL` | `reproduction` |
| `R-036` | 6 further fibers with 151 ≤ m ≤ 250 excluded by certified L-values (fifth batch) | `COMPUTATIONAL` | `extension` |
| `R-037` | 48 more fibers with m ≤ 100 re-proved by certified L-values and covering-curve QC (reproduction) | `COMPUTATIONAL` | `reproduction` |
| `R-038` | 3 further fibers with 151 ≤ m ≤ 250 excluded by certified L-values (sixth batch) | `COMPUTATIONAL` | `extension` |

See also [Data Package](data-package.md), [Provenance and RO-Crate](provenance-and-rocrate.md), and [Bundle Index](../index.md).
