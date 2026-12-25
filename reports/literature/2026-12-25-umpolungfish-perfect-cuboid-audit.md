---
kind: external-audit
title: Independent mathematical and Lean 4 audit of umpolungfish/perfect_cuboid
date: 2026-12-25
baseline_commit: "1e0cfc1"
agents:
  - Google Antigravity, model Orchestrator Gemini Neon, reasoning High (primary audit, Lean 4.37.0 axiom inspection, comparison with PerfectCuboid formalizations)
status: GAP-FOUND
ledger_ids: []
search_log_updated: true
third_party_license_check: unlicensed-cite-only-no-import
---

# Audit of `umpolungfish/perfect_cuboid` (`d7394ab902df`)

- **Date:** 2026-12-25
- **Baseline commit:** `1e0cfc1`
- **Audited repository:** `https://github.com/umpolungfish/perfect_cuboid` at pinned commit `d7394ab902dfa3ab9479b2cd9f6795991f91330e` [umpolungfish2026].
- **Freshness check (GitHub API, 2026-12-25):** **Unchanged** since the 2026-12-18 census (`pushed_at: 2026-10-25T17:11:21Z`, HEAD still `d7394ab902dfa3ab9479b2cd9f6795991f91330e`).
- **License check:** `license: null` (no license declared on GitHub as of 2026-12-25). Per repository conventions, this source is **unlicensed-cite-only-no-import**: zero code, Lean definitions, or text excerpts are imported into this repository.
- **Files audited (SHA-256 of pinned clone):**
  - `PerfectCuboid.lean`: `4648e3d35c525214bbf058467469da0fc8c419e5a9ec7578b3a3c0b348a1fd01` (580 lines, Lean toolchain `leanprover/lean4:v4.28.0`)
  - `perfect_cuboid_phi_c.lean`: `b3846d335f9c295d1cb92871240ad45f944165aa6e2bc56fa30a19361480778f` (earlier/parallel copy without namespace `Millennium.PerfectCuboid` and without Part IX)
  - `cuboid_lift.lean`: `3a6223068b70d60be56aeefeaab1e826be6c0bb43fafc65815ede763dc4ca33a` (40 lines)
  - `README.md`: `b78d7d13188cfe16ecb94641fe94a9b7a46dc3ac72d7f6dda9e41536522ba982` (82 lines)
  - `descent_ctx.md` (32 lines), `perfect_cuboid_proof.md` (509 lines, HTML-in-Markdown), `tex/perfect_cuboid_proof_lifted_body.tex` (510 lines).

## 1. Headline verdict

**No proof of nonexistence; close lead as unproductive.** The main file `PerfectCuboid.lean` is candid in its source comments about leaving the infinite-descent step unproved: it explicitly declares three custom axioms (`descent`, `descent_smaller`, `descent_operator_exists`) that encode the open problem directly. All nonexistence theorems depend on those axioms. The accompanying `README.md` claim that "proving any one of the three descent axioms in ZFC would resolve the problem" is **false** for the first two axioms individually. The repository contains no new arithmetic lemma, no new obstruction for any remaining fiber, and no route that improves on the project's existing Lean 4 library or fiber-exclusion pipeline.

## 2. Claim-by-claim verdicts

