"""Exact local heights at primes q != p, in the normalisation of Bianchi [bianchi2020, Sec. 2] and of PARI.

A local height at q is returned as a rational number c with lambda_q(P) = c * log(q); "log" is the cyclotomic character
(log_p) in the p-adic setting and the real log in the real setting. Conventions (Bianchi, Lemma 2.1 and eq. (4)):

- on a model minimal at q, for P with nonsingular reduction: lambda_q(P) = log max{1, |x(P)|_q} = max(0, -ord_q x(P)) log q;
- other points, via a multiple R = nP with nonsingular reduction:
  lambda_q(P) = (lambda_q(nP) + 2 log|psi_n(P)|_q) / n^2, with psi_n the standard division polynomial
  ([n]P = (phi_n / psi_n^2, ...)); PARI's elldivpol(E, n) equals psi_n for n odd and psi_n * (2y + a1 x + a3) for n even;
- a non-minimal model: lambda_q = lambda_q^min + (1/6) log|Delta / Delta^min|_q.

The global p-adic height is h_p(P) = lambda_p(P) + sum_q lambda_q(P); tests/test_local_heights.py checks the q-parts against
Bianchi's Example 6.3.
"""
from fractions import Fraction

from bseries import padic_zero


def _ord(pari, q, a):
    a = pari(a)
    return 10**9 if a == 0 else int(pari.valuation(a, q))


def psi(pari, E, n, P):
    """The standard division polynomial psi_n at the affine point P = [x, y] (see module docstring)."""
    x, y = P
    f = pari.subst(pari.elldivpol(E, n), "x", x)
    if n % 2 == 0:
        f = f / (2 * y + E[0] * x + E[2])
    return f


def lambda_q(pari, E, q, P):
    """Rational c with lambda_q(P) = c * log q, for P in E(Q) on the model E (any model integral or not at q)."""
    if len(P) == 1:  # PARI's point at infinity is [0] (do not compare Gen vectors with ==)
        raise ValueError("lambda_q is not defined at the point at infinity")
    Em = pari.ellminimalmodel(E)
    change = pari("(e)->my(v); ellminimalmodel(e,&v); v")(E)
    Pm = pari.ellchangepoint(P, change)
    R, n = pari.ellnonsingularmultiple(Em, Pm)
    n = int(n)
    if list(R) == [0]:
        raise ValueError("a multiple of P is the point at infinity: torsion point")
    c = Fraction(max(0, -_ord(pari, q, R[0])))
    if n > 1:
        c = (c - 2 * _ord(pari, q, psi(pari, Em, n, Pm))) / (n * n)
    # back to the original model: lambda = lambda_min + (1/6) log|Delta/Delta_min|_q = lambda_min - ord_q(Delta/Delta_min)/6 log q
    c -= Fraction(_ord(pari, q, E[11] / Em[11]), 6)
    return c


def plog(pari, a, p, n):
    """Iwasawa p-adic logarithm of a nonzero rational a (log_p(p) = 0), to n p-adic digits."""
    from bseries import padic_zero
    a = pari(a)
    v = int(pari.valuation(a, p))
    return pari.log(a / pari(p) ** v + padic_zero(pari, p, n))


def lambda_p_rational(pari, E, p, n, P):
    """Local p-adic height lambda_p(P) of a RATIONAL point P, on a model minimal at every prime, p good ordinary.

    R = mP lies in the kernel of reduction at p and has nonsingular reduction everywhere, so lambda_p(R) = h_p(R) - log_p
    den x(R) (all q != p terms are log max{1,|x|_q}); then lambda_p(P) = (lambda_p(R) + 2 log_p psi_m(P)) / m^2.
    For p-adic (non-rational) points use the p-adic sigma function instead (not implemented yet).
    """
    from fiber_curves import padic_height

    m = int(pari.lcm(pari.ellcard(E, p), pari.ellnonsingularmultiple(E, P)[1]))
    R = pari.ellmul(E, P, m)
    lam_r = padic_height(pari, E, p, n, R) - plog(pari, pari.denominator(R[0]), p, n)
    return (lam_r + 2 * plog(pari, psi(pari, E, m, P), p, n)) / (m * m)


_SIGMA_WP_GP = {}


def _sigma_series_ref(pari, E, p, n, terms=40):
    """Reference implementation using PARI serreverse + subst (used for p <= 3 and tests)."""
    c = pari.ellpadics2(E, p, n)
    f = pari("(E,c,N)->my(L=ellformallog(E,N,'t), X=ellformalpoint(E,N,'t)[1], tz=subst(serreverse(L),'t,'z),"
             " xz=subst(X,'t,tz), g=xz-'z^-2+c); [L, intformal(intformal(g,'z),'z)]")
    return f(E, c, terms)


