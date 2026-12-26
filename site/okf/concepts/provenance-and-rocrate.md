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
  at: '2026-12-25'
verified:
- by: process:tools/check_semantics.py
  at: '2026-12-25'
  x-pc-outcome: validated RO-Crate 1.1 (rocrate-validator), W3C PROV-O SHACL (pyshacl), CodeMeta 2.0,
    and CycloneDX 1.5 SBOM
sources:
- id: prov-jsonld
  title: W3C PROV-JSONLD provenance graph
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/site/provenance/prov.jsonld
  x-pc-path: site/provenance/prov.jsonld
  x-pc-sha256: 893bdfa744481514f888267abd5992d97c262c8d5abe89e33dd183f7f045d9e3
- id: prov-shapes
  title: W3C PROV-O SHACL validation shapes
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/schemas/prov-shapes.ttl
  x-pc-path: schemas/prov-shapes.ttl
  x-pc-sha256: a803df1fbfdf3f053283754a5b2d2043b2d1978e261bdda83f6d444c8a545f45
- id: codemeta-json
  title: CodeMeta 2.0 software metadata crosswalk
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/codemeta.json
  x-pc-path: codemeta.json
  x-pc-sha256: 5dee4f753d72c6af600fe63778bcb1ca55e5a833315334671f072fd1f092fa17
- id: sbom-cdx
  title: CycloneDX 1.5 software bill of materials
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/site/sbom.cdx.json
  x-pc-path: site/sbom.cdx.json
  x-pc-sha256: 580bb6afe39ad23fdbccc5f8367444832abb98de5bd6a56263c28d957b1afb0e
- id: reuse-toml
  title: REUSE 3.3 SPDX license and copyright mapping
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/REUSE.toml
  x-pc-path: REUSE.toml
  x-pc-sha256: 9f86a7466331b9d5d491767dc441ab6d75578942e4f68e2e0c2650236ff5d9be
- id: citation-cff
  title: Citation File Format 1.2 descriptor
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/CITATION.cff
  x-pc-path: CITATION.cff
  x-pc-sha256: 655c0059dac5b595c0790b7ca9e29624a84dfed1144053ea49c01af5c452e5c4
- id: zenodo-json
  title: Zenodo archival metadata
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/.zenodo.json
  x-pc-path: .zenodo.json
  x-pc-sha256: 59527f4d7c1e500c9a5aa4b51b269256c4624f4b7e4ab4551bb6f60fbea09f86
x-pc-scientific-status: GOVERNANCE
x-pc-msc2020:
- 11D25
- 11G05
- 11Y50
- 68V20
---

# W3C PROV, RO-Crate 1.1, CodeMeta 2.0, SBOM, and FAIR Alignment

- **W3C PROV-JSONLD graph:** [`site/provenance/prov.jsonld`](../../provenance/prov.jsonld) (SHA-256 `893bdfa744481514...`, validated by [`schemas/prov-shapes.ttl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/schemas/prov-shapes.ttl))
- **RO-Crate 1.1 descriptor:** [`site/ro-crate-metadata.json`](../../ro-crate-metadata.json)
- **CodeMeta 2.0 crosswalk:** [`codemeta.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/codemeta.json) (SHA-256 `5dee4f753d72c6af...`)
- **CycloneDX 1.5 SBOM:** [`site/sbom.cdx.json`](../../sbom.cdx.json) (SHA-256 `580bb6afe39ad23f...`)
- **REUSE 3.3 licensing:** [`REUSE.toml`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/REUSE.toml)
- **MSC 2020 codes:** `11D25` (Cubic and quartic Diophantine equations), `11G05` (Elliptic curves over global fields), `11Y50` (Computer solution of Diophantine equations), `68V20` (Formalization of mathematics in connection with theorem provers)

See also [Results Ledger](results-ledger.md), [Agent Citizenship](agent-citizenship.md), and [Bundle Index](../index.md).
