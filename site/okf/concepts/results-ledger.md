---
type: ResearchLedger
title: Perfect Cuboid Results Ledger
description: Authoritative ledger of 54 project results (R-001 through R-054) with status tags, dependencies,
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
  at: '2027-01-01'
verified:
- by: process:tools/check_ledger.py
  at: '2027-01-01'
  x-pc-outcome: validated 54 results against schemas/result.schema.json
sources:
- id: ledger
  title: Perfect Cuboid Results Ledger
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/results/ledger.json
  x-pc-path: results/ledger.json
  x-pc-sha256: cd15e911ebf3442975e29306e0b1ed371180e7f9f1fe412e2d827594373f9fdb
- id: result-schema
  title: Result Record JSON Schema
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/schemas/result.schema.json
  x-pc-path: schemas/result.schema.json
  x-pc-sha256: ed9882b836d33e6a2f3748da89c1074594eb640b51df4b82d10b9d86cc1aaa2d
x-pc-scientific-status: MIXED-TAGGED
x-pc-total-results: 54
x-pc-latest-id: R-054
x-pc-counts-by-status:
  COMPUTATIONAL: 39
  CONDITIONAL: 1
  GAP-FOUND: 3
  PROVED-LEAN: 11
x-pc-counts-by-novelty:
  extension: 34
  known: 12
  reproduction: 8
---

# Perfect Cuboid Results Ledger

Canonical source: [`results/ledger.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/results/ledger.json) (SHA-256 `cd15e911ebf34429...`, updated `2027-01-01`).

- **Total recorded results:** 54 (`R-001`–`R-054`)
- **By scientific status:** `COMPUTATIONAL`: 39, `CONDITIONAL`: 1, `GAP-FOUND`: 3, `PROVED-LEAN`: 11
- **By novelty:** `extension`: 34, `known`: 12, `reproduction`: 8

## Recent ledger entries

| ID | Title | Status | Novelty |
| --- | --- | --- | --- |
| `R-049` | 269 fibers with 101 <= m <= 300 excluded by cycle-30 covering-curve QC with proved root counts | `COMPUTATIONAL` | `extension` |
| `R-050` | 113 fibers with 101 <= m <= 300 excluded by rank 0 of E_VW through its isogeny class | `COMPUTATIONAL` | `extension` |
| `R-051` | (248, 153) excluded by certified L(E_UV, 1) and (199, 44) by QC on the genus-2 quotient H | `COMPUTATIONAL` | `extension` |
| `R-052` | 56 fibers with 151 <= m <= 300 excluded by proved covering and cross QC with Magma-found generators | `COMPUTATIONAL` | `extension` |
| `R-053` | Plick's constraint: a length divisible by 25 in every perfect cuboid | `PROVED-LEAN` | `known` |
| `R-054` | 117 fibers with 101 <= m <= 300 excluded in Cycle 31 by proved QC and certified L-values | `COMPUTATIONAL` | `extension` |

See also [Data Package](data-package.md), [Provenance and RO-Crate](provenance-and-rocrate.md), and [Bundle Index](../index.md).
