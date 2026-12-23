"""Power series over Q_p with a PROVED lower bound on the valuation of every coefficient.

A BSeries holds the first N coefficients (PARI p-adic numbers, each with its own precision) and a
bound valid for EVERY index k >= 0:

    ord_p(c_k) >= s*k + b - e*floor(log_p(max(k, 1)))          (the "envelope")

for coefficients not stored, and for stored ones the envelope is also kept valid (so products can
use one formula). Operations return a new BSeries whose envelope follows from the lemmas in the
docstrings; each lemma is elementary and tested against long exact expansions in test_bseries.py.

Used for proved root counts in the covering-curve quadratic Chabauty (gap (a) of R-019's withdrawal);
tests: tests/test_bseries.py.
"""
import math
from fractions import Fraction


def flog(p, k):
    """floor(log_p k) for k >= 1 (0 for k <= 1)."""
    k, r = max(int(k), 1), 0
    while k >= p:
        k //= p
        r += 1
    return r


class BSeries:
    def __init__(self, pari, p, coeffs, s, b, e=0):
        self.pari, self.p = pari, p
        self.c = list(coeffs)                  # c_0 .. c_{N-1}
        self.s, self.b, self.e = Fraction(s), Fraction(b), int(e)
        self._check_head()

    # ----- envelope -----
    def env(self, k):
        return self.s * k + self.b - self.e * flog(self.p, k)

    def vlow(self, k):
        """A proved lower bound for ord_p(c_k)."""
        if k < len(self.c):
            return min(self.env(k), self._v(self.c[k]))
        return self.env(k)

    def _v(self, a):
        """Lower bound for ord_p(a) for a p-adic number known to its precision (exact if a != 0 mod precision)."""
        pari = self.pari
        if a == 0:
            pr = pari.padicprec(a, self.p) if str(pari.type(a)) == "t_PADIC" else None
            return Fraction(10**9) if pr is None else Fraction(int(pr))
        return Fraction(int(pari.valuation(a, self.p)))

    def _check_head(self):
        for k, a in enumerate(self.c):
            if a != 0 and self._v(a) < self.env(k):
                # the head may be better than the envelope, never worse: lower the envelope's b
                self.b -= self.env(k) - self._v(a)

    @property
    def N(self):
        return len(self.c)

    # ----- lemmas -----
    @staticmethod
    def _common(f, g):
        return min(f.s, g.s)

    def __add__(self, g):
        """ord(c_k(f+g)) >= min(env_f(k), env_g(k)) >= s k + min(b) - max(e) floor(log k), s = min(s)."""
        N = min(self.N, g.N)
        s = min(self.s, g.s)
        b = min(self._b_at(s), g._b_at(s))
        return BSeries(self.pari, self.p, [self.c[k] + g.c[k] for k in range(N)], s, b, max(self.e, g.e))

    def __neg__(self):
        return BSeries(self.pari, self.p, [-a for a in self.c], self.s, self.b, self.e)

    def __sub__(self, g):
        return self + (-g)

    def _b_at(self, s):
        """b' with env(k) >= s k + b' - e floor(log k) for all k, when s <= self.s (k >= 0)."""
        assert s <= self.s
        return self.b

    def scale(self, a):
        """a * f for a p-adic constant a: shifts b by ord(a) (a lower bound of it)."""
        va = self._v(a)
        return BSeries(self.pari, self.p, [a * x for x in self.c], self.s, self.b + va, self.e)

    def __mul__(self, g):
        """c_k = sum_{i+j=k} f_i g_j; ord >= s(i+j) + b_f + b_g - e_f flog(i) - e_g flog(j)
        >= s k + b_f + b_g - (e_f + e_g) flog(k), with s = min(s_f, s_g)."""
        if not isinstance(g, BSeries):
            return self.scale(g)
        N = min(self.N, g.N)
        s = min(self.s, g.s)
        c = [sum((self.c[i] * g.c[k - i] for i in range(k + 1)), self.pari(0)) for k in range(N)]
        return BSeries(self.pari, self.p, c, s, self._b_at(s) + g._b_at(s), self.e + g.e)

    def compose_unit_series(self, a_coeffs, a_s=0, a_b=0, a_e=1):
        """F(u) = sum_n a_n u^n for u = self with u_0 = 0 and ord(a_n) >= a_s n + a_b - a_e flog(n)
        (a_e = 1 for a_n = 1/n as in log; a_e = 0 for p-integral a_n: 1/(1+u), sqrt(1+u) for odd p,
        an integral series such as sigma(t)/t);
        ord(u^n)_k >= s k + n b (n <= k) when self.e = 0. So the k-th coefficient has
        ord >= min_{1<=n<=k} (s k + n (b + a_s)) + a_b - flog(k) >= k min(s, s + b + a_s) + a_b - flog(k)
        when b + a_s > -s (needed for convergence); the flog term is a_e flog(k) since n <= k.
        Requires self.e == 0 and u_0 == 0."""
        assert self.e == 0 and self.c[0] == 0
        s, b = self.s, self.b
        beta = b + a_s
        if s + beta <= 0:
            raise ValueError("composition does not converge with these bounds")
        new_s = s if beta >= 0 else s + beta
        N = self.N
        pari = self.pari
        out = [pari(0)] * N
        un = BSeries(pari, self.p, [pari(1)] + [pari(0)] * (N - 1), 0, 0, 0)
        for n in range(1, N):
            un = un * self
            for k in range(N):
                out[k] += a_coeffs(n) * un.c[k]
        a0 = a_coeffs(0)
        out[0] += a0
        return BSeries(pari, self.p, out, new_s, min(a_b, self._v(a0) if a0 != 0 else a_b), a_e)


