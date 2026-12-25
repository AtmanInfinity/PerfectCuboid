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

| Range of m | Fibers | Shown to hold no perfect cuboid | Open | Settled |
| --- | ---: | ---: | ---: | ---: |
| m ≤ 100 | 2,040 | all, by Peschmann (arXiv:2604.28072) and Cipollini (arXiv:2609.14526); 1,961 re-proved here | 0 | earlier work |
| 101 ≤ m ≤ 150 | 2,542 | 2,497 | 45 (41 if a Magma computation is correct) | 98.2 % |
| 151 ≤ m ≤ 250 | 8,125 | 7,580 | 545 | 93.3 % |
| **101 ≤ m ≤ 250** | **10,667** | **10,077** | **590** | **94.5 %** |

<p align="center">
  <img src="site/assets/img/fibers-share.svg" width="560"
       alt="Bar chart of the share of bins shown to hold no perfect cuboid: 98.2 % (2,497 of 2,542) for 101 ≤ m ≤ 150, 93.3 % (7,580 of 8,125) for 151 ≤ m ≤ 250, 94.5 % (10,077 of 10,667) for both.">
  <br><em>Figure 2. Share of the bins shown to hold no perfect cuboid, by range of m.</em>
</p>

A *fiber* is one bin (m, n) of Peschmann's reduction; a perfect cuboid would have to lie in one
of them. The open lists are in `data/census/open_fibers_*.csv`.

<p align="center">
  <img src="site/assets/img/fibers-map-m100.svg" width="640"
       alt="Map of the 2,040 bins with m ≤ 100: 359 re-proved here by 2-descent on the E3 curve, 468 by certified L-values of E3, 1,096 by descent on other curves, 38 by certified L-values of other curves, and 79 settled by Peschmann and Cipollini and not re-proved here.">
  <br><em>Figure 3. The bins with m ≤ 100, all settled by earlier work: the 1,961 this project
  re-proved, by the E3 curve (R-008, R-010) or by the tests used above m = 100 (R-035), and the 79 it
  has not re-proved (light grey).</em>
</p>

<p align="center">
  <img src="site/assets/img/fibers-map.svg" width="640"
       alt="Map of all 10,667 bins with 101 ≤ m ≤ 250, each a small square at (m, n) coloured by the first test that shows it empty; the 590 open bins are black and spread across the whole range.">
  <br><em>Figure 4. Every bin (m, n) with 101 ≤ m ≤ 250, coloured by the first test that shows it
  empty; the open bins are black.</em>
</p>

### What has been done, area by area

| Area | What is here | Status |
| --- | --- | --- |
| Necessary conditions | Lean proofs of classical facts: some edge of every perfect cuboid is divisible by 3, 5, 7, 9, 11 and 19 (and by 16 when the cuboid is primitive), the conditions for 13, 17, 29 and 37, and Korec's condition on the space diagonal. Comparable formalizations exist elsewhere. | Machine-checked (Lean 4) |
| Euler bricks | The 416 primitive Euler bricks with odd edge below 1,000,000 (Rathbun, 2001); none is a perfect cuboid | Reproduction |
| Fiber census, m ≤ 100 | Reproduces two of Peschmann's counts (359 fibers by 2-descent and 468 by the L-value test) and re-proves 1,134 more of the fibers settled by Peschmann and Cipollini with the tests used above m = 100; 1,961 of 2,040 checked by the project's own code, 79 not | Reproduction |
| Fiber census, 101 ≤ m ≤ 150 | A per-fiber table: 2,497 of 2,542 fibers shown to hold no perfect cuboid, using five factor curves and three covering curves per fiber (2-descent, isogenous curves, covering-class 2-Selmer sieve, certified L-values, quadratic Chabauty on the covering curves); 45 open, and 4 more excluded if a computation in the closed-source Magma system is correct. The methods are known; closely related tests over this range were run earlier by others (see the results page) | Computed; extends earlier work |
| Fiber census, 151 ≤ m ≤ 250 | 7,580 of 8,125 fibers shown to hold no perfect cuboid by 2-descent on the five factor curves, on their isogenous curves and on three covering curves per fiber, and by certified L-values (this includes 127 exact E3 certificates from an external review, checked here); 545 open. The L-value run on the largest curves continues | Computed; partial screen |

<p align="center">
  <img src="site/assets/img/fibers-101-150.svg" width="640"
       alt="Bar chart of the 2,542 bins with 101 ≤ m ≤ 150: 2,497 shown empty by eight kinds of test, 45 open.">
  <br><em>Figure 5. The bins with 101 ≤ m ≤ 150, by the first test that shows each one empty.</em>
</p>

<p align="center">
  <img src="site/assets/img/fibers-151-250.svg" width="640"
       alt="Bar chart of the 8,125 bins with 151 ≤ m ≤ 250: 7,580 shown empty by six kinds of test, 545 open.">
  <br><em>Figure 6. The bins with 151 ≤ m ≤ 250, by the same tests and colours.</em>
</p>

The fiber census depends on Peschmann's reduction (arXiv:2604.28072), which is a preprint
and has not been peer reviewed or formalized. Results that depend on it are labelled that way.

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

See [CITATION.cff](CITATION.cff) and [codemeta.json](codemeta.json). Version v0.3.0 is archived on
Zenodo: [doi:10.5281/zenodo.25622138](https://doi.org/10.5281/zenodo.25622138) (v0.2.0:
[doi:10.5281/zenodo.25590400](https://doi.org/10.5281/zenodo.25590400); v0.1.0:
[doi:10.5281/zenodo.25508226](https://doi.org/10.5281/zenodo.25508226)). To cite all versions, use
[doi:10.5281/zenodo.25508225](https://doi.org/10.5281/zenodo.25508225), which always points to the newest release.

## License

Code and proofs: Apache License 2.0 ([LICENSE](LICENSE)).
Text and the results ledger: Creative Commons Attribution 4.0. Data tables: CC0 1.0 from v0.2.0 on, except the
tables with LMFDB data (CC BY-SA 4.0) and the raw Magma replies (CC BY 4.0); see
[docs/license-content.md](docs/license-content.md).
SPDX file-level mapping: [REUSE.toml](REUSE.toml) and `LICENSES/`.
