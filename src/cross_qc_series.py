"""Proved root counts for the pole-at-T=0 quadratic Chabauty of src/cross_qc.py (CrossQC, DualT2QC).

CrossQC.run_qc and DualT2QC.run_qc count the p-adic roots of the truncated series rho - tau with
pari.polrootspadic and ignore the omitted tail (cycle 14's gap, item 2). This module builds rho on
every residue disk they visit as a BSeries with a proved envelope and counts roots with the proved
Strassmann bound, verify_roots and refine_for_k of src/covering_qc_series.py, as src/t2_qc_series.py
does for t2_qc (docs/math/cross-qc-root-counts.md). It refuses (raises) rather than guesses. The disks,
the torsion tables, the four sign flips, the lists of reductions and the CRT combination are run_qc's;
src/cross_qc.py is not changed.

Points with a pole at tau = 0 are handled through A = 1/X and B = Y/X^2 on the original model, written
A = tau^2 a and B = tau b with a, b series built by exact algebra (no division by tau of a computed
series): then t = tau tt on the short model at p, lambda_p = -2 (log tau + log tt + log S(t)), and the
log tau cancels between the two curves of the pair (one pole on each side). The 2-torsion translates
of such a point are computed by the exact addition formula on Y^2 = (X - e_1)(X - e_2)(X - e_3); they
reduce to the 2-torsion points, where covering_qc_series.lam_and_log_w applies.

    import cross_qc_series as xs
    M1, M2, candidates, meta = xs.run_cross_qc_proved(qc)     # qc a cross_qc.CrossQC or DualT2QC
"""
import math

import covering_qc_series as cs
import t2_qc_series as ts
from bseries import (
    BSeries,
    compose_small,
    const,
    inv,
    log1p_coeff,
    padic_zero,
    refit_pos,
)

_AFFINE_TIERS = ((12, 24), (18, 30))
_SPECIAL_TIERS = ((24, 30), (40, 40))


_P = None          # the prime of the run in progress (set by run_cross_qc_proved)


def _c(a):
    return const(cs.pari, _P, a, cs.N, cs.PREC)


def _red(qc, i, P):
    """P (a constant point on curve i's minimal model) reduced mod p, as run_qc's tables key it."""
    from qc_common import reduce_point
    return reduce_point(cs.pari, P, qc.p)


def tau_mul(f):
    """tau * f: g_k = f_(k-1). ord(g_k) >= s (k - 1) + b - e flog(k - 1) >= s k + (b - s) - e flog(k)."""
    pari = f.pari
    return BSeries(pari, f.p, [pari(0)] + list(f.c[:-1]), f.s, f.b - f.s, f.e)


def _unit(p, f, what):
    if f.c[0] == 0 or int(cs.pari.valuation(f.c[0], p)) != 0:
        raise ValueError(f"{what}: not a unit at tau = 0 (disk not supported)")


def _filter_level(p, rho):
    """The largest k <= 4 with every coefficient of rho of index >= 1 (head and proved tail) and the
    precision of rho(0) at least k: a target t with t != rho(0) mod p^k then has Strassmann bound 0."""
    pari = cs.pari
    vals = rho.head_vals()
    lows = []
    for k in range(1, rho.N):
        lows.append(vals[k] if vals[k] is not None else int(pari.padicprec(rho.c[k], p)))
    tail = rho.env_min_from(rho.N) if rho.e else rho.s * rho.N + rho.b
    lows.append(math.floor(tail))
    c0 = rho.c[0]
    lows.append(int(pari.padicprec(c0, p)) if str(pari.type(c0)) == "t_PADIC" else 10**9)
    return max(0, min(4, min(lows)))


def _eval(qc, target_idx, rho, Ls, special):
    k = _filter_level(qc.p, rho)
    targets = target_idx.matching_targets(rho.c[0], k)
    return {"targets": ts.proved_k_pairs(qc.p, rho, Ls, (qc.logG[1], qc.logG[2]), targets, even_at_zero=special),
            "rho": rho}


