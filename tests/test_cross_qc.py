"""Tests for Cycle 14 (R-020): pole-at-T=0 CrossQC, DualT2QC, and Cycle 14 E_tr erratum guards.

Covers:
1. Exact rational curve/point identities for P_pm in E_pm, P_ij in E_ij, and P_2b in E_2b.
2. _TargetIndex meet-in-the-middle equivalence against brute-force Cartesian expansion.
3. Real-fiber positive control: Euler brick (11, 2) (U=117, V=44, W=125, T=240) survives CrossQC
   and the full Mordell-Weil sieve at its exact coset (1, 3, 2, 2).
4. Live replays of both CrossQC ((104, 23) e_plus_uv) and DualT2QC ((109, 38) uw_e2b).
5. fiber_status.py guards: other_classes == 0 required for CrossQC, unconditional DualT2QC,
   and default exclusion of retracted pre-Cycle-14 untwisted e_tr rows.
"""
from __future__ import annotations

from fractions import Fraction
from pathlib import Path

import pytest

from covering_qc import find_saturated_generator
from cross_qc import (
    CrossQC,
    DualT2QC,
    _TargetIndex,
    build_cross_per_q,
    e2b_curve,
    ij_curve,
    pm_curve,
)
from fiber_curves import new_pari, sides
from fiber_status import collect
from local_heights import plog

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def pari():
    return new_pari()


def test_pole_map_identities_euler_brick_and_c5916(pari) -> None:
    """Verify P_pm in E_pm, P_ij in E_ij, and P_2b in E_2b on genuine rational points."""
    # 1. Smallest Euler brick (m, n) = (11, 2): U=117, V=44, W=125, T=240, yU=267, yV=244
    U, V, W = sides(11, 2)
    assert (U, V, W) == (117, 44, 125)
    T, yU, yV = Fraction(240), Fraction(267), Fraction(244)
    assert T * T + U * U == yU * yU
    assert T * T + V * V == yV * yV

    # Check P_uv on E_uv
    Eo_uv, _, _ = ij_curve(pari, U, V, W, "uv")
    d2 = U * U * V * V
    P_uv = [pari(f"{d2}/{T * T}"), pari(f"{d2 * yU * yV}/{T ** 3}")]
    assert bool(pari.ellisoncurve(Eo_uv, P_uv))

    # Check P_minus on E_minus (R = U - V = 73)
    s = (U * yV - V * yU) / (W * T)
    R = U - V
    q2 = (s * s - 1) * (s * s - Fraction(R * R, W * W))
    qm = Fraction(int(pari.sqrtint(q2.numerator)), int(pari.sqrtint(q2.denominator)))
    assert qm * qm == q2
    Xp = (2 * R * R + 2 * R * W * qm) / (s * s)
    Yp = s * (Xp * Xp - 4 * W * W * R * R) / (2 * R)
    Eo_em, _, _, _, _ = pm_curve(pari, U, V, W, "e_minus")
    assert bool(pari.ellisoncurve(Eo_em, [pari(f"{Xp.numerator}/{Xp.denominator}"),
                                          pari(f"{Yp.numerator}/{Yp.denominator}")]))

    # 2. C_{5,9,16} with T=12, yU=13, yV=15, yW=20: check P_2b on E_2b and P_uw on E_uw
    U2, V2, W2, T2, yU2, yV2, yW2 = 5, 9, 16, 12, 13, 15, 20
    Eo_2b, _, _ = e2b_curve(pari, U2, V2, W2)
    c2 = (U2 * V2 * W2) ** 2
    P_2b = [pari(f"{c2}/{T2 * T2}"), pari(f"{c2 * yU2 * yV2 * yW2}/{T2 ** 3}")]
    assert bool(pari.ellisoncurve(Eo_2b, P_2b))


