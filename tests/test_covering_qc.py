"""Tests for Cycle 13 (R-019): covering bielliptic QC, unified X=T^2 QC, and extra covering lcert.

Covers:
1. Exact rational algebraic identities for X_pm, X_puv, X_muv and R_ij = 2 Q_ij + (0,0), R_2a = 2 Q_A.
2. Real-fiber positive control tests (known non-trivial rational point must be found by QC and
   survive the full Mordell-Weil sieve):
   - CoveringQC on (10, 1) X_puv (x = 707/13) and (16, 11) X_pm (x = 3409/17);
   - T2QC on C_{5,9,16} (T* = 12, pair uv_uw).
3. Symmetry invariance check (use_symmetry=True equals full disk enumeration).
4. Live dual-method replay on (101, 84): independently excluded by both CoveringQC (X_pm) and T2QC.
5. Full CSV / job integrity, exact Fraction inequality on all 5 new certified lcert rows,
   other_classes == 0 guard in fiber_status.py, and exact combined count (2,520 settled, 22 open).
"""
import csv
from fractions import Fraction
from pathlib import Path

import pytest

from covering_qc import CoveringQC, build_quotients, curve_spec, mw_sieve, prove_fiber
from fiber_curves import new_pari, sides
from fiber_status import collect, summary
from t2_qc import T2QC, prove_fiber_t2, t2_curve, t2_mw_sieve

ROOT = Path(__file__).resolve().parent.parent
COVERING_CSV = ROOT / "data/census/covering_m101_150.csv"
LCERT_R019_JOBS = ROOT / "data/lvalues/jobs/covering_lcert_r019_m101_150_jobs.csv"
LCERT_R019_CSV = ROOT / "data/lvalues/covering_lcert_r019_m101_150.csv"
COVERING_QC_CSV = ROOT / "data/census/covering_qc_m101_150.csv"
T2_QC_CSV = ROOT / "data/census/t2_qc_m101_150.csv"


@pytest.fixture(scope="module")
def pari():
    return new_pari()


def test_covering_bielliptic_algebraic_identities():
    """Exact polynomial identities for X_pm, X_puv, X_muv (docs/math/covering-bielliptic-qc.md Prop 1.1)."""
    for m, n in ((2, 1), (3, 2), (5, 2)):
        U, V, W = sides(m, n)
        Rp, Rm = U + V, U - V
        for s_val in (Fraction(7, 3), Fraction(11, 5), Fraction(19, 11)):
            t = s_val * s_val
            qp2 = (t - 1) * (t - Fraction(Rp, W) ** 2)
            qm2 = (t - 1) * (t - Fraction(Rm, W) ** 2)
            w2 = (t - Fraction(Rp, W) ** 2) * (t - Fraction(Rm, W) ** 2)

            x2_pm = Rp * Rp * qm2 / qp2
            rhs_pm = 2 * (x2_pm - Rp * Rp) * (x2_pm + Rp * Rp) * (x2_pm - Rm * Rm)
            y2_pm = (W**3 * (x2_pm - Rp * Rp) ** 2 / (2 * U * V * Rp * Rp)) ** 2 * t * qp2
            assert rhs_pm == y2_pm

            x2_p = W * W * w2 / qp2
            rhs_p = -(x2_p - W * W) * (x2_p - Rm * Rm) * (x2_p - 2 * W * W)
            y2_p = (W * (x2_p - W * W) ** 2 / (2 * U * V)) ** 2 * t * qp2
            assert rhs_p == y2_p

            x2_m = W * W * w2 / qm2
            rhs_m = -(x2_m - W * W) * (x2_m - Rp * Rp) * (x2_m - 2 * W * W)
            y2_m = (W * (x2_m - W * W) ** 2 / (2 * U * V)) ** 2 * t * qm2
            assert rhs_m == y2_m


