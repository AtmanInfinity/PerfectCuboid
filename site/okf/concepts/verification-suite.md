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
  at: '2026-12-28'
verified:
- by: process:tools/check_all.py
  at: '2026-12-28'
  x-pc-outcome: all checks passed
runtime: python3.13+pari2.19.1+lean4.37.0
executor:
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/tools/check_all.py
  command: python3 tools/check_all.py
  x-pc-sha256: 6228015aeca54e23b38d2e938c9adb6dcdc111cd8662c4b67f7dc444ca886ab3
attester:
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/.github/workflows/checks.yml
  command: python3 tools/check_all.py && (cd lean && lake build)
  x-pc-sha256: e9a1e33d4c78ca941074582d64eb072645b0414174f159b929fe4d1c7549edd7
sources:
- id: check-all
  title: Master check runner
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/tools/check_all.py
  x-pc-path: tools/check_all.py
  x-pc-sha256: 6228015aeca54e23b38d2e938c9adb6dcdc111cd8662c4b67f7dc444ca886ab3
- id: checks-yml
  title: GitHub Actions CI workflow
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/.github/workflows/checks.yml
  x-pc-path: .github/workflows/checks.yml
  x-pc-sha256: e9a1e33d4c78ca941074582d64eb072645b0414174f159b929fe4d1c7549edd7
x-pc-scientific-status: PROVED-LEAN
---

# Repository Verification Suite and Lean 4 Proof Build

Run `python3 tools/check_all.py` ([`tools/check_all.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/tools/check_all.py)) before every commit, and `cd lean && lake build` to verify all Lean 4 proofs with standard axioms only.

See also [Agent Citizenship](agent-citizenship.md) and [Bundle Index](../index.md).