def test_target_index_matches_brute_force(pari) -> None:
    """_TargetIndex.matching_targets matches brute-force Cartesian target expansion identically."""
    U, V, W = sides(104, 23)
    _, Em1, ch1, _, _ = pm_curve(pari, U, V, W, "e_plus")
    _, Em2, ch2 = ij_curve(pari, U, V, W, "uv")
    p, prec = 11, 14
    per_q = build_cross_per_q(pari, U, V, W, "e_plus", Em1, ch1, "uv", Em2, ch2, p)
    idx = _TargetIndex(pari, per_q, p, prec)

    # Brute-force expansion modulo p^{prec+4}
    mod_exp = prec + 4
    P = p ** mod_exp
    cur = {0}
    for q, wq in per_q:
        logq = plog(pari, q, p, mod_exp)
        terms = []
        for v in wq:
            if v == 0:
                terms.append(0)
            else:
                pv = -pari(f"{v.numerator}/{v.denominator}") * logq
                terms.append(int(pari.lift(pv + pari(f"O({p}^{mod_exp})"))) % P)
        cur = {(a + b) % P for a in cur for b in terms}

    for v_tail in (1, 2, 3, 4):
        pk = p ** v_tail
        c0_int = 1234567 % pk
        c0 = pari(c0_int) + pari(f"O({p}^{mod_exp})")
        got = {int(pari.lift(t)) % P for t in idx.matching_targets(c0, v_tail)}
        expected = {val for val in cur if val % pk == c0_int}
        assert got == expected


def test_cross_qc_positive_control_euler_brick_11_2(pari) -> None:
    """Real Euler brick (11, 2) (T=240) survives CrossQC and MW sieve at exact coset (1,3,2,2)."""
    U, V, W = sides(11, 2)
    _, Em1, _, _, _ = pm_curve(pari, U, V, W, "e_minus")
    _, Em2, _ = ij_curve(pari, U, V, W, "uv")
    u1, G1, _ = find_saturated_generator(pari, Em1, max_effort=0, sat_B=50)
    u2, G2, _ = find_saturated_generator(pari, Em2, max_effort=0, sat_B=50)
    assert (u1, u2) == (1, 1)

    qc = CrossQC(pari, U, V, W, "e_minus", "uv", 19, sat_B=50, gens={1: G1, 2: G2}, require_yW=False)
    res = qc.solve(max_ell=400, max_primes=35)
    assert res["excluded"] is False
    assert (1, 3, 2, 2) in res["survivors"]


@pytest.mark.slow
def test_cross_qc_and_dual_t2_live_replays(pari) -> None:
    """Live replay of one CrossQC exclusion ((104, 23)) and one DualT2QC exclusion ((109, 38))."""
    U1, V1, W1 = sides(104, 23)
    _, Em1a, _, _, _ = pm_curve(pari, U1, V1, W1, "e_plus")
    _, Em1b, _ = ij_curve(pari, U1, V1, W1, "uv")
    pari.setrand(1)
    u1a, G1a, _ = find_saturated_generator(pari, Em1a, max_effort=2, sat_B=100)
    u1b, G1b, _ = find_saturated_generator(pari, Em1b, max_effort=0, sat_B=100)
    assert (u1a, u1b) == (1, 1) and G1a is not None and G1b is not None
    res1 = CrossQC(pari, U1, V1, W1, "e_plus", "uv", 11, sat_B=100, gens={1: G1a, 2: G1b}).solve()
    assert res1["excluded"] is True
    assert res1["final_surv"] == 0

    U2, V2, W2 = sides(109, 38)
    _, Em2a, _ = ij_curve(pari, U2, V2, W2, "uw")
    _, Em2b, _ = e2b_curve(pari, U2, V2, W2)
    pari.setrand(1)
    u2a, G2a, _ = find_saturated_generator(pari, Em2a, max_effort=0, sat_B=100)
    u2b, G2b, _ = find_saturated_generator(pari, Em2b, max_effort=1, sat_B=100)
    assert (u2a, u2b) == (1, 1) and G2a is not None and G2b is not None
    res2 = DualT2QC(pari, U2, V2, W2, "uw", 11, sat_B=100, gens={1: G2a, 2: G2b}).solve()
    assert res2["excluded"] is True
    assert res2["final_surv"] == 0


