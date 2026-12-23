"""Metamorphic (property) checks of src/lcert/apgen.c, where no table of answers is needed.

docs/conventions/code.md, "Property checks where the exact answer is unknown". Curves are chosen
with a fixed seed from cuboid fibers; primes are windows near 10^6 and 10^9. Each property is a
theorem: the Hasse bound |a_p| <= 2 sqrt(p); a_p is the same on isogenous curves; a quadratic
twist by d multiplies a_p by the Legendre symbol (d/p); for p >= 5 of good reduction the rational
torsion injects into E(F_p), so |T| divides p + 1 - a_p.

These properties are necessary, not sufficient: the review of 2026-12-23 flipped the sign of a_p for
p = 7 mod 8 and all of them still passed. What pins the values is the comparison with PARI's ellap
on every prime up to 200,000 and on windows of large primes in tests/test_apgen.py.
"""
import random

import pytest
from test_apgen import apgen

from fiber_curves import fibers, new_pari
from isogeny_rank import isogeny_class
from lcert_census import curve_for

rng = random.Random(20261222)
SAMPLE = [(m, n, rng.choice(["uv", "uw", "vw", "e_plus", "e_minus", "e_tr", "e2b"]))
          for m, n in rng.sample(fibers(101, 150), 4)]


@pytest.fixture(scope="module")
def pari():
    return new_pari(10**9, 38)


def window(pari, lo, count=400):
    ps = [int(pari.nextprime(lo))]
    while len(ps) < count:
        ps.append(int(pari.nextprime(ps[-1] + 1)))
    return ps


@pytest.mark.parametrize("m,n,c", SAMPLE)
@pytest.mark.parametrize("lo", [10**6, 10**9])
def test_hasse_torsion_isogeny_twist(pari, m, n, c, lo):
    E = pari.ellminimalmodel(curve_for(pari, m, n, c))
    ps = window(pari, lo)
    a = apgen(pari, E, ps[0], ps[-1])
    assert len(a) == len(ps)
    bad = {int(p) for p in pari.factor(abs(int(E[11])))[0]}
    T = int(pari.elltors(E)[0])
    for p, ap in zip(ps, a):
        assert ap * ap <= 4 * p
        if p not in bad:
            assert (p + 1 - ap) % T == 0
    for E2 in isogeny_class(pari, E):
        assert apgen(pari, pari.ellminimalmodel(E2), ps[0], ps[-1]) == a
    d = -7 if c != "e2b" else 5
    Et = pari.ellminimalmodel(pari.elltwist(E, d))
    at = apgen(pari, Et, ps[0], ps[-1])
    disc_t = abs(int(Et[11]))
    for p, ap, bt in zip(ps, a, at):
        if p not in bad and disc_t % p:
            assert bt == int(pari.kronecker(d, p)) * ap
