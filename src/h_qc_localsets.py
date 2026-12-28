"""Bad-prime target sets of the quadratic Chabauty on the genus-2 quotient H of the fiber curve (src/h_qc.py), exact.

H: w^2 = (T^2 + U^2)(T^2 + V^2)(T^2 + W^2) has the quotients E1 = E_2a: y^2 = (x + U^2)(x + V^2)(x + W^2) by
phi1 = (T^2, w) and E2 = E_2b: y^2 = (x + V^2 W^2)(x + U^2 W^2)(x + U^2 V^2) by phi2 = (a0/T^2, a0 w/T^3), a0 = (UVW)^2,
on the models of curves() (docs/math/h-quotient-qc.md). With R = phi1(z), R' = phi2(z), Q1 = (0, UVW), the local term
of rho_1 (src/bielliptic_qc.py, [bianchi2020, Thm 6.1]) at a prime q is
    delta_q(z) = c1(R + Q1) + c1(R - Q1) - 2 c2(R') = 2 [c1(R) + c1(Q1) + 2 v_q(T) - c2(R')]
(c = lambda_q / log q on the given models, the normalisation of src/local_heights.py; the second form is the local
quasi-parallelogram law, checked on rational points in tests/test_h_qc.py). The term of rho_2 is kappa_q - delta_q with
kappa_q = 2 c1(Q1) + 2 c2(Q2) + 4 v_q(UVW), Q2 = (0, a0). Only z coming from C_{U,V,W}(Q_q) are kept (T^2 + d^2 squares in
Q_q for d = U, V, W): a cuboid point lies on C, so the target set over C(Q_q) suffices.

- Odd q: delta_q is 0 when q does not divide UVW (U^2 - V^2). Otherwise every bad reduction of E1 and E2 is multiplicative
  and the models are minimal (checked), so c depends only on v(x), v(psi_2) and whether the point reduces to the node
  [cremonaprickettsiksek2005, Prop. 5]: W_odd enumerates the valuation data (v(T), v(T^2 + d^2)) by refining q-adic
  classes of T until each is fixed or saturated (alpha = min(v(psi_2), n/2) constant), and keeps classes whose square
  conditions cannot be decided (a superset).
- q = 2: W_two_exact refines 2-adic classes T in 2^t (u + 2^k Z_2) until every valuation it needs is constant on the
  class (Taylor expansion), with c1 = -min(v phi_n(x), v psi_n^2(x)) / n^2 on the minimal model of E1 (n = c_2(E1);
  ellxn, the formula of local_heights.lambda_q) and the multiplicative formula for E2 (checked: E2 is multiplicative at 2).
- delta_xonly evaluates delta_q at one point exactly by the x-only formula on both curves; tests compare every class.

usage (library): local_sets(pari, U, V, W, G2) -> {q: ([delta values], kappa_q)}"""
import sys
from fractions import Fraction

from local_heights import lambda_q

sys.set_int_max_str_digits(0)


def vq(a, q):
    a = Fraction(a)
    if a == 0:
        return 10**9
    v, x, y = 0, a.numerator, a.denominator
    while x % q == 0:
        x //= q
        v += 1
    while y % q == 0:
        y //= q
        v -= 1
    return v


def curves(pari, U, V, W):
    a4 = U*U + V*V + W*W; a2 = U*U*V*V + U*U*W*W + V*V*W*W; a0 = (U*V*W)**2
    E1 = pari.ellinit([0, a4, 0, a2, a0]); E2 = pari.ellinit([0, a2, 0, a4*a0, a0**2])
    return a4, a2, a0, E1, E2


def cps_mult(n, xval, psi2val, at_node):
    """c (multiple of log q) for a point on a minimal model with multiplicative reduction I_n (n = 0: good)."""
    if xval < 0:
        return Fraction(-xval)
    if n == 0 or not at_node:
        return Fraction(0)
    a = min(Fraction(psi2val), Fraction(n, 2))
    return -a * (n - a) / n


def _odd_setup(pari, U, V, W, q):
    _a4, _a2, _a0, E1, E2 = curves(pari, U, V, W)
    info = {}
    for i, E in ((1, E1), (2, E2)):
        lr = pari.elllocalred(E, q)
        kod = int(lr[1]); f = int(lr[0])
        Em = pari.ellminimalmodel(E)
        if vq(int(E[11]), q) != vq(int(Em[11]), q):
            raise ValueError(f"model {i} not minimal at q={q}")
        if kod == 1:
            info[i] = 0
        elif kod > 4 and f == 1:
            info[i] = kod - 4
        else:
            raise ValueError(f"curve {i} at q={q}: Kodaira {kod}, not multiplicative")
    return info


