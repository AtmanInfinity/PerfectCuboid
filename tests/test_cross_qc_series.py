"""Tests for src/cross_qc_series.py: proved root counts for CrossQC and DualT2QC (src/cross_qc.py).

The proved candidate sets equal the old code's on a DualT2QC run (109, 38) uw_e2b at p = 11 and a CrossQC
run (104, 23) e_plus_uv at p = 11 (both zero-disk branches); and the head of rho on every disk equals the
old code's series to the old precision on (115, 94) e_minus_uw at p = 43 (affine and zero disks),
(38, 23) uv_e2b at p = 71 (DualT2QC: affine, zero and infinity disks) and (109, 30) e_minus_vw at p = 23
(CrossQC's infinity disk, where the old code skips one branch that has points: see
docs/math/cross-qc-root-counts.md).
"""
import pytest

import covering_qc_series as cs
import cross_qc_series as xs
import t2_qc_series as ts
from covering_qc import find_saturated_generator
from cross_qc import (
    CrossQC,
    DualT2QC,
    build_cross_targets,
    build_dual_t2_targets,
    e2b_curve,
    ij_curve,
    pm_curve,
)
from fiber_curves import new_pari, sides


@pytest.fixture(scope="module")
def pari():
    return new_pari(2 * 10**9, 38)


def _gen(pari, Em, effort, sat_B=100):
    for extra in range(3):
        pari.setrand(1)
        u, G, _ = find_saturated_generator(pari, Em, max_effort=effort + extra, sat_B=sat_B)
        if u == 1 and G is not None:
            return G
    raise AssertionError("no generator")


def _cross(pari, m, n, pm, ij, p, effort):
    U, V, W = sides(m, n)
    E1 = pm_curve(pari, U, V, W, pm)[1]
    E2 = (e2b_curve(pari, U, V, W) if ij == "e2b" else ij_curve(pari, U, V, W, ij))[1]
    return CrossQC(pari, U, V, W, pm, ij, p, sat_B=100, gens={1: _gen(pari, E1, effort), 2: _gen(pari, E2, effort)})


def _dual(pari, m, n, ij, p, effort):
    U, V, W = sides(m, n)
    E1, E2 = ij_curve(pari, U, V, W, ij)[1], e2b_curve(pari, U, V, W)[1]
    return DualT2QC(pari, U, V, W, ij, p, sat_B=100, gens={1: _gen(pari, E1, effort), 2: _gen(pari, E2, effort)})


def test_dual_t2_proved_equals_old_on_109_38(pari):
    qc = _dual(pari, 109, 38, "uw", 11, 1)
    M1o, M2o, old, _ = qc.run_qc()
    M1, M2, new, _ = xs.run_cross_qc_proved(qc)
    assert (M1, M2) == (M1o, M2o) and new == old and len(new) == 3712


def test_cross_proved_equals_old_on_104_23(pari):
    qc = _cross(pari, 104, 23, "e_plus", "uv", 11, 2)
    M1o, M2o, old, _ = qc.run_qc()
    M1, M2, new, meta = xs.run_cross_qc_proved(qc)
    assert (M1, M2) == (M1o, M2o) and new == old and len(new) == 3712 and meta["disks"] == 2


def _old_series(qc):
    """The old code's rho on each disk, in run_qc's order (root finding skipped)."""
    seen = []

    def capture(rho, *args, **kw):
        seen.append(rho)
        return 0

    qc._process_disk = capture
    qc.run_qc()
    del qc._process_disk
    return seen


def _mine(pari, qc):
    ts.reset(pari)
    xs._P = qc.p
    cs.configure(pari, 18, 30)
    p, U, V, W = qc.p, qc.U, qc.V, qc.W
    out = []
    if isinstance(qc, CrossQC):
        idx, _ = build_cross_targets(pari, U, V, W, qc.pm, qc.Em[1], qc.ch[1], qc.ij, qc.Em[2], qc.ch[2], p, qc.prec)
        for T0 in range(1, (p - 1) // 2 + 1):
            if all(pari.kronecker((T0 * T0 + a * a) % p, p) == 1 for a in (U, V, W)):
                out += xs.cross_affine_disk(qc, T0, idx)
        out += xs.cross_zero_disks(qc, idx)
        if pari.kronecker(2, p) == 1:
            out += xs.cross_infinity_disk(qc, idx)
    else:
        idx, _ = build_dual_t2_targets(pari, U, V, W, qc.ij, qc.Em[1], qc.ch[1], qc.Em[2], qc.ch[2], p, qc.prec)
        for T0 in range(1, (p - 1) // 2 + 1):
            if all(pari.kronecker((T0 * T0 + a * a) % p, p) == 1 for a in (U, V, W)):
                out += xs.dual_affine_disk(qc, T0, idx)
        out += xs.dual_zero_disk(qc, idx) + xs.dual_infinity_disk(qc, idx)
    return [res["rho"] for res, _, _ in out]


def _agree(pari, p, rho, old):
    for k in range(14):
        d = rho.c[k] - old.polcoef(k)
        if not (d == 0 or int(pari.valuation(d, p)) >= int(pari.padicprec(old.polcoef(k), p))):
            return False
    return True


@pytest.mark.parametrize("kind, args, n_old, n_mine", [
    ("cross", (115, 94, "e_minus", "uw", 43, 0), 4, 4),
    ("dual", (38, 23, "uv", 71, 1), 5, 5),
    ("cross", (109, 30, "e_minus", "vw", 23, 1), 3, 4),
])
def test_rho_matches_old_series_on_every_disk(pari, kind, args, n_old, n_mine):
    qc = _cross(pari, *args) if kind == "cross" else _dual(pari, *args)
    old = _old_series(qc)
    mine = _mine(pari, qc)
    assert len(old) == n_old and len(mine) == n_mine
    for o in old:
        assert sum(_agree(pari, qc.p, r, o) for r in mine) == 1
