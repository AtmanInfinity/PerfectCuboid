"""Reproducible algebraic and PARI/GP checks for the Lorentz / block-universe review.

Verifies the claims in reports/literature/2026-12-26-block-universe-and-lorentz-geometry.md:
1. Control rational boost (3, 4, 0, 5) -> (12, 16, 15, 25) and bounded search 0 < p < q <= 50.
2. Invariance of the Minkowski null cone vs breaking of the diagonal cuboid ideal.
3. Degree-2 map and Q-isogeny from the boost quartics to pair curves E_UW and E_VW.
4. Q-isomorphism E_e <-> E_f, torsion 8, and isogeny links on the R_3 (c^2 + d^2 = g^2) fibration.
5. Type III split rank-4 fibration identities (III-A, III-B), Euler brick (44, 117, 240) control,
   and infinite-order rational sections showing generic Mordell-Weil rank >= 1.

Run: PYTHONPATH=src python3 -m pytest tests/test_lorentz_cuboid_analysis.py
"""

from __future__ import annotations

import math

import pytest
import sympy as sp

from fiber_curves import new_pari, pair_curve, sides


@pytest.fixture(scope="module")
def pari():
    return new_pari(128 * 10**6, 38)


def _is_square(n: int) -> bool:
    if n < 0:
        return False
    r = math.isqrt(n)
    return r * r == n


def _quartic_min_model(pari, a_coeff: int, b_coeff: int):
    eq = pari(f"y^2 - ({a_coeff**2}*x^4 + ({b_coeff})*x^2 + {a_coeff**2})")
    return pari.ellminimalmodel(pari.ellinit(pari.ellfromeqn(eq)))


def test_control_boost_and_bounded_search():
    a0, b0, c0, g0 = 3, 4, 0, 5
    r = sp.Rational(1, 3)
    gamma = (1 + r**2) / (1 - r**2)
    eta = 2 * r / (1 - r**2)
    assert (gamma, eta) == (sp.Rational(5, 4), sp.Rational(3, 4))

    g1 = gamma * g0 + eta * c0
    c1 = eta * g0 + gamma * c0
    ap, bp, cp, gp = int(4 * a0), int(4 * b0), int(4 * c1), int(4 * g1)
    assert (ap, bp, cp, gp) == (12, 16, 15, 25)
    assert ap**2 + bp**2 == 20**2
    assert ap**2 + bp**2 + cp**2 == gp**2
    assert ap**2 + cp**2 == 369 and not _is_square(369)
    assert bp**2 + cp**2 == 481 and not _is_square(481)

    hits_e = 0
    hits_f = 0
    hits_both = 0
    for q in range(2, 51):
        for p in range(1, q):
            if math.gcd(p, q) != 1:
                continue
            a_val = 3 * (q * q - p * p)
            b_val = 4 * (q * q - p * p)
            c_val = 10 * p * q
            se = _is_square(a_val * a_val + c_val * c_val)
            sf = _is_square(b_val * b_val + c_val * c_val)
            hits_e += int(se)
            hits_f += int(sf)
            hits_both += int(se and sf)
    assert (hits_e, hits_f, hits_both) == (0, 0, 0)


def test_lorentz_boost_breaks_cuboid_ideal():
    a, b, c, g, r = sp.symbols("a b c g r")
    gamma = (1 + r**2) / (1 - r**2)
    eta = 2 * r / (1 - r**2)
    cp = eta * g + gamma * c
    gp = gamma * g + eta * c

    assert sp.simplify((a**2 + b**2 + cp**2 - gp**2) - (a**2 + b**2 + c**2 - g**2)) == 0

    face_ac = sp.expand((1 - r**2) ** 2 * (a**2 + cp**2))
    coeff_cg = sp.factor(sp.Poly(face_ac, a, b, c, g).coeff_monomial(c * g))
    assert coeff_cg == 4 * r * (r**2 + 1)
    assert sp.solve(coeff_cg, r) == [0, -sp.I, sp.I]


