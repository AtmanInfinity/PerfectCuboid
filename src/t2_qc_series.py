"""Proved root counts for the X = T^2 quadratic Chabauty of src/t2_qc.py (cycle 14's gap, item 2).

T2QC.run_qc counts the p-adic roots of the truncated series rho - tau with pari.polrootspadic and
ignores the omitted tail. This module builds rho on each residue disk that run_qc visits as a BSeries
(src/bseries.py) with a proved lower bound on every coefficient, and replaces the root count by the
proved one of src/covering_qc_series.py, used directly: Strassmann's bound with the proved tail,
verify_roots isolation and refine_for_k for (k1, k2) mod p^2, through _eval_targets_collapsed
(docs/math/t2-qc-root-counts.md). It refuses, and
does not guess, when the precision is short. The disks, the torsion tables, the four sign flips and
the CRT combination are run_qc's; src/t2_qc.py is not changed (the R-019 record pins it).

The disks of C_{U,V,W}: y_U^2 = T^2 + U^2, y_V^2 = T^2 + V^2, y_W^2 = T^2 + W^2 at p = 3 (mod 4):
  affine    T = T0 + p tau, 1 <= T0 <= (p - 1)/2 with T0^2 + U^2, T0^2 + V^2, T0^2 + W^2 squares mod p;
            y_a = y_a(0) sqrt(1 + w_a(tau)) (covering_qc_series.disk_coords), every point R_i reduces
            to a point of E_i(F_p) other than O and the 2-torsion, so lam_and_log applies;
  zero      T = p tau, y_a = a sqrt(1 + (p tau / a)^2): R_i reduces to (0, 0) on uv, uw, vw
            (lam_and_log_w, via 2 R_i) and to (0, U V W) on e2a (lam_and_log);
  infinity  u = 1/T = p tau: R_i lies in the formal group, t(R_i) = tau (p unit + O(tau)), and
            lambda_p(R_1) - lambda_p(R_2) = -2 log(t_1/t_2) - 2 log S_1(t_1) + 2 log S_2(t_2) with
            S = sigma/t on the short model at p; the log tau parts cancel exactly.
On the zero and infinity disks rho is even in tau (T -> -T maps R_uv, R_uw, R_vw to -R and fixes R_2a);
tau = 0 is a known point (the trivial point T = 0, the points at infinity). For a target equal to
rho(0), g = tau^2 H; the double root is removed only after H(0) is shown nonzero, and every root of H
is counted, as on a Weierstrass disk of src/covering_qc_series.py.

    import t2_qc_series as ts
    M1, M2, candidates, meta = ts.run_t2_qc_proved(qc)        # qc a t2_qc.T2QC
"""
import math

import covering_qc_series as cs
from bseries import (
    BSeries,
    compose_small,
    const,
    inv,
    log1p_coeff,
    padic_zero,
    refit_pos,
)
from t2_targets import build_t2_targets


def reset(pari):
    """Set the PARI instance and clear every cache of covering_qc_series and bseries (one fiber's
    settings at a time). Turns covering_qc_series' comparison with the old code off."""
    from bseries import clear_shift_memo

    cs.pari = pari
    cs.COMPARE = False
    for c in (cs._SIGMA, cs._DISK_QC, cs._CURVE_CACHE, cs._TARGETS_CACHE, cs._K_CLASS_CACHE):
        c.clear()
    clear_shift_memo()


def rho_from(l1, L1, l2, L2, c_ht, qc_prec):
    """rho = (lambda_1 - c_1 L_1^2) - (lambda_2 - c_2 L_2^2) plus the error terms for the two values of c
    (covering_qc_series.c_error): lambda from c at precision cs.PREC - 6, c_ht from PARI's height at
    precision qc_prec + 4."""
    rho = (l1 - (L1 * L1).scale(c_ht[1])) - (l2 - (L2 * L2).scale(c_ht[2]))
    D_c = min(cs.PREC - 6, qc_prec + 4)
    return rho + cs.c_error(L1, D_c) + cs.c_error(L2, D_c)


