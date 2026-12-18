# ABC and perfect cuboids — research audit
17 December 2026

## Result

Two concrete outputs are included.

1. A conditional necessary inequality for primitive perfect cuboids, derived below.
2. An exploratory screen of every admissible repository fiber through m=150. ABC quality of the input Pythagorean triangle did not distinguish the rank-zero and positive-rank groups in the larger range. It supplies no new exclusion.

The experiments use the repository's recorded rank bounds. They do not independently certify those bounds or Peschmann's reduction. No perfect cuboid was found and no general nonexistence result was proved.

## Sources and scope

Repository [AtmanInfinity/PerfectCuboid](https://github.com/AtmanInfinity/PerfectCuboid/tree/6f663c4469517c6d7f9f71292fbb03e1bc3c3f7a), commit 6f663c4469517c6d7f9f71292fbb03e1bc3c3f7a. Inputs are the two data/census/fiber_census JSON files and data/bricks/euler_bricks_primitive_oddedge_lt_1e6.csv. The bundled Euler-brick file is renamed euler_bricks.csv. The Git blob IDs of these inputs are respectively a59f8c323a7b8b2a3284ac93b29ba3d1594a6fd5, ee7226cf5b4ba3ccaf92594cb36d09fb1330833b, and ccf383a083220f46bf9c80cba3980229ede45529. Repository data are CC BY 4.0, code and proofs Apache 2.0 according to the repository README.

[OpenAI's ABC manuscript](https://github.com/openai/math/blob/main/preprints/The-abc-conjecture-December-11-2026/paper.pdf) states an explicit bound for the ABC ratio. [Sutherland's verification page](https://math.mit.edu/~drew/abc/) reports successful formal checks of the specified Lean statements and distinguishes those checks from interpretation of the statements. This audit uses the usual integer ABC statement as a mathematical input. It does not independently replay or audit the full formal proof. The [Asiryan height-bound preprint](https://arxiv.org/html/2612.17510v2) assumes Sato's classification, an effective plane Mordell bound, and specified arithmetic inputs. Its tower bound cannot be attributed to classical ABC alone. This audit does not verify that preprint's complete argument.

## A conditional necessary inequality

Write a primitive hypothetical cuboid as positive integers a_1,a_2,a_3, with f_i the face diagonal opposite a_i and g the space diagonal. Thus gcd(a_1,a_2,a_3)=1 and a_i²+f_i²=g² for each i. Let R=rad(a_1 a_2 a_3 f_1 f_2 f_3 g), where rad takes each distinct prime once.

For every epsilon>0, if ABC holds with a constant K_epsilon>=1 such that C <= K_epsilon rad(ABC)^(1+epsilon) for coprime positive A+B=C, then

    g^4 <= K_epsilon^3 R^(3(1+epsilon)).

Proof. Put h_i=gcd(a_i,g). For each i, h_i also equals gcd(a_i,f_i). Indeed, if p^k divides both a_i and g, then p^(2k) divides f_i²=g²-a_i², so p^k divides f_i. The reverse follows by the same argument. Dividing the triangle by h_i produces a primitive Pythagorean triple x_i²+y_i²=z_i² with z_i=g/h_i. Its three entries are pairwise coprime. Apply ABC to x_i²+y_i²=z_i². Its radical divides R, so z_i² <= K_epsilon R^(1+epsilon).

The h_i are pairwise coprime. If a prime p divided h_i and h_j for i≠j, then p would divide a_i,a_j,g. The equation g²=a_1²+a_2²+a_3² forces p to divide the remaining edge, contradicting primitivity. Hence h_1 h_2 h_3 divides g and min(h_i)<=g^(1/3). Choosing that i gives z_i>=g^(2/3), proving the displayed inequality.

This is a derived conditional necessary condition. No claim of literature novelty is made. It does not establish a bound on g independent of R. An effective K_epsilon could exclude hypothetical configurations with a separately bounded radical, but no usable value of K_epsilon was computed here. A violation observed using an arbitrary K would have no force. The restriction also requires knowledge of the full seven-length radical, so it is not a drop-in exclusion for the existing two-parameter fibers.

## Fiber experiment

For each coprime m>n>0 of opposite parity, form U=m²-n², V=2mn, W=m²+n². These are coprime and U²+V²=W². Score the associated ABC triple by q=log(W²)/log(rad(UVW)). For fixed epsilon>0, ABC implies only finitely many distinct pairs m,n with q>1+epsilon. This follows from the ABC finiteness statement and uniqueness of the primitive Pythagorean parametrization. It gives no reason to assume a perfect cuboid must lie among those exceptional pairs.

The script checked that the two input census files contain exactly the 4,582 admissible pairs through m=150. Rank-zero means recorded torsion 4 and rank upper bound 0. Positive means recorded rank lower bound >0. Unresolved means neither condition. The latter includes fibers the repository may assess separately by numerical L-values. Rank-positive does not imply a perfect cuboid exists.

| Range | Rank zero | Positive lower bound | Unresolved by descent |
|---|---:|---:|---:|
| m<=100 | 359 | 1,157 | 524 |
| 101<=m<=150 | 370 | 1,341 | 831 |
| Total | 729 | 2,498 | 1,355 |

Among all pairs, 79 have q>1, 17 have q>1.1, and 7 have q>1.2. The 17 with q>1.1 comprise 5 rank-zero, 8 positive-lower-bound and 4 unresolved fibers. Threshold comparisons use exact integer powers. Displayed q values and ranking statistics use floating-point logarithms.

For the larger range, the probability that a randomly selected rank-zero fiber has higher q than a randomly selected positive-lower-bound fiber, with half credit for ties, is about 0.497. Restricting comparisons to equal m and weighting by the number of pairs gives about 0.485. A score of 0.5 indicates no ranking advantage. These are descriptive exploratory statistics, with no significance claim. Higher q was chosen as the proposed direction of prediction, and no model was fitted. The smaller range gives about 0.537 overall and 0.509 within m. The evidence does not support using this score to prioritize rank-zero searches.

ABC also says that the high-quality input pairs are finite for each fixed threshold, subject to the conjecture. That finiteness statement does not bound the remaining fibers or prove they cannot contain cuboids.

## Euler-brick cross-check

The script independently checks primitivity and all three face equations for the 416 supplied bricks, and verifies that their squared space diagonals are nonsquares. It normalizes each face triangle before computing q. There are 1,248 face observations and 799 distinct normalized triangles (up to swapping legs). Of the observations, 45 have q>1, 10 have q>1.1, and 2 have q>1.2. Repeated triangles count as repeated observations. The largest q is about 1.204 for the normalized triangle 7,24,25. These bricks are not perfect cuboids.

A separate exhaustive test over primitive boxes with each edge <=100 found 530 with integral space diagonal. It checked the pairwise coprimality of h_i and their divisibility into g for all 530. For the 34 integral opposite-face triangles among them, it checked gcd(a_i,f_i)=h_i and the normalized Pythagorean identities. This tests the elementary steps, not the ABC hypothesis or the full cuboid theorem.

## Recommendation for the repository

Keep the two scripts as an exploratory research cycle. Do not add an exclusion to the ledger on the strength of q. If retaining the inequality, label it CONDITIONAL and state its ABC dependency and missing effective constant. The finite experiment should be COMPUTATIONAL. Neither result is PROVED-LEAN.

For the next cycle, prioritize the unresolved fibers using a method with a demonstrable link to the existence of a cuboid. In particular, obtain certified nonvanishing for any L-value used to exclude a fiber, or use independent descent or another exact method. Keep numerical L-values separate from certified exclusions. For the height-bound route, first match each assumption in Asiryan's theorem to its precise source statement, then verify whether the available formal statements supply the exact hypotheses. This audit has not performed that verification.

## Reproduction

Python 3, standard library only. In the extracted directory run

    python3 abc_cuboid_audit.py
    python3 fiber_abc_screen.py

The programs regenerate audit_results.json, face_quality.csv, fiber_abc_scores.csv and fiber_abc_summary.json. Inputs are bundled. The code does not call external services or modify the GitHub repository.
