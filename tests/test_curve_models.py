"""Code = math gate: every curve the code builds is the curve the written argument uses, up to
isomorphism over Q (not only up to twist or isogeny).

Two elliptic curves over Q are isomorphic exactly when their reduced minimal models
(PARI ellminimalmodel) have the same a-invariants, so each check compares those. The models on
the right are typed from the documents (docs/math/face-exclusion.md, docs/math/covering-exclusions.md)
and from Cipollini's trace curve [cipollini2026], independently of the code on the left. This is
the check that would have caught the wrong twist of E_tr in the withdrawn R-017 to R-019.
"""
import random

import pytest

from covering_census import covering_ell_curve
from fiber_curves import e2_curve, new_pari, pair_curve, sides


def _fibers(count=40, seed=2026):
    rng = random.Random(seed)
    out = {(2, 1), (5, 2), (101, 42), (107, 84), (149, 18), (250, 249)}
    while len(out) < count:
        m = rng.randint(2, 250)
        n = rng.randint(1, m - 1)
        if (m - n) % 2 == 1 and __import__("math").gcd(m, n) == 1:
            out.add((m, n))
    return sorted(out)


FIBERS = _fibers()


@pytest.fixture(scope="module")
def pari():
    return new_pari()


def _cubic(pari, e1, e2, e3):
    """Reduced minimal model of y^2 = (x - e1)(x - e2)(x - e3); roots may be rational."""
    e1, e2, e3 = pari(e1), pari(e2), pari(e3)
    E = pari.ellinit([0, -(e1 + e2 + e3), 0, e1 * e2 + e1 * e3 + e2 * e3, -e1 * e2 * e3])
    return pari.ellminimalmodel(E)


def _same(E, F):
    return [int(a) for a in E[:5]] == [int(a) for a in F[:5]]


def _min(pari, E):
    return pari.ellminimalmodel(E)


@pytest.mark.parametrize("mn", FIBERS)
def test_pair_curves_are_quartic_jacobians(pari, mn):
    """The pair curve of the face argument (docs/math/face-exclusion.md) is the Jacobian of
    z^2 = (t^2 + A^2)(t^2 + B^2), which is y^2 = x(x - (A - B)^2)(x - (A + B)^2). The curve
    Y^2 = X(X + A^2)(X + B^2) of docs/math/covering-exclusions.md has the same name there but is a
    different curve, 2-isogenous to it: same rank, but its torsion must not be used in the face argument."""
    U, V, W = sides(*mn)
    for name, (a, b) in {"uv": (U, V), "uw": (U, W), "vw": (V, W)}.items():
        E = pair_curve(pari, *mn, name)
        assert _same(E, _cubic(pari, 0, (a - b) ** 2, (a + b) ** 2)), (mn, name)
        covering_model = _cubic(pari, 0, -a * a, -b * b)
        assert not _same(E, covering_model), (mn, name)
        degrees = pari.ellisomat(E)[1]  # isogeny-degree matrix of E's Q-isogeny class
        cls = [pari.ellminimalmodel(pari.ellinit(c)) for c in pari.ellisomat(E, 0, 1)[0]]
        idx = [i for i, c in enumerate(cls) if _same(c, covering_model)]
        assert idx and int(degrees[0][idx[0]]) == 2, (mn, name)


@pytest.mark.parametrize("mn", FIBERS)
def test_e3_is_peschmann_curve(pari, mn):
    """E_VW is Peschmann's E3: y^2 = x(x - (m - n)^4)(x - (m + n)^4) [peschmann2026b]."""
    m, n = mn
    assert _same(pair_curve(pari, m, n, "vw"), _cubic(pari, 0, (m - n) ** 4, (m + n) ** 4))


@pytest.mark.parametrize("mn", FIBERS)
def test_e2_curves_are_documented(pari, mn):
    """E_2a: Y^2 = (X + U^2)(X + V^2)(X + W^2); E_2b is isomorphic to y^2 = x(x + U^4)(x + V^4)."""
    U, V, W = sides(*mn)
    assert _same(_min(pari, e2_curve(pari, *mn, "e2a")), _cubic(pari, -U * U, -V * V, -W * W))
    assert _same(_min(pari, e2_curve(pari, *mn, "e2b")), _cubic(pari, 0, -U**4, -V**4))


@pytest.mark.parametrize("mn", FIBERS)
def test_covering_curves_are_documented(pari, mn):
    """E_+ and E_- with R = U +- V; E_tr is Cipollini's (x + 8)(x - (8 - 8k))(x - (8 + 8k)),
    k = W^2/(UV); E_tr^(-1) is its quadratic twist by -1."""
    U, V, W = sides(*mn)
    for name, R in (("e_plus", U + V), ("e_minus", U - V)):
        expected = _cubic(pari, 2 * W * R, -2 * W * R, W * W + R * R)
        assert _same(covering_ell_curve(pari, *mn, name), expected), (mn, name)
    k = pari(W * W) / pari(U * V)
    trace = _cubic(pari, -8, 8 - 8 * k, 8 + 8 * k)
    assert _same(covering_ell_curve(pari, *mn, "e_tr"), trace), mn
    twist = _min(pari, pari.ellinit(pari.elltwist(trace, -4)))
    assert _same(covering_ell_curve(pari, *mn, "e_tr_m1"), twist), mn


def test_old_untwisted_trace_model_is_rejected(pari):
    """Negative control: the withdrawn model Y^2 = X(X - (U-V)^2)(X + (U+V)^2) is a different curve."""
    differs = 0
    for mn in FIBERS:
        U, V, _ = sides(*mn)
        old = _cubic(pari, 0, (U - V) ** 2, -((U + V) ** 2))
        differs += not _same(old, covering_ell_curve(pari, *mn, "e_tr"))
    assert differs == len(FIBERS)
