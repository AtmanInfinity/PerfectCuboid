# Performance notes

What was tried to make the computations faster, what each change gave, and what did not help.
Timings are wall-clock seconds on the project's 2-core cloud machine, measured on 2026-12-23 while
other jobs were running, so they vary by about 20%. Every change listed as adopted gives the same
output as the code it replaced (checked by the tests named, or by a before/after run).
The practical rules that follow from these notes are in [`AGENTS.md`](../AGENTS.md).

## Adopted

| Change | Where | Effect |
| --- | --- | --- |
| Caches for the sigma series and disk set-ups; series products and Taylor shifts as GP loops | `src/covering_qc_series.py`, `src/bseries.py` | proved root counts on (101, 4) X_pm: 71 s → 13.6 s |
| σ/t from the Weierstrass ℘ recursion; shifts shared by every target of a disk; cheapest disk settings first | same | (101, 56) X_puv: 275 s → 33 s |
| σ/t built once per curve, not once per disk; the series reversal on Weierstrass disks over Z_p instead of Q | `src/covering_qc_series.py` | (101, 4): 10.0 s → 5.7 s; (113, 58) X_pm: 152 s → 117 s |
| Coefficient valuations in one PARI call; cached floor(log_p) and envelope minimum; cached `O(p^k)` | `src/bseries.py`, `src/covering_qc_series.py` | (101, 56): 33.3 s → 29.5 s |
| Taylor sum of exp(−x) over one common denominator; pi bounds cached | `src/lcert/__init__.py` | 52 ms → 16 ms per call; the stored-certificate test 144 s → 42 s |
| One shared module for point reduction and the generator tables | `src/qc_common.py` | no speed change; removes two copies (`tests/test_qc_common.py`) |
| a_p chunks from 1.5 · 10⁸ on counted by smalljac through `src/lcert/sjgen.c` (same arguments and bytes as apgen; vendored sources in `src/vendor/smalljac/`), apgen below and as fallback | `src/lcert/__init__.py` | 2 · 10⁶ integers at 2 · 10⁸: 1.57 s → 1.18 s; at 10⁹: 2.2 s → 1.1 s; near 4 · 10⁹: 4.3 s → 1.5 s (2026-12-24, other jobs running); byte-identical on census curves (`tests/test_lcert_sjgen.py`) |

On (113, 58) the proved counts cost about 10 times the old approximate root finder; on the residue
disks the remaining time is in proving the root classes (`verify_roots`) and k mod p² (`refine_for_k`).

## Tried, not adopted

| Change | Result |
| --- | --- |
| a_p program (`src/lcert/apgen.c`): Legendre symbol by the binary Jacobi algorithm instead of a power | 6.1 s → 6.2 s (window at 10⁸), 10.1 s → 9.6 s (at 2·10⁹): no clear gain |
| apgen with profile-guided optimisation (`-fprofile-use`) | slower: 7.9 s and 11.0 s on the same windows |
| 3-torsion information in apgen (smalljac's trick) | estimated about 900 field multiplications per prime to test, about 550 saved on average: a net loss here |
| q = 2 class search: one GP call per class instead of one per coefficient | 217 s → 213 s on (128, 27) X_pm; the time is in PARI's substitutions, not in Python. Kept (same output, fewer calls) |
| gp2c (GP compiled to C; Ubuntu package, PARI 2.15.4) | pure integer GP loops about 2 times faster, a p-adic series product about 15% faster; links only against PARI 2.15, not the 2.19.1 inside cypari2, so usable for stand-alone GP scripts only |
| PARI threads (`parapply`, `parfor`; our PARI has `nbthreads` = 2) | not useful on 2 cores already busy with the census; worth trying on a larger machine |

## External tools compared

| Tool | Licence | Result |
| --- | --- | --- |
| smalljac (from the psage repository) | GPL-2.0-or-later | a_p identical to apgen; 9.4 s against apgen's 9.3 s (window at 10⁸), 5.8 s against 10.0 s (at 2·10⁹). First its ideas were ported instead (Kedlaya–Sutherland); remeasured on 2026-12-24 the gap was still 2–3× above 10⁹, so it is now used for those chunks (Adopted, above) |
| Sagebrush `sagebrush-ap` 0.10.10 | MIT OR Apache-2.0 | slower than smalljac by its own benchmarks (1.23× at 10⁷, 1.6× at 10⁸); used as an independent check instead (below) |
| FLINT, python-flint | LGPL-2.1+, MIT | not needed so far |

## Independent check of the census a_p

`src/ap_crosscheck.py` compares apgen's a_p with Sagebrush's (written separately) and, for the first
300 primes of each window, with PARI's `ellap`. On 20 random census curves (seed 20261223) and the
windows starting at 10⁶, 10⁸ and 2·10⁹: 491,920 a_p checked against Sagebrush and 18,000 against
PARI, with no disagreement (42 s).