| Claim | Source location | Verdict | Reason |
| --- | --- | --- | --- |
| Nonexistence of a perfect cuboid (`perfect_cuboid_nonexistent`, `perfect_cuboid_conjecture_false`, `no_perfect_cuboid`) | `PerfectCuboid.lean` lines 342–358, 456–478 | **Disputed** (conditional only) | All three theorems depend on custom axioms (`descent` or `descent_operator_exists`, confirmed via `#print axioms`). Removing the axioms leaves the open problem untouched. |
| "Proving any one of the three descent axioms in ZFC would resolve the problem" | `README.md` line 9 | **Disputed** | False for Axiom 1 (`descent : Cuboid → Cuboid`), which is trivially inhabited by `def descent_id (p : Cuboid) : Cuboid := p` (typechecked in Lean 4.37.0). Axiom 2 (`descent_smaller`) only constrains the unconstructed constant `descent`. Only Axiom 3 (`descent_operator_exists`) suffices alone (`descent_sufficiency`, lines 511–524). |
| Elementary algebraic and parity chain (`g_sq_decomp` … `factor_gcd_two_coprime`, `sq_mod_four` … `at_least_two_even`) | `PerfectCuboid.lean` lines 102–315 | **Confirmed** (standard/known) | Compile without custom axioms or `sorry` in Lean 4.37.0 (`[propext, Classical.choice, Quot.sound]`). However, every lemma is elementary and already subsumed by the project's stronger Lean 4 modules and classical literature [vanluijk2000], [roberts2010]. |
| "Frobenius closure" (`frobenius_closure`) | `PerfectCuboid.lean` lines 400–401 | **Confirmed** (definitional triviality) | Literally `(mu_update state (delta_query state)).fact = state.fact := rfl`; unfolds struct projection. Zero number-theoretic content. |
| Winding-number conservation (`winding_increment_iff_all_zero`, `winding_monotonic`) | `PerfectCuboid.lean` lines 411–428 | **Confirmed** (definitional wrapper) | Restates the `if r1 = 0 ∧ r2 = 0 ∧ r3 = 0 ∧ r4 = 0 then w + 1 else w` branch in `windingStep` (lines 375–378). Zero topological or arithmetic content. |
| `ouroboric_convergence` in `cuboid_lift.lean` | `cuboid_lift.lean` lines 35–38 | **Confirmed** (vacuous) | Statement is `∀ (s : PerfectCuboidGeometric), PerfectCuboidPhiCLifted s → True`, proved by `intro s h; trivial`. |
| Case A (`g` even halving) and Case B (pairwise coprime edges mod 4) | `descent_ctx.md` lines 11–14 | **Confirmed** (classical, not in `PerfectCuboid.lean`) | Both facts are classical; `halve_g_smaller` and `case_all_gcd_one_impossible` are referenced by name in `descent_ctx.md` but are not present as declarations in `PerfectCuboid.lean`, `perfect_cuboid_phi_c.lean`, or `cuboid_lift.lean`. |
| Case C descent sketch via `c² = (v² - u²)² - (2pq)²` | `descent_ctx.md` lines 15–28; `perfect_cuboid_proof.md` lines 219–240 | **Confirmed as failed** | The author's own notes explicitly acknowledge that the subcases `d = 1`, `d = p`, `d = pq` do not close and that inverting algebraic identities yields no strictly smaller cuboid. |
| Theorem count consistency (`22` vs `24` proved) | `README.md` line 77 vs `PerfectCuboid.lean` line 24, 537 | **Disputed** (minor doc drift) | `README.md` and `tex/perfect_cuboid_proof_lifted_body.tex` (line 24) state 22 proved results; `PerfectCuboid.lean` header and Part X list 24 (after adding `descent_axioms_consolidate` and `descent_sufficiency` in Part IX). |

## 3. Independent Lean 4 verification and axiom trace

The external repo pins `leanprover/lean4:v4.28.0`. Google Antigravity checked copied scratch versions of `PerfectCuboid.lean` and `cuboid_lift.lean` under the project's installed Lean 4.37.0 [lean4] / Mathlib [mathlib2020] (`lake env lean` in `lean/`, outside the repo in `/tmp/ext_audit/lean_checks/`). Both files exited `0` (with deprecation warnings only for `push_neg`, `if_neg`, `if_pos` in `PerfectCuboid.lean`).

