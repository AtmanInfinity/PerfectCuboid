"""Proved root counts for the covering-curve quadratic Chabauty (gap (a) of R-019's withdrawal).

On a residue disk of X at an ordinary prime p, rho(T) = lambda_p(Q_1) - c_1 L_1^2 - (lambda_p(Q_2) - c_2 L_2^2)
is built as a BSeries (src/bseries.py) with a proved lower bound on every coefficient, from the disk
coordinates, the 2-torsion translates Q_i, the p-adic sigma function on the short model at p
(Mazur--Tate; integral, see docs/math/covering-qc-local-sets.md for the bad-prime targets), the division
polynomials and the formal logarithm. For each target, Strassmann's theorem with the proved tail gives a
proved bound on the zeros in Z_p; verify_roots isolates each zero in a residue class holding exactly one,
and refine_for_k reads off k_i = L_i / log G_i mod p^2 for the sieve.

ordinary_disk and weierstrass_disk return, per target, the proved classes and k pairs next to the old
code's (covering_qc.CoveringQC.roots_of_series), which has no tail bound. On the disk of a rational
Weierstrass point W, rho is even in T and rho(W) is one of the targets; for that target the exact double
root T = 0 is removed only after H(0) = g_2 is shown to be nonzero, and every other root is counted.

Call configure(pari, n_terms, prec) first.
"""
import math
from fractions import Fraction

from bseries import (
    BSeries,
    _gp,
    add_const_point,
    change_point,
    clear_shift_memo,
    compose_small,
    const,
    inv,
    log1p_coeff,
    padic_zero,
    refit,
    refit_pos,
    shift,
    sqrt1p_coeff,
    strassmann_shift_base,
)
from covering_qc import CoveringQC, build_W_targets

pari = None
N, PREC, NT = 18, 30, 120


_SIGMA, _DISK_QC, _CURVE_CACHE, _TARGETS_CACHE, _K_CLASS_CACHE = {}, {}, {}, {}, {}
COMPARE = True      # also run the old code's root finder on each disk, for comparison only (not used in the proof)


def sigma_series_short(Es, p, n, terms):
    """[L(t), G(z)] as local_heights.sigma_series returns them, for a short model y^2 = x^3 + a4 x + a6,
    without its two series compositions. On such a model x(z) = P(z), the Weierstrass function with
    g2 = -4 a4, g3 = -4 a6 (y = P'/2), and P'' = 6 P^2 - g2/2. With P = z^-2 + sum_{k>=1} c_k z^(2k),
    the coefficient of z^(2k-2) gives 2 (2k + 3)(k - 2) c_k = 6 sum_{i+j=k-1} c_i c_j - (g2/2)[k = 1]:
    c_1 = g2/20, c_k = 3/((2k + 3)(k - 2)) sum_{m=1}^{k-2} c_m c_(k-1-m) for k >= 3, and c_2 = g3/28
    (from P'^2 = 4 P^3 - g2 P - g3 at z^0). So G = c z^2/2 + sum c_k z^(2k+2)/((2k+1)(2k+2)) exactly
    (c = ellpadics2). Checked coefficient by coefficient against sigma_series in the tests."""
    assert Es[0] == 0 and Es[1] == 0 and Es[2] == 0
    f = pari("(E,c,N)->my(g2=-4*E[4], g3=-4*E[5], K=N\\2+1, ck=vector(K)); if(K>=1, ck[1]=g2/20); if(K>=2, ck[2]=g3/28);"
             " for(k=3,K, ck[k]=3/((2*k+3)*(k-2))*sum(m=1,k-2,ck[m]*ck[k-1-m]));"
             " [ellformallog(E,N,'t), c*'z^2/2 + sum(k=1,K, ck[k]*'z^(2*k+2)/((2*k+1)*(2*k+2))) + O('z^(N+2))]")
    return f(Es, pari.ellpadics2(Es, p, n), terms)


def _sigma(Es, p, n, terms):
    """sigma_series_short, computed once per curve and settings (every disk of one kind uses the same
    curves and settings; the result is the same either way)."""
    key = (id(pari), str([Es[i] for i in range(5)]), p, n, terms)
    if key not in _SIGMA:
        _SIGMA[key] = sigma_series_short(Es, p, n, terms)
    return _SIGMA[key]


def _sigma_over_t(Es, p):
    """sigma(t)/t = (L/t) exp(-G(L)) to O(t^NT), with L, G from _sigma at precision PREC - 6 and NT + 4
    terms (enough true terms for n_avail = NT - 1; checked in the tests). Evaluates G(L) via even-poly
    Horner over Q_p (G(-z) = G(z) for short Weierstrass models), avoiding exact-Q coefficient swell.
    It depends only on the curve and the settings, so it is computed once per curve, not once per disk."""
    key = ("sigma/t", id(pari), str([Es[i] for i in range(5)]), p, PREC, NT)
    if key not in _SIGMA:
        L, G = _sigma(Es, p, PREC - 6, NT + 4)
        fn = _SIGMA.get(("sigma/t_gp", id(pari)))
        if fn is None:
            fn = pari(
                "(L,G,N,p,pr)->my(u=O(p^pr), M=(N+1)\\2, Lv=Vecrev(truncate(L)),"
                " h=Polrev(vector(M,k,if(2*k<=#Lv, Lv[2*k]*(1+u), 0)), 'w) + O('w^M),"
                " h2=h*h, z2='w*h2,"
                " v=Vecrev(truncate(G)), top=(min(N,#v)-1)\\2*2, g=O('w^M));"
                " forstep(k=top,2,-2, g=g*z2 + if(k+1<=#v, v[k+1]*(1+u), 0));"
                " g=g*z2; my(e=h*exp(-g), ev=Vecrev(truncate(e)));"
                " Polrev(vector(N,k,if(k%2==1 && (k+1)\\2<=#ev, ev[(k+1)\\2], 0)), 't) + O('t^N)"
            )
            _SIGMA[("sigma/t_gp", id(pari))] = fn
        S = fn(L, G, NT, p, PREC - 6)
        assert S.polcoef(0) == 1
        _SIGMA[key] = S
    return _SIGMA[key]


def _disk_qc(m, n, family, p, gens):
    """The CoveringQC for the disks of one kind (same settings and generators), built once."""
    key = (id(pari), m, n, family, p, PREC, N, COMPARE, None if gens is None else tuple(str(gens[i]) for i in (1, 2)))
    if key not in _DISK_QC:
        # terms only sizes CoveringQC's own sigma series, which only the old code's comparison uses
        _DISK_QC[key] = CoveringQC(pari, m, n, family, p, prec=PREC - 6, terms=N if COMPARE else 1, gens=gens)
    return _DISK_QC[key]


def configure(pari_, n_terms=18, prec=30, nt=120):
    """Set the PARI instance, the number of stored terms, the p-adic precision and the series length."""
    global pari, N, PREC, NT
    pari, N, PREC, NT = pari_, n_terms, prec, nt