def _rho(qc, lam_diff, L1, L2, w1):
    """(lam_diff - w1 c_1 L_1^2 + c_2 L_2^2) plus the errors for the two values of c (w1 = 4 for the
    4-translate sum: the shift delta z^2 of each translate adds to 4 delta L_1^2)."""
    rho = lam_diff - (L1 * L1).scale(w1 * qc.c_ht[1]) + (L2 * L2).scale(qc.c_ht[2])
    D_c = min(cs.PREC - 6, qc.prec + 4)
    root = {1: 1, 4: 2}[w1]
    return rho + cs.c_error(L1.scale(root), D_c) + cs.c_error(L2, D_c)


# ---------- points ------------------------------------------------------------------------------

def _affine_lam(qc, i, X, Y):
    """lambda_p and log of the point (X, Y) (original model) of curve i on a disk where it reduces to a
    point that is neither O nor 2-torsion."""
    pari, p = cs.pari, qc.p
    qx, qy = cs.change_point(pari, p, X, Y, qc.ch[i], cs.PREC)
    return cs.lam_and_log(p, qc.Em[i], qx, qy), _red(qc, i, [qx.c[0], qy.c[0]])


def _two_tors_lam(qc, i, X, Y):
    """lambda_p and log of (X, Y) (original model) reducing to a nonzero 2-torsion point."""
    pari, p = cs.pari, qc.p
    qx, qy = cs.change_point(pari, p, X, Y, qc.ch[i], cs.PREC)
    return cs.lam_and_log_w(p, qc.Em[i], qx, qy)[:2]


def _formal(qc, i, alpha, beta):
    """For a point with A = 1/X = p^2 tau^2 alpha and B = Y/X^2 = p tau beta on the original model of
    curve i (alpha, beta series, beta(0) a unit): (tt, logS, L) with t = p tau tt on the short model at
    p (tt(0) a unit), logS = log S(t) and L = log(t). With [u, r, s, t] the change to the short model,
    t = -u A (1 - r A) / (B - s A (1 - r A) - t A^2), and the factors p tau are taken out exactly."""
    pari, p = cs.pari, qc.p
    Es, ch_s = cs.short_model(qc.Em[i])
    ch = ts._compose_change([qc.ch[i][j] for j in range(4)], [ch_s[j] for j in range(4)])
    if pari.ellchangecurve(qc.E_orig[i], pari(ch))[:5] != Es[:5]:
        raise AssertionError("composed change does not give the short model")
    u, r, s, t = (pari(x) for x in ch)
    if int(pari.valuation(u, p)) != 0 or any(pari.denominator(x) % p == 0 for x in (r, s, t)):
        raise ValueError("model change not p-integral with a unit scale")
    _ = cs._curve_data(qc.Em[i], p)                  # check_c_models once per curve
    _unit(p, beta, "B/(p tau)")
    A = tau_mul(tau_mul(alpha.scale(p * p)))
    g = alpha * (_c(1) - A.scale(r))
    den = beta - tau_mul(g).scale(s * p) - tau_mul(tau_mul(tau_mul(alpha * alpha))).scale(t * p**3)
    _unit(p, den, "denominator of t")
    tt = (g * inv(den)).scale(-u)
    _unit(p, tt, "t/(p tau)")
    tfull = tau_mul(tt.scale(p))
    S = cs._sigma_over_t(Es, p)
    tsmall = refit_pos(tfull)
    eps = cs.sigma_envelope(p, cs.PREC - 6)
    S1 = compose_small(tsmall, lambda n: S.polcoef(n), a_e=0, drop_constant=True, n_avail=cs.NT - 1, a_s=-eps)
    logS = compose_small(S1, log1p_coeff(pari, p))
    FL = pari.ellformallog(Es, cs.NT, "t")
    L = compose_small(tsmall, lambda n: FL.polcoef(n), a_e=1, n_avail=cs.NT - 1)
    return tt, logS, L


def _log_ratio(p, tt1, tt2):
    """log(tt1/tt2) for unit series: the log of t_1/t_2, the factors p tau having cancelled."""
    return cs.log_unit(p, tt1 * inv(tt2))


def _translate(e, others, A, B):
    """(X, Y) of P + (e, 0) from A = 1/X(P), B = Y(P)/X(P)^2 (exact addition of a 2-torsion point on
    Y^2 = prod (X - e_k)): X' = e + n A/(1 - e A), Y' = -n B/(1 - e A)^2, n = (e - e')(e - e'')."""
    n = (e - others[0]) * (e - others[1])
    d = inv(_c(1) - A.scale(e))
    return _c(e) + (A * d).scale(n), (B * d * d).scale(-n)


