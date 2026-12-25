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

| Range of m | Fibers | Shown to hold no perfect cuboid | Open | Share settled |
| --- | ---: | ---: | ---: | ---: |
| m ≤ 100 | 2,040 | all, by earlier work of Peschmann and Cipollini (1,961 re-checked here) | 0 | earlier work |
| 101 ≤ m ≤ 150 | 2,542 | 2,497 | 45 | 98.2 % |
| 151 ≤ m ≤ 250 | 8,125 | 7,580 | 545 | 93.3 % |
| **101 ≤ m ≤ 250** | **10,667** | **10,077** | **590** | **94.5 %** |

In 101 ≤ m ≤ 150, 4 of the 45 open fibers are also excluded if a computation in the
closed-source Magma system is correct (result R-022). All of these are computer results made
with known methods. They depend on Peschmann's sorting of perfect cuboids into fibers, which is a
preprint and has not been peer reviewed.

## 101 ≤ m ≤ 150

<figure>
  <img src="{{ '/assets/img/fibers-101-150.svg' | relative_url }}" alt="Bar chart of the 2,542 bins with 101 ≤ m ≤ 150: 2,497 shown empty by eight kinds of test, 45 open.">
  <figcaption>The 2,542 fibers with 101 ≤ m ≤ 150, each counted under the first test that shows
  it empty. Details: <a href="{{ '/results.html' | relative_url }}">results</a> R-013, R-015,
  R-016, R-020, R-021, R-022, R-025, R-029, R-030, R-032 and R-034.</figcaption>
</figure>

## 151 ≤ m ≤ 250

<figure>
  <img src="{{ '/assets/img/fibers-151-250.svg' | relative_url }}" alt="Bar chart of the 8,125 bins with 151 ≤ m ≤ 250: 7,580 shown empty by six kinds of test, 545 open.">
  <figcaption>The 8,125 fibers with 151 ≤ m ≤ 250, counted the same way. Quadratic Chabauty has
  not yet been run on this range, and the L-value run on its largest curves continues. Details:
  <a href="{{ '/results.html' | relative_url }}">results</a> R-023, R-024, R-026 to R-028, R-031,
  R-033 and R-036.</figcaption>
</figure>

## m ≤ 100

Every fiber with m ≤ 100 was shown empty by Peschmann and by Cipollini. This project has checked
1,961 of the 2,040 again with its own code (results R-008, R-010 and R-035); the other 79 rest on
their work alone.

<figure>
  <img src="{{ '/assets/img/fibers-map-m100.svg' | relative_url }}" alt="Map of the 2,040 bins with m ≤ 100: 1,961 re-checked here, by the E3 curve or by the tests used above m = 100, and 79 settled only in earlier work.">
  <figcaption>The 2,040 fibers with m ≤ 100, coloured by how this project re-checked them; light
  grey: not re-checked here.</figcaption>
</figure>

## The open fibers

The fibers still open are listed in these files, one row per fiber:

- [101 ≤ m ≤ 150](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/open_fibers_m101_150.csv) (45 fibers)
- [101 ≤ m ≤ 150, if the Magma results are accepted](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/open_fibers_conditional_m101_150.csv) (41 fibers)
- [151 ≤ m ≤ 250](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/open_fibers_m151_250.csv) (545 fibers)

The data are free to reuse (CC0); the lists are updated with each result.
