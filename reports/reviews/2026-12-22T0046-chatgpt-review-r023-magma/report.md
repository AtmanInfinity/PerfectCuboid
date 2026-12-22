# Independent review of R-023

## Review record

- Product and mode **ChatGPT Work Mode, agent**
- Model **6 Luna**, as reported from the product selector by the user. No separate build number was displayed.
- Reasoning setting **Extra High**, as reported by the user.
- Started **2026-12-22T00:17:07-05:00** (America/New_York).
- Finished **2026-12-22T00:46:43-05:00** (America/New_York).
- Custom instructions, project context and memory were active.
- Tools used included local shell and file reading, web search and page reading, browser control of the Magma online calculator, PARI/GP 2.19.1, Lean 4.37.0, Python, SymPy, pytest, cypari2 and jsonschema.
- Commit under review `3e73b9ced0092949f380a5e98bfc676c0cc6cbaa` [perfectcuboid2026, supplied git archive].

## Verdict

**R-023 — unclear in its entirety.** The numerical and mathematical exclusion claims are **confirmed** by an independent rerun and the checks below. The assertion that no timeout occurred in the project's original historical run is **unclear**. The supplied final CSVs do not establish that history, and no original event logs for this range were present in the snapshot. My independent rerun had no timeouts. This limitation does not change the reproduced counts.

The two requested Magma verdicts are **confirmed** for the 40 sampled rows. All 35 excluded curves returned their required torsion and a zero isogeny-descent rank upper bound. All five controls returned a minimum isogeny-descent upper bound of at least one. A positive upper bound alone does not prove positive rank. PARI independently returned positive lower bounds for the controls.

| Check | Result |
| --- | ---: |
| Admissible fibers | 8,125 |
| Excluded by at least one pair curve | 3,780 |
| Remaining for E₂b | 4,345 |
| Further exclusions by E₂b | 1,243 |
| Total excluded | 5,023 |
| Open under these tests | 3,102 |
| R-012 fibers within E_VW exclusions | 127 of 127 |

“Open” means these tests did not exclude the fiber. It does not mean a perfect cuboid exists there. The range is limited to the specified primitive parameterization and $151\le m\le250$.

## Inputs and coverage

All 16 files listed by the request were located and SHA-256 checked. All matched. All seven entries in the outer checksum file also matched. The ZIP comment matched the requested commit. This checks the supplied archive against the request, not an independently authenticated Git object or a public GitHub checkout. See [input checks](evidence/input-check.json) and [original inputs](inputs/).

I opened the listed files as bytes for hashing and read the relevant code, prose and data used for the checks. I did **not** read every line of every file in full, including the archive and every CSV row as prose. Thus `read_all_files` is false. The census CSV rows were parsed and compared programmatically.

## Independent census

The independent GP program enumerates coprime $m>n\ge1$ of opposite parity, with $U=m^2-n^2$, $V=2mn$, $W=m^2+n^2$. It constructs the pair models with roots $0,(A-B)^2,(A+B)^2$, and the translated E₂b model with roots $0,-U^4,-V^4$. The latter translation follows from $W^2=U^2+V^2$. It runs ellrank(E,0) and elltors(E) using setrand(1). The timeout is 60 seconds per fiber job, with the three pair curves sharing a job. Eight workers were used. No job timed out or failed.

The [census script](evidence/pari_census.py) and [comparison script](evidence/compare_pari.py) are independent of the project's curve constructors. The [pair outputs](evidence/pari-pairs.jsonl) cover 24,375 curves. The [E₂b outputs](evidence/pari-e2b.jsonl) cover 4,345 curves. The comparison of all 28,720 torsion orders and rank-bound pairs found [zero differences](evidence/pari-table-differences.json). Full conductor values were not independently recomputed for the entire census. The 40 sample conductors were checked separately. See [census summary](evidence/pari-census-summary.json).

