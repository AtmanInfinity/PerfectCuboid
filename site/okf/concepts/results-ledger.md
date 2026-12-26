---
type: ResearchLedger
title: Perfect Cuboid Results Ledger
description: Authoritative ledger of 45 project results (R-001 through R-045) with status tags, dependencies,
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
  x-pc-outcome: validated 45 results against schemas/result.schema.json
sources:
- id: ledger
  title: Perfect Cuboid Results Ledger
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/results/ledger.json
  x-pc-path: results/ledger.json
  x-pc-sha256: d8891ed975318748bd84d0284591da3dbd2ee0708e1961dbaaa041a2a518ec0d
- id: result-schema
  title: Result Record JSON Schema
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/schemas/result.schema.json
  x-pc-path: schemas/result.schema.json
  x-pc-sha256: ed9882b836d33e6a2f3748da89c1074594eb640b51df4b82d10b9d86cc1aaa2d
x-pc-scientific-status: MIXED-TAGGED
x-pc-total-results: 45
x-pc-latest-id: R-045
x-pc-counts-by-status:
  COMPUTATIONAL: 31
  CONDITIONAL: 1
  GAP-FOUND: 3
  PROVED-LEAN: 10
x-pc-counts-by-novelty:
  extension: 27
  known: 11
  reproduction: 7
---

# Perfect Cuboid Results Ledger

Canonical source: [`results/ledger.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/results/ledger.json) (SHA-256 `d8891ed975318748...`, updated `2026-12-25`).

- **Total recorded results:** 45 (`R-001`–`R-045`)
- **By scientific status:** `COMPUTATIONAL`: 31, `CONDITIONAL`: 1, `GAP-FOUND`: 3, `PROVED-LEAN`: 10
- **By novelty:** `extension`: 27, `known`: 11, `reproduction`: 7

## Recent ledger entries

| ID | Title | Status | Novelty |
| --- | --- | --- | --- |
| `R-040` | Algebraic face-exclusion reduction and curve equivalences (Q_AB ↔ E_AB, E_3 ≅ Q_VW, E_uV ~_2 E_2b) | `PROVED-LEAN` | `known` |
| `R-041` | Algebraic covering-class exclusions in Lean 4 (E_0(Q(i)) infinity class and E_pm -> C_pm) | `PROVED-LEAN` | `known` |
| `R-042` | 49 further fibers with 151 <= m <= 250 excluded by proved covering-curve QC | `COMPUTATIONAL` | `extension` |
| `R-043` | Algebraic Q(i)-trace curve reduction E_tr formalized in Lean 4 | `PROVED-LEAN` | `known` |
| `R-044` | 2 further fibers with m <= 100 re-proved by deeper primes in covering-curve QC (reproduction) | `COMPUTATIONAL` | `reproduction` |
| `R-045` | 5 further fibers with m <= 100 re-proved by covering-curve QC (reproduction) | `COMPUTATIONAL` | `reproduction` |

See also [Data Package](data-package.md), [Provenance and RO-Crate](provenance-and-rocrate.md), and [Bundle Index](../index.md).