def test_boost_quartics_two_isogenous_to_pair_curves(pari):
    # Algebraic degree-2 map from E^2 = U^2*(1-r^2)^2 + 4*W^2*r^2 to z^2 = (t^2+U^2)*(t^2+W^2)
    u, w, r = sp.symbols("u w r")
    t = 2 * w * r / (1 - r**2)
    e_sq = u**2 * (1 - r**2) ** 2 + 4 * w**2 * r**2
    z_sq = (w * (1 + r**2) / (1 - r**2) ** 2) ** 2 * e_sq
    assert sp.simplify(z_sq - (t**2 + u**2) * (t**2 + w**2)) == 0

    for m, n in [(2, 1), (3, 2), (4, 1), (11, 2), (28, 27), (84, 47), (101, 42)]:
        u_val, v_val, w_val = sides(m, n)
        em_b1 = _quartic_min_model(pari, u_val, 4 * w_val**2 - 2 * u_val**2)
        em_b2 = _quartic_min_model(pari, v_val, 4 * w_val**2 - 2 * v_val**2)
        b1_a = list(em_b1[:5])
        b2_a = list(em_b2[:5])

        e_uw = pari.ellminimalmodel(pair_curve(pari, m, n, "uw"))
        iso_uw = pari.ellisomat(e_uw, 0, 1)
        uw_models = [list(pari.ellminimalmodel(pari.ellinit(c))[:5]) for c in iso_uw[0]]
        assert b1_a in uw_models
        if (m, n) == (2, 1):
            idx = uw_models.index(b1_a)
            assert int(iso_uw[1][0, idx]) == 2

        e_vw = pari.ellminimalmodel(pair_curve(pari, m, n, "vw"))
        iso_vw = pari.ellisomat(e_vw, 0, 1)
        vw_models = [list(pari.ellminimalmodel(pari.ellinit(c))[:5]) for c in iso_vw[0]]
        assert b2_a in vw_models


def test_r3_space_diagonal_fibration(pari):
    s, c, d, g = sp.symbols("s c d g")
    e_num = sp.expand(c**2 * (1 + s**2) ** 2 + d**2 * (1 - s**2) ** 2)
    f_num = sp.expand(c**2 * (1 + s**2) ** 2 + 4 * d**2 * s**2)
    assert sp.simplify(e_num - (g**2 * s**4 + 2 * (c**2 - d**2) * s**2 + g**2).subs(g**2, c**2 + d**2)) == 0
    assert sp.simplify(f_num.subs(s, (1 - s) / (1 + s)) * (1 + s) ** 4 / 4 - e_num) == 0

    for m, n in [(2, 1), (3, 2)]:
        u_val, v_val, w_val = sides(m, n)
        for cv, dv, expected_pair, expect_twist in [
            (u_val, v_val, "uw", False),
            (v_val, u_val, "vw", False),
            (v_val, u_val, "uw", True),
        ]:
            ee = pari.ellminimalmodel(
                pari.ellinit(pari.ellfromeqn(pari(f"y^2 - ({w_val**2}*x^4 + {2*(cv**2-dv**2)}*x^2 + {w_val**2})")))
            )
            ef = pari.ellminimalmodel(
                pari.ellinit(pari.ellfromeqn(pari(f"y^2 - ({cv**2}*x^4 + {2*(cv**2+2*dv**2)}*x^2 + {cv**2})")))
            )
            assert list(ee[:5]) == list(ef[:5])
            assert int(pari.elltors(ee)[0]) == 8

            ep0 = pair_curve(pari, m, n, expected_pair)
            if expect_twist:
                a_invs = [int(x) for x in ep0[:5]]
                assert a_invs[0] == 0 and a_invs[2] == 0
                ep = pari.ellminimalmodel(pari.ellinit([0, -a_invs[1], 0, a_invs[3], -a_invs[4]]))
            else:
                ep = pari.ellminimalmodel(ep0)
            iso = pari.ellisomat(ep, 0, 1)
            iso_models = [list(pari.ellminimalmodel(pari.ellinit(curve))[:5]) for curve in iso[0]]
            assert list(ee[:5]) in iso_models