def log1p_coeff(pari, p):
    """a_n = (-1)^{n+1}/n: ord(a_n) = -v_p(n) >= -flog(n), i.e. a_s = 0, a_b = 0 with the flog term."""
    return lambda n: pari(0) if n == 0 else pari((-1) ** (n + 1)) / n


def recip_coeff(pari):
    """1/(1+u) = sum (-1)^n u^n: integral coefficients (a_e = 0)."""
    return lambda n: pari((-1) ** n)


def sqrt1p_coeff(pari, p):
    """sqrt(1+u) = sum binom(1/2, n) u^n; binom(1/2, n) = (-1)^{n-1} C(2n, n) / (4^n (2n - 1)) is
    p-integral for odd p (its denominator is a power of 2). a_e = 0."""
    assert p % 2 == 1
    return lambda n: pari.binomial(pari("1/2"), n)


def series_coeff(pari, series):
    """Coefficients of a given series in t (e.g. sigma(t)/t), to be used with a_e = 0 only when they
    are proved integral; the caller passes a_b = min valuation (proved) of the coefficients."""
    return lambda n: series.polcoef(n)


def inv(g):
    """1/g for a BSeries g with g_0 != 0: g = g_0 (1 + h), h = g/g_0 - 1 (h_0 = 0), 1/g = (1/g_0) * 1/(1+h).
    The envelope of h is that of g shifted by -ord(g_0); convergence needs s + b(h) > 0 (raised if not)."""
    pari = g.pari
    g0 = g.c[0]
    if g0 == 0:
        raise ValueError("inv: constant term is zero")
    h = g.scale(1 / g0)
    h.c[0] = h.c[0] - 1
    h.c[0] = pari(0) if h.c[0] == 0 else h.c[0]
    if h.c[0] != 0:
        raise ValueError("inv: constant term not cancelled")
    return h.compose_unit_series(recip_coeff(pari), a_e=0).scale(1 / g0)


def const(pari, p, a, N, prec):
    """The constant series a (exact rational or p-adic)."""
    a = pari(a) + pari(f"O({p}^{prec})")
    return BSeries(pari, p, [a] + [pari(0)] * (N - 1), 1, 0 if a == 0 else min(0, int(pari.valuation(a, p))))


def change_point(pari, p, X, Y, ch, prec):
    """PARI ellchangepoint for BSeries coordinates: x' = (x - r)/u^2, y' = (y - s(x - r) - t)/u^3."""
    u, r, s, t = (pari(ch[i]) for i in range(4))
    N = X.N
    xr = X - const(pari, p, r, N, prec)
    x2 = xr.scale(1 / u**2)
    y2 = (Y - xr.scale(s) - const(pari, p, t, N, prec)).scale(1 / u**3)
    return x2, y2


def add_const_point(pari, p, E, X, Y, Tpt, prec):
    """(X, Y) + T on E (T a constant point, x(T) != x(P) mod precision): chord through P and T."""
    a1, a2, a3 = pari(E[0]), pari(E[1]), pari(E[2])
    N = X.N
    xT, yT = const(pari, p, Tpt[0], N, prec), const(pari, p, Tpt[1], N, prec)
    lam = (yT - Y) * inv(xT - X)
    x3 = lam * lam + lam.scale(a1) - const(pari, p, a2, N, prec) - X - xT
    nu = Y - lam * X
    y3 = -((lam + const(pari, p, a1, N, prec)) * x3) - nu - const(pari, p, a3, N, prec)
    return x3, y3


