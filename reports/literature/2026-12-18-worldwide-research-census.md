# Worldwide perfect cuboid research census (2021–2026)

Date: 2026-12-18. Public evidence window: 18 December 2021 to 18 December 2026.  
Produced by: ChatGPT (OpenAI), Instant (model version not specified), via web and scholarly search;
edited for repository citation and layout compliance, with arXiv and GitHub records spot-checked on
2026-12-18, by Google Antigravity (Gemini Neon High). Every citation key refers to
[`references.bib`](references.bib); the search is logged in [`search-log.md`](search-log.md).

## What this census covers

A perfect cuboid is a rectangular box with whole-number edge lengths, all three face diagonals, and
the space diagonal. The existence question remains **open** in the public evidence reviewed. A
result ruling out a particular parameter range can be valuable even when the full problem remains
open.

This register covers identifiable people and public projects with evidence in the five-year window.
It includes published mathematics, preprints, student work, computational projects, and separately
labelled unverified proof claims. It cannot establish who is working privately or who is still
working today; a recent posting establishes activity at that date only.

**How to read the entries.** Journal articles and university records are strong evidence of
participation. A preprint establishes what an author claims and when, without establishing that the
result is correct (`PROVED-PREPRINT` or `CLAIMED-UNVERIFIED`). Repository claims are self-reported
unless independently checked. Dates below refer to visible evidence, not a promise of continuous
work. Where a source was checked only via an abstract, index listing, or the initial census search
rather than read in full, that is marked in [`references.bib`](references.bib).

## 1. Research with direct mathematical relevance

