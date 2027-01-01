---
layout: page
title: Census
permalink: /census.html
---

Every possible perfect cuboid falls into one of infinitely many numbered bins, called fibers.
Each fiber is labelled by a pair of whole numbers (m, n). Showing a fiber is empty rules out
every perfect cuboid in it, but cannot settle the whole problem, because there are infinitely
many fibers. The tests are explained in plain words on [How the tests work](methods.html).

## At a glance

The census is kept in bands of 100 values of m.

| Band of `m` | Total bins | Computed | Shown empty | Remaining | Not started | Share empty |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| **2–100** *(re-check)*¹ | 2,040 | 2,040 | 2,040 | 0 | 0 | **100 %** |
| **101–200** | 6,116 | 6,116 | 6,104 | 12² | 0 | **99.8 %** |
| **201–300** | 10,125 | 10,125 | 10,032 | 93³ | 0 | **99.1 %** |
| **New range (101–300)** | **16,241** | **16,241** | **16,136** | **105** | **0** | **99.4 %** |

¹ All 2,040 fibers with `m ≤ 100` were settled earlier by Peschmann and Cipollini; all 2,040 are unconditionally re-proved with this project's own code (all 1,072 from Peschmann). The last two were re-checked in Cycle 30 (interim): `(65, 12)` by Fisher's Θ₄ pairing (`e_tr` has rank 0, no Magma) and `(32, 15)` by quadratic Chabauty on the genus-2 quotient of `E_2a × E_2b`.<br>

² 101–200: Cycles 27–29 closed `(131, 96)` and `(166, 133)` via `cross_qc`, certified `(136, 135)` via `lcert`, and added unconditional `t2_qc` closures. Cycle 30 (interim) closed 78 more by proved covering QC (26 of them with generators first found through the Magma calculator and checked in PARI), 29 by rank 0 of `E_VW` through its isogeny class, and `(199, 44)` by QC on the genus-2 quotient H. Cycle 31 closed 29 more: 15 by proved cross QC (one also by proved `t2_qc`), 9 by proved `t2_qc`, 4 by certified `L(E_VW, 1) ≠ 0` and `(197, 94)` by proved covering QC; 12 remain open.

³ 201–300: All 10,125 fibers are computed through `m = 300`; 181 remained open after Cycle 30 (interim). Cycle 30 closed 332: 243 by proved covering QC and 3 by proved cross QC (30 of these 246 with generators first found through the Magma calculator and checked in PARI), 81 by rank 0 of `E_VW` through its isogeny class, 3 by certified `L(E_VW, 1) ≠ 0`, `(248, 153)` by certified `L(E_UV, 1) ≠ 0`, and `(246, 161)` by QC on the genus-2 quotient H. Cycle 31 closed 88 more: 31 by proved `t2_qc`, 27 by proved cross QC, 12 by proved covering QC and 18 by certified L-values (12 of `L(E_VW, 1)`, 3 of `L(E_UV, 1)` and 3 on covering curves); 93 remain open.

The sorting of perfect cuboids into fibers (master-tuple
reduction, Theorem 2.4 of Peschmann), the algebraic face-exclusion and curve-equivalence
reductions, the covering-class exclusions, and the `E_tr` trace-curve reduction are machine-checked
in Lean 4 (results R-039, R-040, R-041 and R-043); the per-fiber exclusions themselves are computer
results made with known methods.

<figure>
  <img src="{{ '/assets/img/fibers-bands.svg' | relative_url }}" alt="Bar chart of the census in bands of 100: 2–100, all 2,040 unconditionally re-checked here; 101–200, 6,104 of 6,116 shown empty and 12 open; 201–300, 10,032 of 10,125 shown empty and 93 open.">
  <figcaption>The census in bands of 100 values of m.</figcaption>
</figure>

---

## 2–100

Every fiber with m ≤ 100 was shown empty by Peschmann and by Cipollini. This project has
unconditionally re-checked all 2,040 with its own code (results R-008, R-010, R-035, R-037, R-044,
R-045, R-047, Cycle 27 runs and Cycle 30, interim), including all 1,072 fibers settled by Peschmann. Cycle 30
settled the last two: `(65, 12)` by Fisher's Θ₄ pairing and `(32, 15)` by quadratic Chabauty on the
genus-2 quotient of `E_2a × E_2b`.

