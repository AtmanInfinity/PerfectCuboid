---
type: ResearchLedger
title: Perfect Cuboid Results Ledger
description: Authoritative ledger of 24 project results (R-001 through R-024) with status tags, dependencies,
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
  at: '2026-12-21'
verified:
- by: process:tools/check_ledger.py
  at: '2026-12-21'
  x-pc-outcome: validated 24 results against schemas/result.schema.json
sources:
- id: ledger
  title: Perfect Cuboid Results Ledger
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/results/ledger.json
  x-pc-path: results/ledger.json
  x-pc-sha256: 8cf21d58cc9e12c5c831a0d622e8124e99f528a0491a5d7626f0d551c6446d46
- id: result-schema
  title: Result Record JSON Schema
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/schemas/result.schema.json
  x-pc-path: schemas/result.schema.json
  x-pc-sha256: ed9882b836d33e6a2f3748da89c1074594eb640b51df4b82d10b9d86cc1aaa2d
x-pc-scientific-status: MIXED-TAGGED
x-pc-total-results: 24
x-pc-latest-id: R-024
x-pc-counts-by-status:
  COMPUTATIONAL: 14
  CONDITIONAL: 1
  GAP-FOUND: 3
  PROVED-LEAN: 6
x-pc-counts-by-novelty:
  extension: 14
  known: 7
  reproduction: 3
---

# Perfect Cuboid Results Ledger

Canonical source: [`results/ledger.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/results/ledger.json) (SHA-256 `8cf21d58cc9e12c5...`, updated `2026-12-21`).

- **Total recorded results:** 24 (`R-001`–`R-024`)
- **By scientific status:** `COMPUTATIONAL`: 14, `CONDITIONAL`: 1, `GAP-FOUND`: 3, `PROVED-LEAN`: 6
- **By novelty:** `extension`: 14, `known`: 7, `reproduction`: 3

## Recent ledger entries

| ID | Title | Status | Novelty |
| --- | --- | --- | --- |
| `R-019` | Quadratic Chabauty, Mordell-Weil sieving, and L-values: 84 fibers (101 ≤ m ≤ 150) | `GAP-FOUND` | `extension` |
| `R-020` | Covering-class exclusions with corrected trace curves: 295 further fibers with 101 ≤ m ≤ 150 | `COMPUTATIONAL` | `extension` |
| `R-021` | Certified L-values on the open fibers: 2 further fibers with 101 ≤ m ≤ 150 | `COMPUTATIONAL` | `extension` |
| `R-022` | Higher 2-power isogeny descent (Magma): 16 further fibers with 101 ≤ m ≤ 150, conditional on Magma | `CONDITIONAL` | `extension` |
| `R-023` | 5,023 of 8,125 fibers with 151 ≤ m ≤ 250 excluded by five factor curves | `COMPUTATIONAL` | `extension` |
| `R-024` | 990 further fibers with 151 ≤ m ≤ 250 excluded by 2-descent on isogenous curves | `COMPUTATIONAL` | `extension` |

See also [Data Package](data-package.md), [Provenance and RO-Crate](provenance-and-rocrate.md), and [Bundle Index](../index.md).
