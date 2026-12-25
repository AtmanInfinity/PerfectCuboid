"""Golden Library referee, cross-model, planted-mistake, and Lean auditor checks.

Independently cross-checks the five Lean 4 formalizations added in Cycles 22-24:
- Pilot A: lean/PerfectCuboid/MasterTupleReduction.lean
- Pilot B: lean/PerfectCuboid/FaceExclusion.lean
- Pilot C: lean/PerfectCuboid/CurveEquivalences.lean
- Pilot D: lean/PerfectCuboid/CoveringExclusions.lean
- Pilot E: lean/PerfectCuboid/TraceCurve.lean

Covers:
1. Referee verification of Theorem 2.4 (master-tuple reduction) on all 416 primitive Euler
   bricks in data/bricks/euler_bricks_primitive_oddedge_lt_1e6.csv.
2. Exact PARI minimal-model equivalence (including quadratic twists, not merely j-invariants)
   between the Lean Weierstrass models and src/fiber_curves.py / src/covering_census.py.
3. Exact PARI 2-isogeny equivalence between Peschmann's E_uV and E_2b, plus algebraic
   verification of the six finite rational points and negative lift discriminant on E_uV.
4. Exact verification of the Pilot D covering-exclusion map E_pm -> C_pm and visible torsion
   degeneracy across multiple primitive Pythagorean fibers.
5. Seven planted-mistake (mutation) checks proving hypotheses and twists are non-vacuous.
6. Static Lean auditor check confirming zero sorry/admit/axiom/native_decide and complete
   #print axioms coverage across all five Lean modules.
"""

import csv
import math
import re
from fractions import Fraction
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
BRICKS_CSV = ROOT / "data/bricks/euler_bricks_primitive_oddedge_lt_1e6.csv"
LEAN_PILOTS = [
    ROOT / "lean/PerfectCuboid/MasterTupleReduction.lean",
    ROOT / "lean/PerfectCuboid/FaceExclusion.lean",
    ROOT / "lean/PerfectCuboid/CurveEquivalences.lean",
    ROOT / "lean/PerfectCuboid/CoveringExclusions.lean",
    ROOT / "lean/PerfectCuboid/TraceCurve.lean",
]


def _is_admissible_fiber(m: int, n: int) -> bool:
    return 0 < n < m and math.gcd(m, n) == 1 and (m - n) % 2 == 1


def _euclid_params_from_primitive_triple(u: int, v: int, w: int) -> tuple[int, int]:
    """Recover (a, b) with u = a^2 - b^2, v = 2*a*b, w = a^2 + b^2 for odd u."""
    a2 = (w + u) // 2
    b2 = (w - u) // 2
    a = math.isqrt(a2)
    b = math.isqrt(b2)
    assert a * a == a2 and b * b == b2
    return a, b


def _phi(A: Fraction, B: Fraction, t: Fraction, z: Fraction) -> tuple[Fraction, Fraction]:
    x = 2 * t * t + A * A + B * B - 2 * z
    y = -2 * t * x
    return x, y


def _psi(A: Fraction, B: Fraction, x: Fraction, y: Fraction) -> tuple[Fraction, Fraction]:
    t = -y / (2 * x)
    z = t * t + (A * A + B * B - x) / 2
    return t, z


# ---------------------------------------------------------------------------
# Pilot A: MasterTupleReduction referee test on all 416 primitive Euler bricks
# ---------------------------------------------------------------------------


