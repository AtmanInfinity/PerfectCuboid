# Conventions

These rules keep the repository consistent as it grows. Where an established standard
exists, the project follows it instead of inventing its own. Automatic checks enforce most
rules on every change (see `.github/workflows/checks.yml`).

| Topic | Document | Standard followed |
| --- | --- | --- |
| Folder layout and file names | [layout.md](layout.md) | Research-compendium layout |
| Commit messages | [commits.md](commits.md) | [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/) |
| Results ledger | [results.md](results.md) | [JSON Schema 2020-12](https://json-schema.org/) |
| Data files | [data.md](data.md) | [Frictionless Data Package](https://datapackage.org/) |
| Code | [code.md](code.md) | [PEP 8](https://peps.python.org/pep-0008/), checked with [Ruff](https://docs.astral.sh/ruff/) |
| Lean proofs | [lean.md](lean.md) | [Mathlib style guide](https://leanprover-community.github.io/contribute/style.html) |
| Writing and posts | [writing.md](writing.md) | Plain language; status tags in [../program.md](../program.md#status-tags) |
| Cycle and literature reports | [reports.md](reports.md) | [JSON Schema 2020-12](https://json-schema.org/) front matter, bibliography & licensing |
| Website style | [site.md](site.md) | colours, type and figure rules for `site/` |
| External reviews | [reviews.md](reviews.md) | [JSON Schema 2020-12](https://json-schema.org/) request and response |
| Agent citizenship and interoperability | [agent-citizenship.md](agent-citizenship.md) | Multi-agent stewardship, [OKF v0.3](https://github.com/open-knowledge-format/open-knowledge-format), ARD, [W3C PROV](https://www.w3.org/TR/prov-overview/), [RO-Crate 1.1](https://www.researchobject.org/ro-crate/), and FAIR |
| Releases and citation | [releases.md](releases.md) | [Semantic Versioning 2.0.0](https://semver.org/), [CFF 1.2](https://citation-file-format.github.io/) |
| Text formatting | `.editorconfig` | [EditorConfig](https://editorconfig.org/) |
