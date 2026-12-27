"""Bad-prime target sets of the covering-curve quadratic Chabauty, checked by complete enumeration.

For a fiber (m, n) and a covering family (X_pm, X_puv, X_muv), at every bad prime q and both 2-torsion
targets k, enumerate s = x^2 = z + q^t u (z in {0, r1, r2, r3}), keep the s that a point of X(Q_q) can
have (Hensel: s and c prod(s - r_i) squares), and compute Delta_q = (lambda_q(Q1) - lambda_q(Q2)) / log q
exactly from x-coordinates, with n = c_q(E) (x(nQ) = A/B from ellxn, B = psi_n^2). Report every value
outside covering_qc.exact_local_W_q's set, patterns of valuations on which Delta is not constant, and
whether each family of s is constant at its ends.

This is a check of the target sets, not yet a proof: see the conditional Theorem 2.1' in
docs/math/covering-qc-local-sets.md (it rests on local-height formulas from the literature and on
lemmas still to be written).

usage: python3 src/covering_qc_localsets.py out.jsonl m,n,family [m,n,family ...]
       [--q2-depth K]   (only q = 2, every odd u mod 2^K)
"""
import argparse
import itertools
import json
import math
import sys
from fractions import Fraction

from covering_qc import build_quotients, curve_spec, exact_local_W_q
from fiber_curves import new_pari, sides

sys.set_int_max_str_digits(0)

TAMAGAWA_N = True  # n = c_q(E): valid for points of E(Q_q), the only ones evaluated
Q2K = 0  # > 0: only q = 2, every odd u mod 2^K (set by --q2-depth)


def _vq_int(a, b, q):
    if a == 0:
        return 10**9
    v = 0
    while a % q == 0:
        a //= q
        v += 1
    while b % q == 0:
        b //= q
        v -= 1
    return v


def vq(x, q):
    if not isinstance(x, Fraction):
        x = Fraction(x)
    return _vq_int(x.numerator, x.denominator, q)


