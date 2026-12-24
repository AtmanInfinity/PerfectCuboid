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
  at: '2026-12-24'
verified:
- by: process:tools/check_semantics.py
  at: '2026-12-24'
  x-pc-outcome: validated RO-Crate 1.1 (rocrate-validator), W3C PROV-O SHACL (pyshacl), CodeMeta 2.0,
    and CycloneDX 1.5 SBOM
sources:
- id: prov-jsonld
  title: W3C PROV-JSONLD provenance graph
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/site/provenance/prov.jsonld
  x-pc-path: site/provenance/prov.jsonld
  x-pc-sha256: 1984bfb45029af0613d5def520f52113381f71b1f7e921afebf09b29ecd6e43e
- id: prov-shapes
  title: W3C PROV-O SHACL validation shapes
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/schemas/prov-shapes.ttl
  x-pc-path: schemas/prov-shapes.ttl
  x-pc-sha256: a803df1fbfdf3f053283754a5b2d2043b2d1978e261bdda83f6d444c8a545f45
- id: codemeta-json
  title: CodeMeta 2.0 software metadata crosswalk
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/codemeta.json
  x-pc-path: codemeta.json
  x-pc-sha256: da7e500213821b8aa22c75a81ca4dffb707f2ed8e192db5775a961ea1158bbff
- id: sbom-cdx
  title: CycloneDX 1.5 software bill of materials
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/site/sbom.cdx.json
  x-pc-path: site/sbom.cdx.json
  x-pc-sha256: 01bc4fbf5a19d0664594310c9ed1ae5693cd4bdd6eeb20efac8e34b5b05cd234
- id: reuse-toml
  title: REUSE 3.3 SPDX license and copyright mapping
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/REUSE.toml
  x-pc-path: REUSE.toml
  x-pc-sha256: 1b6774f45491a1b9f3b05e1e697254229652093d97718a3f4c687a17db20a50d
- id: citation-cff
  title: Citation File Format 1.2 descriptor
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/CITATION.cff
  x-pc-path: CITATION.cff
  x-pc-sha256: 128336b741fc62f761d94b40d8fb3cb176b21462839e6a5b9bbb39dc84024eee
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

- **W3C PROV-JSONLD graph:** [`site/provenance/prov.jsonld`](../../provenance/prov.jsonld) (SHA-256 `1984bfb45029af06...`, validated by [`schemas/prov-shapes.ttl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/schemas/prov-shapes.ttl))
- **RO-Crate 1.1 descriptor:** [`site/ro-crate-metadata.json`](../../ro-crate-metadata.json)
- **CodeMeta 2.0 crosswalk:** [`codemeta.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/codemeta.json) (SHA-256 `da7e500213821b8a...`)
- **CycloneDX 1.5 SBOM:** [`site/sbom.cdx.json`](../../sbom.cdx.json) (SHA-256 `01bc4fbf5a19d066...`)
- **REUSE 3.3 licensing:** [`REUSE.toml`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/REUSE.toml)
- **MSC 2020 codes:** `11D25` (Cubic and quartic Diophantine equations), `11G05` (Elliptic curves over global fields), `11Y50` (Computer solution of Diophantine equations), `68V20` (Formalization of mathematics in connection with theorem provers)

See also [Results Ledger](results-ledger.md), [Agent Citizenship](agent-citizenship.md), and [Bundle Index](../index.md).