def sigma_series(pari, E, p, n, terms=40):
    """[L(t), G(z)] with sigma(z) = z * exp(-G(z)) the canonical p-adic sigma function (c = s2 = ellpadics2(E, p, n)):
    d^2/dz^2 log sigma = -(x(z) + c), z = L(t) the formal logarithm, t = -x/y.

    For p > 3, transforms E by a u=1 shift to its short model Es (preserving dz and shifting x(z) and s2
    by the same constant r = -b2/12) and uses the Weierstrass P-function recurrence instead of two series
    compositions (~33-38x faster in benchmarks; exact coefficient-for-coefficient match)."""
    if p <= 3:
        return _sigma_series_ref(pari, E, p, n, terms)
    b2 = E[0] ** 2 + 4 * E[1]
    r, s = -b2 / 12, -E[0] / 2
    t = -(E[0] * r + E[2]) / 2
    Es = pari.ellchangecurve(E, [1, r, s, t])
    c = pari.ellpadics2(E, p, n) + r
    key = id(pari)
    fn = _SIGMA_WP_GP.get(key)
    if fn is None:
        fn = pari(
            "(E,Es,c,N)->my(g2=-4*Es[4], g3=-4*Es[5], K=N\\2+1, ck=vector(K));"
            " if(K>=1, ck[1]=g2/20); if(K>=2, ck[2]=g3/28);"
            " for(k=3,K, ck[k]=3/((2*k+3)*(k-2))*sum(m=1,k-2,ck[m]*ck[k-1-m]));"
            " [ellformallog(E,N,'t), c*'z^2/2 + sum(k=1,K, ck[k]*'z^(2*k+2)/((2*k+1)*(2*k+2))) + O('z^(N+2))]"
        )
        _SIGMA_WP_GP[key] = fn
    return fn(E, Es, c, terms)


def lambda_p_kernel(pari, E, p, n, t0, series=None):
    """lambda_p at a p-adic point of the formal group with parameter t0 = -x/y (v_p(t0) >= 1): -2 log_p sigma(z0), z0 = L(t0).
    Works for non-rational points too (the residue-disk step needs this)."""
    from bseries import padic_zero
    L, G = series if series is not None else sigma_series(pari, E, p, n)
    t0 = t0 + padic_zero(pari, p, n + 4)
    z0 = pari.subst(pari.truncate(L), "t", t0)
    return -2 * (pari.log(z0 / pari(p) ** int(pari.valuation(z0, p))) - pari.subst(pari.truncate(G), "z", z0))


# --- the local sets W_q^E = { lambda_q(P) : P in E(Q_q) with q-integral coordinates on the given model } ---

