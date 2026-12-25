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
So far 10,077 of the 10,667 bins with 101 ≤ m ≤ 250 are shown empty and 590 are open. The
2,040 bins with m ≤ 100 were settled by earlier work; 1,961 of them are re-checked here with the
project's own code.

<figure>
  <img src="{{ '/assets/img/fibers-101-150.svg' | relative_url }}" alt="Bar chart of the 2,542 bins with 101 ≤ m ≤ 150: 2,497 shown empty by eight kinds of test, 45 open.">
  <figcaption>The 2,542 bins with 101 ≤ m ≤ 150, by the first test that shows each one empty
  (E3 curve 1,052; pair curves 592; E_2b curve 263, of which 5 by certified L-values; isogenous curves 180; pair L-values 39;
  covering descent 292; covering L-values 10; quadratic Chabauty on the covering curves 69); 45 are open.
  A further 4 are excluded if a
  computation in the closed-source Magma system is correct (R-022). All of these are computer results; the
  tests are known methods. Details:
  <a href="{{ '/results.html' | relative_url }}">results</a> R-013, R-015, R-016, R-020, R-021, R-022, R-025, R-029, R-030, R-032 and R-034.</figcaption>
</figure>

The bins with 151 ≤ m ≤ 250, the full table and the lists of open bins are on the
[Census](census.html) page; [How the tests work](methods.html) explains each test in plain words.

- [How this work is done](about.html): who does what, and why nobody has to be taken on trust.
- [All results](results.html): every claim and its status.
- [Glossary](glossary.html): the words used here, explained simply.