<figure>
  <img src="{{ '/assets/img/fibers-methods-m2-100.svg' | relative_url }}" alt="Stacked bar chart of the 2,040 bins with 2 ≤ m ≤ 100 by the first test that re-checks each bin: E3 curve 827, pair curves 544, E_2b curve 223, isogenous curves 117, pair L-values 15, covering descent 235, covering L-values 6, quadratic Chabauty 73; none left to earlier work.">
  <figcaption>Breakdown of 2 ≤ m ≤ 100 by the first test that re-checks each fiber (same method colours across all three bands).</figcaption>
</figure>

<figure>
  <img src="{{ '/assets/img/fibers-map-m2-100.svg' | relative_url }}" alt="Map of the 2,040 bins with 2 ≤ m ≤ 100 coloured by the first test that re-checks each bin: E3 curve 827, pair curves 544, E_2b curve 223, isogenous curves 117, pair L-values 15, covering descent 235, covering L-values 6, quadratic Chabauty 73; none left to earlier work.">
  <figcaption>The 2,040 fibers with 2 ≤ m ≤ 100, coloured by the same eight tests used in all
  three bands; no fiber is left to earlier work.</figcaption>
</figure>

---

## 101–200

<figure>
  <img src="{{ '/assets/img/fibers-methods-m101-200.svg' | relative_url }}" alt="Stacked bar chart of the 6,116 bins with 101 ≤ m ≤ 200 by the first test that shows each empty: E3 curve 1,052, pair curves 2,280, E_2b curve 784, isogenous curves 638, pair L-values 87, covering descent 929, covering L-values 28, quadratic Chabauty 306; 12 open.">
  <figcaption>Breakdown of 101 ≤ m ≤ 200 by the first test that shows each fiber empty (same method colours across all three bands).</figcaption>
</figure>

<figure>
  <img src="{{ '/assets/img/fibers-map-m101-200.svg' | relative_url }}" alt="Map of the 6,116 bins with 101 ≤ m ≤ 200, coloured by the first test that shows each empty; 12 open bins in black.">
  <figcaption>The 6,116 fibers with 101 ≤ m ≤ 200, each coloured by the first test that shows it
  empty; open fibers are black. Details:
  <a href="{{ '/results.html' | relative_url }}">results</a> R-013 to R-034, R-036, R-038, R-042, R-048 to R-052 and R-054.</figcaption>
</figure>

---

## 201–300

<figure>
  <img src="{{ '/assets/img/fibers-methods-m201-300.svg' | relative_url }}" alt="Stacked bar chart of the 10,125 bins with 201 ≤ m ≤ 300 by the first test that shows each empty: E3 curve 666, pair curves 3,904, E_2b curve 1,594, isogenous curves 1,339, pair L-values 154, covering descent 1,820, covering L-values 33, quadratic Chabauty 522; 93 open.">
  <figcaption>Breakdown of the 10,125 fibers with 201 ≤ m ≤ 300 by the first test that shows each fiber empty (same method colours across all three bands).</figcaption>
</figure>

<figure>
  <img src="{{ '/assets/img/fibers-map-m201-300.svg' | relative_url }}" alt="Map of the 10,125 bins with 201 ≤ m ≤ 300, coloured by the first test that shows each empty, with 93 open bins in black.">
  <figcaption>The 10,125 fibers with 201 ≤ m ≤ 300, coloured the same way; open fibers are black.
  Details: <a href="{{ '/results.html' | relative_url }}">results</a> R-023 to R-028, R-031,
  R-033, R-036, R-038, R-042, R-048 to R-052 and R-054.</figcaption>
</figure>

---

## The open fibers

The fibers still open are listed in these files, one row per fiber, by the ranges in which they were computed. They are rebuilt from `tools/build_status.py` after each result (Cycle 30, interim):

- [101 ≤ m ≤ 150](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/open_fibers_m101_150.csv)
- [151 ≤ m ≤ 250](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/open_fibers_m151_250.csv)
- [251 ≤ m ≤ 300](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/open_fibers_m251_300.csv)
- [101 ≤ m ≤ 150, if Magma results are accepted](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/open_fibers_conditional_m101_150.csv) (empty: no fiber is conditional)
- [m ≤ 100, not yet re-checked here](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/not_reproved_m2_100.csv) (empty: all 2,040 are re-checked)

Earlier states of these lists are kept, unchanged, in `data/census/jobs/undecided_after_*.csv`.

The data are free to reuse (CC0); the lists are updated with each result.
