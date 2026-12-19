---
type: Attested Computation
title: Covering-Class Exclusions and PARI-Free 2-Selmer Certifier
description: PARI-free coupled 5-curve 2-Selmer sieve reducing positive covering classes to {id, inf},
  coupled with exact 2-Selmer and isogeny-class rank-0 exclusions on E_+, E_-, E_tr.
resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/src/covering_census.py
status: stable
tags:
- attested-computation
- covering-descent
- 2-selmer
- pari-free
generated:
  by: perfect-cuboid/build_discovery.py
  at: '2026-12-19'
verified:
- by: process:pytest/tests/test_covering_census.py
  at: '2026-12-19'
  x-pc-outcome: pass
runtime: python3.13+pari2.19.1
executor:
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/src/covering_census.py
  command: PYTHONPATH=src python3 src/covering_census.py OPEN.csv data/census/covering_m101_150.csv --processes
    4
  x-pc-sha256: 3aedd500c5b276bd47a8923bcacd3566c2aa5ccdbb9e6a46dddd29abd982ffab
attester:
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/src/descent_cert.py
  command: PYTHONPATH=src python3 -m pytest -q tests/test_covering_census.py
  x-pc-sha256: 0e1ad74a052168ab839cfa2efe0dd1ad2042675184efd14503ddf253c010ed16
sources:
- id: covering-math
  title: Covering-class exclusion note
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/docs/math/covering-exclusions.md
  x-pc-path: docs/math/covering-exclusions.md
  x-pc-sha256: 26bcdd41d5e28837855a44aeff4c95a72e6b56a01dddfbf31d03eec16adaf1f8
- id: covering-csv
  title: R-017 covering-class table
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/data/census/covering_m101_150.csv
  x-pc-path: data/census/covering_m101_150.csv
  x-pc-sha256: f79f7af0244c894536cecedafebe7d9a80e19ba9165f5811482e1e1c63c92887
- id: descent-cert
  title: PARI-free 2-Selmer certifier
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/src/descent_cert.py
  x-pc-path: src/descent_cert.py
  x-pc-sha256: 0e1ad74a052168ab839cfa2efe0dd1ad2042675184efd14503ddf253c010ed16
x-pc-scientific-status: COMPUTATIONAL
x-pc-ledger-ids:
- R-017
- R-018
---

# Covering-Class Exclusions and PARI-Free 2-Selmer Certifier

Derivation: [`docs/math/covering-exclusions.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/math/covering-exclusions.md). Runner: [`src/covering_census.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/covering_census.py). PARI-free verifier: [`src/descent_cert.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/descent_cert.py).

See also [Certified L-Values](certified-l-values.md) and [Bundle Index](../index.md).