def test_covering_qc_symmetry_and_positive_controls(pari):
    """Symmetry matches full enumeration; real non-trivial rational points survive QC + MW sieve."""
    # Symmetry check on (101, 84) X_pm p=11
    qc_sym = CoveringQC(pari, 101, 84, "X_pm", p=11, prec=14, terms=18, sat_B=500)
    M1a, M2a, sa, _ = qc_sym.run_qc(use_symmetry=False)
    M1b, M2b, sb, _ = qc_sym.run_qc(use_symmetry=True)
    assert (M1a, M2a) == (M1b, M2b) and sa == sb

    # Positive controls: real non-trivial rational points on actual Pythagorean fiber covers
    controls = [
        (10, 1, "X_puv", pari(707) / 13, 19),
        (16, 11, "X_pm", pari(3409) / 17, 19),
    ]
    for m, n, fam, x_q, p_use in controls:
        c, roots, _, _ = curve_spec(m, n, fam)
        _, _, ch1, _, _, ch2 = build_quotients(pari, c, roots)
        y2 = c * (x_q**2 - roots[0]) * (x_q**2 - roots[1]) * (x_q**2 - roots[2])
        y_q = pari.sqrtint(pari.numerator(y2)) / pari.sqrtint(pari.denominator(y2))
        assert y_q**2 == y2

        qc = CoveringQC(pari, m, n, fam, p=p_use, prec=14, terms=18, sat_B=500)
        M1, M2, surv, _ = qc.run_qc(use_symmetry=True)
        M1f, M2f, surv_f, _ = mw_sieve(qc, M1, M2, surv, ell_max=600)

        P1m = pari.ellchangepoint([c * x_q**2, c * y_q], ch1)
        prod_r = roots[0] * roots[1] * roots[2]
        P2m = pari.ellchangepoint([-c * prod_r / x_q**2, c * prod_r * y_q / x_q**3], ch2)

        def find_kt(i, Pm, qc_inst=qc):
            for k in range(-20, 21):
                kG = pari.ellmul(qc_inst.Em[i], qc_inst.G[i], k)
                for ti, T in enumerate(qc_inst.tors[i]):
                    if list(pari.elladd(qc_inst.Em[i], kG, T)) == list(Pm):
                        return (k, ti)
            return None

        kt1, kt2 = find_kt(1, P1m), find_kt(2, P2m)
        assert kt1 is not None and kt2 is not None
        assert (kt1[0] % M1, kt1[1], kt2[0] % M2, kt2[1]) in surv
        assert (kt1[0] % M1f, kt1[1], kt2[0] % M2f, kt2[1]) in surv_f


def test_t2_qc_positive_control(pari):
    """Genuine non-trivial rational point T*=12 on C_{5,9,16} survives T2QC + MW sieve."""
    T_star, U, V, W, yU, yV, yW = 12, 5, 9, 16, 13, 15, 20
    _, _, chA = t2_curve(pari, U, V, W, "uv")
    _, _, chB = t2_curve(pari, U, V, W, "uw")
    qc = T2QC(pari, U, V, W, "uv", "uw", p=19, prec=14, terms=18, sat_B=500, is_pythagorean=False)
    M1, M2, surv, _ = qc.run_qc()
    M1f, M2f, surv_f, _ = t2_mw_sieve(qc, M1, M2, surv, ell_max=400)
    P1m = pari.ellchangepoint([T_star**2, T_star * yU * yV], chA)
    P2m = pari.ellchangepoint([T_star**2, T_star * yU * yW], chB)

    def find_kt(i, Pm):
        for k in range(-20, 21):
            kG = pari.ellmul(qc.Em[i], qc.G[i], k)
            for ti, T in enumerate(qc.tors[i]):
                if list(pari.elladd(qc.Em[i], kG, T)) == list(Pm):
                    return (k, ti)
        return None

    kt1, kt2 = find_kt(1, P1m), find_kt(2, P2m)
    assert kt1 is not None and kt2 is not None
    assert (kt1[0] % M1, kt1[1], kt2[0] % M2, kt2[1]) in surv
    assert (kt1[0] % M1f, kt1[1], kt2[0] % M2f, kt2[1]) in surv_f


def test_dual_method_live_replay_101_84(pari):
    """Fiber (101, 84) is independently excluded by both CoveringQC (X_pm) and T2QC (uw_vw)."""
    r_cov = prove_fiber(pari, 101, 84, families=("X_pm",), max_effort=0, sat_B=500, ell_max=4000)
    assert r_cov["excluded"] is True
    assert r_cov["final_surv"] == 0

    r_t2 = prove_fiber_t2(pari, 101, 84, pairs=(("uw", "vw"),), max_effort=0, sat_B=500, ell_max=4000)
    assert r_t2["excluded"] is True
    assert r_t2["final_surv"] == 0