def _bad_table(kod, n_comp, split):
    """Bianchi 2019, Table 1: values (multiples of log q) of lambda_q on non-identity components, minimal model.
    kod: PARI Kodaira code (elllocalred); n_comp: [E(Q_q):E_0(Q_q)]."""
    if kod > 4:                       # I_n, n = kod - 4
        n = kod - 4
        return {Fraction(-i * (n - i), n) for i in range(1, n // 2 + 1)} if split else {Fraction(-n, 4)}
    table = {3: {Fraction(-1, 2)}, 4: {Fraction(-2, 3)}, -4: {Fraction(-4, 3)}, -3: {Fraction(-3, 2)}}
    if kod in table:
        return table[kod]
    if kod <= -5 or kod == -1:        # PARI codes: -1 = I_0^*, -(4+n) = I_n^* (n >= 1)
        n = 0 if kod == -1 else -kod - 4
        return {Fraction(-1)} if n_comp == 2 else {Fraction(-1), Fraction(-(n + 4), 4)}
    raise ValueError(f"no table entry for Kodaira code {kod}")


def w_table_minimal(pari, Em, q):
    """W_q on q-integral points of a model Em that is minimal at q (Bianchi 2019, Prop. 2.4 + Table 1)."""
    lr = pari.elllocalred(Em, q)
    kod = int(lr[1])
    if kod == 1:
        return {Fraction(0)}
    n_comp = _component_index(pari, Em, q, kod, int(lr[3]))
    if n_comp == 1:
        return {Fraction(0)}
    split = kod > 4 and int(pari.ellap(Em, q)) == 1
    bad = _bad_table(kod, n_comp, split)
    return bad if (q == 2 and kod > 4 and split) else bad | {Fraction(0)}


def _component_index(pari, Em, q, kod, c):
    """[E(Q_q):E_0(Q_q)] = Tamagawa number c_q (elllocalred's 4th entry)."""
    return c


def w_sample(pari, E, q, K, prec=60):
    """Sampled W_q (multiples of log q) on the GIVEN model: all x mod q^K that lift to a q-adic point; any a1..a6.
    A check on w_table/w_set, not a proof (it only sees the residue classes mod q^K)."""
    a1, a2, a3, a4, a6 = (pari(E[i]) for i in range(5))
    # Work on the minimal model (lambda = log max{1,|x|} holds there), then shift by -ord_q(delta)/6 for the given model.
    # n = c_q kills E(Q_q)/E_0(Q_q). Keep n small: psi_n has degree ~ n^2 and a large n loses q-adic precision
    # (seen 2026-12-17: n = 12c gave garbage values).
    Em = pari.ellminimalmodel(E)
    change = pari("(e)->my(v); ellminimalmodel(e,&v); v")(E)
    shift = Fraction(-int(pari.valuation(E[11] / Em[11], q)), 6)
    n = int(pari.elllocalred(Em, q)[3])
    vals = set()
    for x0 in range(q**K):
        X = pari(x0) + padic_zero(pari, q, prec)
        disc = 4 * (X**3 + a2 * X**2 + a4 * X + a6) + (a1 * X + a3) ** 2   # (2y + a1 x + a3)^2
        if disc != 0 and not pari.issquare(disc):
            continue
        Y = ((pari.sqrt(disc) if disc != 0 else 0) - a1 * X - a3) / 2
        Pm = pari.ellchangepoint([X, Y], change)
        R = pari.ellmul(Em, Pm, n)
        if list(R) == [0]:
            continue
        lam = Fraction(max(0, -int(pari.valuation(R[0], q))))
        if n > 1:
            lam = (lam - 2 * int(pari.valuation(psi(pari, Em, n, Pm), q))) / (n * n)
        vals.add(lam + shift)
    return vals


def w_set(pari, E, q):
    """W_q on the GIVEN (possibly non-minimal) model, Bianchi 2019 Lemma 6.4 as summarised there:
    shift by log|delta|_q / 6 (delta = Delta / Delta_min) of the minimal-model set, plus 2k log q for 1 <= k <= ord_q(delta)/12.
    Checked against w_sample in tests."""
    Em = pari.ellminimalmodel(E)
    d = int(pari.valuation(E[11] / Em[11], q))     # ord_q(delta), a multiple of 12
    shift = Fraction(-d, 6)
    out = {shift + w for w in w_table_minimal(pari, Em, q)}
    out |= {shift + 2 * k for k in range(1, d // 12 + 1)}
    return out


def lambda_p_point(pari, E, p, n, P, series=None):
    """lambda_p at any point P (rational or p-adic) with nonsingular reduction at p (p good ordinary):
    m = #E(F_p) puts mP in the formal group; lambda_p(P) = (lambda_p(mP) + 2 log_p psi_m(P)) / m^2, with lambda_p(mP) from the
    sigma series. Returns 0 for P = O (convention lambda(O) = 0 is NOT used by rho: O never occurs there except via +-Q)."""
    if list(P) == [0]:
        raise ValueError("lambda_p is not defined at the point at infinity")
    m = int(pari.ellcard(E, p))
    R = pari.ellmul(E, P, m)
    lam_r = lambda_p_kernel(pari, E, p, n, -R[0] / R[1], series)
    ps = psi(pari, E, m, P)
    v = int(pari.valuation(ps, p))
    return (lam_r + 2 * pari.log(ps / pari(p) ** v + padic_zero(pari, p, n))) / (m * m)


def log_p_point(pari, E, p, n, P):
    """Formal-group logarithm Log(P) = L(t(mP)) / m, m = #E(F_p), for a rational or p-adic point P."""
    m = int(pari.ellcard(E, p))
    R = pari.ellmul(E, P, m)
    L = pari.ellformallog(E, 4 * n, "t")
    return pari.subst(pari.truncate(L), "t", -R[0] / R[1] + padic_zero(pari, p, n + 4)) / m


# --- local images of the genus-2 terms w_{q,i} on X(Q_q), by q-adic sampling ---

def local_model(pari, E, q):
    """(Em, change, n, shift, divpol) for lambda_q at q-adic points: minimal model, change of variables, n = c_q,
    shift = -ord_q(Delta/Delta_min)/6 back to the given model, and PARI's elldivpol(Em, n) (computed once: its degree
    grows like n^2, and recomputing it per point was the bottleneck)."""
    Em = pari.ellminimalmodel(E)
    change = pari("(e)->my(v); ellminimalmodel(e,&v); v")(E)
    n = int(pari.elllocalred(Em, q)[3])
    return Em, change, n, -Fraction(_ord(pari, q, E[11] / Em[11]), 6), pari.elldivpol(Em, n) if n > 1 else None


def lambda_q_padic(pari, E, q, P, model=None):
    """lambda_q (multiple of log q) at a q-adic point P of E on the GIVEN model, via the minimal model and n = c_q.
    Returns None if nP is the identity to the working precision (the sample is then skipped)."""
    Em, change, n, shift, dp = model or local_model(pari, E, q)
    Pm = pari.ellchangepoint(P, change)
    R = pari.ellmul(Em, Pm, n) if n > 1 else Pm
    if len(R) == 1:
        return None
    c = Fraction(max(0, -_ord(pari, q, R[0])))
    if n > 1:
        x, y = Pm
        f = pari.subst(dp, "x", x)
        if n % 2 == 0:
            f = f / (2 * y + Em[0] * x + Em[2])     # same convention as psi()
        if f == 0:                                  # psi_n(P) = 0 to working precision: nP = O, skip the sample
            return None
        c = (c - 2 * _ord(pari, q, f)) / (n * n)
    return c + shift


def w_image_x(pari, a4, a2, a0, q, i, K=3, J=3, prec=None):
    """Values (multiples of log q) of w_{q,i}(z) = lam(phi_i z + Q_i) + lam(phi_i z - Q_i) - 2 lam(phi_j z) over sampled
    z in X(Q_q), X: y^2 = x^6 + a4 x^4 + a2 x^2 + a0, E1, E2, phi_i, Q_i as in src/bielliptic_qc.py.
    Samples x = u q^j, u a unit mod q^K, -J <= j <= ord_q(a0) + J, and x = 0 for i = 2 (x = infinity is excluded for
    i = 2 and x = 0 for i = 1, as rho_i is not defined there). A sampled image, not a proof: check that it is stable
    when K and J grow."""
    a4, a2, a0 = pari(a4), pari(a2), pari(a0)
    E = {1: pari.ellinit([0, a4, 0, a2, a0]), 2: pari.ellinit([0, a2, 0, a4 * a0, a0**2])}
    Q = {1: [0, pari.sqrtint(a0)], 2: [0, a0]}
    j_ = 3 - i
    M = {k: local_model(pari, E[k], q) for k in (1, 2)}
    if prec is None:
        # v_q(psi_n(P)) is about n^2 |lambda| / 2: with n = c_q up to 16 this reaches several hundred digits
        # (seen 2026-12-17, bin (100,49), q = 5: v = 385). Too little precision makes psi_n vanish and loses samples.
        prec = 4 * max(M[1][2], M[2][2]) ** 2 + 60
    def O(d):
        return padic_zero(pari, q, d)

    vals = set()
    # auxiliary q-adic points for the quasi-parallelogram fallback (torsion points such as Q2, or nP = O to precision)
    aux = {k: [] for k in (1, 2)}
    for k in (1, 2):
        for x0 in range(1, 200):
            X = pari(x0) + O(prec)
            fx = X**3 + E[k][1] * X**2 + E[k][3] * X + E[k][4]
            if fx != 0 and pari.issquare(fx):
                aux[k].append([X, pari.sqrt(fx)])
            if len(aux[k]) == 4:
                break

    def lam(k, P):
        r = lambda_q_padic(pari, E[k], q, P, M[k])
        if r is not None:
            return r
        # law at q: c(G+P) + c(G-P) = 2c(G) + 2c(P) + 2 ord_q(x(G) - x(P))
        for G in aux[k]:
            d = G[0] - P[0]
            if d == 0:
                continue
            A, B = pari.elladd(E[k], G, P), pari.ellsub(E[k], G, P)
            if len(A) == 1 or len(B) == 1:
                continue
            ca, cb, cg = (lambda_q_padic(pari, E[k], q, T, M[k]) for T in (A, B, G))
            if None not in (ca, cb, cg):
                return (ca + cb - 2 * cg - 2 * _ord(pari, q, d)) / 2
        return None

    def add(P1, P2):
        Pi, Pj = (P1, P2) if i == 1 else (P2, P1)
        A = pari.elladd(E[i], Pi, Q[i]) if len(Pi) == 2 else Q[i]
        B = pari.ellsub(E[i], Pi, Q[i]) if len(Pi) == 2 else pari.ellneg(E[i], Q[i])
        if len(A) == 1 or len(B) == 1:
            return
        la, lb = lam(i, A), lam(i, B)
        lj = Fraction(0) if len(Pj) == 1 else lam(j_, Pj)
        if la is None or lb is None or lj is None:
            return
        vals.add(la + lb - 2 * lj)

    if i == 2:   # x = 0: phi_2(z) = O, phi_1(z) = (0, +-sqrt a0) = +-Q1
        add([0, Q[1][1]], [0])
    top = int(pari.valuation(a0, q)) + J
    for jexp in range(-J, top + 1):
        for u in range(1, q**K):
            if u % q == 0:
                continue
            x = (pari(u) + O(prec)) * pari(q) ** jexp
            fx = x**6 + a4 * x**4 + a2 * x**2 + a0
            if not pari.issquare(fx):
                continue
            y = pari.sqrt(fx)
            for s in (1, -1):
                add([x**2, s * y], [a0 / x**2, s * a0 * y / x**3])
    return vals
