# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html).
No tagged release has been published yet; release notes prepared for the first archived
release live in [`docs/releases/v0.1.0.md`](docs/releases/v0.1.0.md).

## [Unreleased]

### Added

- **Machine-checked Lean 4 proofs (`R-001`–`R-006`)**: Halcke brick non-perfection,
  classical divisibility conditions (3, 5, 9, 11, 16, 7, 13, 17, 19, 29, 37), and Korec's
  theorem on prime factors `4k + 3` of the space diagonal (Lean 4.37.0 / Mathlib).
- **Euler brick and fiber censuses (`R-007`–`R-019`)**:
  - Primitive Euler bricks with odd edge `< 1,000,000` (`R-007`).
  - Reproduction of Peschmann's `m ≤ 100` E3 census (`R-008`, `R-010`) and extension to
    `101 ≤ m ≤ 150` (`R-009`, `R-011`) plus 127 exact E3 certificates for `151 ≤ m ≤ 250` (`R-012`).
  - Five-curve census (`R-013`), E_2b torsion check (`R-014`), complete 640-fiber isogeny
    2-descent (`R-015`), and certified central L-values (`R-016`).
  - Covering-class 5-curve coupled 2-Selmer sieve and E_+, E_-, E_tr rank-0 exclusions (`R-017`,
    +295 fibers), certified central L-values on covering curves (`R-018`, +22 fibers), and
    higher-conductor covering L-values + 2-torsion translated covering bielliptic quadratic Chabauty
    + unified `X = T^2` quadratic Chabauty and Mordell-Weil sieving (`R-019`, +84 fibers),
    reaching **2,520 of 2,542 fibers settled (99.13%, 22 open)** in `101 ≤ m ≤ 150`.
- **Research and verification tools**:
  - `src/lcert/` certified `L(E, 1)` partial-sum evaluator with proved tail and rounding bounds.
  - `src/descent_cert.py` PARI-free positive-witness 2-Selmer rank-0 certificate generator/verifier.
  - `src/covering_census.py` covering-class 2-Selmer and rank-0 census tool.
  - `src/covering_qc.py` 2-torsion translated covering bielliptic QC + Mordell-Weil sieve engine
    and `src/t2_qc.py` unified `X = T^2` QC + `C_{U,V,W}(F_ell)` Mordell-Weil sieve engine.
  - `src/fiber_status.py` canonical combiner reproducing all `R-013`–`R-019` fiber counts.
- **Literature reviews, external audits, and cycle reports**:
  - Worldwide 2021–2026 literature census, 28-cycle reconciliation, Cipollini archive licensing
    audit (`unlicensed-cite-only-no-import`), and Cycles 01–13 including kill-tests of `N01`–`N20`.
  - Independent reviews filed under `reports/reviews/` with structured responses.
- **Governance, interoperability, and FAIR / licensing / validation standards**:
  - JSON Schema 2020-12 contracts for ledger, posts, cycle/literature reports, external review
    requests/responses, ARD manifest, and Integration Surface Registry (`schemas/`).
  - Multi-agent stewardship policy (`docs/conventions/agent-citizenship.md`) and generator
    (`tools/build_discovery.py`) producing synchronized `site/.well-known/ard.json`,
    `site/integration-surface.json`, `site/okf/` (OKF v0.3), `site/provenance/prov.jsonld`
    (W3C PROV-JSONLD), `site/ro-crate-metadata.json` (RO-Crate 1.1), `codemeta.json`
    (CodeMeta 2.0), and `site/sbom.cdx.json` (CycloneDX 1.5 SBOM).
  - Formal semantic validation (`tools/check_semantics.py`) via `rocrate-validator`
    (`ro-crate-1.1` at `RECOMMENDED` severity) and `rdflib` + `pyshacl` against
    `schemas/prov-shapes.ttl` (W3C PROV-O SHACL).
  - REUSE 3.3 SPDX license and copyright compliance (`REUSE.toml` + `LICENSES/`), covering
    Apache-2.0 code/proofs, CC-BY-4.0 text/data, and GPL-2.0-or-later vendored Denis Simon scripts.
  - Frictionless Data Package CSV dialects, primary keys, 21 cross-table foreign keys, and
    field-level range/enum/required constraints across all 27 CSV tables (`data/datapackage.json`).
  - Community health files in `.github/` (`SECURITY.md`, `CODE_OF_CONDUCT.md`,
    `PULL_REQUEST_TEMPLATE.md`, and `ISSUE_TEMPLATE/`).

### Changed

- Completed the 640-fiber isogeny rank table for `R-015` (superseding the initial 519-fiber run)
  and updated `R-016` wording following independent review.
- Aligned `docs/releases/v0.1.0.md` with the current ledger through `R-019`.