def target_entry(targets, p):
    """The target bookkeeping that covering_qc_series' filters and buckets use."""
    pari = cs.pari
    ent = {"targets": targets, "buckets": {}, "prec_min": None}
    if targets:
        vals = [None if t == 0 else int(pari.valuation(t, p)) for t in targets]
        ent["all_int"] = all(v is None or v >= 0 for v in vals)
        precs = [int(pari.padicprec(t, p)) if str(pari.type(t)) == "t_PADIC" else 10**9 for t in targets]
        ent["prec_min"], ent["precs"] = min(precs), precs
    return ent


def proved_k_pairs(p, rho, Ls, logGs, targets, even_at_zero=False):
    """One entry per target considered: {"k_pairs", "bound", "classes", "message", ...}. Targets that
    covering_qc_series._filter_targets proves to have Strassmann bound 0 are left out (they have no root).
    An entry with classes None or bound None is unproved."""
    if not targets:
        return []
    ent = target_entry(targets, p)
    if len(targets) > 16 and ent.get("all_int", False):
        return cs._eval_targets_collapsed(p, rho, Ls, logGs, cs._filter_targets(p, rho, ent), ent,
                                          is_weierstrass=even_at_zero)
    return cs._eval_targets_collapsed(p, rho, Ls, logGs, targets, {**ent, "prec_min": 0},
                                      is_weierstrass=even_at_zero)


def all_proved(res):
    return all(t["classes"] is not None and t["bound"] is not None for t in res["targets"])


def with_tiers(tiers, build):
    """Run build() at each (terms, prec) of tiers in turn (cs.configure) and return the first result in
    which every target is proved; a check that fails at one tier moves on to the next. build may return
    (res, extra...) with res = {"targets": ...}. If no tier proves everything, the last result (or the
    last error) is returned (or raised), so the caller sees the unproved targets."""
    last = None
    for n_terms, prec in tiers:
        cs.configure(cs.pari, n_terms, prec)
        try:
            out = build()
        except (ValueError, AssertionError) as e:
            last = e
            continue
        if all_proved(out[0] if isinstance(out, tuple) else out):
            return out
        last = out
    if isinstance(last, Exception):
        raise last
    return last


def sqrt_unit_series(p, f, r0=None):
    """sqrt(f) for a BSeries f whose constant term is a p-adic unit: r0 sqrt(1 + w), w = f/f(0) - 1,
    r0 = PARI's square root of f(0) (or the exact r0 given, with r0^2 = f(0))."""
    from bseries import BSeries, padic_zero, sqrt1p_coeff

    pari = cs.pari
    f0 = f.c[0]
    if int(pari.valuation(f0, p)) != 0:
        raise ValueError("sqrt_unit_series: constant term not a unit")
    w = BSeries(pari, p, [pari(0)] + [f.c[k] / f0 for k in range(1, f.N)], f.s, f.b, f.e)
    if r0 is None:
        r0 = pari.sqrt(pari(f0) + padic_zero(pari, p, cs.PREC))
    elif r0 * r0 != f0:
        raise ValueError("sqrt_unit_series: r0^2 != f(0)")
    return w.compose_unit_series(sqrt1p_coeff(pari, p), a_e=0).scale(r0)


_AFFINE_TIERS = ((12, 24), (18, 30))
_SPECIAL_TIERS = ((24, 30), (40, 40))


def _y_series(name, T, yU, yV, yW):
    if name == "uv":
        return T * yU * yV
    if name == "uw":
        return T * yU * yW
    if name == "vw":
        return T * yV * yW
    if name == "e2a":
        return yU * yV * yW
    raise ValueError(name)


