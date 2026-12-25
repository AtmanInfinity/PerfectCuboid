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
| **2–100** *(re-check)*¹ | 2,040 | 2,040 | 2,016 | 24¹ | 0 | **98.8 %** |
| **101–200** | 6,116 | 6,116 | 5,861 | 255² | 0 | **95.8 %** |
| **201–300** | 10,125 | 4,551 | 4,268 | 283 | 5,574³ | **93.8 %** |
| **New range (101–300)** | **16,241** | **10,667** | **10,129** | **538** | **5,574** | **95.0 %** |

¹ All 2,040 fibers with `m ≤ 100` were settled earlier by Peschmann and Cipollini; 2,016 are re-checked with this project's own code (all 1,072 from Peschmann), and 24 rest on Cipollini alone.  
² In 101–200, 251 remain open if a computation in the closed-source Magma system is accepted (result R-022).  
³ Computed through `m = 250`; the 5,574 fibers with `m > 250` have not been started.

The sorting of perfect cuboids into fibers (master-tuple
reduction, Theorem 2.4 of Peschmann), the algebraic face-exclusion and curve-equivalence
reductions, the covering-class exclusions, and the `E_tr` trace-curve reduction are machine-checked
in Lean 4 (results R-039, R-040, R-041 and R-043); the per-fiber exclusions themselves are computer
results made with known methods.

<figure>
  <img src="{{ '/assets/img/fibers-bands.svg' | relative_url }}" alt="Bar chart of the census in bands of 100: 2–100, 2,016 of 2,040 re-checked here; 101–200, 5,861 of 6,116 shown empty and 255 open; 201–300, 4,268 shown empty, 283 open and 5,574 not started.">
  <figcaption>The census in bands of 100 values of m.</figcaption>
</figure>

---

## 2–100

Every fiber with m ≤ 100 was shown empty by Peschmann and by Cipollini. This project has checked
2,016 of the 2,040 again with its own code (results R-008, R-010, R-035, R-037, R-044 and R-045),
including all 1,072 fibers settled by Peschmann; the other 24 rest on Cipollini's work alone for
now.

<figure>
  <img src="{{ '/assets/img/fibers-methods-m2-100.svg' | relative_url }}" alt="Stacked bar chart of the 2,040 bins with 2 ≤ m ≤ 100 by the first test that re-checks each bin: E3 curve 827, pair curves 544, E_2b curve 223, isogenous curves 117, pair L-values 15, covering descent 234, covering L-values 6, quadratic Chabauty 50; 24 settled by earlier work only (Cipollini).">
  <figcaption>Breakdown of 2 ≤ m ≤ 100 by the first test that re-checks each fiber (same method colours across all three bands).</figcaption>
</figure>

<figure>
  <img src="{{ '/assets/img/fibers-map-m2-100.svg' | relative_url }}" alt="Map of the 2,040 bins with 2 ≤ m ≤ 100 coloured by the first test that re-checks each bin: E3 curve 827, pair curves 544, E_2b curve 223, isogenous curves 117, pair L-values 15, covering descent 234, covering L-values 6, quadratic Chabauty 50; 24 settled by earlier work only (Cipollini, amber).">
  <figcaption>The 2,040 fibers with 2 ≤ m ≤ 100, coloured by the same eight tests used in all
  three bands; amber: not yet re-checked here (Cipollini).</figcaption>
</figure>

---

## 101–200

<figure>
  <img src="{{ '/assets/img/fibers-methods-m101-200.svg' | relative_url }}" alt="Stacked bar chart of the 6,116 bins with 101 ≤ m ≤ 200 by the first test that shows each empty: E3 curve 1,052, pair curves 2,280, E_2b curve 784, isogenous curves 609, pair L-values 83, covering descent 929, covering L-values 27, quadratic Chabauty 97; 255 open.">
  <figcaption>Breakdown of 101 ≤ m ≤ 200 by the first test that shows each fiber empty (same method colours across all three bands).</figcaption>
</figure>

<figure>
  <img src="{{ '/assets/img/fibers-map-m101-200.svg' | relative_url }}" alt="Map of the 6,116 bins with 101 ≤ m ≤ 200, coloured by the first test that shows each empty; 255 open bins in black.">
  <figcaption>The 6,116 fibers with 101 ≤ m ≤ 200, each coloured by the first test that shows it
  empty; open fibers are black. Details:
  <a href="{{ '/results.html' | relative_url }}">results</a> R-013 to R-034, R-036, R-038 and R-042.</figcaption>
</figure>

---

## 201–300

<figure>
  <img src="{{ '/assets/img/fibers-methods-m201-300.svg' | relative_url }}" alt="Stacked bar chart of the 4,551 computed bins with 201 ≤ m ≤ 250 (of 10,125 in 201–300) by the first test that shows each empty: pair curves 2,092, E_2b curve 722, isogenous curves 561, pair L-values 71, covering descent 781, covering L-values 20, quadratic Chabauty 21; 283 open, 5,574 with m > 250 not started.">
  <figcaption>Breakdown of the 4,551 computed fibers with 201 ≤ m ≤ 250 by the first test that shows each empty (same method colours across all three bands).</figcaption>
</figure>

<figure>
  <img src="{{ '/assets/img/fibers-map-m201-300.svg' | relative_url }}" alt="Map of the 10,125 bins with 201 ≤ m ≤ 300: up to m = 250 coloured by the first test that shows each empty, with 283 open bins in black; the 5,574 bins with m above 250 in light grey, not started.">
  <figcaption>The 10,125 fibers with 201 ≤ m ≤ 300. Up to m = 250 they are coloured the same way;
  the fibers beyond m = 250 (light grey) have not been started, and the L-value run on the largest
  curves continues. Details: <a href="{{ '/results.html' | relative_url }}">results</a> R-023 to
  R-028, R-031, R-033, R-036, R-038 and R-042.</figcaption>
</figure>

---

## The open fibers

The fibers still open are listed in these files, one row per fiber (by the ranges in which they were computed):

- [101 ≤ m ≤ 150](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/open_fibers_m101_150.csv) (45 fibers)
- [101 ≤ m ≤ 150, if the Magma results are accepted](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/open_fibers_conditional_m101_150.csv) (41 fibers)
- [151 ≤ m ≤ 250](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/open_fibers_m151_250.csv) (493 fibers)
- [m ≤ 100, not yet re-checked here](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/not_reproved_m2_100.csv) (24 fibers, all settled by earlier work)

The data are free to reuse (CC0); the lists are updated with each result.
