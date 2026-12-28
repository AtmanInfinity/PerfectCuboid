---
layout: home
title: Home
---

Does a **perfect cuboid** exist? That is a box whose edges, face diagonals and space
diagonal all have whole-number lengths. Nobody knows. People have searched for one for
almost 300 years. <span class="status-open">The problem is open.</span>

<figure>
  <img src="{{ '/assets/img/perfect-cuboid.svg' | relative_url }}" alt="A box with edges a, b and c, its three face diagonals d, e and f drawn dashed, and its space diagonal g drawn through the inside.">
  <figcaption>A perfect cuboid would have all seven lengths (edges a, b, c; face diagonals d, e, f;
  space diagonal g) whole numbers. The closest kind known is the Euler brick, with six: the box
  44 × 117 × 240 has face diagonals 125, 244 and 267, but its space diagonal is √73225 ≈ 270.6.</figcaption>
</figure>

This site reports the progress of an open research project on that question. Each post
explains one milestone in plain words, then gives the precise result and every file needed
to check it.

## Where things stand

Every possible perfect cuboid falls into one of infinitely many numbered bins (fibers). Showing
a bin is empty rules out every perfect cuboid in it, but cannot settle the whole problem.
So far 15,791 of the 16,241 bins with 101 ≤ m ≤ 300 are shown empty unconditionally and 450 are
open. All 2,040 bins with m ≤ 100 were settled by earlier work; 2,038 of them are unconditionally
re-checked here with the project's own code, and 2 ((65, 12) and (32, 15)) rest on earlier work
only.

<figure>
  <img src="{{ '/assets/img/fibers-bands.svg' | relative_url }}" alt="Bar chart of the census in bands of 100: 2–100, 2,038 of 2,040 bins unconditionally re-checked here and 2 earlier work only (1 conditional on Magma); 101–200, 6,012 of 6,116 shown empty and 104 open; 201–300, 9,779 of 10,125 shown empty and 346 open.">
  <figcaption>The census in bands of 100 values of m: bins shown empty, earlier work / conditional,
  and open. In 2–100, (65, 12) rests conditionally on a computation in the closed-source Magma
  system. All of these are computer results; the tests are known methods. Details:
  <a href="{{ '/results.html' | relative_url }}">results</a>.</figcaption>
</figure>

A map of every bin in each band, the full table and the lists of open bins are on the
[Census](census.html) page; [How the tests work](methods.html) explains each test in plain words.

- [How this work is done](about.html): who does what, and why nobody has to be taken on trust.
- [All results](results.html): every claim and its status.
- [Glossary](glossary.html): the words used here, explained simply.