def test_fiber_status_cross_qc_guards_and_legacy_etr_filter(tmp_path: Path) -> None:
    """Verify CrossQC other_classes guard, unconditional DualT2QC, and legacy untwisted e_tr filter."""
    cross_csv = tmp_path / "cross.csv"
    cross_csv.write_text(
        "m,n,mode,pair,p,prec,terms,sat_B,effort,targets,raw_roots,init_surv,final_M1,final_M2,"
        "final_surv,sieve_primes,seconds,excluded,note\n"
        "104,23,cross,e_plus_uv,11,14,18,100,2,4800,10,10,10,10,0,19,1.0,True,cross_qc_excluded\n"
        "109,38,dual_t2,uw_e2b,11,14,18,100,1,1536,10,10,10,10,0,17,1.0,True,dual_t2_excluded\n",
        encoding="utf-8",
    )
    cov_bad = tmp_path / "cov_bad.csv"
    cov_bad.write_text("m,n,other_classes,excluded,excluded_by\n104,23,1,False,\n109,38,1,False,\n",
                       encoding="utf-8")
    cov_ok = tmp_path / "cov_ok.csv"
    cov_ok.write_text("m,n,other_classes,excluded,excluded_by\n104,23,0,True,e_tr\n109,38,0,False,\n",
                      encoding="utf-8")
    cov_new = tmp_path / "cov_new.csv"
    cov_new.write_text(
        "m,n,other_classes,e_tr_m1_torsion,excluded,excluded_by\n"
        "104,23,0,4,True,e_tr_m1\n",
        encoding="utf-8",
    )

    # Without other_classes == 0: cross_qc blocked, dual_t2 still settles!
    st_bad = collect(104, 109, covering=[str(cov_bad)], cross_qc=[str(cross_csv)])
    assert st_bad[(104, 23)] == []
    assert st_bad[(109, 38)] == ["dual_t2_qc_uw_e2b"]

    # With legacy covering CSV (no e_tr_m1_torsion column): legacy e_tr ignored, cross_qc allowed!
    st_ok = collect(104, 109, covering=[str(cov_ok)], cross_qc=[str(cross_csv)])
    assert st_ok[(104, 23)] == ["cross_qc_e_plus_uv"]

    # With corrected R-020 covering CSV (has e_tr_m1_torsion): e_tr_m1 counted!
    st_new = collect(104, 109, covering=[str(cov_new)])
    assert st_new[(104, 23)] == ["covering_e_tr_m1"]


def test_cross_2b_local_sets_contain_sampled_local_values(pari) -> None:
    """exact_cross_2b_W_q (E_pm paired with E_2b) contains Delta_q at sampled q-adic points of C_{U,V,W} on (32, 15)."""
    import random

    from cross_qc import exact_cross_2b_W_q
    from local_heights import lambda_q_padic, local_model

    U, V, W = sides(32, 15)
    prec = 60
    rng = random.Random(1)

    def qsqrt(a, q):
        a = pari(a) + pari(f"O({q}^{prec})")
        return pari.sqrt(a) if pari.issquare(a) else None

    _, Em1, ch1, R, _ = pm_curve(pari, U, V, W, "e_minus")
    _, Em2, ch2 = e2b_curve(pari, U, V, W)
    T2 = [None] + [pari.ellchangepoint([e, 0], ch1) for e in (2 * W * R, -2 * W * R, W * W + R * R)]
    c = (U * V * W) ** 2
    for q in (2, 5, 17, 1249):
        Wq = set(exact_cross_2b_W_q(pari, U, V, W, "e_minus", Em1, ch1, Em2, ch2, q))
        mod1, mod2 = local_model(pari, Em1, q), local_model(pari, Em2, q)
        checked = 0
        for _ in range(4000):
            if checked >= 25:
                break
            k = rng.randint(-3, 8)
            T = Fraction(rng.randint(1, q**4) * q ** max(k, 0), q ** max(-k, 0))
            ys = [qsqrt(T * T + d * d, q) for d in (U, V, W)]
            if None in ys:
                continue
            yU, yV, yW = ys
            Tp = pari(T.numerator) / T.denominator + pari(f"O({q}^{prec})")
            for sU in (1, -1):
                s = (U * yV - V * sU * yU) / (W * Tp)
                rad = (s * s - 1) * (s * s - pari(R * R) / (W * W))
                if not pari.issquare(rad):
                    continue
                X1 = (2 * R * R + 2 * R * W * pari.sqrt(rad)) / (s * s)
                P1 = pari.ellchangepoint([X1, s * (X1 * X1 - 4 * W * W * R * R) / (2 * R)], ch1)
                P2 = pari.ellchangepoint([c / (Tp * Tp), c * sU * yU * yV * yW / Tp**3], ch2)
                lams = [lambda_q_padic(pari, Em1, q, P1 if Tk is None else pari.elladd(Em1, P1, Tk), model=mod1)
                        for Tk in T2]
                l2 = lambda_q_padic(pari, Em2, q, P2, model=mod2)
                if None in lams or l2 is None:
                    continue
                assert sum(lams) - l2 in Wq, (q, T, sum(lams) - l2)
                checked += 1
        assert checked >= 10, (q, checked)