def _disk_ys(p, U, V, W, T, exact0):
    """y_U, y_V, y_W as BSeries in tau: y_a = sqrt(T^2 + a^2) with y_a(0) PARI's p-adic square root of
    T(0)^2 + a^2, or the exact a on the zero disk (exact0, T(0) = 0)."""
    T2 = T * T
    return [sqrt_unit_series(p, T2 + const(cs.pari, p, a * a, cs.N, cs.PREC), cs.pari(a) if exact0 else None)
            for a in (U, V, W)]


def _const_point_red(qc, i, qx, qy):
    """The reduction mod p of the disk's point at tau = 0 (constant terms on the minimal model)."""
    from qc_common import reduce_point
    return reduce_point(cs.pari, [qx.c[0], qy.c[0]], qc.p)


def _rho(qc, l1, L1, l2, L2):
    return rho_from(l1, L1, l2, L2, qc.c_ht, qc.prec)


def _eval_all(qc, rho, Ls, targets, special):
    return proved_k_pairs(qc.p, rho, Ls, (qc.logG[1], qc.logG[2]), targets, even_at_zero=special)


def affine_disk(qc, T0, targets):
    """Proved root classes and k pairs on the disk T = T0 + p tau. Returns (res, P1_0, P2_0)."""
    pari, p, PREC, N = cs.pari, qc.p, cs.PREC, cs.N
    T = BSeries(pari, p, [pari(T0) + padic_zero(pari, p, PREC), pari(p) + padic_zero(pari, p, PREC)]
                + [pari(0)] * (N - 2), 1, 0)
    yU, yV, yW = _disk_ys(p, qc.U, qc.V, qc.W, T, exact0=False)
    X = T * T
    pts, lams = {}, {}
    for i in (1, 2):
        qx, qy = cs.change_point(pari, p, X, _y_series(qc.names[i], T, yU, yV, yW), qc.ch[i], PREC)
        pts[i] = _const_point_red(qc, i, qx, qy)
        lams[i] = cs.lam_and_log(p, qc.Em[i], qx, qy)
    (l1, L1), (l2, L2) = lams[1], lams[2]
    rho = _rho(qc, l1, L1, l2, L2)
    return {"targets": _eval_all(qc, rho, (L1, L2), targets, False), "rho": rho}, pts[1], pts[2]


def zero_disk(qc, targets):
    """Proved root classes and k pairs on the disk T = p tau (tau = 0: the trivial point)."""
    pari, p, PREC, N = cs.pari, qc.p, cs.PREC, cs.N
    T = BSeries(pari, p, [pari(0), pari(p) + padic_zero(pari, p, PREC)] + [pari(0)] * (N - 2), 1, 0)
    yU, yV, yW = _disk_ys(p, qc.U, qc.V, qc.W, T, exact0=True)
    X = T * T
    lams = {}
    for i in (1, 2):
        qx, qy = cs.change_point(pari, p, X, _y_series(qc.names[i], T, yU, yV, yW), qc.ch[i], PREC)
        if qc.names[i] == "e2a":
            lams[i] = cs.lam_and_log(p, qc.Em[i], qx, qy)
        else:
            lams[i] = cs.lam_and_log_w(p, qc.Em[i], qx, qy)[:2]
    (l1, L1), (l2, L2) = lams[1], lams[2]
    rho = _rho(qc, l1, L1, l2, L2)
    return {"targets": _eval_all(qc, rho, (L1, L2), targets, True), "rho": rho}


def _compose_change(v1, v2):
    """The change [u, r, s, t] equal to v1 followed by v2 (PARI's ellchangecurve convention)."""
    u1, r1, s1, t1 = v1
    u2, r2, s2, t2 = v2
    return [u1 * u2, r1 + u1**2 * r2, s1 + u1 * s2, t1 + u1**2 * s1 * r2 + u1**3 * t2]


