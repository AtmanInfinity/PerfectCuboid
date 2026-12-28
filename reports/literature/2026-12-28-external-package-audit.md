---
kind: external-audit
title: Audit of twelve agent packages and corrections found against main at 58ea256
date: "2026-12-28"
baseline_commit: "58ea256"
agents:
  - Claude (Anthropic), model Claude Opus 5.5 (claude-opus-5-5), reasoning setting not shown in its interface; audit, PARI/GP re-runs and corrections
status: GAP-FOUND
ledger_ids:
  - R-046
search_log_updated: true
third_party_license_check: not-applicable
---

# Audit of twelve agent packages and corrections found against `main` at `58ea256`

- **Date:** 2026-12-28
- **Baseline commit:** `58ea256` (GitHub `main`)
- **Scope:** twelve archives and notes returned by other AI agents on 2026-12-26 and 2026-12-27:
  three Codex (OpenAI, GPT-6 Luna) Lorentz and opposite-edge bundles, one outgoing review package
  (commit `77d93a0`), two ChatGPT (OpenAI) reviews (model 6 Luna, reasoning Extra High; started
  2026-12-27T00:38−05:00 on commit `045a7a2` and 2026-12-27T11:09−05:00 on commit `77d93a0`), and
  material outside this repository's scope. The archives were treated as data; nothing from them was
  run.
- **Tools:** Python 3.13, cypari2 2.2.9 with PARI/GP 2.19.1 [pari2191, cypari2], the repository's
  own checks, and the OpenAlex reference resolver for bibliography metadata.

## 1. Verdict

Claude confirmed five problems in the repository at `58ea256`, all first reported by the two
ChatGPT reviews, and found one missing bibliography entry. None changes a ledger result.

The fix for problem 4 changes the `2–100` count from `2,039 / 2,040` to `2,038 / 2,040`
unconditionally re-proved.

The three Codex bundles were already reconciled in
[`2026-12-26-opposite-edge-certificates.md`](2026-12-26-opposite-edge-certificates.md) (`R-046`);
nothing further from them is needed.

## 2. Problems found

| # | Where | Problem | How it was checked | Fix |
| --- | --- | --- | --- | --- |
| 1 | `src/fisher_ct_pairing.py`, `_is_local_square` | A fixed `O(p^16)` precision reports a square once the valuation reaches 16 | PARI returns `issquare(3·2^20 + O(2^16)) = 1` and `issquare(3·2^20 + O(2^40)) = 0`; likewise for `2·3^20` at 3 | Exact test of valuation and unit part, with a new test |
| 2 | `src/fisher_2power_tower.py`, `ct_pairing_from_local_values` | Passes `-1` for the real place; PARI refuses it as a prime | `hilbert(-1, -1, -1)` raises `not a prime number in hilbertii: -1`; `hilbert(-1, -1, 0) = -1` | Passes `"real"`, with a new test |
| 3 | `tools/check_census_sync.py` | The history comparison runs only when `fiber_history.py` exits 0, so a crash passes | Read the code; new test feeds a failing exit, empty output and a missing band | Each now fails the gate |
| 4 | `data/census/cross_qc_e2b_c27_32_15_m2_100.csv` | The `(e_minus, e2b)` pairing behind the `(32, 15)` exclusion has no implementation in `src/` | `src/cross_qc.py` pairs only `uw`, `vw` and `uv` with `e2b`; no file in `src/` or `tools/` writes mode `cross_e2b` | `(32, 15)` counts as earlier work only (`tools/build_status.py` no longer overlays the file; `tools/fiber_history.py` lists the rows as tried, not closed); the data file is unchanged |
| 5 | `docs/program.md` W2 and W3; [`2026-12-27-euclidean-tensor-geometry.md`](2026-12-27-euclidean-tensor-geometry.md) | Outdated counts; the preprint's authors given as not retrieved | Rebuilt status tables; OpenAlex record of `arXiv:2612.34058` | Current counts; dated correction citing [bryant2026] |
| 6 | `reports/literature/references.bib` | The pairing code uses Fisher's binary-quartic paper, which had no entry | OpenAlex: Research in Number Theory (2022), DOI `10.1007/s40993-022-00376-z`, not retracted | Added [fisher2022]; the docstring cites the key |

The new tests for rows 1–3 pass, and the earlier Fisher tests on `E_17`, `E_34`,
`E_73`, `E_82` and `(65, 12)` give the same results as before, so the corrected helpers do not change
any recorded matrix.

## 3. Independent re-checks

- **Opposite-edge ratios (`R-046`).** PARI `ellrank` and `elltors` on the eleven curves
  `y² = x(x + r)(x + s)` recorded in the certificates give rank `0` and torsion of order `8` for the
  eight excluded ratios, and rank exactly `1` for `15:8:17`, `32:255:257` and `256:16383:16385`,
  as recorded. This is a re-run with the same software family, not an independent method.
- **Census counts.** `tools/build_status.py` at `77d93a0` gives `2,039 / 2,040`, `5,967 / 6,116` and
  `9,612 / 10,125`, the counts the second ChatGPT review reports, and the same at `58ea256`. After the fix for
  problem 4 they are `2,038 / 2,040`, `5,967 / 6,116` and `9,612 / 10,125`, and
  `tools/fiber_history.py` agrees on every fiber (664 fibers not closed unconditionally in both:
  2 + 149 + 513).
- **Not checked.** Four rows of the Cycle 27 `t2_qc` batch, `(168, 47)`, `(168, 155)`, `(170, 39)`
  and `(176, 41)`, gave intermediate survivor counts on replay that differ from the stored ones,
  as reported by the first ChatGPT review; their final survivor counts are `0` in both. The cause
  was not investigated. The real-place sampler in `src/fisher_2power_tower.py` still raises
  `NotImplementedError` for negative `eta`.

## 4. Checks

Run on the corrected tree with the versions the repository pins (`tools/requirements.txt`,
`lean/lean-toolchain`, `lean/lakefile.toml` and the checks workflow).

- `python3 tools/check_all.py --keep-going`: all 14 checks pass (`pytest`: 563 passed,
  6 skipped).
- The `checks.yml` workflow's own commands, run one by one outside GitHub Actions: `ruff check
  --target-version py313 src tests tools`, `pytest -n auto`, commitlint 19.2.1 on every commit of
  the corrections, and lychee 0.25.0 with `--offline --include-fragments` on `**/*.md` (0 errors).
  All pass.
- `lake build` in `lean/` with Lean 4.37.0 [lean4] and Mathlib `863b4fa` [mathlib2020]: 4,241 jobs,
  no errors and no `sorry`; all 93 `#print axioms` lines list only `propext`, `Classical.choice`
  and `Quot.sound`. No file in `lean/` changes.
- Versions: Python 3.13.18 and every package at its pin in `tools/requirements.txt`, among them
  cypari2 2.2.9 with PARI/GP 2.19.1 [pari2191, cypari2], pytest 9.1.1 and ruff 0.17.7.

## 5. Limits

The checks above are computer checks by an AI agent. No person has reviewed them. Problem 4
does not show that `(32, 15)` is open: it was settled by earlier work, and the recorded
`(e_minus, e2b)` run may well be right. Only an implementation that reproduces it can restore it.
