# Does a Perfect Cuboid Exist?

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25508225.svg)](https://doi.org/10.5281/zenodo.25508225)
[![Checks](https://github.com/AtmanInfinity/PerfectCuboid/actions/workflows/checks.yml/badge.svg)](https://github.com/AtmanInfinity/PerfectCuboid/actions/workflows/checks.yml)
[![Licence: Apache-2.0 and CC BY 4.0](https://img.shields.io/badge/licence-Apache--2.0%20%2F%20CC%20BY%204.0-blue)](docs/license-content.md)
[![REUSE 3.3](https://img.shields.io/badge/REUSE-3.3%20compliant-green)](REUSE.toml)
[![Proofs: Lean 4](https://img.shields.io/badge/proofs-Lean%204-informational)](lean/README.md)

An open research project on one of the oldest unsolved problems in number theory:
**does a perfect cuboid exist?**

A *perfect cuboid* is a box whose three edges, three face diagonals and one space diagonal
are all whole numbers. Nobody has found one, and nobody has proved that none exists.

<p align="center">
  <img src="site/assets/img/perfect-cuboid.svg" width="420"
       alt="A box with edges a, b, c, face diagonals d, e, f and space diagonal g. A perfect cuboid would have all seven lengths whole numbers.">
  <br><em>Figure 1. A perfect cuboid would have all seven of these lengths whole numbers.</em>
</p>

This repository holds the project's results, the computer-checked proofs and data behind
them, and plain-language posts about each milestone.

**Contents:** [Status](#status) · [How the bins are tested](#how-the-bins-are-tested) ·
[How this work is done](#how-this-work-is-done) · [Repository layout](#repository-layout) ·
[Checking the proofs](#checking-the-proofs) · [Citing](#citing) · [License](#license)

- **Website and posts:** <https://atmaninfinity.github.io/PerfectCuboid/>
- **Census and the tests in plain words:** [census](https://atmaninfinity.github.io/PerfectCuboid/census.html), [how the tests work](https://atmaninfinity.github.io/PerfectCuboid/methods.html)
- **How the project works:** [docs/program.md](docs/program.md)
- **Every result and its status:** [results/ledger.json](results/ledger.json)

## Status

The perfect cuboid problem is **open**. Nothing here claims to solve it.

### Fiber census at a glance

The census is kept in bands of 100 values of m. Every bin with m ≤ 100 was settled earlier by
Peschmann (arXiv:2604.28072) and Cipollini (arXiv:2609.14526); this project re-proves them with its
own code and extends the census beyond m = 100.

| Band of m | Bins | Shown to hold no perfect cuboid | Open | Not started | Share of computed bins |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2–100 | 2,040 | all, by earlier work; 2,016 re-proved here | 0 (24 not yet re-proved here) | 0 | 98.8 % re-proved |
| 101–200 | 6,116 | 5,861 | 255 (251 if a Magma computation is correct) | 0 | 95.8 % |
| 201–300 | 10,125 | 4,268 | 283 | 5,574 (m > 250) | 93.8 % of 4,551 |
| **101–300** | **16,241** | **10,129** | **538** | **5,574** | **95.0 % of 10,667** |

<p align="center">
  <img src="site/assets/img/fibers-bands.svg" width="900"
       alt="Bar chart of the census in bands of 100: 2–100, 2,016 of 2,040 bins re-proved here and 24 settled only by earlier work; 101–200, 5,861 of 6,116 shown empty and 255 open; 201–300, 4,268 shown empty, 283 open and 5,574 not started.">
  <br><em>Figure 2. The census in bands of 100 values of m.</em>
</p>

A *fiber* is one bin (m, n) of the master-tuple reduction (Theorem 2.4 of Peschmann,
arXiv:2604.28072, now machine-checked in Lean 4 as `R-039`); a perfect cuboid would have to lie in
one of them. The open lists are in `data/census/open_fibers_*.csv` and `data/census/not_reproved_m2_100.csv`.

Figures 3, 5 and 7 break each band down by the first test that settles each bin, using the same
colour for each method across all three bands (Paul Tol's muted palette); Figures 4, 6 and 8 plot
the corresponding bins at `(m, n)`.

<p align="center">
  <img src="site/assets/img/fibers-methods-m2-100.svg" width="900"
       alt="Stacked bar chart of the 2,040 bins with 2 ≤ m ≤ 100 by the first test that re-proves each bin: E3 curve 827, pair curves 544, E_2b curve 223, isogenous curves 117, pair L-values 15, covering descent 234, covering L-values 6, quadratic Chabauty 50; 24 settled by earlier work only (Cipollini).">
  <br><em>Figure 3. Method breakdown for 2 ≤ m ≤ 100 (same method colours across Figures 3, 5 and 7).</em>
</p>

<p align="center">
  <img src="site/assets/img/fibers-map-m2-100.svg" width="900"
       alt="Map of the 2,040 bins with m ≤ 100, each a square at (m, n): 359 re-proved here by 2-descent on the E3 curve, 468 by certified L-values of E3, 1,096 by descent on other curves, 43 by certified L-values of other curves, 50 by quadratic Chabauty on covering curves, and 24 settled by Cipollini and not yet re-proved here (amber).">
  <br><em>Figure 4. The bins with 2 ≤ m ≤ 100, all settled by earlier work: the 2,016 this project
  re-proved and how (R-008, R-010, R-035, R-037, R-044, R-045), and the 24 it has not yet re-proved (amber).</em>
</p>

<p align="center">
  <img src="site/assets/img/fibers-methods-m101-200.svg" width="900"
       alt="Stacked bar chart of the 6,116 bins with 101 ≤ m ≤ 200 by the first test that shows each bin empty: E3 curve 1,052, pair curves 2,280, E_2b curve 784, isogenous curves 609, pair L-values 83, covering descent 929, covering L-values 27, quadratic Chabauty 97; 255 open.">
  <br><em>Figure 5. Method breakdown for 101 ≤ m ≤ 200 (same method colours as Figures 3 and 7).</em>
</p>

<p align="center">
  <img src="site/assets/img/fibers-map-m101-200.svg" width="900"
       alt="Map of the 6,116 bins with 101 ≤ m ≤ 200, each a square at (m, n) coloured by the first test that shows it empty: E3 curve 1,052, pair curves 2,280, E_2b curve 784, isogenous curves 609, pair L-values 83, covering descent 929, covering L-values 27, quadratic Chabauty 97; the 255 open bins are black.">
  <br><em>Figure 6. The bins with 101 ≤ m ≤ 200, by the first test that shows each one empty; open
  bins are black.</em>
</p>

<p align="center">
  <img src="site/assets/img/fibers-methods-m201-300.svg" width="900"
       alt="Stacked bar chart of the 4,551 computed bins with 201 ≤ m ≤ 250 (of 10,125 in 201–300) by the first test that shows each bin empty: pair curves 2,092, E_2b curve 722, isogenous curves 561, pair L-values 71, covering descent 781, covering L-values 20, quadratic Chabauty 21; 283 open, 5,574 with m > 250 not started.">
  <br><em>Figure 7. Method breakdown for the 4,551 computed bins with 201 ≤ m ≤ 250 (same method colours as Figures 3 and 5).</em>
</p>

<p align="center">
  <img src="site/assets/img/fibers-map-m201-300.svg" width="900"
       alt="Map of the 10,125 bins with 201 ≤ m ≤ 300: for m ≤ 250, coloured by the first test that shows each one empty (pair curves 2,092, E_2b curve 722, isogenous curves 561, pair L-values 71, covering descent 781, covering L-values 20, quadratic Chabauty 21) with the 283 open bins black; the 5,574 bins with m above 250 are light grey, not started.">
  <br><em>Figure 8. The bins with 201 ≤ m ≤ 300: computed up to m = 250, by the same tests and
  colours; the bins beyond m = 250 (light grey) have not been started.</em>
</p>

### What has been done, area by area

| Area | What is here | Status |
| --- | --- | --- |
| Necessary conditions & reductions | Lean 4 proofs of classical divisibility facts (3, 5, 7, 9, 11, 13, 16, 17, 19, 29, 37), Korec's condition on the space diagonal, the master-tuple fiber reduction (`R-039`, Theorem 2.4 of arXiv:2604.28072), the algebraic face-exclusion and curve-equivalence reductions (`R-040`), the covering-class exclusions (`R-041`), and the `E_tr` trace-curve reduction (`R-043`). | Machine-checked (Lean 4) |
| Euler bricks | The 416 primitive Euler bricks with odd edge below 1,000,000 (Rathbun, 2001); none is a perfect cuboid | Reproduction |
| Fiber census, 2–100 | Reproduces two of Peschmann's counts (359 fibers by 2-descent and 468 by the L-value test) and re-proves 1,189 more of the fibers settled by Peschmann and Cipollini with the tests used above m = 100 and quadratic Chabauty on covering curves; 2,016 of 2,040 checked by the project's own code (all 1,072 of Peschmann's fibers are re-proved here; the remaining 24 rest on Cipollini alone) | Reproduction |
| Fiber census, 101–200 | A per-fiber table: 5,861 of 6,116 fibers shown to hold no perfect cuboid, using five factor curves and three covering curves per fiber (2-descent, isogenous curves, covering-class 2-Selmer sieve, certified L-values, and proved quadratic Chabauty on covering curves); 255 open, and 4 more excluded if a computation in the closed-source Magma system is correct. The methods are known; closely related tests for m ≤ 150 were run earlier by others (see the results page) | Computed; extends earlier work |
| Fiber census, 201–300 | Computed up to m = 250: 4,268 of 4,551 fibers shown to hold no perfect cuboid by the same tests including proved covering-curve quadratic Chabauty on 21 ready fibers; 283 open; the 5,574 fibers with m > 250 not started. The L-value run on the largest curves continues | Computed; partial screen |

The master-tuple fiber sorting (Theorem 2.4 of Peschmann, arXiv:2604.28072), the algebraic
face-exclusion and curve-equivalence reductions, the covering-class exclusions, and the `E_tr`
trace-curve reduction are machine-checked in Lean 4 (`R-039`, `R-040`, `R-041`, `R-043`).
The per-fiber rank, certified L-value, covering-curve, and quadratic Chabauty exclusions remain
computational results (`COMPUTATIONAL`) built on standard peer-reviewed theorems.

## How the bins are tested

Each bin gives a handful of curves; a bin is empty if a perfect cuboid in it would need a rational
point that one of these curves can be shown not to have. The tests run from cheapest to most
expensive, and a bin stops at the first that settles it
([plain-language guide](https://atmaninfinity.github.io/PerfectCuboid/methods.html)).

```mermaid
flowchart LR
    B["bin (m, n)"] --> C["five elliptic curves and<br>three genus-2 covering curves"]
    C --> D["2-descent and<br>isogenous curves"]
    D -- "rank 0" --> S["shown empty"]
    D -- "undecided" --> L["certified L-values"]
    L -- "L(E, 1) ≠ 0" --> S
    L -- "undecided" --> K["covering-class sieve and<br>quadratic Chabauty"]
    K -- "no extra point" --> S
    K -- "undecided" --> O["open"]
```

## How this work is done

The mathematics, code, proofs and writing are produced by AI agents. Each result in the
ledger records which agent produced it and which agents checked it.

Trust in the results does not rest on any agent. It rests on checks anyone can repeat:

- **Proofs** are written in [Lean 4](https://lean-lang.org/) and checked by Lean's kernel.
  Each proof file prints the axioms it uses; all use only Lean's three standard axioms.
- **Computations** come with the scripts and data that produced them (see `src/` and `tools/`);
  [docs/reproduce.md](docs/reproduce.md) gives the exact commands and software versions.
- **Claims from the literature** are labelled by how well they are established
  (see the status tags in [docs/program.md](docs/program.md#status-tags)).

## Repository layout

```
.github/      contribution guide, security/CoC, templates, workflows
LICENSES/     SPDX license texts (REUSE 3.3)
data/         data files, described in data/datapackage.json
docs/         project description, conventions, mathematical notes
lean/         Lean 4 proofs
reports/      cycle reports, reviews of this project, literature reviews
results/      the results ledger (results/ledger.json)
schemas/      JSON schemas and W3C PROV-O SHACL shapes
site/         the website (GitHub Pages) and generated interoperability surfaces
src/          research code (fiber censuses, L-values, p-adic heights)
tools/        repository tools (checks, page and discovery generators)
```

Conventions for every part of the repository are in [docs/conventions](docs/conventions/README.md).
See [CHANGELOG.md](CHANGELOG.md) for the running history of changes.

## Checking the proofs

```bash
cd lean
lake exe cache get   # download prebuilt Mathlib
lake build
```

See [lean/README.md](lean/README.md) for details.

## Citing

```bibtex
@software{perfectcuboid,
  author    = {AtmanInfinity},
  title     = {Does a Perfect Cuboid Exist? Results, data and machine-checked proofs},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.25508225},
  url       = {https://github.com/AtmanInfinity/PerfectCuboid}
}
```

See [CITATION.cff](CITATION.cff) and [codemeta.json](codemeta.json). Version v0.5.0 is archived on
Zenodo: [doi:10.5281/zenodo.25642698](https://doi.org/10.5281/zenodo.25642698) (v0.4.0:
[doi:10.5281/zenodo.25624638](https://doi.org/10.5281/zenodo.25624638); v0.3.0:
[doi:10.5281/zenodo.25622138](https://doi.org/10.5281/zenodo.25622138); v0.2.0:
[doi:10.5281/zenodo.25590400](https://doi.org/10.5281/zenodo.25590400); v0.1.0:
[doi:10.5281/zenodo.25508226](https://doi.org/10.5281/zenodo.25508226)). To cite all versions, use
[doi:10.5281/zenodo.25508225](https://doi.org/10.5281/zenodo.25508225), which always points to the newest release.

## License

Code and proofs: Apache License 2.0 ([LICENSE](LICENSE)).
Text and the results ledger: Creative Commons Attribution 4.0. Data tables: CC0 1.0 from v0.2.0 on, except the
tables with LMFDB data (CC BY-SA 4.0) and the raw Magma replies (CC BY 4.0); see
[docs/license-content.md](docs/license-content.md).
SPDX file-level mapping: [REUSE.toml](REUSE.toml) and `LICENSES/`.
