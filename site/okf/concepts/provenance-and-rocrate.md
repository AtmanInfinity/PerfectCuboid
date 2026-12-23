---
type: ScholarlyMetadata
title: W3C PROV, RO-Crate 1.1, CodeMeta 2.0, SBOM, REUSE 3.3, and FAIR Profile
description: Linked-data provenance graph (W3C PROV-JSONLD + SHACL), RO-Crate 1.1 descriptor, CodeMeta
  2.0 crosswalk, CycloneDX 1.5 SBOM, and REUSE 3.3 SPDX licensing for FAIR reuse.
resource: https://atmaninfinity.github.io/PerfectCuboid/ro-crate-metadata.json
status: stable
tags:
- w3c-prov
- shacl
- ro-crate
- codemeta
- sbom
- reuse
- fair
- linked-data
generated:
  by: perfect-cuboid/build_discovery.py
  at: '2026-12-23'
verified:
- by: process:tools/check_semantics.py
  at: '2026-12-23'
  x-pc-outcome: validated RO-Crate 1.1 (rocrate-validator), W3C PROV-O SHACL (pyshacl), CodeMeta 2.0,
    and CycloneDX 1.5 SBOM
sources:
- id: prov-jsonld
  title: W3C PROV-JSONLD provenance graph
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/site/provenance/prov.jsonld
  x-pc-path: site/provenance/prov.jsonld
  x-pc-sha256: e958852167a04fa9a907bff117e8a52e088c792d119f36f3b7c7383e7a41628c
- id: prov-shapes
  title: W3C PROV-O SHACL validation shapes
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/schemas/prov-shapes.ttl
  x-pc-path: schemas/prov-shapes.ttl
  x-pc-sha256: a803df1fbfdf3f053283754a5b2d2043b2d1978e261bdda83f6d444c8a545f45
- id: codemeta-json
  title: CodeMeta 2.0 software metadata crosswalk
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/codemeta.json
  x-pc-path: codemeta.json
  x-pc-sha256: c413361bc9b0b2ec4260f1bbc4658662caccbb400c45cbfef63be68eb5021891
- id: sbom-cdx
  title: CycloneDX 1.5 software bill of materials
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/site/sbom.cdx.json
  x-pc-path: site/sbom.cdx.json
  x-pc-sha256: beea441c70654d2c88d8f050564c272953789993569b9f1a9c3a64ca9fa7feb4
- id: reuse-toml
  title: REUSE 3.3 SPDX license and copyright mapping
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/REUSE.toml
  x-pc-path: REUSE.toml
  x-pc-sha256: 4ea1b984517800689d3ed6cfe78c54a26d2d98830c1c76bf27a402af9bcd133a
- id: citation-cff
  title: Citation File Format 1.2 descriptor
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/CITATION.cff
  x-pc-path: CITATION.cff
  x-pc-sha256: da784cdb45a2fc1f8e17940d6c69edfa673be81cbffe34498189c3513da9ad84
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

# W3C PROV, RO-Crate 1.1, CodeMeta 2.0, SBOM, and FAIR Alignment

- **W3C PROV-JSONLD graph:** [`site/provenance/prov.jsonld`](../../provenance/prov.jsonld) (SHA-256 `e958852167a04fa9...`, validated by [`schemas/prov-shapes.ttl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/schemas/prov-shapes.ttl))
- **RO-Crate 1.1 descriptor:** [`site/ro-crate-metadata.json`](../../ro-crate-metadata.json)
- **CodeMeta 2.0 crosswalk:** [`codemeta.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/codemeta.json) (SHA-256 `c413361bc9b0b2ec...`)
- **CycloneDX 1.5 SBOM:** [`site/sbom.cdx.json`](../../sbom.cdx.json) (SHA-256 `beea441c70654d2c...`)
- **REUSE 3.3 licensing:** [`REUSE.toml`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/REUSE.toml)
- **MSC 2020 codes:** `11D25` (Cubic and quartic Diophantine equations), `11G05` (Elliptic curves over global fields), `11Y50` (Computer solution of Diophantine equations), `68V20` (Formalization of mathematics in connection with theorem provers)

See also [Results Ledger](results-ledger.md), [Agent Citizenship](agent-citizenship.md), and [Bundle Index](../index.md).