def _translate_affine(e, others, X, Y):
    """(X, Y) of P + (e, 0) for an affine point P with X - e a unit: X' = e + n/(X - e), Y' = -n Y/(X - e)^2."""
    n = (e - others[0]) * (e - others[1])
    d = inv(X - _c(e))
    return _c(e) + d.scale(n), (Y * d * d).scale(-n)


# ---------- disks of CrossQC -------------------------------------------------------------------

def _roots_pm(qc):
    R, W = qc.R, qc.W
    return (2 * W * R, -2 * W * R, W * W + R * R)


def _pm_point(qc, s, q):
    """(X, Y) on E_pm's original model from s, q (affine branch: s a unit)."""
    R, W = qc.R, qc.W
    _unit(qc.p, s, "s")
    i_s = inv(s)
    X = (_c(2 * R * R) + q.scale(2 * R * W)) * i_s * i_s
    Y = (s * (X * X - _c(4 * W * W * R * R))).scale(cs.pari(1) / (2 * R))
    return X, Y


def _s4_affine(qc, X, Y):
    """Sum of lambda_p over the four 2-torsion translates of an affine point (X, Y) of E_pm (not reducing
    to 2-torsion) and the log."""
    p = qc.p
    _unit(p, Y, "Y(P_pm)")
    roots = _roots_pm(qc)
    (l0, L0), _ = _affine_lam(qc, 1, X, Y)
    total = l0
    for k in range(3):
        Xk, Yk = _translate_affine(roots[k], [roots[j] for j in range(3) if j != k], X, Y)
        (lk, _), _ = _affine_lam(qc, 1, Xk, Yk)
        total = total + lk
    return total, L0


def _pair_point(qc, T, ys, inv_T):
    """P_ij = (d^2 / T^2, d^2 y_i y_j / T^3) (or E_2b's) on the original model of curve 2."""
    yU, yV, yW = ys
    if qc.ij == "e2b":
        c = (qc.U * qc.V * qc.W) ** 2
        return (inv_T * inv_T).scale(c), (yU * yV * yW * inv_T * inv_T * inv_T).scale(c)
    yi = yU if qc.ij[0] == "u" else yV
    yj = yV if qc.ij[1] == "v" else yW
    d2 = (qc.di * qc.dj) ** 2
    return (inv_T * inv_T).scale(d2), (yi * yj * inv_T * inv_T * inv_T).scale(d2)


def cross_affine_disk(qc, T0, target_idx):
    pari, p, PREC, N = cs.pari, qc.p, cs.PREC, cs.N
    T = BSeries(pari, p, [pari(T0) + padic_zero(pari, p, PREC), pari(p) + padic_zero(pari, p, PREC)]
                + [pari(0)] * (N - 2), 1, 0)
    T2 = T * T
    ys = [ts.sqrt_unit_series(p, T2 + _c(a * a)) for a in (qc.U, qc.V)]
    ys.append(ts.sqrt_unit_series(p, T2 + _c(qc.W * qc.W)) if qc.require_yW else None)
    iT = inv(T)
    X2, Y2 = _pair_point(qc, T, ys, iT)
    (l2, L2), red2 = _affine_lam(qc, 2, X2, Y2)
    out = []
    U, V, W, R = qc.U, qc.V, qc.W, qc.R
    for sgn in (1, -1):
        s = (ys[1].scale(U * sgn) - ys[0].scale(V)) * iT.scale(pari(1) / W)
        rhs = (s * s - _c(1)) * (s * s - _c(pari(R * R) / (W * W)))
        rhs0 = int(pari.lift(rhs.c[0] + padic_zero(pari, p, 1))) % p
        if pari.kronecker(rhs0, p) != 1:
            continue
        q = ts.sqrt_unit_series(p, rhs)
        X1, Y1 = _pm_point(qc, s, q)
        s4, L1 = _s4_affine(qc, X1, Y1)
        rho = _rho(qc, s4 - l2, L1, L2, 4)
        out.append((_eval(qc, target_idx, rho, (L1, L2), False), _red_list_affine(qc, X1, Y1), red2))
    return out


