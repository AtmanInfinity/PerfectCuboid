# Novelty review of results R-012 to R-014

Date: 2026-12-17. Produced by Claude (Anthropic) with a web research tool; selective review, not
an exhaustive priority search. Searched: arXiv, journals, GitHub, MathSciNet/zbMATH/OEIS/MathOverflow
where reachable, and the projects named in `docs/program.md`. All 2026 sources below are preprints
or repositories, several AI-assisted, none peer reviewed; they still count as prior work.

## Summary

| Result | Verdict | Closest prior work |
| --- | --- | --- |
| R-012 (E3 rank 0 on 127 fibers, 151 ≤ m ≤ 250) | Extension of known range | Criterion: de Grey, Gibbs and Helm, [arXiv:2401.06784](https://arxiv.org/abs/2401.06784), Thm 1 (with the "either curve" correction of [carrotRakko/perfect-cuboid-playground](https://github.com/carrotRakko/perfect-cuboid-playground)); Peschmann's E3, [arXiv:2604.28072](https://arxiv.org/abs/2604.28072). Aggregate rates for p ≤ 1000 (de Grey–Gibbs–Helm) and p ≤ 200/250 (carrotRakko). No per-fiber list or certificates for 151–250 found. |
| R-013 (five-curve census, 101 ≤ m ≤ 150) | Extension of known range | Same curves as [drew2apps/perfect-cuboid-census](https://github.com/drew2apps/perfect-cuboid-census) (m ≤ 100, 1,629 of 2,040 closed); L-value route as Peschmann §4.4 and Cipollini, [arXiv:2609.14526](https://arxiv.org/abs/2609.14526) (who settles all of m ≤ 100). The partial census of the same 2,542 fibers on GitHub is this project's own earlier R-011. No complete or per-fiber published list for 101–150 found. |
| R-014 (E_2b torsion Z/2 × Z/8; rank 0 excludes; E_2a rank ≥ 1) | Known | Torsion: E_2b ≅ y² = x(x + U⁴)(x + V⁴); K. Ono, "Euler's concordant forms", Acta Arith. 78 (1996); D. S. Kubert, Proc. London Math. Soc. (3) 33 (1976), 193–237; Halbeisen and Hungerbühler, [arXiv:2101.08163](https://arxiv.org/abs/2101.08163), Prop. 1. Exclusion criterion: de Grey–Gibbs–Helm curve EF2 (§7.1.2, Thm 1). Formalized: [yachi/lean-playground PR #27](https://github.com/yachi/lean-playground/pull/27) ("Kubert's Z/2×Z/8 curve", including "rank E″ = 0 rules out the fiber"). E_2a positive rank: de Grey–Gibbs–Helm Thm 2; drew2apps. |

## Consequences

- R-014 is relabelled `known`; it is kept in the ledger as a cited lemma with this project's own
  checks (script, Lean identities), not as a contribution.
- R-012 and R-013 keep `extension`. The contribution is the explicit per-fiber data and
  certificates; public text says "not found in the literature searched".
- Before publication, cross-check: (a) the census restricted to m ≤ 100 against drew2apps'
  1,629 closures and Peschmann's 1,072; (b) R-011's 1,052 fibers are contained in R-013's 1,902.
- The landscape moves quickly (several independent AI-assisted fiber projects since April 2026);
  repeat this search immediately before any result is posted elsewhere.
