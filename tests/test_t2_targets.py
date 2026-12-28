"""The corrected t2 target sets (src/t2_targets.py): the sampled point that leaves the R-019 set."""
from fractions import Fraction

from fiber_curves import new_pari, sides
from local_heights import lambda_q_padic, local_model
from t2_qc import exact_t2_W_q as old_W_q
from t2_qc import t2_curve
from t2_targets import exact_t2_W_q


def test_t2_target_set_contains_the_sampled_point_at_107_84():
    pari = new_pari(4 * 10**8)
    U, V, W = sides(107, 84)
    q, T, prec = 17, 900054, 60
    _, EA, chA = t2_curve(pari, U, V, W, "uv")
    _, EB, chB = t2_curve(pari, U, V, W, "vw")
    Tp = pari(T) + pari(f"O({q}^{prec})")
    yU, yV, yW = (pari.sqrt(Tp * Tp + a * a) for a in (U, V, W))
    PA = pari.ellchangepoint([Tp * Tp, Tp * yU * yV], chA)
    PB = pari.ellchangepoint([Tp * Tp, Tp * yV * yW], chB)
    d = lambda_q_padic(pari, EA, q, PA, model=local_model(pari, EA, q)) - lambda_q_padic(
        pari, EB, q, PB, model=local_model(pari, EB, q))
    assert d == Fraction(-1)
    assert d not in old_W_q(pari, U, V, W, "uv", EA, chA, "vw", EB, chB, q)
    assert d in exact_t2_W_q(pari, U, V, W, "uv", EA, chA, "vw", EB, chB, q)


def test_t2_target_sets_unchanged_where_the_branch_does_not_apply():
    pari = new_pari(4 * 10**8)
    U, V, W = sides(49, 48)               # I_2 at the primes dividing U^2 - V^2: no change
    _, EA, chA = t2_curve(pari, U, V, W, "uv")
    _, EB, chB = t2_curve(pari, U, V, W, "vw")
    for q in [int(x) for x in pari.factor(abs(2 * U * V * W * (U * U - V * V)))[0]]:
        assert exact_t2_W_q(pari, U, V, W, "uv", EA, chA, "vw", EB, chB, q) == old_W_q(
            pari, U, V, W, "uv", EA, chA, "vw", EB, chB, q)