def delta_from_data(q, U, V, W, n1, n2, t, s):
    """delta_q from t = v(T) and s = (s_U, s_V, s_W), s_d = v(T^2 + d^2) (s_d may be a saturated lower bound)."""
    vU, vV, vW = vq(U, q), vq(V, q), vq(W, q)
    vUVW = vU + vV + vW
    S = Fraction(s[0] + s[1] + s[2], 2)       # v(Y_R), Y_R = y_U y_V y_W
    # E1 = E_2a: node mod q at x0 = -V^2 (q | U), -U^2 (q | V or q | U^2 - V^2); good at q | W and other q
    if n1 and t >= 0:
        idx = 1 if vU > 0 else 0               # d = V if q | U else U
        at1 = s[idx] > 0
    else:
        at1 = False
    c1 = cps_mult(n1, 2*t, S, at1)          # psi2(R) = 2 Y_R, v(2) = 0
    # E2 = E_2b: node at x0' = 0 when q | UVW, at -V^2W^2 when q | U^2 - V^2
    xv2 = 2*vUVW - 2*t
    if n2 and xv2 >= 0:
        if vUVW > 0:
            at2 = xv2 > 0
        else:
            at2 = (s[0] - 2*t) > 0             # x(R') + V^2W^2 = V^2 W^2 (T^2+U^2)/T^2
    else:
        at2 = False
    c2 = cps_mult(n2, xv2, 2*vUVW + S - 3*t, at2)
    return 2 * (c1 + 2*t - c2)


