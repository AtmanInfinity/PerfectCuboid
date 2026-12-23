"""Sampled check of src/covering_qc.exact_local_W_q (a property test, not a proof).

For q-adic points of the covering curve X (x mod q^2, and x with a pole of order 1 or 2), the
difference lambda_q(Q1) - lambda_q(Q2) is computed independently, through the multiple c_q(E_i) Q_i,
which lies in the identity component, where lambda_q = max(0, -ord_q x) log q on the minimal model
(Bianchi 2020, Lemma 2.1; src/local_heights.py). Each sampled difference must lie in the claimed
finite set. A wrong set of the kind found in the review of 2026-12-20 (a nonzero difference where
{0} is claimed) is what this catches. Samples are drawn with a fixed seed.
"""
import random
from fractions import Fraction

import pytest

from covering_qc import build_quotients, curve_spec, exact_local_W_q
from fiber_curves import new_pari, sides
from local_heights import psi

PREC = 80


def lam(pari, Em, Q, q, n):
    R = pari.ellmul(Em, Q, n)
    if list(R) == [0]:
        return None
    c = Fraction(max(0, -int(pari.valuation(R[0], q))))
    if n > 1:
        c = (c - 2 * int(pari.valuation(psi(pari, Em, n, Q), q))) / (n * n)
    return c


@pytest.mark.parametrize("m,n,family", [(101, 4, "X_pm"), (116, 37, "X_muv")])
def test_sampled_local_heights_lie_in_the_claimed_sets(m, n, family):
    pari = new_pari(10**9, 38)
    c, roots, ks, _ = curve_spec(m, n, family)
    _, E1m, ch1, _, E2m, ch2 = build_quotients(pari, c, roots)
    U, V, W = sides(m, n)
    r1, r2, r3 = roots
    nonzero = 0
    for q in (int(q) for q in pari.factor(abs(2 * U * V * W * (U + V) * (U - V)))[0]):
        n1, n2 = int(pari.elllocalred(E1m, q)[3]), int(pari.elllocalred(E2m, q)[3])
        for k in ks:
            claimed = set(exact_local_W_q(pari, E1m, ch1, E2m, ch2, c, roots, k, q))
            rnd = random.Random(1000 * q + k)
            pool = range(q * q) if q * q <= 400 else rnd.sample(range(q * q), 400)
            xs = [pari(x0) + pari(f"O({q}^{PREC})") for x0 in pool]
            us = range(1, q) if q < 30 else rnd.sample(range(1, q), 30)
            xs += [1 / (pari(q) ** j * (pari(u) + pari(f"O({q}^{PREC})"))) for j in (1, 2) for u in us]
            T1 = pari.ellchangepoint([c * roots[k], 0], ch1)
            ri, rj = [roots[i] for i in range(3) if i != k]
            T2 = pari.ellchangepoint([-c * ri * rj, 0], ch2)
            for X in xs:
                F = c * (X**2 - r1) * (X**2 - r2) * (X**2 - r3)
                if X == 0 or F == 0 or not pari.issquare(F):
                    continue
                Y = pari.sqrt(F)
                Q1 = pari.elladd(E1m, pari.ellchangepoint([c * X**2, c * Y], ch1), T1)
                Q2 = pari.elladd(E2m, pari.ellchangepoint([-c * r1 * r2 * r3 / X**2, c * r1 * r2 * r3 * Y / X**3], ch2), T2)
                if list(Q1) == [0] or list(Q2) == [0]:
                    continue
                a, b = lam(pari, E1m, Q1, q, n1), lam(pari, E2m, Q2, q, n2)
                if a is None or b is None:
                    continue
                assert a - b in claimed, (q, k, str(X), a - b, sorted(claimed))
                nonzero += a != b
    assert nonzero > 0   # the sample reaches points where the local terms do not cancel