def _t_infinity(qc, i, tau_p, rs):
    """(num, den, Es, ch) with t = num/den the formal parameter of R_i on the short model at p:
    X = 1/w^2, Y = prod r_a / w^3 (w = p tau) on the original model, then the change ch to the
    short model: t = -u w (1 - r w^2) / (prod r_a - s w (1 - r w^2) - t w^3)."""
    pari, p, PREC, N = cs.pari, qc.p, cs.PREC, cs.N
    Es, ch_s = cs.short_model(qc.Em[i])
    ch = _compose_change([qc.ch[i][j] for j in range(4)], [ch_s[j] for j in range(4)])
    if pari.ellchangecurve(qc.E_orig[i], pari(ch))[:5] != Es[:5]:
        raise AssertionError("composed change does not give the short model")
    u, r, s, t = (pari(x) for x in ch)
    if int(pari.valuation(u, p)) != 0 or any(pari.denominator(x) % p == 0 for x in (r, s, t)):
        raise ValueError("model change not p-integral with a unit scale")
    rU, rV, rW = rs
    prod = {"uv": rU * rV, "uw": rU * rW, "vw": rV * rW, "e2a": rU * rV * rW}[qc.names[i]]
    w = tau_p
    one = const(pari, p, 1, N, PREC)
    A = one - (w * w).scale(r)
    num = (w * A).scale(-u)
    den = prod - (w * A).scale(s) - (w * w * w).scale(t)
    return num, den, A, u, Es


def infinity_disk(qc, targets):
    """Proved root classes and k pairs on the disk u = 1/T = p tau (tau = 0: the points at infinity)."""
    pari, p, PREC, N = cs.pari, qc.p, cs.PREC, cs.N
    w = BSeries(pari, p, [pari(0), pari(p) + padic_zero(pari, p, PREC)] + [pari(0)] * (N - 2), 1, 0)
    one = const(pari, p, 1, N, PREC)
    rs = [sqrt_unit_series(p, one + (w * w).scale(a * a), pari(1)) for a in (qc.U, qc.V, qc.W)]
    parts = {}
    for i in (1, 2):
        num, den, A, u, Es = _t_infinity(qc, i, w, rs)
        _ = cs._curve_data(qc.Em[i], p)             # runs check_c_models once per curve
        t = num * inv(den)
        if t.c[0] != 0 or int(pari.valuation(t.c[1], p)) != 1:
            raise ValueError("t(R) is not p tau (unit + O(tau)) at infinity")
        Sser = cs._sigma_over_t(Es, p)
        tsmall = refit_pos(t)
        eps = cs.sigma_envelope(p, PREC - 6)
        S1 = compose_small(tsmall, lambda n, S=Sser: S.polcoef(n), a_e=0, drop_constant=True, n_avail=cs.NT - 1,
                           a_s=-eps)
        logS = compose_small(S1, log1p_coeff(pari, p))
        FL = pari.ellformallog(Es, cs.NT, "t")
        L = compose_small(tsmall, lambda n, F=FL: F.polcoef(n), a_e=1, n_avail=cs.NT - 1)
        parts[i] = (A, u, den, logS, L)
    A1, u1, den1, logS1, L1 = parts[1]
    A2, u2, den2, logS2, L2 = parts[2]
    # t_1 / t_2 = (u_1 A_1 den_2) / (u_2 A_2 den_1): a unit series (the factors p tau cancel exactly)
    ratio = (A1 * den2 * inv(A2 * den1)).scale(u1 / u2)
    lam_diff = (cs.log_unit(p, ratio) + logS1 - logS2).scale(-2)
    rho = lam_diff - (L1 * L1).scale(qc.c_ht[1]) + (L2 * L2).scale(qc.c_ht[2])
    D_c = min(PREC - 6, qc.prec + 4)
    rho = rho + cs.c_error(L1, D_c) + cs.c_error(L2, D_c)
    return {"targets": _eval_all(qc, rho, (L1, L2), targets, True), "rho": rho}


