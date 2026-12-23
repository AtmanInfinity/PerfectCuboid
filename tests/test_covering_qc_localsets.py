"""Tests for src/covering_qc_localsets.py (complete enumeration of the covering-QC bad-prime sets).

1. Hensel realisability: realised_reps agrees with a direct square test on every u mod q.
2. (101, 4) X_pm: every realised value lies in exact_local_W_q's set, and the known value sets at the
   mixed-reduction primes 9377 and 10993 are found.
3. (104, 5) X_pm at q = 7: the values 3/2 and 7/2, which lie outside the claimed sets, come only from
   s with no point of X(Q_7) and are not reported as realised.
"""

from fractions import Fraction

import pytest

import covering_qc_localsets as cl
from covering_qc import curve_spec
from fiber_curves import new_pari


@pytest.fixture(scope="module")
def pari():
    return new_pari()


def test_realised_reps_matches_direct_square_test():
    c, roots, _, _ = curve_spec(104, 5, "X_pm")
    rts = tuple(Fraction(int(r)) for r in roots)
    pts = (Fraction(0),) + rts
    cc = Fraction(c)
    q = 7
    for z in pts:
        for t in range(-2, 6):
            want = {}
            for u in range(1, q):
                s = z + Fraction(q) ** t * u
                if s == 0 or s in rts:
                    continue
                V = tuple(cl.vq(s - r, q) for r in pts)
                if any(v > t for v, r in zip(V, pts) if r != z):  # cancellation: enumerated elsewhere
                    continue
                prod = cc * (s - rts[0]) * (s - rts[1]) * (s - rts[2])
                if cl.is_sq(s, q) and cl.is_sq(prod, q):
                    want.setdefault(V, u)
            got = cl.realised_reps(q, z, t, pts, cc)
            got_V = {tuple(cl.vq(z + Fraction(q) ** t * u - r, q) for r in pts) for u in got}
            assert got_V == set(want), (z, t)


def test_fiber_101_4_xpm_sets(pari):
    rows = cl.enum(pari, 101, 4, "X_pm")
    assert len(rows) == 20
    assert all(not r["outside"] for r in rows)
    assert all(r["V_not_determining"] == 0 and r["families_constant_at_end"] for r in rows)
    seen = {(r["q"], r["k"]): r["seen"] for r in rows}
    assert seen[(9377, 0)] == ["0", "1"]
    assert seen[(9377, 2)] == ["1", "2"]
    assert seen[(10993, 0)] == ["-1", "0"]
    assert seen[(10993, 2)] == ["-2", "-1"]
    assert seen[(17, 0)] == ["0"]


def test_unrealised_values_are_not_reported(pari):
    rows = {(r["q"], r["k"]): r for r in cl.enum(pari, 104, 5, "X_pm")}
    assert "3/2" not in rows[(7, 0)]["seen"]
    assert "7/2" not in rows[(7, 2)]["seen"]
    assert not rows[(7, 0)]["outside"]
    assert not rows[(7, 2)]["outside"]
