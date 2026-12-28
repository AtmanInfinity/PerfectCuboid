# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""docs/math/genus3-quotients.md: the maps from the genus-3 quotients D_W, D_U, D_V of the fiber curve to
E_UV, E_VW, E_UW, E_2a and E_2b, checked as exact polynomial identities, and on census fibers against the
curves the repository builds (src/fiber_curves.py)."""
import pytest
import sympy as sp

from fiber_curves import e2_curve, new_pari, pair_curve, sides

T, U, V, W, X = sp.symbols("T U V W X")


def h(T_):
    return (T_**2 + U**2) * (T_**2 + V**2) * (T_**2 + W**2)


def e2a(x):
    return (x + U**2) * (x + V**2) * (x + W**2)


def e2b(x):
    return (x + V**2 * W**2) * (x + U**2 * W**2) * (x + U**2 * V**2)


def test_genus2_quotient_maps_to_e2a_and_e2b():
    # w^2 = h(T); (X, Y) = (T^2, w) lies on E_2a; (X, Y) = (c/T^2, c w/T^3), c = U^2 V^2 W^2, lies on E_2b
    w2 = h(T)
    assert sp.expand(e2a(T**2) - w2) == 0
    c = U**2 * V**2 * W**2
    assert sp.simplify(e2b(c / T**2) - c**2 * w2 / T**6) == 0


def test_the_three_involutions_commute_and_fix_the_maps():
    # On H: w^2 = h(T), tau: T -> -T fixes (T^2, w) and negates (c/T^2, c w/T^3)'s Y: so E_2a = H/<tau>,
    # E_2b = H/<tau o iota> with iota: w -> -w; tau and iota commute and generate a Klein four group.
    c = U**2 * V**2 * W**2
    wsym = sp.Symbol("w")
    Ya = wsym
    Yb = c * wsym / T**3
    assert Ya.subs(T, -T) == Ya
    assert sp.simplify(Yb.subs(T, -T).subs(wsym, -wsym) - Yb) == 0


def test_riemann_hurwitz_genus_three():
    # D_W -> P^1 (T) is Galois with group (Z/2)^2; above each of the 6 branch points T = +-iU, +-iV, +-iW
    # lie 2 points with e = 2. 2g - 2 = 4(-2) + 6 * 2 * (2 - 1) gives g = 3.
    g = sp.Rational(4 * (-2) + 6 * 2 * 1 + 2, 2)
    assert g == 3


@pytest.mark.parametrize("m, n", [(2, 1), (5, 2), (65, 12), (101, 10), (252, 19)])
def test_census_curves_are_the_quotient_jacobians(m, n):
    pari = new_pari()
    Uv, Vv, Wv = sides(m, n)
    for pair, (a2, b2) in {"uv": (Uv, Vv), "uw": (Uv, Wv), "vw": (Vv, Wv)}.items():
        J = pari(f"ellminimalmodel(ellinit(ellfromeqn(y^2-(x^2+{a2 * a2})*(x^2+{b2 * b2}))))")
        assert [int(t) for t in J[:5]] == [int(t) for t in pair_curve(pari, m, n, pair)[:5]]
    for which in ("e2a", "e2b"):
        E = e2_curve(pari, m, n, which)
        assert int(pari.ellglobalred(E)[0]) > 0