def _red_list_affine(qc, X, Y):
    """[P(0), P(0) + T_3] reduced on the minimal model (as run_qc lists them)."""
    pari = cs.pari
    P = pari.ellchangepoint([X.c[0], Y.c[0]], qc.ch[1])
    Q = pari.elladd(qc.Em[1], P, qc.T2_pm_m[3])
    return [_red(qc, 1, P), _red(qc, 1, Q)]


def _zero_ys(qc, T):
    out = []
    for a in (qc.U, qc.V, qc.W):
        out.append(ts.sqrt_unit_series(qc.p, T * T + _c(a * a), cs.pari(a)))
    return out


def _pair_formal_zero(qc, ys):
    """(alpha, beta) of P_ij (or P_2b) on the zero disk: A = T^2/d^2 = p^2 tau^2 / d^2, B = T y_i y_j / d^2."""
    yU, yV, yW = ys
    if qc.ij == "e2b":
        c = (qc.U * qc.V * qc.W) ** 2
        return _c(cs.pari(1) / c), (yU * yV * yW).scale(cs.pari(1) / c)
    yi = yU if qc.ij[0] == "u" else yV
    yj = yV if qc.ij[1] == "v" else yW
    d2 = (qc.di * qc.dj) ** 2
    return _c(cs.pari(1) / d2), (yi * yj).scale(cs.pari(1) / d2)


def cross_zero_disks(qc, target_idx):
    """Branches 2a (s = O(T): P_pm in the formal group) and 2b (1/s = O(T): P_pm + T_1 in it)."""
    pari, p, PREC, N = cs.pari, qc.p, cs.PREC, cs.N
    U, V, W, R = qc.U, qc.V, qc.W, qc.R
    T = BSeries(pari, p, [pari(0), pari(p) + padic_zero(pari, p, PREC)] + [pari(0)] * (N - 2), 1, 0)
    ys = _zero_ys(qc, T)
    yU, yV = ys[0], ys[1]
    a2, b2 = _pair_formal_zero(qc, ys)
    tt2, logS2, L2 = _formal(qc, 2, a2, b2)
    roots = _roots_pm(qc)
    plus = yV.scale(U) + yU.scale(V)                 # U y_V + V y_U, = 2UV at tau = 0
    _unit(p, plus, "U y_V + V y_U")
    i_plus = inv(plus)
    res = []
    # 2a: s = T (U^2 - V^2) / (W (U y_V + V y_U)) = tau s1
    sig1 = i_plus.scale(pari(U * U - V * V) / W)          # s = p tau sig1
    s1 = sig1.scale(p)
    s = tau_mul(s1)
    f = (_c(1) - s * s) * (_c(1) - (s * s).scale(pari(W * W) / (R * R)))
    q = ts.sqrt_unit_series(p, f, pari(1)).scale(pari(R) / W)
    alpha1 = sig1 * sig1 * inv((_c(R) + q.scale(W)).scale(2 * R))      # A = p^2 tau^2 alpha1
    A = tau_mul(tau_mul(alpha1.scale(p * p)))
    beta1 = (sig1 * (_c(1) - (A * A).scale(4 * W * W * R * R))).scale(pari(1) / (2 * R))   # B = p tau beta1
    B = tau_mul(beta1.scale(p))
    tt1, logS1, L1 = _formal(qc, 1, alpha1, beta1)
    s4_rest = None
    for k in range(3):
        Xk, Yk = _translate(roots[k], [roots[j] for j in range(3) if j != k], A, B)
        lk = _two_tors_lam(qc, 1, Xk, Yk)[0]
        s4_rest = lk if s4_rest is None else s4_rest + lk
    lam = (_log_ratio(p, tt1, tt2) + logS1 - logS2).scale(-2) + s4_rest
    rho = _rho(qc, lam, L1, L2, 4)
    res.append((_eval(qc, target_idx, rho, (L1, L2), True), [pari("[0]"), _red(qc, 1, qc.T2_pm_m[3])],
                pari("[0]")))
    # 2b: w = W T / (-(U y_V + V y_U)) = tau w1; Q = P_b + T_1 in the formal group
    om = i_plus.scale(pari(-W))                             # w = p tau om
    w1 = om.scale(p)
    w = tau_mul(w1)
    w2 = w * w
    qw = ts.sqrt_unit_series(p, (_c(1) - w2) * (_c(1) - w2.scale(pari(R * R) / (W * W))), pari(1))
    D = _c(2 * R * R) + ((_c(-1 - pari(R * R) / (W * W)) + w2.scale(pari(R * R) / (W * W)))
                         * inv(qw + _c(1))).scale(2 * R * W)
    _unit(p, D, "D")
    e1 = roots[0]
    n1 = (roots[0] - roots[1]) * (roots[0] - roots[2])
    Xb_plus_e1 = w2 * D + _c(2 * e1)
    den = inv(_c(n1) + (w2 * D).scale(e1))
    alq = om * om * D * den                                  # A_q = p^2 tau^2 alq
    beq = (Xb_plus_e1 * om * D * den * den).scale(pari(-n1) / (2 * R))   # B_q = p tau beq
    Aq, Bq = tau_mul(tau_mul(alq.scale(p * p))), tau_mul(beq.scale(p))
    ttq, logSq, Lq = _formal(qc, 1, alq, beq)
    s4_rest = None
    for k in range(3):
        Xk, Yk = _translate(roots[k], [roots[j] for j in range(3) if j != k], Aq, Bq)
        lk = _two_tors_lam(qc, 1, Xk, Yk)[0]
        s4_rest = lk if s4_rest is None else s4_rest + lk
    lam = (_log_ratio(p, ttq, tt2) + logSq - logS2).scale(-2) + s4_rest
    rho = _rho(qc, lam, Lq, L2, 4)
    res.append((_eval(qc, target_idx, rho, (Lq, L2), True),
                [_red(qc, 1, qc.T2_pm_m[1]), _red(qc, 1, qc.T2_pm_m[2])], pari("[0]")))
    return res


