"""Tests for src/fiber_curves.py.

Three kinds of test (docs/conventions/code.md, "Testing"):
- known-answer tests: library calls checked against the examples printed in their own documentation, before we rely on them;
- regression tests: every bug found becomes a test, so it cannot come back unnoticed;
- property (metamorphic) tests: relations that must hold whatever the exact value is (e.g. h(2P) = 4 h(P)).

Run: PYTHONPATH=src python3 -m pytest tests
"""
import pytest

from fiber_curves import (
    e2_coefficients,
    e2_curve,
    new_pari,
    padic_height,
    padic_log,
    pair_curve,
    sides,
)


@pytest.fixture(scope="module")
def pari():
    return new_pari(10**8, 38)


# --- known-answer tests: examples from PARI's own documentation (PARI/GP 2.19 help texts) ---

def test_pari_doc_ellpadicheight_vector(pari):
    # ?ellpadicheight: E = ellinit([1,-1,1,0,0]); P = [0,0]; ellpadicheight(E,5,3,P)
    E = pari.ellinit([1, -1, 1, 0, 0])
    assert pari.ellpadicheight(E, 5, 3, [0, 0]) == pari("[3*5 + 5^2 + 2*5^3 + O(5^4), 5^2 + 4*5^4 + O(5^5)]")


def test_pari_doc_ellpadicheight_torsion_is_zero(pari):
    # ?ellpadicheight: E = ellinit("11a1"); P = [5,5] (torsion) -> [0, 0]
    E = pari.ellinit([0, -1, 1, -10, -20])
    assert pari.ellpadicheight(E, 19, 6, [5, 5]) == pari("[0, 0]")


def test_pari_doc_ellpadics2(pari):
    # ?ellpadics2: e = ellinit([17,42]); ellpadics2(e,13,4)
    assert pari.ellpadics2(pari.ellinit([17, 42]), 13, 4) == pari("10 + 2*13 + 6*13^3 + O(13^4)")


# --- regression tests: bugs found on 2026-12-17 ---

def test_e2_names_are_checked():
    # Bug: any name other than "e2a" silently gave E_2b.
    with pytest.raises(ValueError):
        e2_coefficients(25, 4, "a")


def test_e2a_and_e2b_are_the_documented_curves():
    U, V, W = sides(25, 4)
    assert e2_coefficients(25, 4, "e2a") == (U * U, V * V, W * W)
    assert e2_coefficients(25, 4, "e2b") == (V * V * W * W, U * U * W * W, U * U * V * V)


def test_e2a_point_uvw_is_on_the_curve(pari):
    # (0, UVW) lies on E_2a (docs/math/face-exclusion.md); a quick guard that the model is the right one.
    U, V, W = sides(25, 4)
    assert pari.ellisoncurve(e2_curve(pari, 25, 4, "e2a"), [0, U * V * W])


# --- property tests ---

@pytest.mark.parametrize("mn", [(25, 4), (100, 49)])
def test_padic_height_is_quadratic(pari, mn):
    E = e2_curve(pari, *mn, "e2a")
    U, V, W = sides(*mn)
    P = [0, U * V * W]
    p = next(int(q) for q in pari.primes([5, 100])
             if int(pari.ellglobalred(E)[0]) % int(q) and int(pari.ellap(E, q)) % int(q))
    h1, h2, h3 = (padic_height(pari, E, p, 10, pari.ellmul(E, P, k)) for k in (1, 2, 3))
    assert h2 == 4 * h1 and h3 == 9 * h1


def test_padic_log_is_linear(pari):
    E = e2_curve(pari, 25, 4, "e2a")
    U, V, W = sides(25, 4)
    P = [0, U * V * W]
    p = 11
    assert padic_log(pari, E, p, 10, pari.ellmul(E, P, 3)) == 3 * padic_log(pari, E, p, 10, P)


def test_pair_curve_rank_is_isogeny_invariant(pari):
    # Rank is the same on isogenous curves: a cross-check on our curve models.
    E = pair_curve(pari, 25, 4, "uw")
    pari.setrand(1)
    r = pari.ellrank(E)
    for F in pari.ellisomat(E, 0, 1)[0][1:]:  # flag 1: the isogenous curves only, as [a4, a6]
        pari.setrand(1)
        s = pari.ellrank(pari.ellinit(F))
        assert int(s[0]) <= int(r[1]) and int(r[0]) <= int(s[1])


def test_padic_height_known_value_37a(pari):
    """Published: Harvey 2008 (arXiv:0708.3404), Sage, 37a, P = (0,0), p = 5: 4*5 + 3*5^2 + 3*5^3 + 4*5^4 + O(5^5).
    Sage's sign is the opposite of ours."""
    E = pari.ellinit([0, 0, 1, -1, 0])
    h = padic_height(pari, E, 5, 8, [0, 0])
    assert pari.valuation(h + pari("4*5 + 3*5^2 + 3*5^3 + 4*5^4 + O(5^5)"), 5) >= 5


@pytest.mark.parametrize("ch", [[1, 3, 0, 0], [1, -7, 1, 2], [2, 1, 0, 0]])
def test_padic_height_is_model_invariant(pari, ch):
    """Regression: f - s2*g from PARI changes under x -> x + r; padic_height must not."""
    E = pari.ellinit([0, 0, 1, -1, 0])
    E2, P2 = pari.ellchangecurve(E, ch), pari.ellchangepoint([0, 0], ch)
    assert pari.valuation(padic_height(pari, E2, 5, 8, P2) - padic_height(pari, E, 5, 8, [0, 0]), 5) >= 8
