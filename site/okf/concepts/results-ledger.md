---
type: ResearchLedger
title: Perfect Cuboid Results Ledger
description: Authoritative ledger of 31 project results (R-001 through R-031) with status tags, dependencies,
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
  at: '2026-12-23'
verified:
- by: process:tools/check_ledger.py
  at: '2026-12-23'
  x-pc-outcome: validated 31 results against schemas/result.schema.json
sources:
- id: ledger
  title: Perfect Cuboid Results Ledger
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/results/ledger.json
  x-pc-path: results/ledger.json
  x-pc-sha256: 084e2b28b799a77233f0a4ecc5aa33616c62eb66d9be24c64f77ee1f88b18919
- id: result-schema
  title: Result Record JSON Schema
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/schemas/result.schema.json
  x-pc-path: schemas/result.schema.json
  x-pc-sha256: ed9882b836d33e6a2f3748da89c1074594eb640b51df4b82d10b9d86cc1aaa2d
x-pc-scientific-status: MIXED-TAGGED
x-pc-total-results: 31
x-pc-latest-id: R-031
x-pc-counts-by-status:
  COMPUTATIONAL: 21
  CONDITIONAL: 1
  GAP-FOUND: 3
  PROVED-LEAN: 6
x-pc-counts-by-novelty:
  extension: 21
  known: 7
  reproduction: 3
---

# Perfect Cuboid Results Ledger

Canonical source: [`results/ledger.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/results/ledger.json) (SHA-256 `084e2b28b799a772...`, updated `2026-12-23`).

- **Total recorded results:** 31 (`R-001`–`R-031`)
- **By scientific status:** `COMPUTATIONAL`: 21, `CONDITIONAL`: 1, `GAP-FOUND`: 3, `PROVED-LEAN`: 6
- **By novelty:** `extension`: 21, `known`: 7, `reproduction`: 3

## Recent ledger entries

| ID | Title | Status | Novelty |
| --- | --- | --- | --- |
| `R-026` | 1,418 further fibers with 151 ≤ m ≤ 250 excluded by covering classes | `COMPUTATIONAL` | `extension` |
| `R-027` | 97 further fibers with 151 ≤ m ≤ 250 excluded by certified L-values (first batch) | `COMPUTATIONAL` | `extension` |
| `R-028` | 20 further fibers with 151 ≤ m ≤ 250 excluded by certified L-values (second batch) | `COMPUTATIONAL` | `extension` |
| `R-029` | The six largest test curves with 101 ≤ m ≤ 150: two more fibers excluded unconditionally | `COMPUTATIONAL` | `extension` |
| `R-030` | 5 more fibers with 101 ≤ m ≤ 150 excluded by certified L-values on E_2b | `COMPUTATIONAL` | `extension` |
| `R-031` | 22 further fibers with 151 ≤ m ≤ 250 excluded by certified L-values (third batch) | `COMPUTATIONAL` | `extension` |

See also [Data Package](data-package.md), [Provenance and RO-Crate](provenance-and-rocrate.md), and [Bundle Index](../index.md).