def cross_infinity_disk(qc, target_idx):
    """u = 1/T = p tau (only when 2 is a square mod p)."""
    pari, p, PREC, N = cs.pari, qc.p, cs.PREC, cs.N
    U, V, W, R = qc.U, qc.V, qc.W, qc.R
    u = BSeries(pari, p, [pari(0), pari(p) + padic_zero(pari, p, PREC)] + [pari(0)] * (N - 2), 1, 0)
    u2 = u * u
    r = {a: ts.sqrt_unit_series(p, _c(1) + u2.scale(a * a), pari(1)) for a in (U, V, W)}
    if qc.ij == "e2b":
        c = (U * V * W) ** 2
        (l2, L2), red2 = _affine_lam(qc, 2, u2.scale(c), (r[U] * r[V] * r[W]).scale(c))
    else:
        ri = r[U] if qc.ij[0] == "u" else r[V]
        rj = r[V] if qc.ij[1] == "v" else r[W]
        d2 = (qc.di * qc.dj) ** 2
        l2, L2 = _two_tors_lam(qc, 2, u2.scale(d2), (ri * rj * u).scale(d2))
        red2 = _red(qc, 2, pari.ellchangepoint([0, 0], qc.ch[2]))
    out = []
    for sgn in (1, -1):
        s = (r[V].scale(U * sgn) - r[U].scale(V)).scale(pari(1) / W)
        s0 = pari(U * sgn - V) / W
        if s0 * s0 == pari(R * R) / (W * W):
            # s^2 - (R/W)^2 = u^2 sig (s + s0), sig = (U sgn V^2 / (r_V + 1) - V U^2 / (r_U + 1)) / W, exactly
            sig = (inv(r[V] + _c(1)).scale(U * sgn * V * V) - inv(r[U] + _c(1)).scale(V * U * U)).scale(pari(1) / W)
            inner = (s * s - _c(1)) * sig * (s + _c(s0))
            if not pari.issquare(inner.c[0]):
                continue
            if int(pari.valuation(inner.c[0], p)) != 0:
                raise ValueError("infinity disk: inner not a unit (not supported)")
            q = u * ts.sqrt_unit_series(p, inner)
        else:
            rad = (s * s - _c(1)) * (s * s - _c(pari(R * R) / (W * W)))
            if not pari.issquare(rad.c[0]):
                continue
            if int(pari.valuation(rad.c[0], p)) != 0:
                raise ValueError("infinity disk: radicand not a unit (not supported)")
            q = ts.sqrt_unit_series(p, rad)
        X1, Y1 = _pm_point(qc, s, q)
        s4, L1 = _s4_affine(qc, X1, Y1)
        rho = _rho(qc, s4 - l2, L1, L2, 4)
        out.append((_eval(qc, target_idx, rho, (L1, L2), True), _red_list_affine(qc, X1, Y1), red2))
    return out


