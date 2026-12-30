---
type: ResearchLedger
title: Perfect Cuboid Results Ledger
description: Authoritative ledger of 48 project results (R-001 through R-048) with status tags, dependencies,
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
  at: '2026-12-28'
verified:
- by: process:tools/check_ledger.py
  at: '2026-12-28'
  x-pc-outcome: validated 48 results against schemas/result.schema.json
sources:
- id: ledger
  title: Perfect Cuboid Results Ledger
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/results/ledger.json
  x-pc-path: results/ledger.json
  x-pc-sha256: 343e3e16233c88632a1c86b982425ce9da53689bc2975c76118cadf14821c9c1
- id: result-schema
  title: Result Record JSON Schema
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/schemas/result.schema.json
  x-pc-path: schemas/result.schema.json
  x-pc-sha256: ed9882b836d33e6a2f3748da89c1074594eb640b51df4b82d10b9d86cc1aaa2d
x-pc-scientific-status: MIXED-TAGGED
x-pc-total-results: 48
x-pc-latest-id: R-048
x-pc-counts-by-status:
  COMPUTATIONAL: 34
  CONDITIONAL: 1
  GAP-FOUND: 3
  PROVED-LEAN: 10
x-pc-counts-by-novelty:
  extension: 29
  known: 11
  reproduction: 8
---

# Perfect Cuboid Results Ledger

Canonical source: [`results/ledger.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/results/ledger.json) (SHA-256 `343e3e16233c8863...`, updated `2026-12-28`).

- **Total recorded results:** 48 (`R-001`–`R-048`)
- **By scientific status:** `COMPUTATIONAL`: 34, `CONDITIONAL`: 1, `GAP-FOUND`: 3, `PROVED-LEAN`: 10
- **By novelty:** `extension`: 29, `known`: 11, `reproduction`: 8

## Recent ledger entries

| ID | Title | Status | Novelty |
| --- | --- | --- | --- |
| `R-043` | Algebraic Q(i)-trace curve reduction E_tr formalized in Lean 4 | `PROVED-LEAN` | `known` |
| `R-044` | 2 further fibers with m <= 100 re-proved by deeper primes in covering-curve QC (reproduction) | `COMPUTATIONAL` | `reproduction` |
| `R-045` | 5 further fibers with m <= 100 re-proved by covering-curve QC (reproduction) | `COMPUTATIONAL` | `reproduction` |
| `R-046` | Eight opposite-edge ratios c:d:g excluded by PARI-free 2-Selmer descent | `COMPUTATIONAL` | `extension` |
| `R-047` | All 2,040 fibers with m <= 100 re-proved; (32, 15) and (65, 12) without Magma (reproduction) | `COMPUTATIONAL` | `reproduction` |
| `R-048` | 311 fibers with 101 <= m <= 300 excluded by proved t2, cross and H-quotient QC | `COMPUTATIONAL` | `extension` |

See also [Data Package](data-package.md), [Provenance and RO-Crate](provenance-and-rocrate.md), and [Bundle Index](../index.md).