def disk_coords(pari, f, p, x0):
    """BSeries X(T), Y(T) on the disk x = x0 + pT (f(x0) a nonzero square mod p)."""
    T = pari("T")
    fx = pari.subst(f, "x", x0 + p * T)                       # exact polynomial in T
    f0 = pari.subst(f, "x", x0)
    y0 = pari.sqrt(pari(f0) + padic_zero(pari, p, PREC))
    deg = int(pari.poldegree(fx, "T"))
    wc = [pari(0)] + [pari(fx.polcoef(k)) / f0 + padic_zero(pari, p, PREC) for k in range(1, N)]
    # w_k = coefficient of T^k in f(x0 + pT)/f(x0): divisible by p^k (f has integer coefficients, f0 a unit)
    assert all(int(pari.valuation(pari(fx.polcoef(k)), p)) >= k for k in range(1, deg + 1))
    w = BSeries(pari, p, wc, 1, 0)
    Y = w.compose_unit_series(sqrt1p_coeff(pari, p), a_e=0).scale(y0)
    Xc = [pari(x0) + padic_zero(pari, p, PREC), pari(p) + padic_zero(pari, p, PREC)] + [pari(0)] * (N - 2)
    X = BSeries(pari, p, Xc, 1, 0)
    return X, Y, y0



def short_model(Em):
    """y^2 = x^3 + a4 x + a6 by a change with u = 1 (denominators 2 and 3 only: p-integral at p > 3)."""
    b2 = Em[0] ** 2 + 4 * Em[1]
    r, s = -b2 / 12, -Em[0] / 2
    t = -(Em[2] + r * Em[0]) / 2
    ch = pari([pari(1), r, s, t])
    Es = pari.ellchangecurve(Em, ch)
    assert Es[0] == 0 and Es[1] == 0 and Es[2] == 0
    return Es, ch


def poly_at(p, poly, xs):
    deg = int(pari.poldegree(poly, "x"))
    acc = const(pari, p, poly.polcoef(deg, "x"), N, PREC)
    for k in range(deg - 1, -1, -1):
        acc = acc * xs + const(pari, p, poly.polcoef(k, "x"), N, PREC)
    return acc


def log_unit(p, g):
    g0 = g.c[0]
    assert int(pari.valuation(g0, p)) == 0
    h = g.scale(1 / g0)
    h = BSeries(pari, p, [pari(0)] + h.c[1:], h.s, h.b, h.e)
    out = compose_small(refit_pos(h), log1p_coeff(pari, p))
    return BSeries(pari, p, [out.c[0] + pari.log(g0)] + out.c[1:], out.s, out.b, out.e)


def check_c_models(p, Em, Es, ch, D):
    """Fail closed unless PARI's c on the short model equals its c on the minimal model plus the
    translation r of x (x_min = x_short + r, u = 1), to absolute precision D. The error term c_error
    rests on both values being the canonical constant up to their precision on their own model."""
    if int(pari(ch[0])) != 1:
        raise ValueError("short model change with u != 1")
    cm, cs = pari.ellpadics2(Em, p, D), pari.ellpadics2(Es, p, D)
    d = cs - (cm + pari(ch[1]))
    if d != 0 and int(pari.valuation(d, p)) < D:
        raise ValueError("PARI's c is not consistent between the minimal and the short model")