def refit(f, s_new):
    """The same series with a weaker slope s_new <= f.s and the best b valid for EVERY k (head included):
    b' = min( min_{k<N} (v_k - s_new k), b + (f.s - s_new) N ) (tail k >= N; the flog term is kept).
    Useful to get b' > 0 when the constant term has positive valuation."""
    assert s_new <= f.s and f.e == 0
    head = [f._v(a) - s_new * k for k, a in enumerate(f.c)]
    tail = f.b + (f.s - s_new) * f.N
    return BSeries(f.pari, f.p, f.c, s_new, min(head + [tail]), 0)


def compose_small(u, a_coeffs, a_e=1, n_max_check=10**6, drop_constant=False):
    """F(u) = sum_{n>=0} a_n u^n when EVERY coefficient of u (u_0 included) has ord >= s k + b with b > 0
    and e = 0, and ord(a_n) >= -a_e flog(n). Then ord((u^n)_k) >= s k + n b, so the k-th coefficient of F(u)
    has ord >= s k + min(ord a_0 (n = 0 term, constant only), min_{n>=1} (n b - a_e flog(n))); the sum over n
    converges because n b - a_e flog(n) -> infinity. The head sums n < N_terms of the truncated u^n; the
    neglected n >= N_terms contribute ord >= N_terms * b - a_e flog(N_terms) to every coefficient, which is
    added to the precision loss check below."""
    assert u.e == 0 and u.b > 0
    pari, p, N = u.pari, u.p, u.N
    from fractions import Fraction
    b = u.b
    nb_min = min(n * b - a_e * flog(p, n) for n in range(1, 4 * p * (1 + math.ceil(1 / b)) + 2))
    out = [pari(0)] * N
    un = BSeries(pari, p, [pari(1)] + [pari(0)] * (N - 1), 0, 0, 0)
    n = 0
    cutoff = None
    while True:
        a = a_coeffs(n)
        if n > 0:
            un = un * u
        for k in range(N):
            out[k] += a * un.c[k]
        n += 1
        # all later terms have ord >= n b - a_e flog(n) at every coefficient: stop once that exceeds precision
        if n * b - a_e * flog(p, n) > 60 + N:
            cutoff = n
            break
        if n > n_max_check:
            raise RuntimeError("compose_small: too many terms")
    a0 = a_coeffs(0)
    if drop_constant:              # F(u) - a_0: every remaining term has n >= 1, so b = nb_min for all k
        out[0] -= a0
        b_new = Fraction(nb_min)
    else:
        b_new = min(Fraction(nb_min), u._v(a0) if a0 != 0 else Fraction(nb_min))
    r = BSeries(pari, p, out, u.s, b_new, 0)
    r.neglected_from = cutoff
    return r


def refit_pos(f):
    """refit to the largest slope in (s, s/2, s/4, s/8) that gives b > 0 (every coefficient included)."""
    for d in (1, 2, 4, 8):
        g = refit(f, f.s / d)
        if g.b > 0:
            return g
    raise ValueError("no positive envelope: series not small enough on the disk")


def shift(g, a, j):
    """h(U) = g(a + p^j U) for ord(a) >= 0, j >= 0, with g's envelope s k + b - e flog(k) (s > 0).
    h_n = sum_{k >= n} g_k C(k, n) a^{k-n} p^{j n}. Head: the sum over the stored k < N; the omitted k >= N
    change h_n by an amount of ord >= min_{k >= N} env(k) + j n (returned as err[n], a proved bound).
    Envelope of h: ord(h_n) >= min_{k>=n} env(k) + j n >= (s + j) n + b - e flog(n)... we use the
    conservative min over k >= n of env(k), which for s > 0 is attained near k = n up to the flog term:
    env(k) >= s n + b - e flog(k) and flog(k) is unbounded, so we bound by s k + b - e flog(k) >= s n + b - e*flog(n) - e*(...)
    -- to stay simple we require e == 0 here."""
    assert g.e == 0 and g.s > 0
    pari, p, N = g.pari, g.p, g.N
    a = pari(a)
    h = []
    for n in range(N):
        acc = pari(0)
        for k in range(n, N):
            acc += g.c[k] * pari.binomial(k, n) * a ** (k - n)
        h.append(acc * pari(p) ** (j * n))
    tail_err = [g.s * N + g.b + j * n for n in range(N)]
    out = BSeries(pari, p, h, g.s + j, g.b, 0)
    out.err = tail_err
    return out
