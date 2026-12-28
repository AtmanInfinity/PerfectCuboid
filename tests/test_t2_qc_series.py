"""Tests for src/t2_qc_series.py: proved root counts for the X = T^2 quadratic Chabauty of t2_qc.

On (163, 68) uv_uw at p = 43 (two affine disks, the zero disk and the infinity disk) rho is built on
every disk as a BSeries; its head equals the old code's series to the old precision, its envelope
holds for 60 exact terms and a bound one unit stronger is caught, and the proved candidates equal
the old code's. A series whose truncation has no root but whose tail allows some is refused.
"""
from fractions import Fraction

import pytest

import covering_qc_series as cs
import t2_qc_series as ts
from bseries import BSeries, padic_zero
from covering_qc import find_saturated_generator
from fiber_curves import new_pari, sides
from t2_qc import T2QC, t2_curve


@pytest.fixture(scope="module")
def pari():
    return new_pari(2 * 10**9, 38)


def _qc(pari, m, n, a, b, p, effort=0):
    U, V, W = sides(m, n)
    gens = {}
    for i, nm in ((1, a), (2, b)):
        _, Em, _ = t2_curve(pari, U, V, W, nm)
        pari.setrand(1)
        gens[i] = find_saturated_generator(pari, Em, max_effort=effort, sat_B=500)[1]
    return T2QC(pari, U, V, W, a, b, p, prec=14, terms=18, sat_B=500, gens=gens)


def _disks(qc):
    out = []
    for T0 in range(1, (qc.p - 1) // 2 + 1):
        if all(qc.pari.kronecker((T0 * T0 + a * a) % qc.p, qc.p) == 1 for a in (qc.U, qc.V, qc.W)):
            out.append(("affine", lambda T0=T0: ts.affine_disk(qc, T0, [])[0]["rho"]))
    out.append(("zero", lambda: ts.zero_disk(qc, [])["rho"]))
    out.append(("infinity", lambda: ts.infinity_disk(qc, [])["rho"]))
    return out


def test_proved_candidates_equal_old_on_163_68(pari):
    qc = _qc(pari, 163, 68, "uv", "uw", 43)
    M1o, M2o, old, _ = qc.run_qc()
    M1, M2, new, meta = ts.run_t2_qc_proved(qc)
    assert meta["disks"] == 4
    assert (M1, M2) == (M1o, M2o) and new == old and len(new) == 19904


def test_rho_matches_old_series_on_every_disk(pari):
    qc = _qc(pari, 163, 68, "uv", "uw", 43)
    seen = []
    orig = qc.roots_of_series

    def capture(series, target):
        if not seen or seen[-1] is not series:
            seen.append(series)
        return orig(series, target)

    qc.roots_of_series = capture
    qc.run_qc()
    ts.reset(pari)
    cs.configure(pari, 18, 30)
    mine = [(kind, build()) for kind, build in _disks(qc)]
    assert [k for k, _ in mine] == ["affine", "affine", "zero", "infinity"] and len(seen) == 4
    for (_, rho), old in zip(mine, seen, strict=True):
        for k in range(14):
            d = rho.c[k] - old.polcoef(k)
            assert d == 0 or int(pari.valuation(d, 43)) >= int(pari.padicprec(old.polcoef(k), 43))


def test_envelope_holds_for_60_terms_and_one_unit_more_is_caught(pari):
    """The envelope of rho at 18 stored terms holds for the coefficients 18..59 of the same series
    computed to 60 terms; the largest constant b' for which s k + b' still holds is found, and an
    envelope with b' + 1 is violated by some coefficient (so the check has teeth)."""
    qc = _qc(pari, 163, 68, "uv", "uw", 43)
    for kind, build in _disks(qc):
        ts.reset(pari)
        cs.configure(pari, 18, 40)
        short = build()
        ts.reset(pari)
        cs.configure(pari, 60, 40)
        long = build()
        assert short.e == 0
        slack = None
        for k in range(short.N, 60):
            c = long.c[k]
            if c == 0 or int(pari.padicprec(c, 43)) <= int(pari.valuation(c, 43)):
                continue
            v = int(pari.valuation(c, 43))
            assert v >= short.env(k), (kind, k)
            gap = v - short.s * k
            slack = gap if slack is None else min(slack, gap)
        assert slack is not None and slack >= short.b
        strong = slack + 1
        assert any(int(pari.valuation(long.c[k], 43)) < short.s * k + strong
                   for k in range(short.N, 60) if long.c[k] != 0
                   and int(pari.padicprec(long.c[k], 43)) > int(pari.valuation(long.c[k], 43))), kind


def test_truncated_count_is_refused_when_the_tail_allows_roots(pari):
    """g = 43 - T^18 + T^19 has a simple root in Z_43 near T = 1 (g(1) = 43, g'(1) = 1), but its
    18-term truncation is the constant 43, with no root: counting the truncation's roots, as
    T2QC.roots_of_series does, misses it. The proved count, given only the stored head and an honest
    envelope (a unit at worst beyond it), refuses instead of answering 0."""
    p = 43
    full = pari("43 - T^18 + T^19")
    assert sum(1 for r in pari.polrootspadic(full, p, 10) if int(pari.valuation(r, p)) >= 0) == 1
    assert len(pari.polrootspadic(pari("43 + 0*T"), p, 10)) == 0
    cs.pari = pari
    cs.configure(pari, 18, 30)
    head = [pari(p) + padic_zero(pari, p, 30)] + [padic_zero(pari, p, 30)] * 17
    bound, why = cs.strassmann(p, BSeries(pari, p, head, Fraction(1, 36), -1))   # true for c_18, c_19
    assert bound is None and "tail" in why


def test_e2a_pair_matches_the_recorded_candidates(pari):
    """(144, 97) vw_e2a at p = 11 (zero disk with E_2a through lam_and_log): the proved candidate set has
    the size the cycle-27 run recorded (init_surv = 2624 in data/census/t2_qc_c27_m101_200.csv)."""
    qc = _qc(pari, 144, 97, "vw", "e2a", 11)
    _, _, new, meta = ts.run_t2_qc_proved(qc)
    assert len(new) == 2624 and meta["disks"] == 2
