"""Tests for src/h_qc.py and src/h_qc_localsets.py (quadratic Chabauty on the genus-2 quotient H, E_2a x E_2b).

- the local quasi-parallelogram law in the normalisation of local_heights (used to rewrite delta_q and rho);
- the exact bad-prime sets of (32, 15) and, class by class, the agreement of the valuation-class formulas with the exact
  x-only height formula at the class representatives;
- rho as a proved BSeries equals src/bielliptic_qc_fast.py's series on an affine disk, the disk x = 0 and x = infinity;
- positive control [bianchi2020, Example 6.3]: on y^2 = x^6 + x^2 + 1 at p = 11 the rational points (1/2, 9/8) are
  proved roots for the published target log 2;
- (32, 15) at p = 19: every target has a proved root count and the sieve leaves no label (slow).
"""
import json
from fractions import Fraction

import pytest

import h_qc
from fiber_curves import new_pari, sides
from h_qc_localsets import W_odd, W_two_exact, curves, delta_xonly, local_sets
from local_heights import lambda_q

G1_32_15 = "[-1429951, -228757950]"
G2_32_15 = ("[-68920690684492325819435266150400/133895662625316859569, "
            "280141999095078944558700887014023392726220800000/1549350809033383416051478875753]")


@pytest.fixture(scope="module")
def pari():
    return new_pari(2 * 10**9, 38)


def _g2(pari):
    U, V, W = sides(32, 15)
    E2 = curves(pari, U, V, W)[4]
    P = pari(G2_32_15)
    assert pari.ellisoncurve(E2, P)
    return P


def test_quasi_parallelogram_law(pari):
    U, V, W = sides(32, 15)
    E1 = curves(pari, U, V, W)[3]
    G, Q = pari(G1_32_15), pari(f"[0, {U * V * W}]")
    for k in (1, 3):
        P = pari.ellmul(E1, G, k)
        for q in (2, 3, 5, 17, 1759):
            lhs = lambda_q(pari, E1, q, pari.elladd(E1, P, Q)) + lambda_q(pari, E1, q, pari.ellsub(E1, P, Q))
            rhs = 2 * lambda_q(pari, E1, q, P) + 2 * lambda_q(pari, E1, q, Q) + 2 * int(pari.valuation(P[0] - Q[0], q))
            assert lhs == rhs


def test_local_sets_32_15(pari):
    U, V, W = sides(32, 15)
    ls = local_sets(pari, U, V, W, _g2(pari))
    assert ls[2][0] == ["19", "111/5", "116/5", "119/5", "24"]
    assert {q: ls[q][0] for q in (3, 5, 7, 17, 23, 47, 1249, 1759)} == {
        3: ["3", "4"], 5: ["2", "3", "4"], 7: ["0"], 17: ["2", "3", "4"], 23: ["0"], 47: ["3", "4"],
        1249: ["2", "4"], 1759: ["0"]}


@pytest.mark.parametrize("q", [3, 5, 7, 47])
def test_odd_classes_match_xonly(pari, q):
    U, V, W = sides(32, 15)
    _, cl = W_odd(pari, U, V, W, q, with_classes=True)
    for t, u, _k, _s, und, d in cl:
        if not und:
            assert delta_xonly(pari, U, V, W, q, Fraction(u) * Fraction(q) ** t) == d


def test_two_adic_classes_match_xonly(pari):
    U, V, W = sides(32, 15)
    _, cl = W_two_exact(pari, U, V, W, BT=12, with_classes=True)
    assert cl
    for t, u, _k, d in cl:
        assert delta_xonly(pari, U, V, W, 2, Fraction(u) * Fraction(2) ** t) == d


def test_rho_matches_bielliptic_qc(pari):
    from bielliptic_qc_fast import BiellipticQCFast
    U, V, W = sides(32, 15)
    a4, a2, a0, _, _ = curves(pari, U, V, W)
    G1, G2, p = pari(G1_32_15), _g2(pari), 19
    old = BiellipticQCFast(pari, a4, a2, a0, p, n=12, terms=18, gens={1: G1, 2: G2})
    hp = h_qc.HProved(pari, a4, a2, a0, p, G1, G2, h_qc.bad_primes(pari, U, V, W))
    for label, kind, data in old.disks():
        if kind == "affine" and data[0] != 4:
            continue
        i = 1 if kind in ("affine", "inf") else 2
        s = old.rho_series(i, kind, data)
        if kind == "affine":
            r = hp.rho_affine(*data)[0]
        elif kind == "zero":
            r = hp.rho_zero(data[1])[0]
        else:
            r = hp.rho_inf(data)[0]
        for k in range(8):
            d = s.polcoef(k) - r.c[k]
            assert d == 0 and int(pari.padicprec(d, p)) >= 12, (label, k)


def test_bianchi_example_positive_control(pari):
    p = 11
    G1 = pari.ellrank(pari.ellinit([0, 0, 0, 1, 1]))[3][0]
    hp = h_qc.HProved(pari, 0, 1, 1, p, G1, pari("[0, 1]"), [2, 31])
    log2 = pari.log(2 + pari(f"O({p}^28)"))
    for x0, root in ((6, Fraction(-1, 2)), (5, Fraction(-1, 2))):
        ys = 9 * pow(8, -1, p) % p
        rho, L1, L2 = hp.rho_affine(x0, ys)
        res = hp.classes(rho, L1, L2, [log2], even=False)[0]
        assert res["classes"], res["message"]
        assert any((root.numerator * pow(root.denominator, -1, p**j) - a) % p**j == 0 for a, j in res["classes"])


@pytest.mark.slow
def test_32_15_excluded_at_19(pari):
    row = h_qc.prove(pari, 32, 15, 19, _g2(pari))
    assert row["final_surv"] == 0 and row["excluded"], json.dumps(row)


def test_two_adic_class_near_a_root_of_x_prime(pari):
    """Regression (2026-12-28): on (246, 161) two 2-adic classes contain a root of x(R') on the minimal model of E_2b;
    v(x(R')) is unbounded there but only its sign matters, so the classes are decided, not left undecided."""
    U, V, W = sides(246, 161)
    assert [str(x) for x in W_two_exact(pari, U, V, W)] == ["7", "8"]


def test_e2b_point_reads_census_generators(pari):
    """--generators takes data/census/generators_*.csv rows (minimal-model key) and finds E_2b's point for (32, 15)."""
    import csv
    from pathlib import Path

    from h_qc import e2b_point

    f = Path(__file__).resolve().parents[1] / "data/census/generators_c30_32_15_m2_100.csv"
    with open(f, newline="") as fh:
        rows = list(csv.DictReader(fh))
    U, V, W = sides(32, 15)
    E2 = curves(pari, U, V, W)[4]
    P = e2b_point(pari, 32, 15, rows)
    assert P is not None and pari.ellisoncurve(E2, P) and int(pari.ellorder(E2, P)) == 0
    assert e2b_point(pari, 32, 15, rows[:1]) is None
