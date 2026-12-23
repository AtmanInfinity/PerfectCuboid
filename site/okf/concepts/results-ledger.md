---
type: ResearchLedger
title: Perfect Cuboid Results Ledger
description: Authoritative ledger of 30 project results (R-001 through R-030) with status tags, dependencies,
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
  x-pc-outcome: validated 30 results against schemas/result.schema.json
sources:
- id: ledger
  title: Perfect Cuboid Results Ledger
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/results/ledger.json
  x-pc-path: results/ledger.json
  x-pc-sha256: ecb4a5268c2c71dfa5a13ffe46f8e61ec9e45b9bc69b9df8ad5049f2e4e186b8
- id: result-schema
  title: Result Record JSON Schema
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/schemas/result.schema.json
  x-pc-path: schemas/result.schema.json
  x-pc-sha256: ed9882b836d33e6a2f3748da89c1074594eb640b51df4b82d10b9d86cc1aaa2d
x-pc-scientific-status: MIXED-TAGGED
x-pc-total-results: 30
x-pc-latest-id: R-030
x-pc-counts-by-status:
  COMPUTATIONAL: 20
  CONDITIONAL: 1
  GAP-FOUND: 3
  PROVED-LEAN: 6
x-pc-counts-by-novelty:
  extension: 20
  known: 7
  reproduction: 3
---

# Perfect Cuboid Results Ledger

Canonical source: [`results/ledger.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/results/ledger.json) (SHA-256 `ecb4a5268c2c71df...`, updated `2026-12-23`).

- **Total recorded results:** 30 (`R-001`–`R-030`)
- **By scientific status:** `COMPUTATIONAL`: 20, `CONDITIONAL`: 1, `GAP-FOUND`: 3, `PROVED-LEAN`: 6
- **By novelty:** `extension`: 20, `known`: 7, `reproduction`: 3

## Recent ledger entries

| ID | Title | Status | Novelty |
| --- | --- | --- | --- |
| `R-025` | 5 further fibers with 101 ≤ m ≤ 150 excluded by certified L-values | `COMPUTATIONAL` | `extension` |
| `R-026` | 1,418 further fibers with 151 ≤ m ≤ 250 excluded by covering classes | `COMPUTATIONAL` | `extension` |
| `R-027` | 97 further fibers with 151 ≤ m ≤ 250 excluded by certified L-values (first batch) | `COMPUTATIONAL` | `extension` |
| `R-028` | 20 further fibers with 151 ≤ m ≤ 250 excluded by certified L-values (second batch) | `COMPUTATIONAL` | `extension` |
| `R-029` | The six largest test curves with 101 ≤ m ≤ 150: two more fibers excluded unconditionally | `COMPUTATIONAL` | `extension` |
| `R-030` | 5 more fibers with 101 ≤ m ≤ 150 excluded by certified L-values on E_2b | `COMPUTATIONAL` | `extension` |

See also [Data Package](data-package.md), [Provenance and RO-Crate](provenance-and-rocrate.md), and [Bundle Index](../index.md).