def test_r019_datasets_and_fiber_status_counts(tmp_path):
    """Verify exact CSV integrity, Fraction bounds, other_classes guard, and 2,520/2,542 settled count."""
    cov_ok = set()
    with open(COVERING_CSV, newline="") as f:
        for r in csv.DictReader(f):
            if r["other_classes"] == "0":
                cov_ok.add((int(r["m"]), int(r["n"])))

    # 1. lcert R-019 jobs/results alignment + exact Fraction inequality
    with open(LCERT_R019_JOBS, newline="") as f:
        jobs = [(int(r["m"]), int(r["n"]), r["curve"]) for r in csv.DictReader(f)]
    with open(LCERT_R019_CSV, newline="") as f:
        lrows = list(csv.DictReader(f))
    assert len(jobs) == len(lrows) == 8
    assert {(int(r["m"]), int(r["n"]), r["curve"]) for r in lrows} == set(jobs)
    lcert_excl = set()
    for r in lrows:
        if r["certified"] == "True":
            mn = (int(r["m"]), int(r["n"]))
            assert mn in cov_ok
            assert abs(Fraction(r["S"])) > Fraction(r["tail_bound"]) + Fraction(r["round_bound"])
            lcert_excl.add(mn)
    assert len(lcert_excl) == 5

    # 2. covering_qc CSV integrity
    with open(COVERING_QC_CSV, newline="") as f:
        crows = list(csv.DictReader(f))
    assert len(crows) == 101
    cqc_excl = set()
    for r in crows:
        if r["excluded"] == "True":
            mn = (int(r["m"]), int(r["n"]))
            assert mn in cov_ok
            assert r["family"] in ("X_pm", "X_puv", "X_muv")
            assert int(r["final_surv"]) == 0
            cqc_excl.add(mn)
    assert len(cqc_excl) == 53

    # 3. t2_qc CSV integrity
    with open(T2_QC_CSV, newline="") as f:
        trows = list(csv.DictReader(f))
    assert len(trows) == 48
    t2_excl = set()
    for r in trows:
        if r["excluded"] == "True":
            assert r["pair"] in ("uv_uw", "uv_vw", "uw_e2a", "vw_e2a", "uv_e2a", "uw_vw")
            assert int(r["final_surv"]) == 0
            t2_excl.add((int(r["m"]), int(r["n"])))
    assert len(t2_excl) == 26

    # 4. Guard test: covering_qc must NOT settle a fiber without other_classes == 0
    fake_cov = tmp_path / "fake_cov.csv"
    fake_cov.write_text("m,n,other_classes,excluded,excluded_by\n101,84,1,False,\n")
    st_guarded = collect(101, 101, covering=[str(fake_cov)], covering_qc=[str(COVERING_QC_CSV)])
    assert st_guarded[(101, 84)] == []

    # 5. Full combined status for 101 <= m <= 150
    status = collect(
        101, 150,
        e3_census=str(ROOT / "data/census/fiber_census_m101_150.json"),
        e3_lvalues=str(ROOT / "data/lvalues/e3_lvalues_ambiguous_m2_150.csv"),
        pair_census=str(ROOT / "data/census/pair_census_m101_150.csv"),
        e2_census=str(ROOT / "data/census/e2_census_undecided_m101_150.csv"),
        pair_lvalues=[str(ROOT / "data/lvalues/pair_lvalues_numeric_m101_150.csv")],
        isogeny_rank=[
            str(ROOT / "data/census/isogeny_rank_m101_150.csv"),
            str(ROOT / "data/census/isogeny_rank_m101_150_complete.csv"),
        ],
        lcert=[
            str(ROOT / "data/lvalues/e3_lcert_m2_150.csv"),
            str(ROOT / "data/lvalues/lcert_m101_150.csv"),
            str(ROOT / "data/lvalues/lcert_uv_cycle9_m101_150.csv"),
            str(ROOT / "data/lvalues/covering_lcert_m101_150.csv"),
            str(LCERT_R019_CSV),
        ],
        covering=[str(COVERING_CSV)],
        covering_qc=[str(COVERING_QC_CSV)],
        t2_qc=[str(T2_QC_CSV)],
        ignore_legacy_etr=False,
    )
    # Historical (withdrawn, GAP-FOUND) R-019 count, reproduced only with the legacy flag.
    assert summary(status) == {"fibers": 2542, "settled": 2520, "open": 22}


def test_extra_point_supplies_a_checked_point(tmp_path, monkeypatch):
    import covering_qc as cq
    from fiber_curves import new_pari

    pari = new_pari(10**8, 38)
    table = tmp_path / "extra.csv"
    table.write_text("min_curve,x,y\n0 0 0 0 -2,3,5\n0 0 0 -1 0,0,0\n")
    monkeypatch.setenv("PC_EXTRA_GENERATORS", str(table))
    monkeypatch.setattr(cq, "_EXTRA_POINTS", None)
    E = pari.ellinit([0, 0, 0, 0, -2])
    assert [int(c) for c in cq.extra_point(pari, E)] == [3, 5]
    assert cq.extra_point(pari, pari.ellinit([0, 0, 0, -1, 0])) is None   # (0,0) is torsion
    assert cq.extra_point(pari, pari.ellinit([0, 0, 0, 1, 1])) is None    # no entry
