---
type: ResearchLedger
title: Perfect Cuboid Results Ledger
description: Authoritative ledger of 32 project results (R-001 through R-032) with status tags, dependencies,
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
  x-pc-outcome: validated 32 results against schemas/result.schema.json
sources:
- id: ledger
  title: Perfect Cuboid Results Ledger
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/results/ledger.json
  x-pc-path: results/ledger.json
  x-pc-sha256: db5d1b10fba374068e14f79425fc29509167782e0d43a0ac570d4e8bf1b6594f
- id: result-schema
  title: Result Record JSON Schema
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/schemas/result.schema.json
  x-pc-path: schemas/result.schema.json
  x-pc-sha256: ed9882b836d33e6a2f3748da89c1074594eb640b51df4b82d10b9d86cc1aaa2d
x-pc-scientific-status: MIXED-TAGGED
x-pc-total-results: 32
x-pc-latest-id: R-032
x-pc-counts-by-status:
  COMPUTATIONAL: 22
  CONDITIONAL: 1
  GAP-FOUND: 3
  PROVED-LEAN: 6
x-pc-counts-by-novelty:
  extension: 22
  known: 7
  reproduction: 3
---

# Perfect Cuboid Results Ledger

Canonical source: [`results/ledger.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/results/ledger.json) (SHA-256 `db5d1b10fba37406...`, updated `2026-12-23`).

- **Total recorded results:** 32 (`R-001`–`R-032`)
- **By scientific status:** `COMPUTATIONAL`: 22, `CONDITIONAL`: 1, `GAP-FOUND`: 3, `PROVED-LEAN`: 6
- **By novelty:** `extension`: 22, `known`: 7, `reproduction`: 3

## Recent ledger entries

| ID | Title | Status | Novelty |
| --- | --- | --- | --- |
| `R-027` | 97 further fibers with 151 ≤ m ≤ 250 excluded by certified L-values (first batch) | `COMPUTATIONAL` | `extension` |
| `R-028` | 20 further fibers with 151 ≤ m ≤ 250 excluded by certified L-values (second batch) | `COMPUTATIONAL` | `extension` |
| `R-029` | The six largest test curves with 101 ≤ m ≤ 150: two more fibers excluded unconditionally | `COMPUTATIONAL` | `extension` |
| `R-030` | 5 more fibers with 101 ≤ m ≤ 150 excluded by certified L-values on E_2b | `COMPUTATIONAL` | `extension` |
| `R-031` | 22 further fibers with 151 ≤ m ≤ 250 excluded by certified L-values (third batch) | `COMPUTATIONAL` | `extension` |
| `R-032` | 59 fibers with 101 ≤ m ≤ 150 excluded by covering-curve quadratic Chabauty (proved) | `COMPUTATIONAL` | `extension` |

See also [Data Package](data-package.md), [Provenance and RO-Crate](provenance-and-rocrate.md), and [Bundle Index](../index.md).