# ---------- disks of DualT2QC ------------------------------------------------------------------

def _dual_points(qc, ys, iT):
    yU, yV, yW = ys
    yi = yU if qc.ij[0] == "u" else yV
    yj = yV if qc.ij[1] == "v" else yW
    d2 = (qc.di * qc.dj) ** 2
    c2 = (qc.U * qc.V * qc.W) ** 2
    i2 = iT * iT
    return ((i2.scale(d2), (yi * yj * i2 * iT).scale(d2)), (i2.scale(c2), (yU * yV * yW * i2 * iT).scale(c2)))


def dual_affine_disk(qc, T0, target_idx):
    pari, p, PREC, N = cs.pari, qc.p, cs.PREC, cs.N
    T = BSeries(pari, p, [pari(T0) + padic_zero(pari, p, PREC), pari(p) + padic_zero(pari, p, PREC)]
                + [pari(0)] * (N - 2), 1, 0)
    T2 = T * T
    ys = [ts.sqrt_unit_series(p, T2 + _c(a * a)) for a in (qc.U, qc.V, qc.W)]
    (X1, Y1), (X2, Y2) = _dual_points(qc, ys, inv(T))
    (l1, L1), red1 = _affine_lam(qc, 1, X1, Y1)
    (l2, L2), red2 = _affine_lam(qc, 2, X2, Y2)
    rho = _rho(qc, l1 - l2, L1, L2, 1)
    return [(_eval(qc, target_idx, rho, (L1, L2), False), [red1], red2)]


def dual_zero_disk(qc, target_idx):
    pari, p, PREC, N = cs.pari, qc.p, cs.PREC, cs.N
    T = BSeries(pari, p, [pari(0), pari(p) + padic_zero(pari, p, PREC)] + [pari(0)] * (N - 2), 1, 0)
    yU, yV, yW = _zero_ys(qc, T)
    yi = yU if qc.ij[0] == "u" else yV
    yj = yV if qc.ij[1] == "v" else yW
    d2 = (qc.di * qc.dj) ** 2
    c2 = (qc.U * qc.V * qc.W) ** 2
    tt1, logS1, L1 = _formal(qc, 1, _c(pari(1) / d2), (yi * yj).scale(pari(1) / d2))
    tt2, logS2, L2 = _formal(qc, 2, _c(pari(1) / c2), (yU * yV * yW).scale(pari(1) / c2))
    lam = (_log_ratio(p, tt1, tt2) + logS1 - logS2).scale(-2)
    rho = _rho(qc, lam, L1, L2, 1)
    return [(_eval(qc, target_idx, rho, (L1, L2), True), [pari("[0]")], pari("[0]"))]


def dual_infinity_disk(qc, target_idx):
    pari, p, PREC, N = cs.pari, qc.p, cs.PREC, cs.N
    U, V, W = qc.U, qc.V, qc.W
    u = BSeries(pari, p, [pari(0), pari(p) + padic_zero(pari, p, PREC)] + [pari(0)] * (N - 2), 1, 0)
    u2 = u * u
    r = {a: ts.sqrt_unit_series(p, _c(1) + u2.scale(a * a), pari(1)) for a in (U, V, W)}
    ri = r[U] if qc.ij[0] == "u" else r[V]
    rj = r[V] if qc.ij[1] == "v" else r[W]
    d2 = (qc.di * qc.dj) ** 2
    c2 = (U * V * W) ** 2
    l1, L1 = _two_tors_lam(qc, 1, u2.scale(d2), (ri * rj * u).scale(d2))
    (l2, L2), red2 = _affine_lam(qc, 2, u2.scale(c2), (r[U] * r[V] * r[W]).scale(c2))
    rho = _rho(qc, l1 - l2, L1, L2, 1)
    red1 = _red(qc, 1, pari.ellchangepoint([0, 0], qc.ch[1]))
    return [(_eval(qc, target_idx, rho, (L1, L2), True), [red1], red2)]


# ---------- driver -----------------------------------------------------------------------------

