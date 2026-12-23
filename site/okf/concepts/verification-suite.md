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
  at: '2026-12-22'
verified:
- by: process:tools/check_all.py
  at: '2026-12-22'
  x-pc-outcome: all checks passed
runtime: python3.13+pari2.19.1+lean4.37.0
executor:
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/tools/check_all.py
  command: python3 tools/check_all.py
  x-pc-sha256: 2fe7500d660f36bc053efc8446882c641713648d1de4e86bb10d0738f638ba0c
attester:
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/.github/workflows/checks.yml
  command: python3 tools/check_all.py && (cd lean && lake build)
  x-pc-sha256: 73e269f6bb85f88a3aedfa4fbae0a9640ccfd183102489c71f3fc3cac601c5ae
sources:
- id: check-all
  title: Master check runner
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/tools/check_all.py
  x-pc-path: tools/check_all.py
  x-pc-sha256: 2fe7500d660f36bc053efc8446882c641713648d1de4e86bb10d0738f638ba0c
- id: checks-yml
  title: GitHub Actions CI workflow
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/.github/workflows/checks.yml
  x-pc-path: .github/workflows/checks.yml
  x-pc-sha256: 73e269f6bb85f88a3aedfa4fbae0a9640ccfd183102489c71f3fc3cac601c5ae
x-pc-scientific-status: PROVED-LEAN
---

# Repository Verification Suite and Lean 4 Proof Build

Run `python3 tools/check_all.py` ([`tools/check_all.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/tools/check_all.py)) before every commit, and `cd lean && lake build` to verify all Lean 4 proofs with standard axioms only.

See also [Agent Citizenship](agent-citizenship.md) and [Bundle Index](../index.md).
