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
| **2–100** *(re-check)*¹ | 2,040 | 2,040 | 2,038 | 2¹ | 0 | **99.90 %** |
| **101–200** | 6,116 | 6,116 | 6,003 | 113² | 0 | **98.2 %** |
| **201–300** | 10,125 | 10,125 | 9,766 | 359³ | 0 | **96.5 %** |
| **New range (101–300)** | **16,241** | **16,241** | **15,769** | **472** | **0** | **97.1 %** |

¹ All 2,040 fibers with `m ≤ 100` were settled earlier by Peschmann and Cipollini; 2,038 are unconditionally re-checked with this project's own code (all 1,072 from Peschmann). The other 2, `(65, 12)` and `(32, 15)`, rest on earlier work only; `(65, 12)` also has a re-check conditional on Magma's `TwoPowerIsogenyDescentRankBound` (`e_tr`).  
² In 101–200, Cycle 27 closed `(131, 96)` via `cross_qc`, certified `(136, 135)` via `lcert`, and added 48 unconditional `t2_qc` closures.  
³ All 10,125 fibers in 201–300 are computed through `m = 300`; 359 remain open.

The sorting of perfect cuboids into fibers (master-tuple
reduction, Theorem 2.4 of Peschmann), the algebraic face-exclusion and curve-equivalence
reductions, the covering-class exclusions, and the `E_tr` trace-curve reduction are machine-checked
in Lean 4 (results R-039, R-040, R-041 and R-043); the per-fiber exclusions themselves are computer
results made with known methods.

<figure>
  <img src="{{ '/assets/img/fibers-bands.svg' | relative_url }}" alt="Bar chart of the census in bands of 100: 2–100, 2,038 of 2,040 unconditionally re-checked here and 2 earlier work only (1 conditional on Magma); 101–200, 6,003 of 6,116 shown empty and 113 open; 201–300, 9,766 of 10,125 shown empty and 359 open.">
  <figcaption>The census in bands of 100 values of m.</figcaption>
</figure>

---

## 2–100

Every fiber with m ≤ 100 was shown empty by Peschmann and by Cipollini. This project has
unconditionally re-checked 2,038 of the 2,040 with its own code (results R-008, R-010, R-035,
R-037, R-044, R-045, and Cycle 27 runs), including all 1,072 fibers settled by Peschmann; the two
remaining fibers, `(65, 12)` and `(32, 15)`, rest on earlier work only; `(65, 12)` also has a
re-check conditional on Magma's `TwoPowerIsogenyDescentRankBound` for `e_tr`.

<figure>
  <img src="{{ '/assets/img/fibers-methods-m2-100.svg' | relative_url }}" alt="Stacked bar chart of the 2,040 bins with 2 ≤ m ≤ 100 by the first test that re-checks each bin: E3 curve 827, pair curves 544, E_2b curve 223, isogenous curves 117, pair L-values 15, covering descent 234, covering L-values 6, quadratic Chabauty 72; 2 conditional/earlier work only.">
  <figcaption>Breakdown of 2 ≤ m ≤ 100 by the first test that re-checks each fiber (same method colours across all three bands).</figcaption>
</figure>

<figure>
  <img src="{{ '/assets/img/fibers-map-m2-100.svg' | relative_url }}" alt="Map of the 2,040 bins with 2 ≤ m ≤ 100 coloured by the first test that re-checks each bin: E3 curve 827, pair curves 544, E_2b curve 223, isogenous curves 117, pair L-values 15, covering descent 234, covering L-values 6, quadratic Chabauty 72; 2 conditional/earlier work only (amber).">
  <figcaption>The 2,040 fibers with 2 ≤ m ≤ 100, coloured by the same eight tests used in all
  three bands; amber: `(65, 12)` and `(32, 15)`, earlier work only.</figcaption>
</figure>

---

## 101–200

<figure>
  <img src="{{ '/assets/img/fibers-methods-m101-200.svg' | relative_url }}" alt="Stacked bar chart of the 6,116 bins with 101 ≤ m ≤ 200 by the first test that shows each empty: E3 curve 1,052, pair curves 2,280, E_2b curve 784, isogenous curves 609, pair L-values 83, covering descent 929, covering L-values 27, quadratic Chabauty 239; 113 open.">
  <figcaption>Breakdown of 101 ≤ m ≤ 200 by the first test that shows each fiber empty (same method colours across all three bands).</figcaption>
</figure>

<figure>
  <img src="{{ '/assets/img/fibers-map-m101-200.svg' | relative_url }}" alt="Map of the 6,116 bins with 101 ≤ m ≤ 200, coloured by the first test that shows each empty; 113 open bins in black.">
  <figcaption>The 6,116 fibers with 101 ≤ m ≤ 200, each coloured by the first test that shows it
  empty; open fibers are black. Details:
  <a href="{{ '/results.html' | relative_url }}">results</a> R-013 to R-034, R-036, R-038 and R-042.</figcaption>
</figure>

---

## 201–300

<figure>
  <img src="{{ '/assets/img/fibers-methods-m201-300.svg' | relative_url }}" alt="Stacked bar chart of the 10,125 bins with 201 ≤ m ≤ 300 by the first test that shows each empty: E3 curve 666, pair curves 3,904, E_2b curve 1,594, isogenous curves 1,258, pair L-values 135, covering descent 1,820, covering L-values 30, quadratic Chabauty 359; 359 open.">
  <figcaption>Breakdown of the 10,125 fibers with 201 ≤ m ≤ 300 by the first test that shows each fiber empty (same method colours across all three bands).</figcaption>
</figure>

<figure>
  <img src="{{ '/assets/img/fibers-map-m201-300.svg' | relative_url }}" alt="Map of the 10,125 bins with 201 ≤ m ≤ 300, coloured by the first test that shows each empty, with 359 open bins in black.">
  <figcaption>The 10,125 fibers with 201 ≤ m ≤ 300, coloured the same way; open fibers are black.
  Details: <a href="{{ '/results.html' | relative_url }}">results</a> R-023 to R-028, R-031,
  R-033, R-036, R-038 and R-042.</figcaption>
</figure>

---

## The open fibers

The fibers still open are listed in these files, one row per fiber (by the ranges in which they were computed; Cycle 27 closures are overlaid in `tools/build_status.py` and tracked in `tools/fiber_history.py`):

- [101 ≤ m ≤ 150](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/open_fibers_m101_150.csv) (ledger snapshot before Cycle 27)
- [101 ≤ m ≤ 150, if the Magma results are accepted](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/open_fibers_conditional_m101_150.csv) (ledger snapshot before Cycle 27)
- [151 ≤ m ≤ 250](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/open_fibers_m151_250.csv) (ledger snapshot before Cycle 27)
- [m ≤ 100, not yet re-checked here](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/not_reproved_m2_100.csv) (ledger snapshot before Cycle 27; `(65, 12)` and `(32, 15)` rest on earlier work only)

The data are free to reuse (CC0); the lists are updated with each result.
