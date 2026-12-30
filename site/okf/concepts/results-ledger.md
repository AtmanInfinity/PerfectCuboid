---
type: ResearchLedger
title: Perfect Cuboid Results Ledger
description: Authoritative ledger of 51 project results (R-001 through R-051) with status tags, dependencies,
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
  x-pc-outcome: validated 51 results against schemas/result.schema.json
sources:
- id: ledger
  title: Perfect Cuboid Results Ledger
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/results/ledger.json
  x-pc-path: results/ledger.json
  x-pc-sha256: ba2378e5c580f4335edb92375a2690dd9529bc95783849eccfb63b790d441f6d
- id: result-schema
  title: Result Record JSON Schema
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/schemas/result.schema.json
  x-pc-path: schemas/result.schema.json
  x-pc-sha256: ed9882b836d33e6a2f3748da89c1074594eb640b51df4b82d10b9d86cc1aaa2d
x-pc-scientific-status: MIXED-TAGGED
x-pc-total-results: 51
x-pc-latest-id: R-051
x-pc-counts-by-status:
  COMPUTATIONAL: 37
  CONDITIONAL: 1
  GAP-FOUND: 3
  PROVED-LEAN: 10
x-pc-counts-by-novelty:
  extension: 32
  known: 11
  reproduction: 8
---

# Perfect Cuboid Results Ledger

Canonical source: [`results/ledger.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/results/ledger.json) (SHA-256 `ba2378e5c580f433...`, updated `2026-12-28`).

- **Total recorded results:** 51 (`R-001`–`R-051`)
- **By scientific status:** `COMPUTATIONAL`: 37, `CONDITIONAL`: 1, `GAP-FOUND`: 3, `PROVED-LEAN`: 10
- **By novelty:** `extension`: 32, `known`: 11, `reproduction`: 8

## Recent ledger entries

| ID | Title | Status | Novelty |
| --- | --- | --- | --- |
| `R-046` | Eight opposite-edge ratios c:d:g excluded by PARI-free 2-Selmer descent | `COMPUTATIONAL` | `extension` |
| `R-047` | All 2,040 fibers with m <= 100 re-proved, none depending on Magma (reproduction) | `COMPUTATIONAL` | `reproduction` |
| `R-048` | 311 fibers with 101 <= m <= 300 excluded by proved t2, cross and H-quotient QC | `COMPUTATIONAL` | `extension` |
| `R-049` | 269 fibers with 101 <= m <= 300 excluded by cycle-30 covering-curve QC with proved root counts | `COMPUTATIONAL` | `extension` |
| `R-050` | 113 fibers with 101 <= m <= 300 excluded by rank 0 of E_VW through its isogeny class | `COMPUTATIONAL` | `extension` |
| `R-051` | (248, 153) excluded by certified L(E_UV, 1) and (199, 44) by QC on the genus-2 quotient H | `COMPUTATIONAL` | `extension` |

See also [Data Package](data-package.md), [Provenance and RO-Crate](provenance-and-rocrate.md), and [Bundle Index](../index.md).
