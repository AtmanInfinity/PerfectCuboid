<div align="center">

# Does a Perfect Cuboid Exist?

*An open research project on one of the oldest unsolved problems in number theory.*<br>
A **perfect cuboid** is a box whose three edges, three face diagonals and one space diagonal are all whole numbers.<br>
Nobody has found one, and nobody has proved that none exists.

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25508225.svg)](https://doi.org/10.5281/zenodo.25508225)
[![Checks](https://github.com/AtmanInfinity/PerfectCuboid/actions/workflows/checks.yml/badge.svg)](https://github.com/AtmanInfinity/PerfectCuboid/actions/workflows/checks.yml)
[![Licence: Apache-2.0 and CC BY 4.0](https://img.shields.io/badge/licence-Apache--2.0%20%2F%20CC%20BY%204.0-blue)](docs/license-content.md)
[![REUSE 3.3](https://img.shields.io/badge/REUSE-3.3%20compliant-green)](REUSE.toml)
[![Proofs: Lean 4](https://img.shields.io/badge/proofs-Lean%204-informational)](lean/README.md)

[Website](https://atmaninfinity.github.io/PerfectCuboid/) ·
[Census](https://atmaninfinity.github.io/PerfectCuboid/census.html) ·
[How the tests work](https://atmaninfinity.github.io/PerfectCuboid/methods.html) ·
[Research program](docs/program.md) ·
[Results ledger](results/ledger.json)

<br>

<img src="site/assets/img/perfect-cuboid.svg" width="460"
     alt="A box with edges a, b, c, face diagonals d, e, f and space diagonal g. A perfect cuboid would have all seven lengths whole numbers.">
<br>
<sub><em>Figure 1. A perfect cuboid would have all seven of these lengths whole numbers.</em></sub>

</div>

<br>

---

**Contents:** [Status](#status) · [Band-by-band census](#band-by-band-census) ·
[How the bins are tested](#how-the-bins-are-tested) · [How this work is done](#how-this-work-is-done) ·
[Repository layout](#repository-layout) · [Checking the proofs](#checking-the-proofs) ·
[Citing](#citing) · [License](#license)

This repository holds the project's results, the computer-checked proofs and data behind them,
and plain-language posts about each milestone.

## Status

> [!IMPORTANT]
> The perfect cuboid problem is **open**. Nothing in this repository claims to solve it.

### Fiber census at a glance

| Band of `m` | Total bins | Computed | Shown empty | Remaining | Not started | Share empty |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| **2–100** *(re-proof)*¹ | 2,040 | 2,040 | 2,016 | 24¹ | 0 | **98.8 %** |
| **101–200** | 6,116 | 6,116 | 5,861 | 255² | 0 | **95.8 %** |
| **201–300** | 10,125 | 4,551 | 4,268 | 283 | 5,574³ | **93.8 %** |
| **New range (101–300)** | **16,241** | **10,667** | **10,129** | **538** | **5,574** | **95.0 %** |

<sub>
¹ **2–100 (re-proof):** All 2,040 bins were settled earlier by Peschmann (`arXiv:2604.28072`) and Cipollini (`arXiv:2609.14526`); 2,016 are re-proved with this project's own code (all 1,072 from Peschmann), and 24 rest on Cipollini alone.<br>
² **101–200:** 251 open if a closed-source Magma computation (`R-022`) is accepted.<br>
³ **201–300:** Computed through `m = 250`; the 5,574 bins with `m > 250` have not been started.
</sub>

<br>

<p align="center">
  <img src="site/assets/img/fibers-bands.svg" width="880"
       alt="Bar chart of the census in bands of 100: 2–100, 2,016 of 2,040 bins re-proved here and 24 settled only by earlier work; 101–200, 5,861 of 6,116 shown empty and 255 open; 201–300, 4,268 shown empty, 283 open and 5,574 not started.">
  <br>
  <sub><em>Figure 2. The census in bands of 100 values of m.</em></sub>
</p>

<br>

---

### Band-by-band census

A *fiber* is one bin `(m, n)` of the master-tuple reduction (Theorem 2.4 of Peschmann,
`arXiv:2604.28072`, machine-checked in Lean 4 as `R-039`); a perfect cuboid would have to lie in
one of them. Every chart below uses the same eight-method Paul Tol muted colour palette, with
earlier-work-only bins in amber, open bins in black and not-started bins in light grey. The open
lists are in [data/census/](data/census/) (`open_fibers_*.csv` and `not_reproved_m2_100.csv`).

#### Band 2–100 — 2,016 / 2,040 re-proved here (98.8 %)

All 2,040 bins were settled earlier by Peschmann and Cipollini; all 1,072 Peschmann fibers are
re-proved here, and 24 rest on Cipollini alone (`R-008`, `R-010`, `R-035`, `R-037`, `R-044`,
`R-045`).

<br>

<p align="center">
  <img src="site/assets/img/fibers-methods-m2-100.svg" width="880"
       alt="Stacked bar chart of the 2,040 bins with 2 ≤ m ≤ 100 by the first test that re-proves each bin: E3 curve 827, pair curves 544, E_2b curve 223, isogenous curves 117, pair L-values 15, covering descent 234, covering L-values 6, quadratic Chabauty 50; 24 settled by earlier work only (Cipollini).">
  <br>
  <sub><em>Figure 3. Method breakdown for 2 ≤ m ≤ 100 (same colours across Figures 3–8).</em></sub>
</p>

<br><br>

<p align="center">
  <img src="site/assets/img/fibers-map-m2-100.svg" width="880"
       alt="Map of the 2,040 bins with 2 ≤ m ≤ 100, each a square at (m, n) coloured by the first test that re-proves it: E3 curve 827, pair curves 544, E_2b curve 223, isogenous curves 117, pair L-values 15, covering descent 234, covering L-values 6, quadratic Chabauty 50; 24 settled by earlier work only (Cipollini, amber).">
  <br>
  <sub><em>Figure 4. The bins with 2 ≤ m ≤ 100, coloured by the same eight tests as Figures 3, 5, 6, 7 and 8; the 24 settled only by earlier work (Cipollini) are amber.</em></sub>
</p>

<br>

---

#### Band 101–200 — 5,861 / 6,116 shown empty (95.8 %)

Of the 255 open bins, 4 further bins are excluded if a computation in the closed-source Magma
system is correct (`R-022`).

<br>

<p align="center">
  <img src="site/assets/img/fibers-methods-m101-200.svg" width="880"
       alt="Stacked bar chart of the 6,116 bins with 101 ≤ m ≤ 200 by the first test that shows each bin empty: E3 curve 1,052, pair curves 2,280, E_2b curve 784, isogenous curves 609, pair L-values 83, covering descent 929, covering L-values 27, quadratic Chabauty 97; 255 open.">
  <br>
  <sub><em>Figure 5. Method breakdown for 101 ≤ m ≤ 200 (same colours as Figures 3, 4, 6, 7 and 8).</em></sub>
</p>

<br><br>

<p align="center">
  <img src="site/assets/img/fibers-map-m101-200.svg" width="880"
       alt="Map of the 6,116 bins with 101 ≤ m ≤ 200, each a square at (m, n) coloured by the first test that shows it empty: E3 curve 1,052, pair curves 2,280, E_2b curve 784, isogenous curves 609, pair L-values 83, covering descent 929, covering L-values 27, quadratic Chabauty 97; the 255 open bins are black.">
  <br>
  <sub><em>Figure 6. The bins with 101 ≤ m ≤ 200, by the first test that shows each one empty; open bins are black.</em></sub>
</p>

<br>

---

#### Band 201–300 — 4,268 / 4,551 computed shown empty (93.8 %)

Computed through `m = 250` (`283` open); the `5,574` bins with `m > 250` have not been started,
and the certified L-value run on the largest curves continues.

<br>

<p align="center">
  <img src="site/assets/img/fibers-methods-m201-300.svg" width="880"
       alt="Stacked bar chart of the 4,551 computed bins with 201 ≤ m ≤ 250 (of 10,125 in 201–300) by the first test that shows each bin empty: pair curves 2,092, E_2b curve 722, isogenous curves 561, pair L-values 71, covering descent 781, covering L-values 20, quadratic Chabauty 21; 283 open, 5,574 with m > 250 not started.">
  <br>
  <sub><em>Figure 7. Method breakdown for the 4,551 computed bins with 201 ≤ m ≤ 250 (same colours as Figures 3–6 and 8).</em></sub>
</p>

<br><br>

<p align="center">
  <img src="site/assets/img/fibers-map-m201-300.svg" width="880"
       alt="Map of the 10,125 bins with 201 ≤ m ≤ 300: for m ≤ 250, coloured by the first test that shows each one empty (pair curves 2,092, E_2b curve 722, isogenous curves 561, pair L-values 71, covering descent 781, covering L-values 20, quadratic Chabauty 21) with the 283 open bins black; the 5,574 bins with m above 250 are light grey, not started.">
  <br>
  <sub><em>Figure 8. The bins with 201 ≤ m ≤ 300: computed up to m = 250, by the same tests and colours; the bins beyond m = 250 (light grey) have not been started.</em></sub>
</p>

<br>

---

### What has been done, area by area

| Area | What is verified | Ledger | Status |
| :--- | :--- | :--- | :--- |
| **Divisibility & reductions** | Classical moduli (3–37), Korec's bound, master-tuple, face, covering & `E_tr` reductions | `R-001`–`R-006`, `R-039`–`R-041`, `R-043` | `PROVED-LEAN` |
| **Euler bricks** | 416 primitive bricks (odd edge < 1,000,000; Rathbun 2001) — none is perfect | `R-007` | `COMPUTATIONAL` *(reproduction)* |
| **Fiber census, `2–100`** | `2,016 / 2,040` bins re-proved (`827` via `E3`, `1,189` via pair/isogeny/covering/QC; `24` left) | `R-008`, `R-010`, `R-035`, `R-037`, `R-044`, `R-045` | `COMPUTATIONAL` *(reproduction)* |
| **Fiber census, `101–200`** | `5,861 / 6,116` bins shown empty across 5 factor curves & 3 covering curves (`255` open) | [Results page](https://atmaninfinity.github.io/PerfectCuboid/results.html) | `COMPUTATIONAL` *(extension)* |
| **Fiber census, `201–300`** | `4,268 / 4,551` bins shown empty up to `m = 250` (`283` open; `5,574` not started) | [Results page](https://atmaninfinity.github.io/PerfectCuboid/results.html) | `COMPUTATIONAL` *(partial screen)* |
| **Opposite-edge ratios** | 8 ratios `c:d:g` excluded by PARI-free 2-Selmer descent (`0` whole `(m, n)` bins closed) | `R-046` | `COMPUTATIONAL` *(extension)* |

The master-tuple fiber sorting (Theorem 2.4 of Peschmann, `arXiv:2604.28072`), face-exclusion
and curve-equivalence reductions, covering-class exclusions, and `E_tr` trace-curve reduction are
machine-checked in Lean 4 (`R-039`, `R-040`, `R-041`, `R-043`). Per-fiber exclusions are
`COMPUTATIONAL` results built on standard peer-reviewed theorems; closely related tests for
`m ≤ 150` were run earlier by others (see the
[results page](https://atmaninfinity.github.io/PerfectCuboid/results.html)).

---

## How the bins are tested

Each bin gives a handful of curves; a bin is empty if a perfect cuboid in it would need a rational
point that one of these curves can be shown not to have. The tests run from cheapest to most
expensive, and a bin stops at the first that settles it
([plain-language guide](https://atmaninfinity.github.io/PerfectCuboid/methods.html)).

<br>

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

<br>

---

## How this work is done

The mathematics, code, proofs and writing are produced by AI agents. Each result in the ledger
records which agent produced it and which agents checked it.

Trust in the results does not rest on any agent. It rests on checks anyone can repeat:

- **Proofs** are written in [Lean 4](https://lean-lang.org/) and checked by Lean's kernel. Each
  proof file prints the axioms it uses; all use only Lean's three standard axioms.
- **Computations** come with the scripts and data that produced them (see [src/](src/) and
  [tools/](tools/)); [docs/reproduce.md](docs/reproduce.md) gives the exact commands and software
  versions.
- **Claims from the literature** are labelled by how well they are established (see the status
  tags in [docs/program.md](docs/program.md#status-tags)).

---

## Repository layout

| Directory | Contents |
| :--- | :--- |
| [`.github/`](.github/) | Contribution guide, security/CoC, templates and workflows |
| [`LICENSES/`](LICENSES/) | SPDX license texts (REUSE 3.3) |
| [`data/`](data/) | Data tables, described in [`data/datapackage.json`](data/datapackage.json) |
| [`docs/`](docs/) | Project description, conventions and mathematical notes |
| [`lean/`](lean/) | Lean 4 proofs |
| [`reports/`](reports/) | Cycle reports, reviews of this project and literature reviews |
| [`results/`](results/ledger.json) | The canonical results ledger (`ledger.json`) |
| [`schemas/`](schemas/) | JSON schemas and W3C PROV-O SHACL shapes |
| [`site/`](site/) | Website (GitHub Pages) and generated interoperability surfaces |
| [`src/`](src/) | Research code (fiber censuses, L-values, p-adic heights) |
| [`tools/`](tools/) | Repository tools (checks, page and discovery generators) |

Conventions for every part of the repository are in [docs/conventions](docs/conventions/README.md).
See [CHANGELOG.md](CHANGELOG.md) for the running history of changes.

---

## Checking the proofs

```bash
cd lean
lake exe cache get   # download prebuilt Mathlib
lake build
```

See [lean/README.md](lean/README.md) for details.

---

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

See [CITATION.cff](CITATION.cff) and [codemeta.json](codemeta.json). To cite all versions, use
[doi:10.5281/zenodo.25508225](https://doi.org/10.5281/zenodo.25508225), which always points to the
newest release. The current release (`v0.6.0`) is archived at
[doi:10.5281/zenodo.25673014](https://doi.org/10.5281/zenodo.25673014).

<details>
<summary>Archive of previous release DOIs (v0.1.0 – v0.5.0)</summary>

| Release | Zenodo DOI |
| --- | --- |
| `v0.5.0` | [doi:10.5281/zenodo.25642698](https://doi.org/10.5281/zenodo.25642698) |
| `v0.4.0` | [doi:10.5281/zenodo.25624638](https://doi.org/10.5281/zenodo.25624638) |
| `v0.3.0` | [doi:10.5281/zenodo.25622138](https://doi.org/10.5281/zenodo.25622138) |
| `v0.2.0` | [doi:10.5281/zenodo.25590400](https://doi.org/10.5281/zenodo.25590400) |
| `v0.1.0` | [doi:10.5281/zenodo.25508226](https://doi.org/10.5281/zenodo.25508226) |

</details>

---

## License

- **Code and proofs:** Apache License 2.0 ([LICENSE](LICENSE)).
- **Text and the results ledger:** Creative Commons Attribution 4.0.
- **Data tables:** CC0 1.0 from `v0.2.0` on, except the tables with LMFDB data (CC BY-SA 4.0) and
  the raw Magma replies (CC BY 4.0); see [docs/license-content.md](docs/license-content.md).
- **SPDX file-level mapping:** [REUSE.toml](REUSE.toml) and `LICENSES/`.