def test_type_iii_split_rank4_generic_rank_positive(pari):
    # III-A: a^2 - b^2 + f^2 - e^2 = 0, t = (a+b)/(e+f)
    t, u1, u2 = sp.symbols("t u1 u2")
    a = (t * u1 + u2) / 2
    b = (t * u1 - u2) / 2
    e = (u1 + t * u2) / 2
    f = (u1 - t * u2) / 2
    assert sp.simplify(a**2 - b**2 - (e**2 - f**2)) == 0
    assert sp.simplify(4 * (a**2 + b**2) - 2 * (t**2 * u1**2 + u2**2)) == 0
    assert sp.simplify(4 * (e**2 - a**2) - (1 - t**2) * (u1**2 - u2**2)) == 0
    assert sp.simplify(4 * (e**2 + b**2) - (1 + t**2) * (u1**2 + u2**2)) == 0

    # Euler brick (44, 117, 240), face diagonals (125, 244, 267)
    ae, be, ce, de, ee, fe = 44, 117, 240, 125, 244, 267
    t_eb = sp.Rational(ae + be, ee + fe)
    u2_eb = ae - be
    x_eb = sp.Rational(ee + fe, u2_eb)
    assert t_eb == sp.Rational(23, 73)
    assert x_eb == -7
    assert 2 * (t_eb**2 * x_eb**2 + 1) == sp.Rational(2 * de, u2_eb) ** 2
    assert (1 - t_eb**2) * (x_eb**2 - 1) == sp.Rational(2 * ce, u2_eb) ** 2
    assert ae**2 + be**2 + ce**2 == 73225 and not _is_square(73225)

    for p, q in [(1, 2), (1, 3), (2, 3), (1, 4)]:
        d_val = q**4 - p**4
        u_val = sp.Rational(q + p, q - p)

        e_cg = pari.ellinit([0, 0, 0, 4 * d_val**2, 0])
        y_cg = sp.sqrt(2 * d_val * u_val * (u_val**2 + 1))
        assert y_cg.is_rational
        p_cg = pari(f"[{2 * d_val * u_val}, {2 * d_val * y_cg}]")
        assert int(pari.ellisoncurve(e_cg, p_cg)) == 1
        assert int(pari.ellorder(e_cg, p_cg)) == 0

        k1 = 2 * (q**2 - p**2) * (p**2 + q**2)
        e_cd = pari.ellinit([0, 4 * (q**2 - p**2) * (p**2 - q**2), 0, 4 * (q**2 - p**2) ** 2 * (p**2 + q**2) ** 2, 0])
        y_cd = sp.sqrt(2 * (q**2 - p**2) * u_val * ((p**2 + q**2) * u_val**2 + 2 * (p**2 - q**2) * u_val + (p**2 + q**2)))
        assert y_cd.is_rational
        p_cd = pari(f"[{k1 * u_val}, {k1 * y_cd}]")
        assert int(pari.ellisoncurve(e_cd, p_cd)) == 1
        assert int(pari.ellorder(e_cd, p_cd)) == 0

    # III-B: g^2 + c^2 = e^2 + f^2, u = (g+e)/(f+c)
    u, v1, v2 = sp.symbols("u v1 v2")
    g_b = (u * v1 + v2) / 2
    e_b = (u * v1 - v2) / 2
    f_b = (v1 + u * v2) / 2
    c_b = (v1 - u * v2) / 2
    assert sp.simplify(4 * (e_b**2 - c_b**2) - (u**2 - 1) * (v1**2 - v2**2)) == 0
    assert sp.simplify(4 * (f_b**2 - c_b**2) - 4 * u * v1 * v2) == 0
    assert sp.simplify(4 * (g_b**2 - c_b**2) - ((u**2 - 1) * v1**2 + 4 * u * v1 * v2 + (1 - u**2) * v2**2)) == 0

    for p, q in [(2, 1), (3, 1), (3, 2), (4, 1)]:
        d_b = p * q * (p**2 - q**2)
        e_ab = pari.ellinit([0, 0, 0, -d_b**2, 0])
        p_ab = pari(f"[{d_b * sp.Rational(p, q)}, {d_b * sp.Rational(p * (p**2 - q**2), q)}]")
        assert int(pari.ellisoncurve(e_ab, p_ab)) == 1
        assert int(pari.ellorder(e_ab, p_ab)) == 0

        e_bd = pari.ellinit([0, 4 * (p * q) ** 2, 0, -(p * q) ** 2 * (p**2 - q**2) ** 2, 0])
        p_bd = pari(f"[{d_b * sp.Rational(p, q)}, {d_b * sp.Rational(p * (p**2 + q**2), q)}]")
        assert int(pari.ellisoncurve(e_bd, p_bd)) == 1
        assert int(pari.ellorder(e_bd, p_bd)) == 0
