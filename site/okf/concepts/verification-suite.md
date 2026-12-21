---
type: Attested Computation
title: Repository Verification Suite and Lean 4 Proof Build
description: Automated verification gate checking layout, reports, bibliography, ledger SHA-256s, novelty
  gate, generated pages/discovery/PROV/RO-Crate surfaces, Frictionless data package, lint, commits, pytest,
  and Lean 4 proofs.
resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/tools/check_all.py
status: stable
tags:
- attested-computation
- ci
- lean4
- verification
generated:
  by: perfect-cuboid/build_discovery.py
  at: '2026-12-21'
verified:
- by: process:tools/check_all.py
  at: '2026-12-21'
  x-pc-outcome: all checks passed
runtime: python3.13+pari2.19.1+lean4.37.0
executor:
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/tools/check_all.py
  command: python3 tools/check_all.py
  x-pc-sha256: 43ca30c3db3dd81fad065b7305ab32a1cf41f9e1b8214405a5cb37f5007b580d
attester:
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/.github/workflows/checks.yml
  command: python3 tools/check_all.py && (cd lean && lake build)
  x-pc-sha256: e7b8dba43e83107d78f324258a7eff3dc0d752e8aa89ca6153be589799fbe692
sources:
- id: check-all
  title: Master check runner
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/tools/check_all.py
  x-pc-path: tools/check_all.py
  x-pc-sha256: 43ca30c3db3dd81fad065b7305ab32a1cf41f9e1b8214405a5cb37f5007b580d
- id: checks-yml
  title: GitHub Actions CI workflow
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/.github/workflows/checks.yml
  x-pc-path: .github/workflows/checks.yml
  x-pc-sha256: e7b8dba43e83107d78f324258a7eff3dc0d752e8aa89ca6153be589799fbe692
x-pc-scientific-status: PROVED-LEAN
---

# Repository Verification Suite and Lean 4 Proof Build

Run `python3 tools/check_all.py` ([`tools/check_all.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/tools/check_all.py)) before every commit, and `cd lean && lake build` to verify all Lean 4 proofs with standard axioms only.

See also [Agent Citizenship](agent-citizenship.md) and [Bundle Index](../index.md).
