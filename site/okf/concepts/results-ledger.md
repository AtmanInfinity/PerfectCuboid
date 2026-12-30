---
type: ResearchLedger
title: Perfect Cuboid Results Ledger
description: Authoritative ledger of 52 project results (R-001 through R-052) with status tags, dependencies,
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
  x-pc-outcome: validated 52 results against schemas/result.schema.json
sources:
- id: ledger
  title: Perfect Cuboid Results Ledger
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/results/ledger.json
  x-pc-path: results/ledger.json
  x-pc-sha256: a7f41cb7d7992f4b19d87a355d7aede967bcf8d7d2c8985c6070e3acbe3f7463
- id: result-schema
  title: Result Record JSON Schema
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/schemas/result.schema.json
  x-pc-path: schemas/result.schema.json
  x-pc-sha256: ed9882b836d33e6a2f3748da89c1074594eb640b51df4b82d10b9d86cc1aaa2d
x-pc-scientific-status: MIXED-TAGGED
x-pc-total-results: 52
x-pc-latest-id: R-052
x-pc-counts-by-status:
  COMPUTATIONAL: 38
  CONDITIONAL: 1
  GAP-FOUND: 3
  PROVED-LEAN: 10
x-pc-counts-by-novelty:
  extension: 33
  known: 11
  reproduction: 8
---

# Perfect Cuboid Results Ledger

Canonical source: [`results/ledger.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/results/ledger.json) (SHA-256 `a7f41cb7d7992f4b...`, updated `2026-12-28`).

- **Total recorded results:** 52 (`R-001`–`R-052`)
- **By scientific status:** `COMPUTATIONAL`: 38, `CONDITIONAL`: 1, `GAP-FOUND`: 3, `PROVED-LEAN`: 10
- **By novelty:** `extension`: 33, `known`: 11, `reproduction`: 8

## Recent ledger entries

| ID | Title | Status | Novelty |
| --- | --- | --- | --- |
| `R-047` | All 2,040 fibers with m <= 100 re-proved, none depending on Magma (reproduction) | `COMPUTATIONAL` | `reproduction` |
| `R-048` | 311 fibers with 101 <= m <= 300 excluded by proved t2, cross and H-quotient QC | `COMPUTATIONAL` | `extension` |
| `R-049` | 269 fibers with 101 <= m <= 300 excluded by cycle-30 covering-curve QC with proved root counts | `COMPUTATIONAL` | `extension` |
| `R-050` | 113 fibers with 101 <= m <= 300 excluded by rank 0 of E_VW through its isogeny class | `COMPUTATIONAL` | `extension` |
| `R-051` | (248, 153) excluded by certified L(E_UV, 1) and (199, 44) by QC on the genus-2 quotient H | `COMPUTATIONAL` | `extension` |
| `R-052` | 56 fibers with 151 <= m <= 300 excluded by proved covering and cross QC with Magma-found generators | `COMPUTATIONAL` | `extension` |

See also [Data Package](data-package.md), [Provenance and RO-Crate](provenance-and-rocrate.md), and [Bundle Index](../index.md).
