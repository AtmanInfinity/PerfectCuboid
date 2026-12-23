"""Tests for src/covering_qc_q2.py (Claim E: the covering-QC bad-prime sets at q = 2).

(101, 4) X_pm has good reduction at 2 on both quotients; (106, 39) X_puv has additive reduction (I*_m)
at 2 on one of them. On both, every class and every tail disc is resolved, and every value found lies in
exact_local_W_q's set.
"""

import pytest

import covering_qc_q2 as q2
from fiber_curves import new_pari


@pytest.fixture(scope="module")
def pari():
    return new_pari()


@pytest.mark.parametrize(("m", "n", "fam", "values"), [(101, 4, "X_pm", ["0"]), (106, 39, "X_puv", ["-2"])])
def test_q2_classes_resolved_and_inside(pari, m, n, fam, values):
    row = q2.q2_classes(pari, m, n, fam)
    for r in row["by_k"].values():
        assert r["unresolved"] == 0
        assert r["n_outside"] == 0
        assert r["seen"] == values


@pytest.mark.parametrize(("m", "n", "fam"), [(101, 4, "X_pm"), (106, 39, "X_puv")])
def test_q2_tails_constant_and_inside(pari, m, n, fam):
    row = q2.q2_tails(pari, m, n, fam)
    for r in row["by_k"].values():
        assert not r["failed"]
        assert not r["outside"]


def test_class_vals_match_the_coefficient_loop(pari):
    """_class_vals (one GP call per class) against the per-coefficient loop it replaced."""
    import random
    from fractions import Fraction

    def old(P, s0, L):
        Q = pari.Pol(pari.subst(P, "s", s0 + pari(2) ** L * pari("h")), "h")
        cs = [10**9 if pari.polcoef(Q, j, "h") == 0 else int(pari.valuation(pari.polcoef(Q, j, "h"), 2))
              for j in range(int(pari.poldegree(Q, "h")) + 1)]
        return cs[0], min(cs[1:], default=10**9), min(cs)

    rnd = random.Random(7)
    polys = [pari("s"), pari("3*s^3 - 5/4*s + 7"), pari("s^2 - 2"), pari("(s - 1/3)^4*12"), pari("5")]
    for _ in range(200):
        s0 = Fraction(rnd.randrange(-500, 500), 2 ** rnd.randrange(0, 8)) * rnd.choice([1, 3, Fraction(1, 3)])
        L = rnd.randrange(-7, 30)
        s0p = pari(f"{s0.numerator}/{s0.denominator}")
        want = []
        for i, P in enumerate(polys):          # the old loop stopped at the first failing polynomial
            r = old(P, s0p, L)
            want.append(r)
            need = 3 if i < 2 else 1
            if not (r[0] < 10**9 and r[1] >= r[0] + need) and i not in q2.LB_OK:
                break
        assert q2._class_vals(pari, pari(polys), s0p, L) == want