def W_odd(pari, U, V, W, q, with_classes=False):
    """Exact set of delta_q over T in C_{U,V,W}(Q_q) (T != 0, infinity included as limits), by class refinement.
    Classes whose square conditions cannot be decided (saturated towers) are kept (superset)."""
    info = _odd_setup(pari, U, V, W, q)
    n1, n2 = info[1], info[2]
    ds = (U, V, W)
    vds = [vq(d, q) for d in ds]
    D = max(vds + [vq(U*U - V*V, q)])
    vals, classes = {}, []
    CAP = 2*max(n1, n2) + 8*D + 24
    for t in range(-1, D + 2):
        stack = [(u, 1) for u in range(1, q)]
        while stack:
            u, k = stack.pop()
            s, undecided, ok = [], False, True
            for d, vd in zip(ds, vds):
                if t > vd:
                    s.append(2*vd); continue
                if t < vd:
                    s.append(2*t); continue
                # t == vd: A = u^2 + (d/q^t)^2 mod q^k, T^2 + d^2 = q^{2t} (A + O(q^k))
                dd = d // q**vd
                A = (u*u + dd*dd) % q**k
                va = vq(A, q) if A else 10**9
                if va < k:
                    s.append(2*t + va)
                    unit = (A // q**va) % q
                    if va % 2 or pow(unit, (q - 1)//2, q) != 1:
                        ok = False
                else:
                    if 2*t + k >= CAP:
                        s.append(2*t + k); undecided = True
                    else:
                        s.append(None)
            if not ok:
                continue
            if None in s:
                stack += [(u + j*q**k, k + 1) for j in range(q)]
                continue
            dl = delta_from_data(q, U, V, W, n1, n2, t, s)
            vals.setdefault(dl, 0); vals[dl] += 1
            if with_classes:
                classes.append((t, u, k, tuple(s), undecided, dl))
    return (sorted(vals), classes) if with_classes else sorted(vals)


def c_rational(pari, E, q, P, G=None):
    """c at a rational point (torsion allowed, via the quasi-parallelogram law with a non-torsion auxiliary point)."""
    if int(pari.ellorder(E, P)) == 0:
        return lambda_q(pari, E, q, P)
    if G is not None:
        for k in range(1, 6):
            Gk = pari.ellmul(E, G, k)
            A, B = pari.elladd(E, Gk, P), pari.ellsub(E, Gk, P)
            if len(A) == 2 and len(B) == 2 and Gk[0] != P[0]:
                d = Gk[0] - P[0]
                return (lambda_q(pari, E, q, A) + lambda_q(pari, E, q, B) - 2*lambda_q(pari, E, q, Gk)
                        - 2*int(pari.valuation(d, q))) / 2
    for x0 in range(1, 10**4):
        fx = x0**3 + int(E[1])*x0**2 + int(E[3])*x0 + int(E[4])
        if fx > 0 and pari.issquare(fx):
            G = [x0, pari.sqrtint(fx)]
            if int(pari.ellorder(E, G)) == 0 and pari(G[0]) != P[0]:
                A, B = pari.elladd(E, G, P), pari.ellsub(E, G, P)
                if len(A) == 2 and len(B) == 2 and int(pari.ellorder(E, A)) == 0 and int(pari.ellorder(E, B)) == 0:
                    return (lambda_q(pari, E, q, A) + lambda_q(pari, E, q, B) - 2*lambda_q(pari, E, q, G)
                            - 2*vq(Fraction(int(pari.numerator(G[0] - P[0])), int(pari.denominator(G[0] - P[0]))), q)) / 2
    raise ValueError("no auxiliary point")


def _taylor(pari, g, T0):
    """Coefficients of g(T0 + h) as Fractions (g a PARI polynomial in T with rational coefficients)."""
    h = pari("h")
    gh = pari.subst(g, "T", T0 + h)
    d = int(pari.poldegree(gh, "h"))
    return [Fraction(str(pari.polcoef(gh, j, "h"))) for j in range(d + 1)]


def _val_on_class(pari, g, T0, m, q=2):
    """(v0, low, exact): v(g(T)) for T in T0 + q^m Z_q. exact=True: v(g) = v0 on the whole class.
    Otherwise v(g) >= low on the class. Also returns the constant term."""
    co = _taylor(pari, g, T0)
    v0 = vq(co[0], q)
    tail = min((vq(c, q) + j*m for j, c in enumerate(co) if j and c != 0), default=10**9)
    if v0 < tail:
        return v0, tail, True, co[0]
    return None, min(v0, tail), False, co[0]


def W_two_exact(pari, U, V, W, KMAX=48, BT=None, with_classes=False):
    """Exact set of delta_2 over T in C_{U,V,W}(Q_2), T != 0 (limits included), by 2-adic class refinement.
    E1 = E_2a: c from c = -min(v phi_n(x), v psi_n^2(x)) / n^2 on its minimal model, n = c_2(E1) (any n killing
    the component group); E2 = E_2b must be multiplicative at 2 (checked): CPS formula from v(psi_2^2(x))."""
    _a4, _a2, a0, E1, E2 = curves(pari, U, V, W)
    nu = vq(V, 2)
    c1Q = c_rational(pari, E1, 2, pari(f"[0, {U*V*W}]"))
    T = pari("T")
    E1m = pari.ellminimalmodel(E1); ch1 = pari("(e)->my(v); ellminimalmodel(e,&v); v")(E1)
    E2m = pari.ellminimalmodel(E2); ch2 = pari("(e)->my(v); ellminimalmodel(e,&v); v")(E2)
    sh1 = Fraction(-vq(Fraction(str(E1[11] / E1m[11])), 2), 6)
    sh2 = Fraction(-vq(Fraction(str(E2[11] / E2m[11])), 2), 6)
    lr2 = pari.elllocalred(E2m, 2)
    if int(lr2[1]) <= 4 or int(lr2[0]) != 1:
        raise ValueError("E_2b not multiplicative at 2")
    n2 = int(lr2[1]) - 4
    n1 = int(pari.elllocalred(E1m, 2)[3])
    u1, r1 = pari(ch1[0]), pari(ch1[1]); u2, r2 = pari(ch2[0]), pari(ch2[1])
    AB = pari.ellxn(E1m, n1)
    x1 = (T**2 - r1) / u1**2
    A1 = pari.subst(AB[0], "x", x1); B1 = pari.subst(AB[1], "x", x1)
    N2 = a0 - r2 * T**2; D2 = u2**2 * T**2
    b2, b4, b6 = E2m[5], E2m[6], E2m[7]
    P3 = 4*N2**3 + b2*N2**2*D2 + 2*b4*N2*D2**2 + b6*D2**3
    fs = [T**2 + d*d for d in (U, V, W)]
    if BT is None:
        BT = 2*nu + 2*n2 + 24
    vals, classes, undecided = {}, [], 0
    for t in range(-BT, BT + 1):
        stack = [(u, 3) for u in (1, 3, 5, 7)]
        while stack:
            u, k = stack.pop()
            T0 = Fraction(u) * Fraction(2)**t
            m = t + k
            need = False
            ok = True
            # square conditions on T^2 + d^2
            for f in fs:
                v, low, ex, c0 = _val_on_class(pari, f, T0, m)
                if not ex:
                    need = True; break
                if v % 2:
                    ok = False; break
                if low - v >= 3:
                    unit = (c0 / Fraction(2)**v)
                    if (unit.numerator * pow(unit.denominator, -1, 8)) % 8 != 1:
                        ok = False; break
                else:
                    need = True; break
            if not ok:
                continue
            if not need:
                vA, lA, eA, _ = _val_on_class(pari, A1, T0, m)
                vB, lB, eB, _ = _val_on_class(pari, B1, T0, m)
                if eA and eB:
                    mn = min(vA, vB)
                elif eA and vA <= lB:
                    mn = vA
                elif eB and vB <= lA:
                    mn = vB
                else:
                    need = True
            if not need:
                vN, lN, eN, _ = _val_on_class(pari, N2, T0, m)
                # x(R') near a root of N2 on the minimal model: only x integral matters there, which the lower
                # bound already shows when it is >= 0
                if not eN and lN - 2*vq(Fraction(str(u2)), 2) - 2*t < 0:
                    need = True
                else:
                    xv2 = (vN if eN else lN) - 2*vq(Fraction(str(u2)), 2) - 2*t
                    if xv2 < 0:
                        c2 = Fraction(-xv2)
                    else:
                        vP, lP, eP, _ = _val_on_class(pari, P3, T0, m)
                        if not eP:
                            if lP - 3*(2*vq(Fraction(str(u2)), 2) + 2*t) >= n2:   # saturated: alpha = n/2
                                psi2sq = n2
                            else:
                                need = True
                        else:
                            psi2sq = vP - 3*(2*vq(Fraction(str(u2)), 2) + 2*t)
                        if not need:
                            if psi2sq > 0:
                                a = min(Fraction(psi2sq, 2), Fraction(n2, 2))
                                c2 = -a*(n2 - a)/n2
                            else:
                                c2 = Fraction(0)
            if need:
                if k >= KMAX:
                    undecided += 1
                    continue
                stack += [(u, k + 1), (u + 2**k, k + 1)]
                continue
            c1 = -Fraction(mn, n1*n1)
            dl = 2*(c1 + sh1 + c1Q + 2*t - (c2 + sh2))
            vals[dl] = vals.get(dl, 0) + 1
            if with_classes:
                classes.append((t, u, k, dl))
    if undecided:
        raise ValueError(f"{undecided} classes undecided at depth {KMAX}")
    return (sorted(vals), classes) if with_classes else sorted(vals)


_XCACHE = {}


def delta_xonly(pari, U, V, W, q, T0, cache=None):
    """delta_q at T = T0 (rational, with T0^2 + d^2 squares in Q_q) from the exact x-only formula
    c = -min(v phi_n(x), v psi_n^2(x)) / n^2 on minimal models (n = c_q), via 2 [c1(R) + c1(Q1) + 2 v(T) - c2(R')]."""
    cache = _XCACHE if cache is None else cache
    key = (U, V, W, q)
    if key not in cache:
        _a4, _a2, a0, E1, E2 = curves(pari, U, V, W)
        mods = []
        for E in (E1, E2):
            Em = pari.ellminimalmodel(E); ch = pari("(e)->my(v); ellminimalmodel(e,&v); v")(E)
            n = int(pari.elllocalred(Em, q)[3])
            sh = Fraction(-vq(Fraction(str(E[11] / Em[11])), q), 6)
            mods.append((pari.ellxn(Em, n), n, ch, sh))
        c1Q = c_rational(pari, E1, q, pari(f"[0, {U*V*W}]"))
        cache[key] = (a0, mods, c1Q)
    a0, mods, c1Q = cache[key]

    def c(i, x):
        AB, n, ch, sh = mods[i]
        xm = (pari(str(x)) - ch[1]) / ch[0]**2
        A = pari.subst(AB[0], "x", xm); B = pari.subst(AB[1], "x", xm)
        vA = int(pari.valuation(A, q)) if A != 0 else 10**9; vB = int(pari.valuation(B, q)) if B != 0 else 10**9
        return -Fraction(min(vA, vB), n*n) + sh
    T0 = Fraction(T0)
    return 2*(c(0, T0*T0) + c1Q + 2*vq(T0, q) - c(1, Fraction(a0)/(T0*T0)))


def bad_primes(pari, U, V, W):
    """The primes dividing 2 U V W (U^2 - V^2): the only ones where delta_q can be nonzero."""
    return sorted({int(p) for p in pari.factor(abs(2*U*V*W*(U*U - V*V)))[0]})


def local_sets(pari, U, V, W, G2):
    """{q: (sorted delta_q values as strings, kappa_q as string)} at every bad prime; G2 a non-torsion point of E2
    (auxiliary point for c2 at the torsion point Q2)."""
    _a4, _a2, a0, E1, E2 = curves(pari, U, V, W)
    Q1 = pari(f"[0, {U*V*W}]"); Q2 = pari(f"[0, {a0}]")
    out = {}
    for q in bad_primes(pari, U, V, W):
        Wq = W_two_exact(pari, U, V, W) if q == 2 else W_odd(pari, U, V, W, q)
        kap = 2*c_rational(pari, E1, q, Q1) + 2*c_rational(pari, E2, q, Q2, G2) + 4*vq(U*V*W, q)
        out[q] = ([str(x) for x in Wq], str(kap))
    return out
