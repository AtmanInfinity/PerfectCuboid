---
kind: software-note
title: "cypari2 / libpari 2.19.1 double-free in gunclone_deep after idealred/idealmin on degree-4 nfinit"
date: "2026-12-30"
status: not-yet-reproduced-standalone
---

# `cypari2` / `libpari 2.19.1` double-free after `idealred` / `idealmin` on degree-4 `nfinit`

While developing the clean-room biquadratic (`V₄`) `C₄ → C₈` descent module
([`src/fisher_c8_v4.py`](../../../src/fisher_c8_v4.py)), calling `pari.idealred(L, [J, 1])` or
`idealmin(L, J)` inside a GP closure on a degree-4 totally real `nfinit(Fm)` object (with large
`bnfsunit` elements from a field of regulator ~`5.78 × 10⁶`) reproducibly aborted Python with
exit code 134 (`SIGABRT`):

```text
free(): double free detected in tcache 2
...
libpari-gmp-tls-723f5447.so.2.19.1(gunclone+0x80)
libpari-gmp-tls-723f5447.so.2.19.1(gunclone_deep+0x130)
cypari2/gen.cpython-313-x86_64-linux-gnu.so
```

## Observed environment
- Python `3.13.18`
- `cypari2` shipping `libpari-gmp-tls` `2.19.1` (`(2, 19, 1)`)
- Linux `x86_64`

## Trigger
1. Construct the reduced `C₄` monic quartic `Fm` for `(204, 149)` (`cs = (149, 353, 161, 8468117)`)
   via `fisher_c8_v4.c4_monic_quartic`.
2. Enumerate a raw `bnfsunit` element `d0` via `fisher_c8_v4.enumerate_v4_c8_deltas` (~556-char
   polynomial, regulator `5.78 × 10⁶`, fundamental unit lengths `[267, 979, 1041]`).
3. Call `idealred(L, [J, 1])` or `idealmin(L, J)` on the square-root ideal `J` of `(d0)` in `L = nfinit(Fm)`.
4. Calling the same operations on a quadratic subfield (`quadregulator`, `quadunit`) does not crash.

## Workaround used in this repository
- Avoid calling `idealred` / `idealmin` directly in `cypari2` on large degree-4 `nfinit` objects.
- Keep `C₈` minimization and unit-lattice reduction in compact power-product form or over the small
  quadratic subfield `ℚ(√m₃)` (e.g. `m₃ = 5,610` on `(204, 149)`), and avoid holding expanded `B.fu`
  polynomials alongside `bnfsunit` objects across `cypari2` GC boundaries.

## Check of the standalone reproducer (2026-12-30)

`repro_pari_idealred_double_free.py` ran to the end without an abort in the reconciliation's cloud
environment (Python 3.13, the cypari2 2.2.9 wheel with PARI 2.19.1, Linux x86_64): it prints
"Completed without abort". The crash was seen only on the full trigger above. Before the finding
is reported upstream, a standalone script that does abort is needed, and the same steps should be
run in plain `gp` 2.19.1: an abort there points to PARI itself, none points to cypari2's memory
handling (the trace ends in cypari2's `gen` module calling `gunclone_deep`).
