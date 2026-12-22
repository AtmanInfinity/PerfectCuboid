---
kind: novelty-review
title: Novelty review of result R-019 (quadratic Chabauty, Mordell-Weil sieving, and covering L-values on 101 <= m <= 150)
date: 2026-12-19
baseline_commit: 5c51348
agents:
  - Google Antigravity (Gemini Neon High, literature check and review)
status: COMPUTATIONAL
ledger_ids:
  - R-019
search_log_updated: true
third_party_license_check: not-applicable
---

# Novelty review of result R-019

Date: 2026-12-19. Produced by Google Antigravity (model Gemini Neon High, reasoning High). Selective
review built on prior search-log entries (`2026-12-17` bielliptic quadratic Chabauty and central
L-values, `2026-12-18` covering-class exclusions, and `2026-12-19` Cipollini package audit in
[`search-log.md`](search-log.md)); not an exhaustive priority search.

## Summary

| Result | Verdict | Closest prior work |
| --- | --- | --- |
| R-019 (84 further exclusions in `101 <= m <= 150`: 5 covering `lcert`, 53 2-torsion translated covering bielliptic QC on `X_pm`/`X_puv`/`X_muv`, 26 unified `X = T^2` QC on `{E_UV, E_UW, E_VW, E_2a}`, bringing `101 <= m <= 150` to 2,520/2,542 settled and 22 open) | **Extension of known range** (`extension`) | Bielliptic quadratic Chabauty via $p$-adic sigma functions: Bianchi [bianchi2020], Bianchi–Padurariu [bianchipadurariu2022], Betts–Duque-Rosero–Hashimoto–Spelier [bdhs2024]. Mordell–Weil sieving: Bruin–Stoll [bruinstoll2010]. Diagonal genus-5 coverings and $p$-adic height / Kummer / bielliptic exclusions on cuboid fibers for `m <= 100`: Stoll [stoll2019], Cipollini [cipollini2026], [cipollinipkg2026] (which covers `m <= 100` only; unlicensed archive, cite-only, zero code/data imported). Central $L$-values: Cremona [cremona1997], [bcdt2001], [grosszagier1986], [kolyvagin1988]. |

## Method vs data

- **Method (`known`):** Bielliptic quadratic Chabauty using $p$-adic sigma functions and minimal-model
  local height tables [bianchi2020], combined with Bruin–Stoll Mordell–Weil sieving [bruinstoll2010]
  and central $L$-value certification [cremona1997], are established techniques. Our clean-room
  2-torsion translated formulation on $X_\pm, X_{+,uv}, X_{-,uv}$ and unified common-$X$ ($X = T^2$)
  formulation on $C_{U,V,W}$ avoid $q$-adic sampling via closed-form bad-prime cancellation
  ([`docs/math/covering-bielliptic-qc.md`](../../docs/math/covering-bielliptic-qc.md)), which is a
  clean engineering and algebraic specialization of known quadratic Chabauty machinery rather than a
  new general theorem.
- **Data (`extension`):** No published paper, preprint, or public repository inspected in our
  2026-12-17 through 2026-12-19 searches provides per-fiber quadratic Chabauty, Mordell–Weil sieve,
  or certified covering $L$-value exclusions in the `101 <= m <= 150` frontier (`R-019` settles 84
  previously open fibers, reducing undecided fibers from 106 to 22).

## Verdict

`extension` (new per-fiber certified exclusion data in `101 <= m <= 150`; underlying methods `known`).
