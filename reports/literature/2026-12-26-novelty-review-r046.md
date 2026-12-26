---
kind: novelty-review
title: "Novelty review of R-046: eight certified opposite-edge ratio exclusions"
date: 2026-12-26
baseline_commit: "f960a57"
agents:
  - "Google-Antigravity:orchestrator-gemini-neon (reasoning High, literature check and verdict)"
status: COMPUTATIONAL
ledger_ids:
  - R-046
search_log_updated: true
third_party_license_check: open-license-verified
---

# Novelty review of R-046: eight certified opposite-edge ratio exclusions

Baseline commit: `f960a570665223ce347e9be4d06e0377d4396ca6`. Date: 2026-12-26.
This review clears ledger entry `R-046` for the repository novelty gate
(`python3 tools/check_novelty_gate.py`).

## Claim reviewed

`R-046` certifies via PARI-free split $2$-isogeny graph $2$-Selmer descent
([`src/descent_cert.py`](../../src/descent_cert.py)) and exact $\mathbb{F}_p$ torsion bounds that
no positive perfect cuboid has edge : opposite face diagonal : space diagonal ratio $c:d:g$ in
`{3:4:5, 4:3:5, 5:12:13, 12:5:13, 8:15:17, 16:63:65, 64:1023:1025, 128:4095:4097}`.

## Literature searched

Prior repository entries in [`search-log.md`](search-log.md) and [`references.bib`](references.bib)
were read first (`stolltesta2010`, `vanluijk2000`, `peschmann2026b`, `cipollini2026`,
`silverman2009`, `kloosterman2007`, `cremona2025`), followed by targeted web searches on
2026-12-26 for:

- `"perfect cuboid" "3:4:5" "opposite" face diagonal space diagonal`
- `"perfect cuboid" "y^2 = x(x+1)(x+t^4)" OR "x(x+(L-K)^2)(x+(L+K)^2)"`
- `"perfect cuboid" "128:4095:4097" OR "64:1023:1025" OR "16:63:65"`
- `"y^2 = x(x+1)(x+t^4)" "K3" elliptic surface rank`

Paywalled indices (MathSciNet, zbMATH) were not queried directly, so absence from the search does
not prove priority.

## Overlap with prior work

- **Underlying fibration and geometry (known):** the projection to $c^2 + d^2 = g^2$ is one of the
  rank-$3$ quadric fibrations of the cuboid surface classified in [stolltesta2010, Section 5].
- **Underlying elliptic curve (known):** for a primitive triple $(H, K, L)$, the curve
  $R^2 = Z(Z+(L-K)^2)(Z+(L+K)^2)$ is the negative quadratic twist of the pair curve $E_{KL}$
  (`R-040`), isomorphic over $\mathbb{Q}$ to $E_{UW}^{(-1)}$ (for 6 of the 8 ratios) or
  $2$-isogenous over $\mathbb{Q}$ to $E_{UW}$ (for `3:4:5` and `5:12:13`).
- **Methods (known):** full $2$-Selmer descent via split $2$-isogenies is standard
  ([silverman2009, VII.6.3 and X.1]); the elliptic K3 rank formula is the Shioda–Tate formula
  ([kloosterman2007, Theorem 2.4]); saturation of rank-$1$ generators uses `mwrank 20250122`
  ([cremona2025]).
- **Distinct from master-tuple exclusions:** [peschmann2026b] and [cipollini2026] exclude fixed
  face ratios $a:b:d$ ($m \le 100$). Fixing $c:d:g = H:K:L$ is a transverse slice across all
  master-tuple fibers (fixing $T = WH/K$ on a given face $(U,V,W)$).

## Verdict

**`extension`** (data / certified exclusions not found in the literature searched; does not claim
priority). The projection, curve family, descent method, and K3 rank formula are all **known**.
What was not found in the literature searched is the explicit set of eight certified
opposite-edge ratio exclusions (plus the two saturated rank-$1$ generators and the explicit
infinite positive-rank specialization family documented in
[`2026-12-26-opposite-edge-certificates.md`](2026-12-26-opposite-edge-certificates.md)).