| Declaration | `#print axioms` output (Lean 4.37.0) | Classification |
| --- | --- | --- |
| `Millennium.PerfectCuboid.g_sq_decomp` | `[propext, Classical.choice, Quot.sound]` | Standard algebra (`g² = d² + f² - b²`) |
| `Millennium.PerfectCuboid.factor_gcd_two_coprime` | `[propext, Classical.choice, Quot.sound]` | Standard parity/gcd lemma |
| `Millennium.PerfectCuboid.at_least_two_even` | `[propext, Classical.choice, Quot.sound]` | Standard mod-4 parity lemma |
| `Millennium.PerfectCuboid.frobenius_closure` | no axioms | Definitional (`rfl`) |
| `Millennium.PerfectCuboid.winding_increment_iff_all_zero` | `[propext, Classical.choice, Quot.sound]` | `if`-branch unpacking |
| `Millennium.PerfectCuboid.winding_monotonic` | `[propext, Classical.choice, Quot.sound]` | `if`-branch inequality |
| `Millennium.PerfectCuboid.no_perfect_cuboid` | `[propext, Classical.choice, Quot.sound, Millennium.PerfectCuboid.descent]` | **Custom axiom `descent`** |
| `Millennium.PerfectCuboid.perfect_cuboid_nonexistent` | `[propext, Classical.choice, Quot.sound, Millennium.PerfectCuboid.descent_operator_exists]` | **Custom axiom `descent_operator_exists`** |
| `Millennium.PerfectCuboid.perfect_cuboid_conjecture_false` | `[propext, Classical.choice, Quot.sound, Millennium.PerfectCuboid.descent_operator_exists]` | **Custom axiom `descent_operator_exists`** |
| `Millennium.PerfectCuboid.descent_axioms_consolidate` | `[Millennium.PerfectCuboid.descent]` | **Custom axiom `descent`** |
| `Millennium.PerfectCuboid.descent_sufficiency` | `[propext, Classical.choice, Quot.sound]` | Well-foundedness of `ℕ` (conditional on hypothesis `h`) |
| `ouroboric_convergence` (`cuboid_lift.lean`) | no axioms | Vacuous (`→ True := trivial`) |

Additionally, appending `def descent_id (p : Millennium.PerfectCuboid.Cuboid) : Millennium.PerfectCuboid.Cuboid := p` typechecked without error, giving a trivial model of Axiom 1 alone that carries no contradiction.

Note on scope: `PerfectCuboid.lean` line 25–26 imports all of `Mathlib`, and its three axioms are declared directly (`axiom descent` line 335, `axiom descent_smaller` line 338, `axiom descent_operator_exists` line 451). There are zero `sorry` occurrences in `PerfectCuboid.lean`, which is irrelevant to validity because custom axioms bypass proof obligations in the exact same way for logical completeness.

## 4. Comparison with PerfectCuboid repository and prior work

- **Parity and factorization lemmas:** `at_least_two_even` and `sq_mod_four` / `sq_mod_eight` are already superseded by `lean/PerfectCuboid/EulerBrickCore.lean` (mod 3, 5, 11, 9), `lean/PerfectCuboid/Sixteen.lean` (16 divides an edge of every primitive Euler brick), `lean/PerfectCuboid/Div3.lean`–`Div37.lean`, `lean/PerfectCuboid/Korec.lean`, and `lean/PerfectCuboid/MasterTupleReduction.lean` (Euclid parametrization and coprimality of master tuples, formalized against [peschmann2026b] Theorem 2.4).
- **Descent gap:** This project already does not rely on elementary infinite descent for Case C, which is precisely the open core of the perfect cuboid problem. The fiber exclusions operate on the explicit rational-point arithmetic of the elliptic and genus-2/5 covering curves (`E_3`, `E_2b`, `E_+`, `E_-`, `E_tr`) [peschmann2026b], [cipollini2026].
- **Missing or inaccessible materials:** `PERFECT_CUBOID.pdf` was present in the clone (83,016 bytes) as a rendered PDF of the narrative; Google Antigravity audited the authoritative source files (`PerfectCuboid.lean`, `perfect_cuboid_phi_c.lean`, `cuboid_lift.lean`, `descent_ctx.md`, `perfect_cuboid_proof.md`, and `tex/perfect_cuboid_proof_lifted_body.tex`) directly. Lean `v4.28.0` itself was not run because Lean 4.37.0 compiled all three Lean files directly without any missing API.

## 5. Recommendation

**Close this lead as unproductive.** Do not adopt any code, Lean definitions, or lemmas (both because no intermediate lemma is new and because the repository has no license). Preserve all current fiber statuses. No repository governance update is required: the existing `external-audit` and `unlicensed-cite-only-no-import` rules handle this case cleanly.