Separately, I ran the project's `fiber_status.collect` on the stored pair and E₂b data and compared its open set against the supplied open CSV. The 127 R-012 fibers were read from the supplied R-012 census and were all in the E_VW exclusion set. See [stored counts](evidence/stored-counts.json) and [audit script](evidence/audit_results.py).

## Sample and Magma

The supplied 40 rows were reconstructed using the stated seed 2026122201 and the ordering and selection in the audit script. All matched. I rebuilt each curve from $(m,n)$, and checked rational isomorphism using the exact rational scaling relation between $c_4,c_6$, including the sign of $c_6$. This is stronger than comparing $j$ alone. The 40 listed models also had the expected torsion and conductor under GP 2.19.1. [Sample script](evidence/pari_check.py) and [GP outputs](evidence/pari-sample.jsonl) contain the models, commands and outputs.

I used the Magma online calculator, which reported **V2.30-1** on completed runs. For each row I requested `#TorsionSubgroup(E)`, `RankBounds(E)` and `TwoPowerIsogenyDescentRankBound(E,P)` for each of the three nonzero rational 2-torsion points. I checked each recorded point against the exact Weierstrass equation and the 2-torsion condition. All 120 points were valid and distinct within each curve.

The [per-row summary](evidence/sample-summary.json) gives the minimum isogeny-descent bound and any completed full rank bounds. Indices are zero-based CSV data-row indices. The [parsed results](evidence/magma-results.json) also give each individual point and bound.

- Excluded rows 0–34 had torsion 4 for the pair curves or 16 for E₂b and a minimum descent bound of 0. All also had `RankBounds` equal to `[0,0]`.
- Controls 35–39 had minimum descent bounds 1, 1, 2, 1, 1 respectively. Completed full rank bounds were `[1,1]`, `[2,2]`, and `[0,1]` for rows 35, 37, 39. Full rank-bound runs for rows 36 and 38 did not finish within the 40-second retry window. Those timeouts are not results. The separate isogeny-descent runs did finish.
- The GP control rank intervals were `[1,1]`, `[1,3]`, `[2,2]`, `[1,1]`, `[1,1]` in that order. GP returned an explicit non-torsion point for row 37 in the default-effort run, and no point list for the other four. The reported positive lower bounds are GP outputs, not independently supplied point certificates for all five. See [control outputs](evidence/pari-control-points.json) and [script](evidence/pari_control_points.py).

The [initial input and UI snapshots](evidence/magma-initial.json), [descent retries](evidence/magma-descent-retries.json), and [rank retries](evidence/magma-rank-retries.json) preserve the submitted input strings and captured output or error text. Ten initial combined runs hit browser wait deadlines. I reran the torsion and isogeny portions separately, then retried the full rank bounds separately. One descent retry, index 4, was transcribed from the visible calculator output. Some snapshots include surrounding UI text and prior commands. The intended input strings and captured UI do not constitute a complete byte-for-byte server log for every initial attempt. Two observed server connection failures also occurred during the initial attempts. No missing output is treated as a mathematical result.

The Magma manual [magma2026, TwoPowerIsogenyDescentRankBound] describes the returned value as an upper bound for rank and identifies the chosen 2-torsion point. Fisher [fisher2015, §1] supplies descent background. Bosma, Cannon and Playoust [bosma1997, §1] describe the system. The manual mirror is version 2.26.5, while the calculator identified itself as V2.30-1. Magma is closed source. Agreement here is a cross-check between two systems, not a proof of Magma's correctness.

## Mathematical check

For a perfect cuboid with two edges in ratio $U:V$, rescale its edges to $U,V,t$ with nonzero rational $t$. The quantities $t^2+U^2,t^2+V^2,t^2+W^2$ are squares. Thus every pair gives a rational point on $z^2=(t^2+A^2)(t^2+B^2)$. The smooth genus-one curve has two points at infinity and two at $t=0$. These are distinct rational points. If the Jacobian has rank zero and torsion order four, the rational point set has exactly four elements. The four displayed points exhaust it, excluding a nonzero finite $t$.

