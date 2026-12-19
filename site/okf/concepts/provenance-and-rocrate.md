---
type: ScholarlyMetadata
title: W3C PROV Provenance Graph, RO-Crate 1.1, and FAIR Profile
description: Linked-data provenance graph (W3C PROV-JSONLD) and RO-Crate 1.1 descriptor packaging all
  ledger claims, datasets, software versions, dual licenses, and MSC 2020 codes for FAIR reuse.
resource: https://atmaninfinity.github.io/PerfectCuboid/ro-crate-metadata.json
status: stable
tags:
- w3c-prov
- ro-crate
- fair
- provenance
- linked-data
generated:
  by: perfect-cuboid/build_discovery.py
  at: '2026-12-19'
verified:
- by: process:tools/build_discovery.py
  at: '2026-12-19'
  x-pc-outcome: validated W3C PROV-JSONLD and RO-Crate 1.1 graph integrity
sources:
- id: prov-jsonld
  title: W3C PROV-JSONLD provenance graph
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/site/provenance/prov.jsonld
  x-pc-path: site/provenance/prov.jsonld
  x-pc-sha256: e23d49075a9b96fda7055c9f8d9d49a2cdc0b5b29bebcbad23d4739dd7907db9
- id: citation-cff
  title: Citation File Format 1.2 descriptor
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/CITATION.cff
  x-pc-path: CITATION.cff
  x-pc-sha256: 39c5f296c5b1c5793b06245b268055f2d19c4a93b6d6d6bf6fe1db526ee474d5
- id: zenodo-json
  title: Zenodo archival metadata
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/.zenodo.json
  x-pc-path: .zenodo.json
  x-pc-sha256: fd47b61fd38d59fcbd36961cbb521fa740f8707573bae32f8530413d1b6447f5
x-pc-scientific-status: GOVERNANCE
x-pc-msc2020:
- 11D25
- 11G05
- 11Y50
- 68V20
---

# W3C PROV, RO-Crate 1.1, and FAIR Alignment

- **W3C PROV-JSONLD graph:** [`site/provenance/prov.jsonld`](../../provenance/prov.jsonld) (SHA-256 `e23d49075a9b96fd...`)
- **RO-Crate 1.1 descriptor:** [`site/ro-crate-metadata.json`](../../ro-crate-metadata.json)
- **MSC 2020 codes:** `11D25` (Cubic and quartic Diophantine equations), `11G05` (Elliptic curves over global fields), `11Y50` (Computer solution of Diophantine equations), `68V20` (Formalization of mathematics in connection with theorem provers)

See also [Results Ledger](results-ledger.md), [Agent Citizenship](agent-citizenship.md), and [Bundle Index](../index.md).