def _is_sq_int(a, b, q):
    """Exact check whether nonzero a/b is a square in Q_q."""
    if a == 0:
        return False
    v = 0
    while a % q == 0:
        a //= q
        v += 1
    while b % q == 0:
        b //= q
        v -= 1
    if v & 1:
        return False
    if q == 2:
        return (a * b) & 7 == 1
    return pow((a % q) * pow(b % q, -1, q) % q, (q - 1) // 2, q) == 1


def is_sq(a, q):
    """a in Q, nonzero, is a square in Q_q."""
    if not isinstance(a, Fraction):
        a = Fraction(a)
    return _is_sq_int(a.numerator, a.denominator, q)


def leg(a, q):
    return pow(a % q, (q - 1) // 2, q) == 1


def realised_reps(q, z, t, pts, cc, _cl=None, _c_info=None):
    """Exhaustive over u mod q (q odd): one u for each V(s) of s = z + q^t u that a point of X(Q_q) can
    have (s and c prod(s - r_i) squares; leading unit residues decide, by Hensel). u with a cancellation
    (v(s - r) > t) is skipped: those s are enumerated around r itself."""
    if _cl is None:
        cl = []
        for r in pts:  # pts = (0, r1, r2, r3)
            d = z - r
            if d == 0:
                cl.append(None)
            else:
                vd = vq(d, q)
                du = d / Fraction(q) ** vd if vd >= 0 else d * Fraction(q) ** (-vd)
                cl.append((vd, du.numerator % q * pow(du.denominator % q, -1, q) % q))
    else:
        cl = _cl
    if _c_info is None:
        vc = vq(cc, q)
        cu = cc / Fraction(q) ** vc if vc >= 0 else cc * Fraction(q) ** (-vc)
        cres = cu.numerator % q * pow(cu.denominator % q, -1, q) % q
    else:
        vc, cres = _c_info
    half = (q - 1) // 2
    v_fixed = [None if c_ is None else (c_[0] if c_[0] < t else None) for c_ in cl]
    r_fixed = [None if c_ is None else (c_[1] if c_[0] < t else None) for c_ in cl]
    v_eq = [c_ is not None and c_[0] == t for c_ in cl]
    r_eq = [c_[1] if c_ is not None and c_[0] == t else 0 for c_ in cl]
    v_tpl = tuple(v_fixed[i] if v_fixed[i] is not None else t for i in range(4))
    if (v_tpl[0] & 1) or ((vc + v_tpl[1] + v_tpl[2] + v_tpl[3]) & 1):
        return []
    eq_indices = [i for i in range(4) if v_eq[i]]
    # Precompute constant product factor for indices < t
    c_prod = cres
    for i in range(1, 4):
        if r_fixed[i] is not None:
            c_prod = (c_prod * r_fixed[i]) % q
    # Common case: no index has v(z - r) == t, so all u in [1, q-1] share the same V tuple.
    if not eq_indices:
        r0_is_u = r_fixed[0] is None
        u_count = sum(1 for i in range(1, 4) if r_fixed[i] is None)
        for u in range(1, q):
            r0 = u if r0_is_u else r_fixed[0]
            if pow(r0, half, q) != 1:
                continue
            p_rest = c_prod * (pow(u, u_count, q) if u_count else 1) % q
            if pow(p_rest, half, q) == 1:
                return [u]
        return []
    for u in range(1, q):
        ok = True
        r0 = r_fixed[0] if r_fixed[0] is not None else ((r_eq[0] + u) % q if v_eq[0] else u)
        if r0 == 0 or pow(r0, half, q) != 1:
            continue
        p_rest = c_prod
        for i in range(1, 4):
            if r_fixed[i] is not None:
                continue
            ri = (r_eq[i] + u) % q if v_eq[i] else u
            if ri == 0:
                ok = False
                break
            p_rest = (p_rest * ri) % q
        if ok and pow(p_rest, half, q) == 1:
            return [u]
    return []


def enum(pari, m, n, fam):
    c, roots, (kA, kB), _ = curve_spec(m, n, fam)
    _E1, E1m, ch1, _E2, E2m, ch2 = build_quotients(pari, c, roots)
    U, V, W = sides(m, n)
    primes = [int(q) for q in pari.factor(abs(2 * U * V * W * (U + V) * (U - V)))[0]]
    rts = tuple(Fraction(int(r)) for r in roots)
    r1_i, r2_i, r3_i = int(roots[0]), int(roots[1]), int(roots[2])
    cc = Fraction(c)
    vc_cache = {}
    Fr = lambda x: Fraction(str(x))
    u1, rr1, u2, rr2 = Fr(ch1[0]), Fr(ch1[1]), Fr(ch2[0]), Fr(ch2[1])
    e1_i = [c * r for r in (r1_i, r2_i, r3_i)]
    u1_sq, u2_sq = u1 * u1, u2 * u2
    r1n, r1d, u1n, u1d = rr1.numerator, rr1.denominator, u1_sq.numerator, u1_sq.denominator
    r2n, r2d, u2n, u2d = rr2.numerator, rr2.denominator, u2_sq.numerator, u2_sq.denominator
    D1, D2 = r1d * u1n, r2d * u2n
    x1_params = []
    x2_params = []
    rs_i = (r1_i, r2_i, r3_i)
    P_abc = -c * r1_i * r2_i * r3_i
    for k in range(3):
        e = e1_i[k]
        o1 = [e1_i[j] for j in range(3) if j != k]
        c1 = (e - o1[0]) * (e - o1[1])
        x1_params.append((e, (e * r1d - r1n) * u1d, c1 * r1d * u1d))
        ii, jj = [aa for aa in range(3) if aa != k]
        e2 = -c * rs_i[ii] * rs_i[jj]
        o2 = (-c * rs_i[k] * rs_i[ii], -c * rs_i[k] * rs_i[jj])
        c2 = (e2 - o2[0]) * (e2 - o2[1])
        x2_params.append((e2, (e2 * r2d - r2n) * u2d, c2 * r2d * u2d))
    cache = {}
    eval_gp_batch = pari(
        "(A,B,ns,ds,q)->vector(#ns,i,my(v=ns[i]/ds[i], a=subst(A,'x,v), b=subst(B,'x,v));"
        " if(b==0, [-1,-1], [valuation(b,q), if(a==0, 10^9, valuation(a,q))]))"
    )

    def lam_x_batch(Em, key, ns, ds, q, nl):
        if (key, nl) not in cache:
            A, B = pari.ellxn(Em, nl)
            if int(pari.pollead(B)) != nl * nl:
                raise RuntimeError("ellxn denominator is not psi_n^2")
            cache[(key, nl)] = (A, B)
        A, B = cache[(key, nl)]
        res = eval_gp_batch(A, B, ns, ds, q)
        out = []
        for vb, va in res:
            vb_i = int(vb)
            if vb_i == -1:
                out.append(None)
            else:
                va_i = int(va)
                out.append(max(0, vb_i - va_i) - vb_i)
        return out

    def X1m_int(s_n, s_d, k):
        e, a_k, b_k = x1_params[k]
        denom = c * s_n - e * s_d
        return a_k * denom + b_k * s_d, D1 * denom

    def X2m_int(s_n, s_d, k):
        e2, a_k, b_k = x2_params[k]
        denom = P_abc * s_d - e2 * s_n
        return a_k * denom + b_k * s_n, D2 * denom

    pts = (Fraction(0),) + rts
    pts_int = (0, r1_i, r2_i, r3_i)

    def u_list(q, z, t, z_cl=None, c_info=None):
        if q == 2 and Q2K:
            return range(1, 2 ** Q2K, 2)  # every odd residue mod 2^K
        if q < 60:
            return range(1, q)
        return sorted(set(range(1, 60)) | set(realised_reps(q, z, t, pts, cc, _cl=z_cl, _c_info=c_info)))

    rows = []
    if Q2K:
        primes = [2]
    for q in primes:
        # n kills the component group of each curve, also over a ramified quadratic extension
        ex = 1
        for Em in (E1m, E2m):
            kod = int(pari.elllocalred(Em, q)[1])
            g = kod - 4 if kod >= 5 else (1 if kod == 1 else 12)  # I_N: N; additive: 12 (safe bound)
            ex = ex * g // math.gcd(ex, g)
        nl = max(2, 2 * ex * (2 if q == 2 else 1))
        # for points of E(Q_q) the Tamagawa number c_q = |E(Q_q)/E_0(Q_q)| suffices (Bianchi Lemma 2.1)
        n1, n2 = (int(pari.elllocalred(Em, q)[3]) for Em in (E1m, E2m))
        vdiff = [_vq_int(a - b, 1, q) for a, b in itertools.combinations(pts_int, 2)]
        nmax = max([int(pari.elllocalred(Em, q)[1]) - 4 for Em in (E1m, E2m)] + [0])
        thi = max(v for v in vdiff if v < 10**8) + max(7, (nmax + 1) // 2 + 3)  # affine-tail margin
        vc = _vq_int(c, 1, q)
        vc_cache[q] = vc
        cu = Fraction(c) / Fraction(q) ** vc if vc >= 0 else Fraction(c) * Fraction(q) ** (-vc)
        c_info = (vc, cu.numerator % q * pow(cu.denominator % q, -1, q) % q)
        z_cls = []
        for z in pts:
            cl = []
            for r in pts:
                d = z - r
                if d == 0:
                    cl.append(None)
                else:
                    vd = _vq_int(d.numerator, d.denominator, q)
                    du = d / Fraction(q) ** vd if vd >= 0 else d * Fraction(q) ** (-vd)
                    cl.append((vd, du.numerator % q * pow(du.denominator % q, -1, q) % q))
            z_cls.append(cl)
        qt_map = {t: (Fraction(q**t) if t >= 0 else Fraction(1, q ** (-t))) for t in range(-7, thi + 1)}
        nl1 = n1 if TAMAGAWA_N else nl
        nl2 = n2 if TAMAGAWA_N else nl
        den1, den2 = nl1 * nl1, nl2 * nl2
        lcm_d = math.lcm(den1, den2)
        s1, s2 = lcm_d // den1, lcm_d // den2
        for k in (kA, kB):
            claimed = set(exact_local_W_q(pari, E1m, ch1, E2m, ch2, c, roots, k, q))
            seen, byV, tails, unconf = set(), {}, {}, {}
            tail_bad = []
            for zi, z in enumerate(pts):
                z_i = pts_int[zi]
                z_cl = z_cls[zi]
                last, by_t = [], {}
                for t in range(-7, thi + 1):
                    qt = qt_map[t]
                    qt_n, qt_d = qt.numerator, qt.denominator
                    vt = set()
                    meta = []
                    x1ns, x1ds, x2ns, x2ds = [], [], [], []
                    for uu in u_list(q, z, t, z_cl=z_cl, c_info=c_info):
                        s_n = z_i * qt_d + qt_n * uu
                        s_d = qt_d
                        if s_n == 0:
                            continue
                        d1_n = s_n - r1_i * s_d
                        if d1_n == 0:
                            continue
                        d2_n = s_n - r2_i * s_d
                        if d2_n == 0:
                            continue
                        d3_n = s_n - r3_i * s_d
                        if d3_n == 0:
                            continue
                        v0 = _vq_int(s_n, s_d, q)
                        if v0 & 1:
                            continue
                        v1 = _vq_int(d1_n, s_d, q)
                        v2 = _vq_int(d2_n, s_d, q)
                        v3 = _vq_int(d3_n, s_d, q)
                        if (vc + v1 + v2 + v3) & 1:
                            continue
                        real = _is_sq_int(s_n, s_d, q) and _is_sq_int(c * d1_n * d2_n * d3_n * s_d, 1, q)
                        if TAMAGAWA_N and not real:
                            continue  # n = c_q is valid only for points over Q_q itself
                        x1n, x1d = X1m_int(s_n, s_d, k)
                        x2n, x2d = X2m_int(s_n, s_d, k)
                        meta.append(((v0, v1, v2, v3), real))
                        x1ns.append(x1n)
                        x1ds.append(x1d)
                        x2ns.append(x2n)
                        x2ds.append(x2d)
                    if meta:
                        as_ = lam_x_batch(E1m, 1, x1ns, x1ds, q, nl1)
                        bs_ = lam_x_batch(E2m, 2, x2ns, x2ds, q, nl2)
                        for (Vs, real), a, b in zip(meta, as_, bs_):
                            if a is None or b is None:
                                continue
                            d = a * s1 - b * s2
                            if not real:
                                unconf.setdefault(Vs, set()).add(d)
                                continue
                            byV.setdefault(Vs, set()).add(d)
                            seen.add(d)
                            vt.add(d)
                            shape = tuple("*" if x == t else x for x in Vs)
                            by_t.setdefault(t, {}).setdefault(shape, set()).add(d)
                    if vt:
                        last.append(sorted(vt))
                tails[zi] = [[str(Fraction(x, lcm_d)) for x in v] for v in last[-3:]]
                vfin = [v for v in vdiff if v < 10**8]
                ts_hi = sorted(t for t in by_t if t > max(vfin))           # only coordinate t moves
                ts_lo = sorted(t for t in by_t if t < min(0, min(vfin)))   # s -> infinity (z = 0)
                ends = [ts_hi[-2:]] + ([ts_lo[:2]] if zi == 0 else [])
                for pair in ends:
                    if len(pair) < 2:
                        continue
                    a_, b_ = by_t[pair[0]], by_t[pair[1]]
                    for sh in set(a_) & set(b_):
                        if not (a_[sh] == b_[sh] and len(a_[sh]) == 1):
                            tail_bad.append([
                                zi,
                                pair,
                                str(sh),
                                [str(Fraction(x, lcm_d)) for x in sorted(a_[sh])],
                                [str(Fraction(x, lcm_d)) for x in sorted(b_[sh])],
                            ])
            const_end = not tail_bad
            seen_f = {Fraction(x, lcm_d) for x in seen}
            rows.append({"m": m, "n": n, "family": fam, "q": q, "k": k,
                             "n_lambda": [n1, n2] if TAMAGAWA_N else nl, "patterns": len(byV),
                             "seen": [str(x) for x in sorted(seen_f)],
                             "claimed": [str(x) for x in sorted(claimed)],
                             "outside": [str(x) for x in sorted(seen_f - claimed)],
                             "unrealised_in_sample": [str(x) for x in sorted({Fraction(v, lcm_d) for ds in unconf.values() for v in ds})],
                             "patterns_never_realised": len(set(unconf) - set(byV)),
                             "full_residues": True,  # q < 60 all u; q >= 60 one u per realised V
                             "V_not_determining": sum(1 for d in byV.values() if len(d) > 1),
                             "families_constant_at_end": const_end, "tail_bad": tail_bad[:6]})
    return rows


def lam_formula(w, pair, m):
    """lambda/log q from the valuations w_j = v(X - e_j) (Lemma C; m = 0 for good reduction)."""
    if min(w) < 0:
        return Fraction(-min(w))
    if m == 0 or min(w[pair[0]], w[pair[1]]) <= 0:
        return Fraction(0)
    M = min(Fraction(sum(w), 2), Fraction(m, 2))
    return -M * (m - M) / m



def tail_check(pari, mm, nn, fam):
    """Claim D at odd primes, by formula: for every tail of points of X(Q_q) (s tending to a root, to 0 or
    to infinity, t moving in steps of 2), the valuations w_j = v(X - e_j) are affine in t, Lemma C gives
    lambda_1 - lambda_2 as a function of t, and the result reports any tail where that function is not
    eventually constant (bad_slope) or becomes constant only beyond the enumeration's t range (t0_over)."""
    spec = f"{mm},{nn},{fam}"
    c, roots, (kA, kB), _ = curve_spec(mm, nn, fam)
    _, E1m, ch1, _, E2m, ch2 = build_quotients(pari, c, roots)
    U, V, W = sides(mm, nn)
    primes = [int(q) for q in pari.factor(abs(2 * U * V * W * (U + V) * (U - V)))[0] if int(q) != 2]
    rts = tuple(Fraction(int(r)) for r in roots)
    cc = Fraction(c)
    F = lambda x: Fraction(str(x))
    u1, rr1, u2, rr2 = F(ch1[0]), F(ch1[1]), F(ch2[0]), F(ch2[1])
    e1 = [(cc * r - rr1) / (u1 * u1) for r in rts]           # 2-torsion x on E1m, index = root
    e2 = [(-cc * rts[(i + 1) % 3] * rts[(i + 2) % 3] - rr2) / (u2 * u2) for i in range(3)]
    worst = {"spec": spec, "rows": 0, "bad_slope": [], "t0_over": []}
    for q in primes:
        kods = [int(pari.elllocalred(E, q)[1]) for E in (E1m, E2m)]
        if min(kods) < 1:
            raise RuntimeError(f"additive reduction at odd q={q}")
        ms = [k - 4 if k >= 5 else 0 for k in kods]
        pairs = []
        for es in (e1, e2):
            pr = [(a, b) for a, b in itertools.combinations(range(3), 2) if vq(es[a] - es[b], q) > 0]
            pairs.append(pr[0] if pr else (0, 1))
        vdiff = [vq(a - b, q) for a, b in itertools.combinations((Fraction(0),) + rts, 2)]
        vmax = max(v for v in vdiff if v < 10**8)
        thi = vmax + max(7, (max(ms) + 1) // 2 + 3)
        for k in (kA, kB):
            def ws(s, k=k, q=q):
                x1 = cc * s
                e = cc * rts[k]
                o = [cc * rts[j] for j in range(3) if j != k]
                X1 = (e + (e - o[0]) * (e - o[1]) / (x1 - e) - rr1) / (u1 * u1)
                i, j = [a for a in range(3) if a != k]
                x2 = -cc * rts[0] * rts[1] * rts[2] / s
                e_ = -cc * rts[i] * rts[j]
                o_ = [-cc * rts[k] * rts[i], -cc * rts[k] * rts[j]]
                X2 = (e_ + (e_ - o_[0]) * (e_ - o_[1]) / (x2 - e_) - rr2) / (u2 * u2)
                return [vq(X1 - e1[j], q) for j in range(3)], [vq(X2 - e2[j], q) for j in range(3)]

            for zi, z in enumerate((Fraction(0),) + rts):
                # steps of 2 in t: square conditions need even valuations, so a tail of points of
                # X(Q_q) moves t by 2 (both parities of the start are tried)
                ends = [(2, vmax + 1), (2, vmax + 2)] + ([(-2, -vmax - 1), (-2, -vmax - 2)] if zi == 0 else [])
                for sign, t1 in ends:
                    # a unit u giving a point of X(Q_q) with no cancellation at t1 and t1 + sign
                    u_ok = None
                    for u in range(1, min(q, 400)):
                        ok = True
                        for t in (t1, t1 + sign, t1 + 2 * sign):
                            s = z + Fraction(q) ** t * u
                            if s == 0 or s in rts or not (is_sq(s, q) and is_sq(cc * (s - rts[0]) * (s - rts[1]) * (s - rts[2]), q)):
                                ok = False
                                break
                        if ok:
                            u_ok = u
                            break
                    if u_ok is None:
                        continue  # no point of X(Q_q) on this tail
                    W0 = ws(z + Fraction(q) ** t1 * u_ok)
                    W1 = ws(z + Fraction(q) ** (t1 + sign) * u_ok)
                    W2 = ws(z + Fraction(q) ** (t1 + 2 * sign) * u_ok)
                    # affine check and coefficients per step
                    lin = all(W2[c_][j] - W1[c_][j] == W1[c_][j] - W0[c_][j] for c_ in (0, 1) for j in range(3))
                    beta = [[W1[c_][j] - W0[c_][j] for j in range(3)] for c_ in (0, 1)]


                    def delta_at(step, W0=W0, beta=beta, pairs=pairs, ms=ms):
                        w1 = [W0[0][j] + beta[0][j] * step for j in range(3)]
                        w2 = [W0[1][j] + beta[1][j] * step for j in range(3)]
                        return lam_formula(w1, pairs[0], ms[0]) - lam_formula(w2, pairs[1], ms[1])

                    # lam_formula changes branch only where some w_j = 0, w_j = w_k or sum_j w_j = m; past the
                    # last such step every branch is fixed and lambda_1 - lambda_2 is a polynomial of degree
                    # at most 2 in the step (M is affine there), so three equal values make it constant
                    # (review of 2026-12-23: a fixed 200-step scan needs this bound)
                    bps = []
                    for c_ in (0, 1):
                        a_, b_ = W0[c_], beta[c_]
                        bps += [Fraction(-a_[j], b_[j]) for j in range(3) if b_[j]]
                        bps += [Fraction(a_[k_] - a_[j], b_[j] - b_[k_])
                                for j, k_ in itertools.combinations(range(3), 2) if b_[j] != b_[k_]]
                        if sum(b_):
                            bps.append(Fraction(ms[c_] - sum(a_), sum(b_)))
                    past = max([0] + [math.floor(x) + 1 for x in bps if x >= 0])
                    vals = [delta_at(st) for st in range(past + 3)]
                    last = vals[past]
                    t0_step = max([i for i, v_ in enumerate(vals) if v_ != last] + [-1]) + 1
                    # constant only if all three values agree (second review of 2026-12-23: the first form
                    # returned 0 when the first two agreed and the third differed)
                    slope_tail = 0 if vals[past] == vals[past + 1] == vals[past + 2] else \
                        (vals[past + 2] - vals[past + 1]) or (vals[past + 1] - vals[past]) or 1
                    t0 = t1 + sign * t0_step
                    worst["rows"] += 1
                    if not lin or slope_tail != 0:
                        worst["bad_slope"].append([q, k, zi, sign, lin, str(slope_tail)])
                    if (sign > 0 and t0 > thi) or (sign < 0 and t0 < -7):
                        worst["t0_over"].append([q, k, zi, sign, t0, thi])
    return worst


def _run_spec(args):
    spec, q2k = args
    global Q2K
    Q2K = q2k
    m, n, fam = spec.split(",")
    pari = new_pari(10**9, 38)
    try:
        rows = enum(pari, int(m), int(n), fam)
    except Exception as exc:  # noqa: BLE001 -- record and go on: one failure must not stop the batch
        rows = [{"m": int(m), "n": int(n), "family": fam, "error": repr(exc)}]
    return spec, rows


def main(argv=None):
    import csv

    from fiber_curves import default_processes

    global Q2K
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("out")
    ap.add_argument("specs", nargs="*", help="m,n,family")
    ap.add_argument("--from-csv", dest="from_csv", default=None,
                    help="read unique excluded m,n,family specs from a covering_qc_proved CSV")
    ap.add_argument("--q2-depth", type=int, default=0)
    ap.add_argument("--processes", type=int, default=0,
                    help="worker count (0 = auto from CPU and available RAM)")
    ap.add_argument("--limit", type=int, default=None,
                    help="cap the number of specs processed")
    a = ap.parse_args(argv)
    Q2K = a.q2_depth
    specs = list(a.specs)
    if a.from_csv:
        seen = set(specs)
        with open(a.from_csv, newline="") as f:
            for r in csv.DictReader(f):
                if r.get("excluded") in ("True", "true", "1", None, ""):
                    sp = f"{int(r['m'])},{int(r['n'])},{r['family']}"
                    if sp not in seen:
                        seen.add(sp)
                        specs.append(sp)
    if a.limit is not None:
        specs = specs[:max(0, a.limit)]
    if not specs:
        raise SystemExit("no specs provided (pass m,n,family args or --from-csv)")
    procs = default_processes(a.processes, mem_per_worker_gb=1.0)
    if procs > 1 and len(specs) > 1:
        import multiprocessing as mp
        with mp.Pool(min(procs, len(specs))) as pool, open(a.out, "a") as fh:
            for spec, rows in pool.imap_unordered(_run_spec, [(sp_, Q2K) for sp_ in specs]):
                fh.writelines(json.dumps(r) + "\n" for r in rows)
                fh.flush()
                bad = sum(len(r.get("outside", [])) for r in rows)
                print(spec, "rows", len(rows), "outside", bad, "errors", sum("error" in r for r in rows), flush=True)
    else:
        pari = new_pari(10**9, 38)
        with open(a.out, "a") as fh:
            for spec in specs:
                m, n, fam = spec.split(",")
                try:
                    rows = enum(pari, int(m), int(n), fam)
                except Exception as exc:  # noqa: BLE001 -- record and go on: one failure must not stop the batch
                    rows = [{"m": int(m), "n": int(n), "family": fam, "error": repr(exc)}]
                fh.writelines(json.dumps(r) + "\n" for r in rows)
                bad = sum(len(r.get("outside", [])) for r in rows)
                print(spec, "rows", len(rows), "outside", bad, "errors", sum("error" in r for r in rows), flush=True)


if __name__ == "__main__":
    main()