def run_cross_qc_proved(qc, affine_tiers=_AFFINE_TIERS, special_tiers=_SPECIAL_TIERS):
    """run_qc of CrossQC or DualT2QC with the root handling replaced by proved counts. Returns
    (M1, M2, candidates, meta) for qc._sieve_loop; raises ValueError when a target has no proved count
    or a disk is of a kind not supported here."""
    from covering_qc import _crt_combine
    from cross_qc import CrossQC, DualT2QC, build_cross_targets, build_dual_t2_targets

    pari, p = qc.pari, qc.p
    if p <= 3:
        raise ValueError("p must be > 3 (short model, Mazur-Tate sigma)")
    previous = cs.COMPARE
    global _P
    ts.reset(pari)
    _P = p
    try:
        U, V, W = qc.U, qc.V, qc.W
        if isinstance(qc, CrossQC):
            target_idx, _ = build_cross_targets(pari, U, V, W, qc.pm, qc.Em[1], qc.ch[1], qc.ij, qc.Em[2],
                                                qc.ch[2], p, qc.prec)
        elif isinstance(qc, DualT2QC):
            target_idx, _ = build_dual_t2_targets(pari, U, V, W, qc.ij, qc.Em[1], qc.ch[1], qc.Em[2], qc.ch[2],
                                                  p, qc.prec)
        else:
            raise TypeError("qc must be a CrossQC or a DualT2QC")
        _, _, ord_Gp, pt_to_kt = qc._setup_red_p()
        pe = p * p
        M1, M2 = math.lcm(pe, ord_Gp[1]), math.lcm(pe, ord_Gp[2])
        candidates = set()
        stats = {"unproved": 0, "roots": 0, "disks": 0}

        def collect(items):
            for res, P1_list, P2_0 in items:
                stats["disks"] += 1
                kt2 = pt_to_kt[2].get(str(P2_0), [])
                kt1 = [kt for P in P1_list for kt in pt_to_kt[1].get(str(P), [])]
                for t in res["targets"]:
                    if t["classes"] is None or t["bound"] is None:
                        stats["unproved"] += 1
                        continue
                    stats["roots"] += len(t["k_pairs"])
                    if not kt1 or not kt2:
                        continue
                    for k1, k2 in t["k_pairs"]:
                        if k1 is None or k2 is None:
                            continue
                        for a1, t1 in _crt_combine(k1 % pe, pe, kt1, ord_Gp[1], M1):
                            for a2, t2 in _crt_combine(k2 % pe, pe, kt2, ord_Gp[2], M2):
                                qc._add_4signs(candidates, a1, t1, a2, t2, M1, M2)

        def tiers(t, build):
            return ts.with_tiers(t, lambda: _wrap(build()))[1]

        for T0 in range(1, (p - 1) // 2 + 1):
            t2 = (T0 * T0) % p
            sq = [pari.kronecker((t2 + a * a) % p, p) == 1 for a in (U, V, W)]
            if isinstance(qc, CrossQC):
                if not (sq[0] and sq[1]) or (qc.require_yW and not sq[2]):
                    continue
                collect(tiers(affine_tiers, lambda T0=T0: cross_affine_disk(qc, T0, target_idx)))
            else:
                if not all(sq):
                    continue
                collect(tiers(affine_tiers, lambda T0=T0: dual_affine_disk(qc, T0, target_idx)))
        if isinstance(qc, CrossQC):
            collect(tiers(special_tiers, lambda: cross_zero_disks(qc, target_idx)))
            if pari.kronecker(2, p) == 1:
                collect(tiers(special_tiers, lambda: cross_infinity_disk(qc, target_idx)))
        else:
            collect(tiers(special_tiers, lambda: dual_zero_disk(qc, target_idx)))
            collect(tiers(special_tiers, lambda: dual_infinity_disk(qc, target_idx)))
        if stats["unproved"]:
            raise ValueError(f"{stats['unproved']} targets without a proved root count")
        return M1, M2, candidates, {"targets": target_idx.total, "raw_roots": stats["roots"], "disks": stats["disks"]}
    finally:
        cs.COMPARE = previous


def _wrap(items):
    """with_tiers takes a result {"targets": ...} first: pack a disk's list of (res, P1_list, P2_0)."""
    return ({"targets": [t for res, _, _ in items for t in res["targets"]]}, items)