def sigma_envelope(p, D):
    """A slope eps with ord_p of every coefficient of S = sigma/t (the code's sigma) at least -eps n.

    The code's sigma is built from PARI's value of c (ellpadics2 on the same model, absolute precision
    D: c = c_can + delta with ord(delta) >= D), so sigma = sigma_can * exp(-delta z^2 / 2) with z = L(t).
    sigma_can / t has integral coefficients ([mazurtate1991], as recalled in [blakestad2023, Section 3];
    p > 3, good ordinary). The coefficient of t^k in (delta L^2 / 2)^j / j! is a sum of products of 2j
    coefficients of L of degrees k_i >= 1 (sum k), each of ord >= -log_p(k_i); with v(j!) < j/(p - 1)
    and prod k_i <= (k/2j)^(2j) it has ord >= j (A - 2 log_p(k/2j)), A = D - 1/(p - 1). Over y = k/2j >= 1
    the minimum of (A - 2 log_p y)/(2y) is -1/(e ln p p^(A/2)), at log_p y = A/2 + 1/ln p. So every
    coefficient of exp(-delta L^2/2) has ord >= -eps k with eps = 1/(e ln p p^(A/2)), and so does S.
    Returned as a rational upper bound of eps, in exact arithmetic: e >= 2, ln p >= 2(p - 1)/(p + 1)
    and p^(A/2) >= p^(floor(A) // 2), so e ln p p^(A/2) >= den below. (The first version claimed the
    factor integral since ord(delta) >= 1; the review of 2026-12-23 showed that this fails after
    substituting z = L(t). The second review asked for this rounding to be exact.)"""
    A = Fraction(D) - Fraction(1, p - 1)
    den = math.floor(2 * Fraction(2 * (p - 1), p + 1) * Fraction(p) ** (math.floor(A) // 2))
    if den < 1:
        raise ValueError("sigma_envelope: precision of c too low")
    return Fraction(1, den)


def c_error(L, D):
    """The series (delta_1 - delta_2) L^2 with an unknown constant of ord >= D: zeros known to
    O(p^(D + ord bound)), with L^2's envelope moved up by D. The local height at p (sigma from c on
    the short model) and c_ht (PARI's height on the minimal model, its own c) use values of c that are
    each the canonical one up to ord >= their precision; rho is unchanged when both move together
    (lambda_p and c_ht log^2 shift by the same delta z^2), so only the difference enters."""
    LL = L * L
    pari, p = L.pari, L.p
    coeffs = [padic_zero(pari, p, math.floor(D + LL.vlow(k))) for k in range(LL.N)]
    return BSeries(pari, p, coeffs, LL.s, LL.b + D, LL.e)


def _curve_data(Em, p):
    """Per-curve objects independent of the disk: (Es, ch, mm, FL, psi14), with check_c_models run once."""
    key = (id(pari), tuple(str(Em[i]) for i in range(5)), p, PREC, NT)
    hit = _CURVE_CACHE.get(key)
    if hit is None:
        Es, ch = short_model(Em)
        mm = int(pari.ellcard(Em, p))
        check_c_models(p, Em, Es, ch, PREC - 6)
        FL = pari.ellformallog(Es, NT, "t")       # sum a_k t^k / k with a_k integral (invariant differential)
        psi14 = {k: psi_xy(Es, k) for k in (1, 2, 3, 4)}
        hit = (Es, ch, mm, FL, psi14)
        _CURVE_CACHE[key] = hit
    return hit


def _divpol_vals(p, Es, sx, sy, two_y_inv, indices):
    """psi_k(sx, sy) for k in indices on the short model Es: y^2 = x^3 + a4 x + a6, via the O(log k)
    division-polynomial recurrence (memoized top-down)."""
    a4, a6 = Es[3], Es[4]
    memo = {}

    def get(k):
        if k in memo:
            return memo[k]
        if k == 0:
            v = const(pari, p, 0, N, PREC)
        elif k == 1:
            v = const(pari, p, 1, N, PREC)
        elif k == 2:
            v = sy.scale(2)
        elif k == 3:
            x2 = sx * sx
            v = (x2 * x2).scale(3) + x2.scale(6 * a4) + sx.scale(12 * a6) - const(pari, p, a4 * a4, N, PREC)
        elif k == 4:
            x2 = sx * sx
            x3 = x2 * sx
            x4 = x2 * x2
            poly = (x4 * x2 + x4.scale(5 * a4) + x3.scale(20 * a6) - x2.scale(5 * a4 * a4)
                    - sx.scale(4 * a4 * a6) - const(pari, p, a4 * a4 * a4 + 8 * a6 * a6, N, PREC))
            v = sy.scale(4) * poly
        elif k % 2 == 1:
            n = k // 2
            pn = get(n)
            pn1 = get(n + 1)
            v = get(n + 2) * (pn * pn * pn) - get(n - 1) * (pn1 * pn1 * pn1)
        else:
            n = k // 2
            pn1 = get(n - 1)
            pnp1 = get(n + 1)
            v = get(n) * (get(n + 2) * (pn1 * pn1) - get(n - 2) * (pnp1 * pnp1)) * two_y_inv
        memo[k] = v
        return v

    return {k: get(k) for k in indices}


def _lam_and_log_divpol(p, Em, qx, qy):
    """Reference lam_and_log using PARI elldivpol + Horner poly_at (kept for equivalence testing)."""
    Es, ch = short_model(Em)
    sx, sy = change_point(pari, p, qx, qy, ch, PREC)
    mm = int(pari.ellcard(Em, p))
    two_y_inv = inv(sy.scale(2))
    psis = {0: const(pari, p, 0, N, PREC)}
    for k in range(max(1, mm - 2), mm + 3):
        f = poly_at(p, pari.elldivpol(Es, k), sx)
        psis[k] = f * two_y_inv if k % 2 == 0 else f
    omega = (psis[mm + 2] * psis[mm - 1] * psis[mm - 1] - psis[mm - 2] * psis[mm + 1] * psis[mm + 1]) * two_y_inv.scale(pari("1/2"))
    ratio = -((sx * psis[mm] * psis[mm] - psis[mm - 1] * psis[mm + 1]) * inv(omega))
    tR = ratio * psis[mm]
    check_c_models(p, Em, Es, ch, PREC - 6)
    Sser = _sigma_over_t(Es, p)
    tsmall = refit(tR, Fraction(1, 2))
    eps = sigma_envelope(p, PREC - 6)
    S1 = compose_small(tsmall, lambda n: Sser.polcoef(n), a_e=0, drop_constant=True, n_avail=NT - 1, a_s=-eps)
    lam = (log_unit(p, ratio) + compose_small(S1, log1p_coeff(pari, p))).scale(pari(-2) / (mm * mm))
    FL = pari.ellformallog(Es, NT, "t")
    z = compose_small(tsmall, lambda n: FL.polcoef(n), a_e=1, n_avail=NT - 1)
    return lam, z.scale(pari(1) / mm)


def lam_and_log(p, Em, qx, qy):
    """(lambda_p(Q), L(t(mQ))/m) as BSeries, m = #E(F_p); Q = (qx, qy) on the minimal model Em."""
    Es, ch, mm, FL, _ = _curve_data(Em, p)
    sx, sy = change_point(pari, p, qx, qy, ch, PREC)
    two_y_inv = inv(sy.scale(2))
    psis = _divpol_vals(p, Es, sx, sy, two_y_inv, range(max(0, mm - 2), mm + 3))
    psis.setdefault(0, const(pari, p, 0, N, PREC))
    omega = (psis[mm + 2] * psis[mm - 1] * psis[mm - 1] - psis[mm - 2] * psis[mm + 1] * psis[mm + 1]) * two_y_inv.scale(pari("1/2"))
    ratio = -((sx * psis[mm] * psis[mm] - psis[mm - 1] * psis[mm + 1]) * inv(omega))
    tR = ratio * psis[mm]
    Sser = _sigma_over_t(Es, p)
    tsmall = refit(tR, Fraction(1, 2))
    eps = sigma_envelope(p, PREC - 6)
    S1 = compose_small(tsmall, lambda n: Sser.polcoef(n), a_e=0, drop_constant=True, n_avail=NT - 1, a_s=-eps)
    lam = (log_unit(p, ratio) + compose_small(S1, log1p_coeff(pari, p))).scale(pari(-2) / (mm * mm))
    z = compose_small(tsmall, lambda n: FL.polcoef(n), a_e=1, n_avail=NT - 1)
    return lam, z.scale(pari(1) / mm)


def strassmann(p, g):
    """Proved bound on the number of zeros of g in Z_p: the largest index attaining the minimum valuation,
    provided every coefficient beyond the head is proved larger (envelope) and the head valuations are exact."""
    vals = g.head_vals()
    known = [v for v in vals if v is not None]
    vmin = min(known)
    # a head zero must be proved above vmin by its precision
    for k, v in enumerate(vals):
        if v is None and int(pari.padicprec(g.c[k], p)) <= vmin:
            return None, f"coefficient {k} not known to valuation > {vmin}"
    tail_min = g.env_min_from(g.N)
    if tail_min <= vmin:
        return None, f"tail envelope {float(tail_min)} not above {vmin}"
    return max(k for k, v in enumerate(vals) if v == vmin), "ok"


def _lt_frac_int(f, k):
    """Exact f < k for Fraction f and int k without creating a Fraction."""
    return f.numerator < k * f.denominator


def _le_frac_int(f, k):
    """Exact f <= k for Fraction f and int k without creating a Fraction."""
    return f.numerator <= k * f.denominator


def _env_lin_lt(s, b, mult, need):
    """Exact s * mult + b < need for Fractions s, b and ints mult, need without creating a Fraction."""
    sn, sd = s.numerator, s.denominator
    bn, bd = b.numerator, b.denominator
    return sn * mult * bd + bn * sd < need * sd * bd


def _env_lin_le(s, b, mult, need):
    """Exact s * mult + b <= need for Fractions s, b and ints mult, need without creating a Fraction."""
    sn, sd = s.numerator, s.denominator
    bn, bd = b.numerator, b.denominator
    return sn * mult * bd + bn * sd <= need * sd * bd


def strassmann_err(p, h):
    """As strassmann, also requiring the head coefficients that decide the bound to be known beyond
    the error h.err[n] left by the omitted tail of the series h was shifted from."""
    vals = h.head_vals()
    known = [v for v in vals if v is not None]
    if not known:
        return None, "all zero"
    vmin = min(known)
    if _le_frac_int(h.err.base, vmin):          # err[n] increases with n: err[0] = err.base is the smallest
        return None, f"tail error not above {vmin}"
    for n, v in enumerate(vals):
        if v is None and int(pari.padicprec(h.c[n], p)) <= vmin:
            return None, f"coefficient {n} not known above {vmin}"
    if h.e == 0:
        if _env_lin_le(h.s, h.b, h.N, vmin):
            return None, "tail envelope"
    elif h.env_min_from(h.N) <= vmin:
        return None, "tail envelope"
    return max(k for k, v in enumerate(vals) if v == vmin), "ok"


def verify_roots(p, g, j_max=6):
    """Proved list of the roots of g in Z_p, each as a residue class a mod p^j holding exactly one root,
    by recursion on residue classes: N0(g(a + p^j U)) = 0 -> no root (not even in C_p) in that class;
    = 1 -> exactly one root, which lies in Z_p (it is fixed by Galois, being unique); >= 2 -> split.
    Every Z_p root of g lies in exactly one returned class. Returns (classes, message) or (None, reason)."""
    total, why = strassmann(p, g)
    if total is None:
        return None, why
    if total == 0:
        return [], "ok"
    out = []
    zero_digits = _gp(pari, "zero_digits")
    zero_digits_tail = _gp(pari, "zero_digits_tail")
    has_base = getattr(g, "shift_base", None) is not None and g.e == 0

    def rec(a, j):
        if has_base:
            cnt, why, info = strassmann_shift_base(g, a, j)
            if cnt is None:
                raise ValueError(f"class {a} mod p^{j}: {why}")
            if cnt == 0:
                return
            if cnt == 1 and j > 0:
                out.append((a, j))
                return
            if j >= j_max:
                raise ValueError(f"class {a} mod p^{j}: {cnt} roots not separated")
            h0, _, _, vmin, td = info
            digits = zero_digits_tail(h0, td, p, vmin)
        else:
            h = shift(g, a, j)
            cnt, why = strassmann_err(p, h)
            if cnt is None:
                raise ValueError(f"class {a} mod p^{j}: {why}")
            if cnt == 0:
                return
            if cnt == 1 and j > 0:
                out.append((a, j))
                return
            if j >= j_max:
                raise ValueError(f"class {a} mod p^{j}: {cnt} roots not separated")
            vmin = min(v for v in h.head_vals() if v is not None)
            td = getattr(h, "_tail_evals", None)
            if td is not None:
                digits = zero_digits_tail(h.c[0], td, p, vmin)
            else:
                pc = getattr(h, "_pari_c", None)
                digits = zero_digits(pari(h.c) if pc is None else pc, p, vmin)
        for d in digits:
            rec(a + int(d) * p**j, j + 1)
    try:
        rec(0, 0)
    except ValueError as e:
        return None, str(e)
    if len(out) > total:
        return None, "more classes than the Strassmann bound"
    return out, "ok"


def refine_for_k(p, g, Ls, logGs, a, j, j_max=12):
    """For a class (a, j) holding exactly one root of g, descend into the sub-class holding it until every
    L_i(a + p^j U) is constant mod logG_i p^2 (all coefficients n >= 1 and the tail errors of the shifted L_i
    have ord >= ord(logG_i) + 2). Returns (a, j, [k_i mod p^2 or None if ord(k_i) < 0])."""
    ls_t = tuple(Ls)
    lgs_t = tuple(logGs)
    ls_key = tuple(id(L) for L in ls_t) + tuple(id(lg) for lg in lgs_t)
    has_base = getattr(g, "shift_base", None) is not None and g.e == 0
    vlgs = None
    needs = None
    while True:
        hit = _K_CLASS_CACHE.get((ls_key, a, j))
        if hit is not None and hit[0] == ls_t and hit[1] == lgs_t:
            if hit[2] is not None:
                return a, j, list(hit[2])
            ok = False
        else:
            if vlgs is None:
                vlgs = [int(pari.valuation(lg, p)) for lg in lgs_t]
                needs = [vlg + 2 for vlg in vlgs]
            ok = True
            ks = []
            for L, lg, vlg, need in zip(ls_t, lgs_t, vlgs, needs):
                if _env_lin_lt(L.s, L.b, L.N, need - j) or _env_lin_lt(L.s, L.b, 1, need - j):
                    ok = False
                    break
                h = shift(L, a, j)
                h_vals = h.head_vals()
                if _lt_frac_int(h.err.base, need) or _env_lin_lt(h.s, h.b, 1, need):
                    ok = False
                    break
                if h.e == 0:
                    if _env_lin_lt(h.s, h.b, h.N, need):
                        ok = False
                        break
                elif h.env_min_from(h.N) < need:
                    ok = False
                    break
                bad_head = False
                for n_idx in range(1, h.N):
                    vn = h_vals[n_idx]
                    if vn is None:
                        cn = h.c[n_idx]
                        if str(pari.type(cn)) == "t_PADIC" and int(pari.padicprec(cn, p)) < need:
                            bad_head = True
                            break
                    elif vn < need:
                        bad_head = True
                        break
                if bad_head:
                    ok = False
                    break
                # the constant term is known to absolute precision min(its own precision, the tail error);
                # k mod p^2 needs the quotient to 2 digits, and "not integral" needs its valuation exact
                # (review of 2026-12-23: the first version did not check this)
                c0 = h.c[0]
                known = min(int(pari.padicprec(c0, p)), math.floor(h.err[0]))
                if c0 != 0 and int(pari.valuation(c0, p)) < vlg:          # k not integral
                    if known <= int(pari.valuation(c0, p)):
                        raise ValueError("ord(k) < 0 not proved: constant term not known beyond its valuation")
                    ks.append(None)
                elif known - vlg < 2:
                    raise ValueError(f"k not known mod p^2: constant term known to p^{known}, ord(logG) = {vlg}")
                else:
                    kv = (c0 + padic_zero(pari, p, known)) / lg
                    # the quotient's own precision covers that of logG too (second review of 2026-12-23)
                    if int(pari.padicprec(kv, p)) < 2:
                        raise ValueError("k not known mod p^2: quotient (or logG) not known to two digits")
                    ks.append(int(pari.lift(kv + padic_zero(pari, p, 2))) % p**2)
            if ok:
                _K_CLASS_CACHE[(ls_key, a, j)] = (ls_t, lgs_t, list(ks))
                return a, j, ks
            _K_CLASS_CACHE[(ls_key, a, j)] = (ls_t, lgs_t, None)
        if j >= j_max:
            raise ValueError(f"k not constant by depth {j_max}")
        # Since (a, j) holds a unique root, one Hensel step predicts the next digit d mod p;
        # we verify strassmann_err == 1 directly and fall back to scanning all p digits otherwise.
        nxt = []
        if has_base:
            cnt, _, info = strassmann_shift_base(g, a, j)
            if cnt == 1:
                h0_raw, h1_raw, v1, vmin, _ = info
                if v1 == vmin:
                    pv = pari(p) ** vmin
                    h0 = h0_raw / pv
                    h1 = h1_raw / pv
                    if int(pari.padicprec(h0, p)) >= 1 and int(pari.padicprec(h1, p)) >= 1:
                        d = int(pari.lift((-h0 / h1) + padic_zero(pari, p, 1))) % p
                        cand = a + d * p**j
                        if strassmann_shift_base(g, cand, j + 1)[0] == 1:
                            nxt = [cand]
            if not nxt:
                nxt = [a + d * p**j for d in range(p) if strassmann_shift_base(g, a + d * p**j, j + 1)[0] == 1]
        else:
            h = shift(g, a, j)
            cnt, _ = strassmann_err(p, h)
            if cnt == 1:
                vals = h.head_vals()
                vmin = min(v for v in vals if v is not None)
                if len(vals) > 1 and vals[1] == vmin:
                    pv = pari(p) ** vmin
                    h0 = h.c[0] / pv
                    h1 = h.c[1] / pv
                    if int(pari.padicprec(h0, p)) >= 1 and int(pari.padicprec(h1, p)) >= 1:
                        d = int(pari.lift((-h0 / h1) + padic_zero(pari, p, 1))) % p
                        cand = a + d * p**j
                        if strassmann_err(p, shift(g, cand, j + 1))[0] == 1:
                            nxt = [cand]
            if not nxt:
                nxt = [a + d * p**j for d in range(p) if strassmann_err(p, shift(g, a + d * p**j, j + 1))[0] == 1]
        if len(nxt) != 1:
            raise ValueError(f"root not isolated in a unique sub-class at depth {j + 1}: {len(nxt)}")
        a, j = nxt[0], j + 1



def psi_xy(Es, n):
    """psi_n on the short model Es as (A, B): psi_n = A(x) + y B(x) (src/local_heights.psi convention)."""
    f = pari.elldivpol(Es, n)
    if n % 2:
        return f, pari(0)
    cubic = pari("x^3") + Es[3] * pari("x") + Es[4]
    q, r = pari.divrem(f, 2 * cubic)
    assert r == 0
    return pari(0), q


def ev(p, AB, sx, sy):
    A, B = AB
    out = const(pari, p, 0, N, PREC)
    if A != 0:
        out = out + poly_at(p, A, sx)
    if B != 0:
        out = out + poly_at(p, B, sx) * sy
    return out


def lam_and_log_w(p, Em, qx, qy):
    """lambda_p(Q) and L(t(2Q))/2 when Q reduces to a nonzero 2-torsion point (y not a unit)."""
    Es, ch, _, FL, psi14 = _curve_data(Em, p)
    sx, sy = change_point(pari, p, qx, qy, ch, PREC)
    psi = {k: ev(p, psi14[k], sx, sy) for k in (1, 2, 3)}
    A4, B4 = psi14[4]
    assert A4 == 0
    omega = poly_at(p, B4, sx).scale(pari("1/4"))          # omega_2 = psi_4 psi_1^2 / (4y) = B_4 / 4
    ratio = -((sx * psi[2] * psi[2] - psi[1] * psi[3]) * inv(omega))
    tR = ratio * psi[2]
    Sser = _sigma_over_t(Es, p)
    tsmall = refit_pos(tR)
    eps = sigma_envelope(p, PREC - 6)
    S1 = compose_small(tsmall, lambda n: Sser.polcoef(n), a_e=0, drop_constant=True, n_avail=NT - 1, a_s=-eps)
    lam = (log_unit(p, ratio) + compose_small(S1, log1p_coeff(pari, p))).scale(pari(-2) / 4)
    z = compose_small(tsmall, lambda n: FL.polcoef(n), a_e=1, n_avail=NT - 1)
    return lam, z.scale(pari(1) / 2), int(pari.valuation(ratio.c[0], p)), int(pari.valuation(psi[2].c[0], p))



def _cached_targets(m, n, family, qc, k_idx, p):
    """Cached (targets, gp_vec, precs, min_prec, neg_flag) for build_W_targets on one curve/k_idx."""
    key = (id(pari), m, n, family, k_idx, p, qc.prec)
    hit = _TARGETS_CACHE.get(key)
    if hit is None:
        targets, _ = build_W_targets(pari, m, n, qc.E1m, qc.ch1, qc.E2m, qc.ch2, qc.c, qc.roots, k_idx, p, qc.prec)
        hit = {"targets": targets, "buckets": {}, "gp_vec": None, "prec_min": None}
        if targets:
            # Minimum p-adic precision across all targets and whether every target is p-integral.
            # (If any target has negative valuation, fall back to the GP vector filter or full scan.)
            vals = [None if t == 0 else int(pari.valuation(t, p)) for t in targets]
            all_int = all(v is None or v >= 0 for v in vals)
            precs = [int(pari.padicprec(t, p)) if str(pari.type(t)) == "t_PADIC" else 10**9 for t in targets]
            hit["all_int"] = all_int
            hit["prec_min"] = min(precs)
            hit["precs"] = precs
        _TARGETS_CACHE[key] = hit
    return hit


def _filter_targets(p, rho, cache_entry):
    """Return the subset of targets that are NOT provably Strassmann-bound-0 at this disk's rho.

    Every skipped target t is p-integral, has v_p(rho_0 - t) < M where
      M <= min(v_p(rho_k) for k>=1, floor(rho.s*N + min(rho.b, 0)), padicprec(rho_0), padicprec(t)),
    so strassmann(p, rho - t) is mathematically guaranteed to return (0, 'ok')."""
    targets = cache_entry["targets"]
    if COMPARE or len(targets) <= 16 or not cache_entry.get("all_int", False):
        return targets
    r0 = rho.c[0]
    if r0 != 0 and int(pari.valuation(r0, p)) < 0:
        return targets
    vals = rho.head_vals()
    # Minimum proved valuation among coefficients k >= 1 (using padicprec for exact/inexact zeros).
    v_pos = []
    for k in range(1, rho.N):
        if vals[k] is None:
            v_pos.append(int(pari.padicprec(rho.c[k], p)) if str(pari.type(rho.c[k])) == "t_PADIC" else 10**9)
        else:
            v_pos.append(vals[k])
    prec0 = int(pari.padicprec(r0, p)) if str(pari.type(r0)) == "t_PADIC" else 10**9
    tail_bound = math.floor(rho.s * rho.N + min(rho.b, 0))
    M = min(v_pos + [tail_bound, prec0, cache_entry["prec_min"]])
    if M < 1:
        return targets
    buckets = cache_entry["buckets"]
    if M not in buckets:
        mod = p ** M
        pz = padic_zero(pari, p, M)
        bk = {}
        for t in targets:
            rk = int(pari.lift(t + pz)) % mod
            bk.setdefault(rk, []).append(t)
        buckets[M] = bk
    mod = p ** M
    key = int(pari.lift(r0 + padic_zero(pari, p, M))) % mod
    return buckets[M].get(key, [])


def _eval_targets_collapsed(p, rho, Ls, logGs, targets, t_entry, is_weierstrass=False):
    """Evaluate strassmann + verify_roots + refine_for_k across targets by collapsing targets
    congruent mod p^K into a single representative t_rep = rk + O(p^K).

    Because PARI propagates the O(p^K) uncertainty through every valuation, Strassmann,
    isolation, and Hensel refinement step, any bucket that finishes without raising ValueError
    or returning None proves the exact same k_pairs for every target in that bucket. Any bucket
    that hits a precision limit (or g.c[0] == 0 mod p^K) is split to K + 1, falling back to
    full-precision per-target evaluation at K_max or singleton buckets. On Weierstrass disks,
    any exact T = 0 target (rho.c[0] - t == 0) is handled first with exact T^2 division so an
    inexact bucket representative never enters the T^2 division branch."""
    out = []

    def eval_exact(targ, allow_w_zero):
        g = target_series(rho, targ)
        bound, _why = strassmann(p, g)
        if allow_w_zero and g.c[0] == 0:
            # T = 0 is the rational Weierstrass point W; see comment in weierstrass_disk.
            assert all(g.c[k] == 0 for k in range(1, g.N, 2)), "rho not even to precision"
            if g.e != 0:
                raise ValueError("dividing by T^2 needs e = 0 (flog(k + 2) > flog(k) otherwise)")
            g = BSeries(pari, p, g.c[2:], g.s, g.b + 2 * g.s, g.e)
            assert g.c[0] != 0, "H(0) not provably nonzero: W may not be a simple double root"
        rts, msg = verify_roots(p, g)
        mine = sorted(tuple(refine_for_k(p, g, Ls, logGs, a, j)[2]) for a, j in (rts or []))
        out.append({"k_pairs": list(mine), "bound": bound, "classes": rts, "message": msg,
                    "k_proved": sorted(map(str, mine)), "k_old": None, "same": None})

    rem = targets
    if is_weierstrass:
        exact_zeros = [t for t in targets if (rho.c[0] - t) == 0]
        if len(exact_zeros) > 1:
            raise AssertionError("targets not distinct at T = 0")
        if exact_zeros:
            eval_exact(exact_zeros[0], allow_w_zero=True)
            rem = [t for t in targets if (rho.c[0] - t) != 0]

    K_min = min(3, t_entry["prec_min"])
    K_max = min(6, t_entry["prec_min"])
    if K_min < 1 or len(rem) <= 16:
        for t in rem:
            eval_exact(t, allow_w_zero=False)
        return out

    def process_bucket(bucket, K):
        if len(bucket) == 1 or K > K_max:
            for t in bucket:
                eval_exact(t, allow_w_zero=False)
            return
        mod = p ** K
        pz = padic_zero(pari, p, K)
        groups = {}
        for t in bucket:
            rk = int(pari.lift(t + pz)) % mod
            groups.setdefault(rk, []).append(t)
        for rk, sub in groups.items():
            if len(sub) == 1:
                eval_exact(sub[0], allow_w_zero=False)
                continue
            t_rep = pari(rk) + pz
            g = target_series(rho, t_rep)
            # Never pass an inexact zero (rho.c[0] == rk mod p^K) into strassmann or T^2 division.
            if g.c[0] == 0:
                process_bucket(sub, K + 1)
                continue
            try:
                bound, _why = strassmann(p, g)
                if bound is None:
                    process_bucket(sub, K + 1)
                    continue
                rts, msg = verify_roots(p, g)
                if rts is None:
                    process_bucket(sub, K + 1)
                    continue
                mine = sorted(tuple(refine_for_k(p, g, Ls, logGs, a, j)[2]) for a, j in rts)
            except ValueError:
                process_bucket(sub, K + 1)
                continue
            out.append({"k_pairs": list(mine), "bound": bound, "classes": rts, "message": msg,
                        "k_proved": sorted(map(str, mine)), "k_old": None, "same": None})

    process_bucket(rem, K_min)
    return out


def ordinary_disk(m, n, family, p, x0, ys=None, gens=None):
    """Proved root classes and k pairs on an ordinary residue disk x = x0 + pT, with the old code's for comparison.
    ys: if given, the branch of Y with Y(0) = ys mod p (as covering_qc.run_qc chooses it).
    gens: the Mordell-Weil generators to use (run_qc_proved passes the sieve's, so that k counts
    multiples of the same generators); None finds them as CoveringQC does."""
    out = {"targets": []}
    if p <= 3:
        raise ValueError("p must be > 3 (short model, Mazur-Tate sigma)")
    qc = _disk_qc(m, n, family, p, gens)
    if gens is not None and any(str(qc.G[i]) != str(gens[i]) for i in (1, 2)):
        raise ValueError("the disk does not use the caller's generators")
    c, roots = qc.c, qc.roots
    r1, r2, r3 = roots
    X, Y, y0 = disk_coords(pari, qc.f, p, x0)
    if ys is not None and int(pari.lift(y0 + padic_zero(pari, p, 1))) % p != ys % p:
        Y, y0 = Y.scale(-1), -y0
        assert int(pari.lift(y0 + padic_zero(pari, p, 1))) % p == ys % p
    kA = qc.k_pair[0]
    T1m, T2m = qc._T_pts(kA)
    R = r1 * r2 * r3
    iX = inv(X)
    x1, y1 = change_point(pari, p, (X * X).scale(c), Y.scale(c), qc.ch1, PREC)
    x2, y2 = change_point(pari, p, (iX * iX).scale(-c * R), (Y * iX * iX * iX).scale(c * R), qc.ch2, PREC)
    q1 = add_const_point(pari, p, qc.E1m, x1, y1, T1m, PREC)
    q2 = add_const_point(pari, p, qc.E2m, x2, y2, T2m, PREC)
    l1, L1 = lam_and_log(p, qc.E1m, *q1)
    l2, L2 = lam_and_log(p, qc.E2m, *q2)
    rho = (l1 - (L1 * L1).scale(qc.c_ht[1])) - (l2 - (L2 * L2).scale(qc.c_ht[2]))
    D_c = min(PREC - 6, qc.prec + 4)          # precisions of c in lam_and_log* and in qc.hG
    rho = rho + c_error(L1, D_c) + c_error(L2, D_c)
    if COMPARE:      # reference rho from covering_qc on the same disk
        T_var = pari("T") + pari(f"O(T^{N})")
        Xp = pari(x0) + padic_zero(pari, p, PREC) + (pari(p) + padic_zero(pari, p, PREC)) * T_var
        Yp = pari.sqrt(pari.subst(qc.f, "x", Xp))
        if int(pari.valuation(Yp.polcoef(0) - y0, p)) < 1:
            Yp = -Yp
        rho_ref, L1ref, L2ref = qc.eval_rho_and_logs(Xp, Yp, kA)
        agree = [99 if rho.c[k] == rho_ref.polcoef(k) else int(pari.valuation(rho.c[k] - rho_ref.polcoef(k), p)) for k in range(N - 4)]
        out["rho_agreement"] = min(agree)
    out["envelope"] = (str(rho.s), str(rho.b), rho.e)
    t_entry = _cached_targets(m, n, family, qc, kA, p)
    targets = _filter_targets(p, rho, t_entry)
    if not COMPARE and len(targets) > 16 and t_entry.get("all_int", False):
        out["targets"] = _eval_targets_collapsed(
            p, rho, (L1, L2), (qc.logG[1], qc.logG[2]), targets, t_entry, is_weierstrass=False
        )
        return out
    for targ in targets:
        g = target_series(rho, targ)
        bound, _why = strassmann(p, g)
        rts, msg = verify_roots(p, g)
        mine = sorted(tuple(refine_for_k(p, g, (L1, L2), (qc.logG[1], qc.logG[2]), a, j)[2]) for a, j in (rts or []))
        # the old code's k values, from its approximate roots
        olds = None
        if COMPARE:
            _, ort, _r_prec = qc.roots_of_series(rho_ref, targ)
            olds = []
            for rt in ort:
                kk = []
                for Lser, i in ((L1ref, 1), (L2ref, 2)):
                    kv = pari.subst(pari.truncate(Lser), "T", rt) / qc.logG[i]
                    kk.append(None if int(pari.valuation(kv, p)) < 0 else int(pari.lift(kv + padic_zero(pari, p, 2))) % p**2)
                olds.append(tuple(kk))
        out["targets"].append({"k_pairs": list(mine), "bound": bound, "classes": rts, "message": msg, "k_proved": sorted(map(str, mine)),
                               "k_old": None if olds is None else sorted(map(str, olds)),
                               "same": None if olds is None else sorted(map(str, mine)) == sorted(map(str, olds))})
    return out


def weierstrass_disk(m, n, family, p, x0, gens=None):
    """Proved root classes and k pairs on the residue disk of a rational Weierstrass point, with the old code's.
    gens: as for ordinary_disk."""
    out = {"targets": []}
    if p <= 3:
        raise ValueError("p must be > 3 (short model, Mazur-Tate sigma)")
    qc = _disk_qc(m, n, family, p, gens)
    if gens is not None and any(str(qc.G[i]) != str(gens[i]) for i in (1, 2)):
        raise ValueError("the disk does not use the caller's generators")
    c, roots = qc.c, qc.roots
    r1, r2, r3 = roots
    w_a, w_b = qc.w_xs
    kA, kB = qc.k_pair
    w_map = {}
    for xw, k_use in ((w_a, kB), (-w_a, kB), (w_b, kA), (-w_b, kA)):
        w_map[xw % p] = (xw, k_use)
    x_w, k_use = w_map[x0]
    # X = x_w + g(Y^2), Y = p T
    h = pari("h")
    F = pari.subst(qc.f, "x", x_w + h)
    assert F.polcoef(0, "h") == 0 and int(pari.valuation(F.polcoef(1, "h"), p)) == 0
    # g(w) = F^-1, integral since F'(0) is a unit. F has integer coefficients; reversing it over Z_p with
    # relative precision PREC + 4 (PARI tracks every loss) gives g to absolute precision >= PREC + 4,
    # beyond the PREC that Y carries, so nothing is lost, and avoids exact rationals that grow with NT.
    assert all(pari.denominator(F.polcoef(k, "h")) == 1 for k in range(int(pari.poldegree(F, "h")) + 1))
    g = pari.serreverse(F * (1 + padic_zero(pari, p, PREC + 4)) + pari(f"O(h^{NT})"))
    Yc = [pari(0), pari(p) + padic_zero(pari, p, PREC)] + [pari(0)] * (N - 2)
    Y = BSeries(pari, p, Yc, 1, 0)
    Y2 = refit(Y * Y, Fraction(1, 2))
    Gx = compose_small(Y2, lambda k: pari.polcoef(g, k, "h"), a_e=0, n_avail=NT - 1)
    X = Gx + const(pari, p, x_w, N, PREC)
    T1m, T2m = qc._T_pts(k_use)
    R = r1 * r2 * r3
    iX = inv(X)
    x1, y1 = change_point(pari, p, (X * X).scale(c), Y.scale(c), qc.ch1, PREC)
    x2, y2 = change_point(pari, p, (iX * iX).scale(-c * R), (Y * iX * iX * iX).scale(c * R), qc.ch2, PREC)
    q1 = add_const_point(pari, p, qc.E1m, x1, y1, T1m, PREC)
    q2 = add_const_point(pari, p, qc.E2m, x2, y2, T2m, PREC)
    l1, L1, _vr1, _vp1 = lam_and_log_w(p, qc.E1m, *q1)
    l2, L2, _vr2, _vp2 = lam_and_log_w(p, qc.E2m, *q2)
    rho = (l1 - (L1 * L1).scale(qc.c_ht[1])) - (l2 - (L2 * L2).scale(qc.c_ht[2]))
    D_c = min(PREC - 6, qc.prec + 4)          # precisions of c in lam_and_log* and in qc.hG
    rho = rho + c_error(L1, D_c) + c_error(L2, D_c)
    if COMPARE:      # reference, as covering_qc.run_qc does on this disk
        T_var = pari("T") + pari(f"O(T^{N})")
        pp = pari(p) + padic_zero(pari, p, qc.prec + 5)
        Yp = pp * T_var
        Xp = pari(x_w) + 0 * T_var
        fprime = pari.deriv(qc.f, "x")
        for _ in range(6):
            Xp = Xp - (pari.subst(qc.f, "x", Xp) - Yp**2) / pari.subst(fprime, "x", Xp)
        Xp = pari(x_w) + (Xp - Xp.polcoef(0))
        rho_ref, L1ref, L2ref = qc.eval_rho_and_logs(Xp, Yp, k_use, is_weierstrass=True)
        agree = [99 if rho.c[k] == rho_ref.polcoef(k) else int(pari.valuation(rho.c[k] - rho_ref.polcoef(k), p)) for k in range(N - 4)]
        out["rho_agreement"] = min(agree)
    out["envelope"] = (str(rho.s), str(rho.b), rho.e)
    t_entry = _cached_targets(m, n, family, qc, k_use, p)
    targets = _filter_targets(p, rho, t_entry)
    if not COMPARE and len(targets) > 16 and t_entry.get("all_int", False):
        out["targets"] = _eval_targets_collapsed(
            p, rho, (L1, L2), (qc.logG[1], qc.logG[2]), targets, t_entry, is_weierstrass=True
        )
        return out
    for targ in targets:
        g = target_series(rho, targ)
        bound, _why = strassmann(p, g)
        if g.c[0] == 0:
            # T = 0 is the rational Weierstrass point W; rho(W) is one of the targets exactly (each local term
            # extends continuously to W and the product formula holds there; to be written in docs/math), and the computed targets are distinct to working precision,
            # so this target IS rho(W) and g(0) = 0 exactly. rho is even in T (the involution Y -> -Y fixes
            # the disk and rho), so g = T^2 H with H's coefficients g_{k+2}; count the roots of H instead.
            assert all(g.c[k] == 0 for k in range(1, g.N, 2)), "rho not even to precision"
            assert sum(1 for t2 in targets if (rho.c[0] - t2) == 0) == 1, "targets not distinct at T = 0"
            if g.e != 0:
                raise ValueError("dividing by T^2 needs e = 0 (flog(k + 2) > flog(k) otherwise)")
            g = BSeries(pari, p, g.c[2:], g.s, g.b + 2 * g.s, g.e)   # head shortened by 2; tail by the envelope
            # W is an exact double root only if H(0) = g_2 != 0: a p-adic number known to its precision
            assert g.c[0] != 0, "H(0) not provably nonzero: W may not be a simple double root"
        rts, msg = verify_roots(p, g)
        mine = []
        for a, j in (rts or []):
            mine.append(tuple(refine_for_k(p, g, (L1, L2), (qc.logG[1], qc.logG[2]), a, j)[2]))
        olds = None
        if COMPARE:
            _, ort, r_prec = qc.roots_of_series(rho_ref, targ)
            olds = []
            for rt in ort:
                if rt == 0 or int(pari.valuation(rt, p)) >= r_prec - 1:
                    continue
                kk = []
                for Lser, i in ((L1ref, 1), (L2ref, 2)):
                    kv = pari.subst(pari.truncate(Lser), "T", rt) / qc.logG[i]
                    kk.append(None if int(pari.valuation(kv, p)) < 0 else int(pari.lift(kv + padic_zero(pari, p, 2))) % p**2)
                olds.append(tuple(kk))
        out["targets"].append({"k_pairs": list(mine), "bound": bound, "classes": rts, "message": msg, "k_proved": sorted(map(str, mine)),
                               "k_old": None if olds is None else sorted(map(str, olds)),
                               "same": None if olds is None else sorted(map(str, mine)) == sorted(map(str, olds))})
    return out


def run_qc_proved(qc, use_symmetry=True, compare=False):
    """See _run_qc_proved. compare: also run the old code's root finder on each disk (diagnostic only)."""
    global COMPARE
    previous, COMPARE = COMPARE, compare
    try:
        return _run_qc_proved(qc, use_symmetry)
    finally:
        COMPARE = previous


def target_series(rho, targ):
    """rho - targ as a BSeries that shares rho's shifted coefficients (see bseries.shift)."""
    t = const(pari, rho.p, targ, rho.N, PREC)
    g = rho - t
    g.shift_base, g.shift_delta0 = rho, t.c[0]
    return g


def _run_qc_proved(qc, use_symmetry=True):
    """covering_qc.CoveringQC.run_qc with the root handling replaced by proved counts.

    The torsion tables, the residue disks visited, the symmetries and the CRT combination are those of
    run_qc (src/covering_qc.py is kept unchanged: the R-019 record pins it); only the pairs
    (k1, k2) mod p^2 come from verify_roots and refine_for_k instead of approximate roots. Returns
    (M1, M2, candidates, meta) for covering_qc.mw_sieve. It uses the caller's PARI instance and sets
    the disk settings itself (n_ord_tiers and n_w_tiers: (terms, prec), cheapest first)."""
    global pari
    pari = qc.pari                   # the caller's PARI instance (review of 2026-12-23: no hidden setup)
    _SIGMA.clear()
    _DISK_QC.clear()                 # caches hold one fiber's disk settings at a time
    _CURVE_CACHE.clear()
    _TARGETS_CACHE.clear()
    _K_CLASS_CACHE.clear()
    clear_shift_memo()
    from covering_qc import _crt_combine
    from qc_common import mw_tables

    p = qc.p
    kA, kB = qc.k_pair
    Ep = {i: pari.ellinit(qc.Em[i], p) for i in (1, 2)}

    red_pt, ord_Gp, pt_to_kt = mw_tables(pari, Ep, qc.G, qc.tors, p)
    f0 = int(pari.subst(qc.f, "x", 0)) % p
    if f0 == 0 or pari.kronecker(f0, p) != -1:
        raise ValueError("x=0 has Q_p points")
    if pari.kronecker(qc.c % p, p) != -1:
        raise ValueError("x=inf has Q_p points")
    pe = p * p
    M1, M2 = math.lcm(pe, ord_Gp[1]), math.lcm(pe, ord_Gp[2])
    candidates = set()
    unproved = 0

    def add(a1, t1, a2, t2, sym_x, sym_y):
        candidates.add((a1 % M1, t1, a2 % M2, t2))
        if sym_y:
            candidates.add(((-a1) % M1, qc.tors_neg[1][t1], (-a2) % M2, qc.tors_neg[2][t2]))
        if sym_x:
            candidates.add((a1 % M1, t1, (-a2) % M2, qc.tors_neg[2][t2]))
            if sym_y:
                candidates.add(((-a1) % M1, qc.tors_neg[1][t1], a2 % M2, t2))

    w_a, w_b = qc.w_xs
    w_map = {xw % p: (xw, k_use) for xw, k_use in ((w_a, kB), (-w_a, kB), (w_b, kA), (-w_b, kA))}
    prod_r = qc.roots[0] * qc.roots[1] * qc.roots[2]
    x_end = (p - 1) // 2 + 1 if use_symmetry else p
    for x0 in range(1, x_end):
        fx = int(pari.subst(qc.f, "x", x0)) % p
        if fx == 0:
            x_exact, _ = w_map[x0]
            P1_0 = red_pt(1, pari.ellchangepoint([qc.c * x_exact**2, 0], qc.ch1))
            P2_0 = red_pt(2, pari.ellchangepoint([-qc.c * (prod_r // (x_exact**2)), 0], qc.ch2))
            kt1, kt2 = pt_to_kt[1].get(str(P1_0), []), pt_to_kt[2].get(str(P2_0), [])
            if not kt1 or not kt2:
                continue
            res = _with_tiers(run_qc_proved.n_w_tiers,
                              lambda x0=x0: weierstrass_disk(qc.m, qc.n, qc.family, p, x0, gens=qc.G), qc.pari)
            sym = (use_symmetry, False)
        else:
            if pari.kronecker(fx, p) != 1:
                continue
            ys = int(pari.sqrt(pari.Mod(fx, p)).lift())
            if not use_symmetry:
                raise NotImplementedError("use_symmetry=False is not ported")
            P1_0 = red_pt(1, pari.ellchangepoint([qc.c * x0**2, qc.c * ys], qc.ch1))
            P2_0 = red_pt(2, pari.ellchangepoint([-qc.c * prod_r * pow(x0, -2, p), qc.c * prod_r * ys * pow(x0, -3, p)], qc.ch2))
            kt1, kt2 = pt_to_kt[1].get(str(P1_0), []), pt_to_kt[2].get(str(P2_0), [])
            if not kt1 or not kt2:
                continue
            res = _with_tiers(run_qc_proved.n_ord_tiers,
                              lambda x0=x0, ys=ys: ordinary_disk(qc.m, qc.n, qc.family, p, x0, ys=ys, gens=qc.G), qc.pari)
            sym = (use_symmetry, use_symmetry)
        for t in res["targets"]:
            if t["classes"] is None or t["bound"] is None:
                unproved += 1
                continue
            for k1, k2 in t["k_pairs"]:
                if k1 is None or k2 is None:
                    continue
                for a1, t1 in _crt_combine(k1 % pe, pe, kt1, ord_Gp[1], M1):
                    for a2, t2 in _crt_combine(k2 % pe, pe, kt2, ord_Gp[2], M2):
                        add(a1, t1, a2, t2, *sym)
    if unproved:
        raise ValueError(f"{unproved} targets without a proved root count")
    return M1, M2, candidates, {"ord_Gp": ord_Gp}


def _with_tiers(tiers, disk, pari_):
    """Run a disk at the cheapest (terms, prec) first and at the next only if some target is left
    without a proved count or the disk fails its checks. Every tier gives proved counts or none, so
    the first one that proves every target is as good as the largest."""
    last = None
    for n_terms, prec in tiers:
        configure(pari_, n_terms, prec)
        try:
            res = disk()
        except (ValueError, AssertionError) as e:   # a check failed at this precision: try the next tier
            last = e
            continue
        if all(t["classes"] is not None and t["bound"] is not None for t in res["targets"]):
            return res
        last = res
    if isinstance(last, Exception):
        raise last
    return last


run_qc_proved.n_ord_tiers = ((12, 24), (18, 30))
run_qc_proved.n_w_tiers = ((24, 30), (40, 40))