The pair cubic used in the independent script is $y^2=x(x-(A-B)^2)(x-(A+B)^2)$. For example, with $P=AB$ and $S=A^2+B^2$, the generic transformation is $x=S+2P(z+P)/t^2$, $y=2Px/t$. Substitution gives the cubic. The inverse on the corresponding open sets is $t=2Px/y$, $z=(x-S)t^2/(2P)-P$. The listed sample models were checked using rational scaling, not just their $j$-invariants.

For E₂b, put $p=V^2W^2,q=U^2W^2,r=U^2V^2$. The point
$X=(UVW/t)^2$, $Y=U^2V^2W^2 w/t^3$, where $w^2=(t^2+U^2)(t^2+V^2)(t^2+W^2)$, lies on $Y^2=(X+p)(X+q)(X+r)$. Each of $X,X+p,X+q,X+r$ is a square, with $X\ne0$. For a split cubic the standard 2-descent criterion places this point in $2E(\mathbb Q)$.

To check the torsion identities, set $a=VW,b=UW,c=UV$ and $Q=(ab+ac+bc,(a+b)(a+c)(b+c))$. Substitution gives the curve equation. Its tangent slope is $a+b+c$, so $2Q=(0,abc)$. The next doubling has $x(4Q)=-r$ using $W^2=U^2+V^2$, hence $4Q=(-r,0)$ and $Q$ has order eight. The 2-torsion point $(-p,0)$ is different from $4Q$ since $p>r$. These generate a subgroup of order 16. Mazur's theorem [mazur1977, Theorem 8] then gives the full torsion group $\mathbb Z/2 \times \mathbb Z/8$. The doubles of torsion have $x\in\{\infty,0,-r\}$, so none has a nonzero square $x$. If rank is zero, all points are torsion and the cuboid point cannot exist. The [symbolic identity script](evidence/torsion_identity.py) independently reduced the polynomial identities modulo $W^2-U^2-V^2$; [output](evidence/torsion-identity.txt) records the checks. This is an algebraic review, not a Lean formalization.

## Tests and software

PARI/GP 2.19.1 [pari2026, ellrank and elltors] was built and installed locally. Lean 4.37.0 [lean2026, version output] and Lake were installed locally and a [Lean smoke test](evidence/lean-smoke.lean) compiled successfully. The [version record](evidence/tool-versions.txt) includes the exact Lean commit and locally computed download hashes. Lean was used only for the installation smoke test. No Mathlib proof or R-023 formal proof was checked.

Python [python2026, local interpreter] ran the scripts, and SymPy [sympy2026, polynomial reduction] checked the identities. The selected repository tests using pytest [pytest2026, test run] returned [162 passed](evidence/pytest.txt). They used cypari2 2.2.4 [cypari2026, installed distribution] with its bundled PARI 2.17.2. The response was validated with python-jsonschema [jsonschema2026, local validation]. The project pins cypari2 2.2.9, unavailable from the package index used here. All independent census and sample GP computations used the separately installed PARI/GP 2.19.1 executable. The test environment therefore differs from the project's pinned one.

## Prior work and scope

AtmanInfinity [perfectcuboid2026, ledger R-012] already records the 127 E_VW cases as a subset, with exact descent certificates. De Grey, Gibbs and Helm [degrey2024, §§7.1.2–7.1.3] give the related elliptic reductions and face-ratio obstruction. Peschmann [peschmann2026b, abstract] reports torsion-intersection exclusions on 1,072 master-tuple fibers with maximum parameter at most 100. I read the abstract for that scope, not its full proof. I found no independently checked publication in this review containing the exact 151–250 counts. That is not a comprehensive novelty determination.

## Reproduction and references

See [README](README.md) for commands and [references.bib](references.bib) for the single bibliography. All source keys and software versions are listed in [review-response.json](review-response.json). Web pages were read on 2026-12-22. The repository source is the supplied snapshot. The review does not change the repository.
