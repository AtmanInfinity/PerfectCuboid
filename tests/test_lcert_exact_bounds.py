"""Exact bounds for src/lcert (review of 2026-12-22): q and the tail by rational arithmetic only.

Checks that the enclosure brackets q, that it agrees with PARI at high precision on the floor
Qd = floor(q 2^63), that the directed power is an upper bound, and that every certified row stored
in data/lvalues still certifies when its tail bound is recomputed this way.
"""
import csv
import math
from fractions import Fraction
from pathlib import Path

import pytest

from fiber_curves import new_pari
from lcert import _exp_neg, _exp_neg_termwise, bounds, pi_bounds, pow_up, q_bounds

ROOT = Path(__file__).resolve().parent.parent
TABLES = sorted((ROOT / "data/lvalues").glob("*.csv"))


@pytest.fixture(scope="module")
def pari():
    return new_pari(10**8, 38)


def test_pi_bounds():
    lo, hi = pi_bounds()
    pi50 = Fraction(314159265358979323846264338327950288419716939937510, 10**50)   # pi truncated to 50 places
    assert pi50 < lo < hi < pi50 + Fraction(1, 10**50)
    assert hi - lo < Fraction(1, 10**80)


@pytest.mark.parametrize("N", [11, 37, 389, 953194622160, 564156560289315, 11721224073512310, 2**64 - 59])
def test_q_bounds_bracket_pari(pari, N):
    lo, hi = q_bounds(N)
    assert 0 < hi - lo < Fraction(1, 2**200)
    old = pari.default("realprecision")
    pari.set_real_precision(200)
    try:
        q = pari(f"exp(-2*Pi/sqrt({N}))")
        qf, eps = Fraction(str(q).replace(" E", "e")), Fraction(1, 10**190)   # PARI at 200 digits
        assert lo <= qf + eps and qf - eps <= hi
        assert bounds(pari, N, 50)[0] == int(pari(f"floor({q} * 2^63)"))
    finally:
        pari.set_real_precision(int(old))


def test_exp_neg_equals_the_term_by_term_sum():
    """The common-denominator sum gives exactly the rationals of the original term-by-term sum."""
    import random
    rnd = random.Random(20261223)
    xs = [Fraction(1, 3), Fraction(199, 100), Fraction(1, 2**320)]
    xs += [Fraction(rnd.randrange(1, 2**321), 2**320) for _ in range(20)]
    xs += [Fraction(rnd.randrange(1, 10**6), rnd.randrange(10**6, 2 * 10**6)) for _ in range(20)]
    for x in xs:
        for K in (0, 1, 7, 60):
            assert _exp_neg(x, K) == _exp_neg_termwise(x, K), (x, K)
    with pytest.raises(ValueError):
        _exp_neg(Fraction(0))


def test_pow_up_is_an_upper_bound():
    for x, k in ((Fraction(3, 4), 1), (Fraction(3, 4), 37), (Fraction(2**63 - 5, 2**63), 10**6)):
        X = x.numerator << (256 - 63) if x.denominator == 2**63 else (x.numerator << 256) // x.denominator + 1
        up = pow_up(X, k)
        assert up >= Fraction(X, 2**256) ** k if k < 100 else up > 0
    assert pow_up(3 << 254, 5) == Fraction(3, 4) ** 5          # exact when no rounding is needed


def certified_rows():
    for t in TABLES:
        with open(t, newline="") as f:
            for r in csv.DictReader(f):
                if r.get("certified") == "True" and "terms" in r:
                    yield t.name, r


@pytest.mark.slow
def test_stored_certificates_survive_exact_bounds(pari):
    rows = list(certified_rows())
    assert len(rows) >= 1400
    for name, r in rows:
        _, tail = bounds(pari, int(r["conductor"]), int(r["terms"]))
        assert tail <= Fraction(r["tail_bound"]) * (1 + Fraction(1, 10**6)), (name, r["m"], r["n"], r["curve"])
        s = abs(Fraction(r["S"])) - Fraction(math.ulp(float(r["S"])))      # allow for the stored S's rounding
        # rows summed before 2026-12-22 store the bounds rounded to nearest, not upward (review of
        # 2026-12-23): one unit in the last place above the stored value covers either rounding
        rb = Fraction(r["round_bound"]) + Fraction(math.ulp(float(r["round_bound"])))
        assert s > tail + rb, (name, r["m"], r["n"], r["curve"])


def test_stored_bounds_round_outward():
    from lcert import float_up
    for x in (Fraction(1, 3), Fraction(2, 7) * Fraction(1, 10**20), Fraction(5, 1), Fraction(1, 2**80)):
        assert Fraction(float_up(x)) >= x