def test_master_tuple_reduction_on_all_416_primitive_euler_bricks():
    rows = list(csv.DictReader(BRICKS_CSV.open(encoding="utf-8")))
    assert len(rows) == 416

    halcke_checked = False
    for row in rows:
        X = int(row["odd_edge"])
        Y = int(row["even_edge_1"])
        Z = int(row["even_edge_2"])
        d = int(row["d_ab"])
        e = int(row["d_ac"])
        f = int(row["d_bc"])

        assert X % 2 == 1 and Y % 2 == 0 and Z % 2 == 0
        assert math.gcd(math.gcd(X, Y), Z) == 1
        assert X * X + Y * Y == d * d
        assert X * X + Z * Z == e * e
        assert Y * Y + Z * Z == f * f

        p = math.gcd(X, Y)
        q = math.gcd(X, Z)
        assert math.gcd(p, q) == 1

        a, b = _euclid_params_from_primitive_triple(X // p, Y // p, d // p)
        m, n = _euclid_params_from_primitive_triple(X // q, Z // q, e // q)
        assert _is_admissible_fiber(a, b)
        assert _is_admissible_fiber(m, n)

        U1, V1 = a * a - b * b, 2 * a * b
        U2, V2 = m * m - n * n, 2 * m * n
        g = math.gcd(U1, U2)

        assert X * g == U1 * U2
        assert Y * g == V1 * U2
        assert Z * g == U1 * V2
        assert X == (U1 * U2) // g
        assert Y == (V1 * U2) // g
        assert Z == (U1 * V2) // g
        assert (V1 * U2) ** 2 + (U1 * V2) ** 2 == (g * f) ** 2

        if (X, Y, Z) == (117, 44, 240):
            assert (a, b, m, n) == (11, 2, 8, 5)
            halcke_checked = True

    assert halcke_checked


# ---------------------------------------------------------------------------
# Pilot B: FaceExclusion exact minimal-model & Halcke witness checks
# ---------------------------------------------------------------------------


def test_face_exclusion_halcke_witness():
    A, B = Fraction(44), Fraction(117)
    t, z = Fraction(240), Fraction(244 * 267)
    assert z * z == (t * t + A * A) * (t * t + B * B)

    x, y = _phi(A, B, t, z)
    assert (x, y) == (Fraction(529), Fraction(-253920))
    assert x != 0 and y != 0
    assert y * y == x * (x - (A + B) ** 2) * (x - (A - B) ** 2)
    assert _psi(A, B, x, y) == (t, z)


def test_face_exclusion_lean_model_matches_fiber_curves_exact_twist():
    pytest.importorskip("cypari2")
    import fiber_curves as fc

    pari = fc.new_pari(stack=64 * 10**6)
    sample_fibers = [(2, 1), (3, 2), (4, 1), (5, 2), (7, 4), (11, 2)]

    for m, n in sample_fibers:
        U, V, W = fc.sides(m, n)
        pair_map = {"uv": (U, V), "uw": (U, W), "vw": (V, W)}
        for pair, (A, B) in pair_map.items():
            # Lean FaceExclusion.OnWeierstrass: y^2 = x(x - (A+B)^2)(x - (A-B)^2)
            s = (A + B) ** 2 + (A - B) ** 2
            p = ((A + B) ** 2) * ((A - B) ** 2)
            E_lean = pari.ellminimalmodel(pari.ellinit([0, -s, 0, p, 0]))
            E_src = fc.pair_curve(pari, m, n, pair)
            assert list(E_lean[:5]) == list(E_src[:5]), (
                f"Minimal model mismatch on ({m},{n}) {pair}: "
                f"{list(E_lean[:5])} != {list(E_src[:5])}"
            )


# ---------------------------------------------------------------------------
# Pilot C: CurveEquivalences exact PARI checks (E_3 == Q_VW, E_uV ~_2 E_2b)
# ---------------------------------------------------------------------------


def test_curve_equivalences_e3_and_euv_isogeny():
    pytest.importorskip("cypari2")
    import fiber_curves as fc

    pari = fc.new_pari(stack=64 * 10**6)
    sample_fibers = [(2, 1), (3, 2), (4, 1), (5, 2), (7, 4), (11, 2)]

    for m, n in sample_fibers:
        U, V, W = fc.sides(m, n)
        assert U * U + V * V == W * W

        # 1. Peschmann's E_3: y^2 = x(x - (m-n)^4)(x - (m+n)^4) == Q_VW minimal model
        r1, r2 = (m - n) ** 4, (m + n) ** 4
        E3_min = pari.ellminimalmodel(pari.ellinit([0, -(r1 + r2), 0, r1 * r2, 0]))
        Evw_min = fc.pair_curve(pari, m, n, "vw")
        assert list(E3_min[:5]) == list(Evw_min[:5])

        # 2. Peschmann's E_uV Weierstrass cubic from CurveEquivalences.euv_to_weierstrass:
        #    y^2 = x(x^2 - 2*b*x + b^2 - 4*a*c) is 2-isogenous over Q to E_2b
        a = V * V * W * W
        b = 4 * (U**4 - 2 * V**4)
        c = -16 * V * V * (U * U - V * V)
        E_uV_min = pari.ellminimalmodel(pari.ellinit([0, -2 * b, 0, b * b - 4 * a * c, 0]))
        E_2b_min = pari.ellminimalmodel(fc.e2_curve(pari, m, n, "e2b"))

        # Check exact 2-isogeny in PARI's ellisomat
        iso = pari.ellisomat(E_uV_min)
        curves = iso[0]
        mat = iso[1]
        target = list(E_2b_min[:5])
        deg2_matches = [
            idx
            for idx in range(len(curves))
            if list(pari.ellminimalmodel(pari.ellinit(curves[idx][0]))[:5]) == target
            and int(mat[0, idx]) == 2
        ]
        assert deg2_matches, f"E_uV not 2-isogenous to E_2b on ({m},{n})"

        # 3. Verify the 6 finite rational points and negative lift discriminant on E_uV
        Uf, Vf, Wf = Fraction(U), Fraction(V), Fraction(W)
        finite_pts = [
            (Fraction(2), 4 * Uf * Uf),
            (Fraction(2), -4 * Uf * Uf),
            (Fraction(-2), 4 * Uf * Uf),
            (Fraction(-2), -4 * Uf * Uf),
            (2 * Vf / Wf, Fraction(0)),
            (-2 * Vf / Wf, Fraction(0)),
        ]
        assert len(set(finite_pts)) == 6
        for u0, Y0 in finite_pts:
            rhs = (Vf * Vf * u0 * u0 + 4 * (Uf * Uf - Vf * Vf)) * (Wf * Wf * u0 * u0 - 4 * Vf * Vf)
            assert Y0 * Y0 == rhs
        for u0 in (2 * Vf / Wf, -2 * Vf / Wf):
            assert u0 * u0 - 4 == -4 * Uf * Uf / (Wf * Wf) < 0


# ---------------------------------------------------------------------------
# Planted-mistake (mutation) checks
# ---------------------------------------------------------------------------


def test_planted_mistake_1_wrong_quadratic_twist_detected():
    """Flipping the sign of (A+-B)^2 gives the (-1)-twist; PARI must distinguish it."""
    pytest.importorskip("cypari2")
    import fiber_curves as fc

    pari = fc.new_pari(stack=64 * 10**6)
    U, _V, W = fc.sides(5, 2)
    A, B = U, W
    s = (A + B) ** 2 + (A - B) ** 2
    p = ((A + B) ** 2) * ((A - B) ** 2)
    E_wrong_twist = pari.ellminimalmodel(pari.ellinit([0, +s, 0, p, 0]))
    E_true = fc.pair_curve(pari, 5, 2, "uw")

    # Same j-invariant over C, but different minimal model over Q!
    assert E_wrong_twist[12] == E_true[12]
    assert list(E_wrong_twist[:5]) != list(E_true[:5])


def test_planted_mistake_2_dropping_A_ne_B_breaks_x_ne_zero():
    """Without A != B, phiX can vanish on Q_{A,A}."""
    A = B = Fraction(3)
    t = Fraction(4)
    z = t * t + A * A  # 25, satisfies z^2 = (t^2 + 9)^2
    assert z * z == (t * t + A * A) * (t * t + B * B)
    x, y = _phi(A, B, t, z)
    assert x == 0 and y == 0


def test_planted_mistake_3_trivial_t_zero_caught_by_y_ne_zero():
    """The trivial t = 0 points on Q_AB map to 2-torsion (y = 0) and are rejected."""
    A, B = Fraction(44), Fraction(117)
    for z in (A * B, -A * B):
        assert z * z == (A * A) * (B * B)
        x, y = _phi(A, B, Fraction(0), z)
        assert y == 0
        assert x in ((A - B) ** 2, (A + B) ** 2)


def test_planted_mistake_4_swapped_pair_changes_rank_verdict():
    """On (5, 2), E_uw has rank 0 while E_uv and E_vw have rank 1; mis-indexing fails."""
    pytest.importorskip("cypari2")
    import fiber_curves as fc

    pari = fc.new_pari(stack=64 * 10**6)
    lb_uw, ub_uw = fc.rank_bounds(pari, fc.pair_curve(pari, 5, 2, "uw"), seconds=15)
    lb_uv, _ub_uv = fc.rank_bounds(pari, fc.pair_curve(pari, 5, 2, "uv"), seconds=15)
    lb_vw, _ub_vw = fc.rank_bounds(pari, fc.pair_curve(pari, 5, 2, "vw"), seconds=15)
    assert (lb_uw, ub_uw) == (0, 0)
    assert lb_uv >= 1 and lb_vw >= 1


def test_planted_mistake_5_non_primitive_brick_violates_unique_odd():
    """Doubling Halcke's brick gives an Euler brick with zero odd edges (gcd = 2 != 1)."""
    X, Y, Z = 2 * 117, 2 * 44, 2 * 240
    d, e, f = 2 * 125, 2 * 267, 2 * 244
    assert X * X + Y * Y == d * d
    assert X * X + Z * Z == e * e
    assert Y * Y + Z * Z == f * f
    assert math.gcd(math.gcd(X, Y), Z) == 2
    assert X % 2 == 0 and Y % 2 == 0 and Z % 2 == 0


def test_covering_exclusions_epm_map_and_torsion():
    """Verify Pilot D E_pm -> C_pm map and visible torsion degeneracy across fibers."""
    for m, n in [(2, 1), (3, 2), (4, 1), (5, 2)]:
        U, V, W = Fraction(m * m - n * n), Fraction(2 * m * n), Fraction(m * m + n * n)
        for Rpm in (U + V, U - V):
            pts = [
                (W * W + Rpm * Rpm, Fraction(0), Fraction(0)),
                (2 * W * W, 2 * W * (W * W - Rpm * Rpm), Rpm / W),
                (2 * W * W, -2 * W * (W * W - Rpm * Rpm), -Rpm / W),
                (2 * Rpm * Rpm, 2 * Rpm * (Rpm * Rpm - W * W), Fraction(1)),
                (2 * Rpm * Rpm, -2 * Rpm * (Rpm * Rpm - W * W), Fraction(-1)),
            ]
            for X, Y, expected_s in pts:
                assert Y * Y == (X - 2 * W * Rpm) * (X + 2 * W * Rpm) * (X - (W * W + Rpm * Rpm))
                den = X * X - (2 * W * Rpm) ** 2
                assert den != 0
                s = 2 * Rpm * Y / den
                q = Rpm * (X - 2 * W * W) * (X - 2 * Rpm * Rpm) / (W * den)
                assert s == expected_s
                assert q * q == (s * s - 1) * (s * s - (Rpm / W) ** 2)


def test_planted_mistake_6_degenerate_gaussian_ratio():
    """Dropping V > 0 allows mu = (yW + T)/(U + iV) to equal 1 (degenerate E_0 point)."""
    U, V = Fraction(3), Fraction(0)
    yW_plus_T = Fraction(3)
    den = U * U + V * V
    mu_re = yW_plus_T * U / den
    mu_im = -yW_plus_T * V / den
    assert (mu_re, mu_im) == (Fraction(1), Fraction(0))


def test_trace_curve_lean_model_matches_covering_census_exact_twist():
    """Verify Pilot E Lean models E_tr and E_tr^{(-1)} match covering_census.py exact twists."""
    pytest.importorskip("cypari2")
    import covering_census as cc
    import fiber_curves as fc

    def sqfree_part(x: int) -> int:
        res = 1
        p = 2
        while p * p <= x:
            odd = 0
            while x % p == 0:
                x //= p
                odd ^= 1
            if odd:
                res *= p
            p += 1 if p == 2 else 2
        return res * x

    pari = fc.new_pari(stack=64 * 10**6)
    for m, n in [(2, 1), (3, 2), (4, 1), (5, 2), (7, 4), (11, 2)]:
        U, V, _W = fc.sides(m, n)
        d = sqfree_part(2 * U * V)
        r1 = -d * (U - V) ** 2
        r2 = d * (U + V) ** 2
        # Lean TraceCurve.OnEtrInt: Y^2 = X*(X + d*(U-V)^2)*(X - d*(U+V)^2)
        E_tr_lean = pari.ellminimalmodel(pari.ellinit([0, -(r1 + r2), 0, r1 * r2, 0]))
        E_tr_src = pari.ellminimalmodel(cc.covering_ell_curve(pari, m, n, "e_tr"))
        assert list(E_tr_lean[:5]) == list(E_tr_src[:5])

        # Lean TraceCurve.OnEtrM1Qi: Y^2 = X*(X - d*(U-V)^2)*(X + d*(U+V)^2)
        E_m1_lean = pari.ellminimalmodel(pari.ellinit([0, (r1 + r2), 0, r1 * r2, 0]))
        E_m1_src = pari.ellminimalmodel(cc.covering_ell_curve(pari, m, n, "e_tr_m1"))
        assert list(E_m1_lean[:5]) == list(E_m1_src[:5])


def test_planted_mistake_7_etr_untwisted_model_fails():
    """Dropping d = sqfree(2UV) (the withdrawn R-017..R-019 bug) keeps j but changes the Q-model."""
    pytest.importorskip("cypari2")
    import covering_census as cc
    import fiber_curves as fc

    pari = fc.new_pari(stack=64 * 10**6)
    U, V, _W = fc.sides(2, 1)  # (3, 4, 5), d = 6 != 1
    r1, r2 = -(U - V) ** 2, (U + V) ** 2
    E_untwisted = pari.ellminimalmodel(pari.ellinit([0, -(r1 + r2), 0, r1 * r2, 0]))
    E_true = pari.ellminimalmodel(cc.covering_ell_curve(pari, 2, 1, "e_tr"))
    assert E_untwisted[12] == E_true[12]
    assert list(E_untwisted[:5]) != list(E_true[:5])


# ---------------------------------------------------------------------------
# Static Lean Auditor check: zero sorry/admit/axiom/native_decide + #print axioms
# ---------------------------------------------------------------------------


def test_lean_pilots_auditor_hygiene():
    forbidden = [
        (re.compile(r"\bsorry\b"), "sorry"),
        (re.compile(r"\badmit\b"), "admit"),
        (re.compile(r"^\s*axiom\b", re.MULTILINE), "axiom"),
        (re.compile(r"\bnative_decide\b"), "native_decide"),
    ]
    thm_re = re.compile(r"^theorem\s+([A-Za-z0-9_']+)", re.MULTILINE)
    print_re = re.compile(r"^#print\s+axioms\s+([A-Za-z0-9_.']+)", re.MULTILINE)

    for path in LEAN_PILOTS:
        text = path.read_text(encoding="utf-8")
        # Strip block comments /- ... -/ and line comments -- ... before scanning code
        no_block = re.sub(r"/-.*?-/", "", text, flags=re.DOTALL)
        code = re.sub(r"--[^\n]*", "", no_block)

        for pat, label in forbidden:
            assert not pat.search(code), f"Forbidden token {label!r} found in {path.name}"

        theorems = thm_re.findall(code)
        printed = {name.split(".")[-1] for name in print_re.findall(code)}
        assert theorems, f"No theorems found in {path.name}"
        missing = [t for t in theorems if t not in printed]
        assert not missing, f"{path.name}: theorems missing #print axioms: {missing}"