| People | Evidence in window | Work and status | Key / Public source |
| --- | --- | --- | --- |
| Aubrey de Grey, Philip Gibbs, Louie Helm | 2024 | Search algorithms and restrictions on possible face or internal rectangle ratios. Published in *Geombinatorics* 33(3). | `[degrey2024]` ([arXiv:2401.06784](https://arxiv.org/abs/2401.06784)) |
| William Paulsen, Graham West | 2022 | Connected cuboids to congruent-number elliptic curves and gave a rank-one obstruction. Published in *Houston Journal of Mathematics* 48(2) (a gap in Theorem 4.2 is noted and addressed in `[asiryan2026b]`). | `[paulsen2022]` ([Journal issue](https://www.math.uh.edu/~hjm/Vol48-2.html)) |
| Michael Stoll, Damiano Testa | 2026 listing | Curves on the cuboid surface, with a classification of low-degree curves. Earlier work on the surface predates this window. | `[stolltesta2010]` ([arXiv:1009.0388](https://arxiv.org/abs/1009.0388)) · [Warwick record](https://wrap.warwick.ac.uk/id/eprint/48790/) |
| Madoka Horie, Takuya Yamauchi | 2025–26 | L-function and Picard group of the surface parametrizing cuboids. Algebraic geometry relevant to the problem, without a resolution of existence. | `[horie2025]` ([arXiv:2512.22520](https://arxiv.org/abs/2512.22520)) |
| René Peschmann | 2026 | Quartic and elliptic-curve reductions, exponent-one blockers, and a reported exclusion of 1,072 specified fibers (`m <= 100`). Directly relevant to family-by-family exclusions. | `[peschmann2026a]`, `[peschmann2026b]`, `[peschmann2026c]` ([2604.09328](https://arxiv.org/abs/2604.09328) · [2604.28072](https://arxiv.org/abs/2604.28072) · [2605.00573](https://arxiv.org/abs/2605.00573) · [Project site](https://renepeschmann.de/research)) |
| Ricky Cipollini | 2026 | Reports eliminating the 968 remaining fibers in the same bounded parameter range (`m <= 100`) as Peschmann. Bounded-fiber preprint result, not a proof for all cuboids. | `[cipollini2026]` ([arXiv:2609.14526](https://arxiv.org/abs/2609.14526)) |
| Valery Asiryan | 2025–26 | Cuboid-polynomial irreducibility, rank-condition work, and a conditional height bound relying on explicitly stated assumptions. | `[asiryan2025]`, `[asiryan2026b]`, `[asiryan2026c]` ([2510.11768](https://arxiv.org/abs/2510.11768) · [2610.10643](https://arxiv.org/abs/2610.10643) · [2612.17510](https://arxiv.org/abs/2612.17510)) |
| Valery Asiryan, Randall L. Rathbun | 2026 | Computational evidence and elimination arguments concerning factorization of the second cuboid quintic. | `[asiryan2026a]` ([arXiv:2601.07899](https://arxiv.org/abs/2601.07899)) |
| Dean Quach | 2022–23 | Temple undergraduate research presentation on another constraint on the perfect cuboid (work in progress; not read in full here). | `[quach2023]` ([Recipient list](https://cst.temple.edu/department-mathematics/undergraduate/research-opportunities/previous-gurm-recipients) · [Presentation](https://cst.temple.edu/sites/cst/files/PerfectCuboidPresentation.pdf)) |

These are the most directly useful starting points for comparing this project's exclusion census
with prior mathematical work. Publication date alone does not show that an author is actively
working on the problem in December 2026.

## 2. Other named work and unverified proof claims

All proof claims in this section are `CLAIMED-UNVERIFIED` in this project unless independently
checked elsewhere.

| Person | Evidence in window | Work and status | Key / Public source |
| --- | --- | --- | --- |
| Shuma Sato | Dec 2026 | Claims a classification of genus-zero and genus-one curves on the cuboid surface. Hexagon preprint discloses substantial AI generation; needs independent checking. | `[sato2026]` ([Hexagon](https://hexagonmath.org/2612.00964v2) · [Lean repo](https://github.com/aomussi/perfect-cuboid-lean), commit `c95c2665b483`) |
| Lawrence Sarsam | Dec 2026 | Conditional height bound and decision procedure depending on unproved inputs, including `[sato2026]`. Treat the dependency chain as unverified. Listed GitHub repo `muhasaresa/perfect-cuboid-research` returned HTTP 404 on 2026-12-18. | `[sarsam2026]` ([Hexagon](https://hexagonmath.org/abs/2612.01758v1)) |
| Natalia Aleshkevich | 2022 | Preprint claims nonexistence using primitive Pythagorean triples. No independently established complete proof identified. | `[aleshkevich2022]` ([arXiv:2203.01149](https://arxiv.org/abs/2203.01149)) |
| Ivor Lloyd | 2022–24 | Preprint claims an obstruction to an odd internal diagonal. Unverified; revision history matters when assessing the argument. | `[lloyd2022]` ([arXiv:2206.06160](https://arxiv.org/abs/2206.06160)) |
| Somnath Maiti | 2023–26 | Proposes conjectures and relationships involving perfect cuboids and Euler bricks (presented as conjectures). | `[maiti2023]` ([arXiv:2312.09091](https://arxiv.org/abs/2312.09091)) |
| Stéphane Yelle | 2026 | Claims an elementary obstruction based on divisibility and descent. Complete argument not independently validated here. | `[yelle2026]` ([arXiv:2602.00239](https://arxiv.org/abs/2602.00239)) |
| Jamal Agbanwa | 2025 | Proposed divisor-based nonexistence arguments and invited Lean formalization collaboration. Unverified. | `[agbanwa2025]` ([Zenodo](https://zenodo.org/records/15496014) · [GitHub](https://github.com/JAgbanwa/Perfect-Cuboid-Lean-Proof), commit `1d0f05b56233`) |
| Taha Muhammad | 2024–26 | Working paper claiming a short nonexistence proof; public page includes a comment challenging a step. Reported in initial search; not read in full here. | `[muhammad2024]` ([Cambridge Open Engage](https://www.cambridge.org/engage/coe/article-details/6a0340194770e67d92dcee61)) |
| Zakhar Pekhterev | 2023 | Proposed constraints and a proof attempt in a public preprint. Unverified; reported in initial search, not read in full here. | `[pekhterev2023]` ([Preprint PDF](https://rxiv.org/pdf/2306.0160v1.pdf)) |
| Alexander Belogourov | 2022, 2026 | Distributed-search proposal and a later claimed equivalence with related geometric problems. Unverified; reported in initial search, not read in full here. | `[belogourov2022]` ([2022 search doc](https://www.scribd.com/document/823516800/Distributed-search-for-a-perfect-cuboid) · [2026 text](https://www.academia.edu/83027639/On_the_Equivalence_of_the_Perfect_Cuboid_Perfect_Square_Triangle_and_Heronian_Trirectangular_Tetrahedron_Problems)) |
| Jonathan f(n) Reed | 2026 | Public nonexistence proof claim using rank exhaustion and polynomial irreducibility. Unverified. | `[reed2026]` ([Zenodo](https://zenodo.org/records/19074228) · [GitHub](https://github.com/AEjonanonymous/Non-existence-of-Perfect-Cuboids), commit `3ef0e4ba0b1e`) |

## 3. Adjacent work

| Person | Evidence in window | Relevance | Key / Public source |
| --- | --- | --- | --- |
| Djamel Himane | 2024 | Generator for primitive Euler bricks (an Euler brick need not have an integer space diagonal). | `[himane2024]` ([arXiv:2405.13061](https://arxiv.org/abs/2405.13061)) |
| Oliver Knill | 2022 | Discusses the problem in a broader mathematical exposition; limited evidence of direct research on the open problem. | `[knill2022]` ([arXiv:2205.13285](https://arxiv.org/abs/2205.13285)) |

## 4. Public software and project leads

These are project identities, not necessarily distinct people or teams. A handle may represent an
individual, a group, or an AI-assisted workflow, and repository content can change after this
census.

| Public identity | What is visible | Key / Evidence and limits |
| --- | --- | --- |
| `AtmanInfinity/PerfectCuboid` | This project: computational fiber census (`m <= 150`, partial `151 <= m <= 250`), certified L-values, Lean 4 proofs of classical conditions. | [Repository](https://github.com/AtmanInfinity/PerfectCuboid) |
| `renpe/euler-brick-obstructions` | Code accompanying Peschmann's papers `[peschmann2026a]`–`[peschmann2026c]`. Same author as Section 1. | `[renpe2026]` ([GitHub](https://github.com/renpe/euler-brick-obstructions), commit `358593717e23`) |
| `weiqi-kids/perfect-cuboid-problem` | Public audits (`PRIOR-ART-PESCHMANN-1.md`) and 2-Selmer work (self-identified as CΛ / Lightman Chang). | `[weiqikids2026]` ([GitHub](https://github.com/weiqi-kids/perfect-cuboid-problem), commit `bd3018b896c8`) |
| `nkc-daiki/perfect-cuboid-chabauty` | Reports Chabauty–Coleman computations on fibers of the perfect cuboid surface (499 parameter values). Claimed checks have not been rerun here. | `[nkcdaiki2026]` ([GitHub](https://github.com/nkc-daiki/perfect-cuboid-chabauty), commit `327af0d1154c`) |
| `yachi/lean-playground` | Independent Lean 4 formalizations of classical cuboid conditions, Korec's condition, and Kubert's Z/2 × Z/8 curve (PRs #3, #5, #18, #27). | `[yachi2026]` ([GitHub](https://github.com/yachi/lean-playground), commit `cdf4d695d275`) |
| `umpolungfish/perfect_cuboid` | Lean 4 framework with assumptions for unresolved steps; inspect current commit and axioms before relying on claims. | `[umpolungfish2026]` ([GitHub](https://github.com/umpolungfish/perfect_cuboid), commit `d7394ab902df`) |
| `EveMissLab / AMRAL` | Research packages on bounded searches and arithmetic geometry; individual contributors not established here. | `[evemisslab2026]` ([Methods overview](https://amral.evemisslab.com/en/perfect-cuboid/methods/) · [Nov 2026 package](https://amral.evemisslab.com/en/research-packages/perfect-cuboid-pitc/PC_PITC_R49_Lean_20261123/)) |
| `JAgbanwa/Perfect-Cuboid-Lean-Proof` | Public Lean collaboration initiative associated with `[agbanwa2025]`. | `[agbanwa2025]` ([GitHub](https://github.com/JAgbanwa/Perfect-Cuboid-Lean-Proof), commit `1d0f05b56233`) |

### Leads outside the main count

- `drew2apps/perfect-cuboid-census` (`[drew2apps2026]`, commit `ff3f8153502d`): reproduces `m <= 100` fiber census and compares against Peschmann's 1,072 fibers.
- `carrotRakko/perfect-cuboid-playground` (`[carrotrakko2026]`, commit `667eb37df1c9`): aggregate five-curve rank scan up to `p <= 200` (already tracked in prior novelty reviews).
- GitCode project (`https://gitcode.com/2401_87097737/perfect-cuboid-study`): December 2026 report indexed in search, but authorship and repository contents could not be independently verified.
- Google DeepMind Formal Conjectures (`[formalconjectures2026]`): formal statement infrastructure (`EulerBrick.lean`), not a team solving the open problem.
- `yoyo@home / Rechenkraft` (`[yoyohome2026]`): historical distributed-computing lead with no confirmed perfect-cuboid activity inside the 2021–2026 window.

## 5. Priority comparisons for this project

1. **Peschmann (`[peschmann2026a]`–`[peschmann2026c]`) and Cipollini (`[cipollini2026]`):** closest match to excluding entire parameter families (`m <= 100`). Compare fiber definitions, parameter ranges, and exact certificates before making novelty claims.
2. **de Grey, Gibbs, and Helm (`[degrey2024]`):** compare search strategies and restrictions on possible face ratios.
3. **Paulsen and West (`[paulsen2022]`) and Asiryan (`[asiryan2026b]`):** compare elliptic-curve rank obstructions.
4. **Asiryan and Rathbun (`[asiryan2025]`, `[asiryan2026a]`, `[asiryan2026c]`):** compare polynomial factorization and conditional height arguments.
5. **Stoll and Testa (`[stolltesta2010]`) and Horie and Yamauchi (`[horie2025]`):** relevant if future cycles use the geometry or L-function of the cuboid surface.
6. **Public code projects (`[nkcdaiki2026]`, `[weiqikids2026]`, `[carrotrakko2026]`, `[drew2apps2026]`):** compare reproducibility, parameter conventions, and verification methods; treat self-reported totals as provisional until certificates are independently checked.

## 6. Completeness and limits

The register draws on public web and scholarly searches across arXiv, journal and university pages,
preprint platforms (Hexagon, Zenodo, Cambridge Open Engage, rxiv), and public GitHub repositories
using queries for "perfect cuboid", "Euler brick", "rational cuboid", elliptic curves, and cuboid
polynomials. Some sources were checked only through abstracts or indexed records, and no full
mathematical audit of every paper or repository was performed. This is a best-effort public census,
not a guarantee that every country, language, or unpublished project is represented, and it does not
establish priority for any result in this repository.
