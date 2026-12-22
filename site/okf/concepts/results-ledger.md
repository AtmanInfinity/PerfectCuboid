---
type: ResearchLedger
title: Perfect Cuboid Results Ledger
description: Authoritative ledger of 23 project results (R-001 through R-023) with status tags, dependencies,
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
  x-pc-outcome: validated 23 results against schemas/result.schema.json
sources:
- id: ledger
  title: Perfect Cuboid Results Ledger
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/results/ledger.json
  x-pc-path: results/ledger.json
  x-pc-sha256: 8496b813b4eada93513aead959f2620245be0bc1e8d679d23ed013252a69cdc0
- id: result-schema
  title: Result Record JSON Schema
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/schemas/result.schema.json
  x-pc-path: schemas/result.schema.json
  x-pc-sha256: ed9882b836d33e6a2f3748da89c1074594eb640b51df4b82d10b9d86cc1aaa2d
x-pc-scientific-status: MIXED-TAGGED
x-pc-total-results: 23
x-pc-latest-id: R-023
x-pc-counts-by-status:
  COMPUTATIONAL: 13
  CONDITIONAL: 1
  GAP-FOUND: 3
  PROVED-LEAN: 6
x-pc-counts-by-novelty:
  extension: 13
  known: 7
  reproduction: 3
---

# Perfect Cuboid Results Ledger

Canonical source: [`results/ledger.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/results/ledger.json) (SHA-256 `8496b813b4eada93...`, updated `2026-12-21`).

- **Total recorded results:** 23 (`R-001`–`R-023`)
- **By scientific status:** `COMPUTATIONAL`: 13, `CONDITIONAL`: 1, `GAP-FOUND`: 3, `PROVED-LEAN`: 6
- **By novelty:** `extension`: 13, `known`: 7, `reproduction`: 3

## Recent ledger entries

| ID | Title | Status | Novelty |
| --- | --- | --- | --- |
| `R-018` | Certified L-values on covering curves: 22 further fibers with 101 ≤ m ≤ 150 | `GAP-FOUND` | `extension` |
| `R-019` | Quadratic Chabauty, Mordell-Weil sieving, and L-values: 84 fibers (101 ≤ m ≤ 150) | `GAP-FOUND` | `extension` |
| `R-020` | Covering-class exclusions with corrected trace curves: 295 further fibers with 101 ≤ m ≤ 150 | `COMPUTATIONAL` | `extension` |
| `R-021` | Certified L-values on the open fibers: 2 further fibers with 101 ≤ m ≤ 150 | `COMPUTATIONAL` | `extension` |
| `R-022` | Higher 2-power isogeny descent (Magma): 16 further fibers with 101 ≤ m ≤ 150, conditional on Magma | `CONDITIONAL` | `extension` |
| `R-023` | 5,023 of 8,125 fibers with 151 ≤ m ≤ 250 excluded by five factor curves | `COMPUTATIONAL` | `extension` |

See also [Data Package](data-package.md), [Provenance and RO-Crate](provenance-and-rocrate.md), and [Bundle Index](../index.md).