def run_t2_qc_proved(qc, affine_tiers=_AFFINE_TIERS, special_tiers=_SPECIAL_TIERS):
    """T2QC.run_qc with the root handling replaced by proved counts. Returns (M1, M2, candidates, meta)
    for t2_qc.t2_mw_sieve; raises ValueError when some target has no proved root count."""
    from covering_qc import _crt_combine
    from qc_common import mw_tables

    pari = qc.pari
    previous = cs.COMPARE
    reset(pari)                       # the caller's PARI instance; caches cleared
    try:
        p = qc.p
        if p <= 3:
            raise ValueError("p must be > 3 (short model, Mazur-Tate sigma)")
        U, V, W = qc.U, qc.V, qc.W
        targets, _ = build_t2_targets(pari, U, V, W, qc.names[1], qc.Em[1], qc.ch[1], qc.names[2], qc.Em[2],
                                      qc.ch[2], p, qc.prec, is_pythagorean=qc.is_pythagorean)
        Ep = {i: pari.ellinit(qc.Em[i], p) for i in (1, 2)}
        red_pt, ord_Gp, pt_to_kt = mw_tables(pari, Ep, qc.G, qc.tors, p)
        pe = p * p
        M1, M2 = math.lcm(pe, ord_Gp[1]), math.lcm(pe, ord_Gp[2])
        candidates = set()
        unproved = 0
        n_roots = 0

        def add_4signs(a1, t1, a2, t2):
            na1, nt1 = (-a1) % M1, qc.tors_neg[1][t1]
            na2, nt2 = (-a2) % M2, qc.tors_neg[2][t2]
            candidates.update({(a1 % M1, t1, a2 % M2, t2), (a1 % M1, t1, na2, nt2),
                               (na1, nt1, a2 % M2, t2), (na1, nt1, na2, nt2)})

        def collect(res, P1_0, P2_0):
            nonlocal unproved, n_roots
            kt1, kt2 = pt_to_kt[1].get(str(P1_0), []), pt_to_kt[2].get(str(P2_0), [])
            for t in res["targets"]:
                if t["classes"] is None or t["bound"] is None:
                    unproved += 1
                    continue
                n_roots += len(t["k_pairs"])
                if not kt1 or not kt2:
                    continue
                for k1, k2 in t["k_pairs"]:
                    if k1 is None or k2 is None:
                        continue
                    for a1, t1 in _crt_combine(k1 % pe, pe, kt1, ord_Gp[1], M1):
                        for a2, t2 in _crt_combine(k2 % pe, pe, kt2, ord_Gp[2], M2):
                            add_4signs(a1, t1, a2, t2)

        disks = 0
        for T0 in range(1, (p - 1) // 2 + 1):
            t2 = (T0 * T0) % p
            if any(pari.kronecker((t2 + a * a) % p, p) != 1 for a in (U, V, W)):
                continue
            # the reductions of R_i do not depend on the tier: skip disks run_qc skips before any series
            res, P1_0, P2_0 = with_tiers(affine_tiers, lambda T0=T0: affine_disk(qc, T0, targets))
            collect(res, P1_0, P2_0)
            disks += 1
        P1_0 = red_pt(1, pari.ellchangepoint([0, 0 if qc.names[1] != "e2a" else U * V * W], qc.ch[1]))
        P2_0 = red_pt(2, pari.ellchangepoint([0, 0 if qc.names[2] != "e2a" else U * V * W], qc.ch[2]))
        if pt_to_kt[1].get(str(P1_0)) and pt_to_kt[2].get(str(P2_0)):
            collect(with_tiers(special_tiers, lambda: zero_disk(qc, targets)), P1_0, P2_0)
            disks += 1
        collect(with_tiers(special_tiers, lambda: infinity_disk(qc, targets)), pari("[0]"), pari("[0]"))
        disks += 1
        if unproved:
            raise ValueError(f"{unproved} targets without a proved root count")
        return M1, M2, candidates, {"targets": len(targets), "raw_roots": n_roots, "ord_Gp": ord_Gp, "disks": disks}
    finally:
        cs.COMPARE = previous

