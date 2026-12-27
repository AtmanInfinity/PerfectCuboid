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
import functools
import math
from fractions import Fraction

try:
    import flint as _flint
except ImportError:
    _flint = None

_FLINT_CTX = {}


@functools.lru_cache(maxsize=1 << 16)
def flog(p, k):
    """floor(log_p k) for k >= 1 (0 for k <= 1). Cached: called millions of times on a few small k."""
    k, r = max(int(k), 1), 0
    while k >= p:
        k //= p
        r += 1
    return r


_GP = {}


def _gp(pari, name):
    """GP versions of the two inner loops (the same operations in the same order as the Python loops
    they replace, run inside PARI: no Python object per term)."""
    key = (id(pari), name)
    if key not in _GP:
        src = {
            "mul": "(a,b,N)->vector(N,k,sum(i=0,k-1,a[i+1]*b[k-i],0))",
            "mul_nzv": (
                "(a,b,N,p)->my(c=vector(N,k,sum(i=0,k-1,a[i+1]*b[k-i],0)),"
                " nz=vectorsmall(N,k,c[k]!=0));"
                " [c, nz, vectorsmall(N,k,if(nz[k],valuation(c[k],p),0))]"
            ),
            # Taylor shift g(a + p^j x) via C-level libpari polynomial substitution (exact, 2.9x faster than GP loop)
            "shift": "(g,a,j,p,N)->Vecrev(subst(Polrev(g),'x,p^j*'x+a),N)",
            "shift_nzv": (
                "(g,a,j,p,N)->my(out=Vecrev(subst(Polrev(g),'x,p^j*'x+a),N),"
                " nz=vectorsmall(N,k,out[k]!=0));"
                " [out, nz, vectorsmall(N,k,if(nz[k],valuation(out[k],p),0))]"
            ),
            "vals": "(c,p)->vector(#c,k,if(c[k]==0,-1,valuation(c[k],p)))",
            # [nz, v]: nz[k] = 1 if c[k] != 0, and then v[k] = ord_p(c[k]) (v[k] = 0 for a zero)
            "nzvals": "(c,p)->my(nz=vectorsmall(#c,k,c[k]!=0)); [nz, vectorsmall(#c,k,if(nz[k],valuation(c[k],p),0))]",
            # digits d in 0..p-1 where sum_k c[k] d^k is zero or has valuation > vmin (conservative: skips only provably N_0 = 0 digits)
            "zero_digits": "(c,p,vmin)->my(N=#c); select(d->my(s=c[N]); forstep(k=N-1,1,-1, s=s*d+c[k]); if(s==0,1,valuation(s,p)>vmin), [0..p-1])",
            # sum_{k=1}^{N-1} c[k+1] d^k for d = 0..p-1 (shared across all targets h0 on the same shifted base)
            "tail_evals": "(c,p)->my(N=#c); vector(p,di, my(d=di-1); if(d==0, 0, my(s=c[N]); forstep(k=N-1,2,-1, s=s*d+c[k]); s*d))",
            "zero_digits_tail": "(h0,td,p,vmin)->select(d->my(s=h0+td[d+1]); if(s==0,1,valuation(s,p)>vmin), [0..p-1])",
            # target indices i where valuation(r0 - ts[i], p) >= vmin (or r0 == ts[i])
            "filter_targets": "(r0,ts,p,vmin)->select(i->my(d=r0-ts[i]); d==0||valuation(d,p)>=vmin, [1..#ts])",
            # F(u) = sum_{n=0}^{#as-1} as[n+1] u^n truncated to N terms, without intermediate BSeries objects
            "compose_small": (
                "(u,as,N)->my(us=Ser(u,'x,N), out=O('x^N), un=1+O('x^N));"
                " for(n=1,#as,"
                "  if(n>1, un=un*us);"
                "  if(as[n]!=0, out+=as[n]*un));"
                " vector(N,k,polcoef(out,k-1,'x))"
            ),
            # Extract [ok, min_pr, max_neg, u_lifts, a_lifts] for optional FLINT fmpz_mod_poly compose_small.
            # Returns [0] if any u[k] is non-integral or non-(t_PADIC/t_INT), or if any a[n] is non-(t_PADIC/t_INT/t_FRAC).
            "flint_extract": (
                "(u,as,p)->my(Nu=#u, Na=#as, mpr=10^9, mneg=0, ul=vector(Nu), al=vector(Na));"
                " for(k=1,Nu, my(x=u[k], tp=type(x));"
                "  if(tp==\"t_PADIC\", my(vp=valuation(x,p)); if(vp<0, return([0]));"
                "   mpr=min(mpr, padicprec(x,p)),"
                "   tp==\"t_INT\", 0,"
                "   return([0])));"
                " if(mpr==10^9 || mpr<=2, return([0]));"
                " for(n=1,Na, my(x=as[n], tp=type(x));"
                "  if(tp==\"t_PADIC\", if(x!=0, my(vp=valuation(x,p)); if(vp<0, mneg=max(mneg,-vp)));"
                "   mpr=min(mpr, padicprec(x,p)),"
                "   tp==\"t_FRAC\", my(vp=valuation(denominator(x),p)); if(vp>0, mneg=max(mneg,vp)),"
                "   tp==\"t_INT\", 0,"
                "   return([0])));"
                " if(mpr<=mneg+2, return([0]));"
                " my(mod=p^mpr, pm=p^mneg, pz=O(p^mpr));"
                " for(k=1,Nu, ul[k]=lift(u[k]+pz));"
                " for(n=1,Na, al[n]=lift(as[n]*pm+pz));"
                " [1, mpr, mneg, ul, al]"
            ),
        }[name]
        _GP[key] = pari(src)
    return _GP[key]


@functools.lru_cache(maxsize=1 << 16)
def _env_min_from(p, s, b, e, K):
    """BSeries.env_min_from for the envelope (s, b, e); cached, since shifted series share envelopes."""
    def env(k):
        return s * k + b - e * flog(p, k)
    best = env(K)
    r = flog(p, max(K, 1)) + 1
    while True:
        best = min(best, env(p**r))
        # env(p^(r+1)) - env(p^r) = s p^r (p - 1) - e >= 0 from here on: later blocks only grow
        if s * p**r * (p - 1) >= e:
            return best
        r += 1


_PZ = {}


def padic_zero(pari, p, k):
    """The p-adic zero O(p^k), built once per (instance, p, k): parsing "O(p^k)" costs about 5 us,
    a lookup well under 1 us. PARI numbers are immutable, so sharing the object is safe."""
    key = (id(pari), int(p), int(k))
    z = _PZ.get(key)
    if z is None:
        z = _PZ[key] = pari(f"O({int(p)}^{int(k)})")
    return z


def head_vals(pari, c, p):
    """[ord_p(c_k), or None where c_k == 0] for a list of PARI numbers, in one GP call (the same values
    as int(pari.valuation(c_k, p)) term by term; tests/test_bseries.py compares them)."""
    if not c:
        return []
    nz, v = _gp(pari, "nzvals")(pari(c), p)
    return [int(b) if a else None for a, b in zip(nz, v)]


class BSeries:
    def __init__(self, pari, p, coeffs, s, b, e=0, _vals=None, _skip_check=False):
        self.pari, self.p = pari, p
        self.c = list(coeffs)                  # c_0 .. c_{N-1}
        self.s = s if type(s) is Fraction else Fraction(s)
        self.b = b if type(b) is Fraction else Fraction(b)
        self.e = int(e)
        if _skip_check:
            self._vals = _vals
        else:
            self._check_head(_vals)

    # ----- envelope -----
    def env(self, k):
        return self.s * k + self.b - self.e * flog(self.p, k)

    def env_min_from(self, K):
        """min over ALL k >= K of env(k), exactly: on each block p^r <= k < p^(r+1) the envelope is
        increasing (s > 0), so the minimum is at k = max(K, p^r); past the block where s p^r - e r stops
        decreasing every later block is larger (review of 2026-12-23: a fixed window of k is not enough
        when e > 0)."""
        assert self.s > 0
        return _env_min_from(self.p, self.s, self.b, self.e, max(int(K), 0))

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

    def _check_head(self, vals=None):
        """The head may be better than the envelope, never worse: lower b by the largest deficit
        max_k (env(k) - ord(c_k)) over the nonzero stored coefficients (integer arithmetic: s = sn/sd)."""
        if not self.c:
            self._vals = []
            return
        if vals is None:
            vals = head_vals(self.pari, self.c, self.p)
        self._vals = vals
        sn, sd, e, p = self.s.numerator, self.s.denominator, self.e, self.p
        worst = None
        for k, v in enumerate(vals):
            if v is None:
                continue
            t = sn * k - sd * (e * flog(p, k) + v)          # sd * (env(k) - b - v)
            if worst is None or t > worst:
                worst = t
        if worst is not None and worst * self.b.denominator + sd * self.b.numerator > 0:
            self.b = Fraction(-worst, sd)

    def head_vals(self):
        """Cached [ord_p(c_k) or None] computed at construction (safe because BSeries.c is never mutated)."""
        return self._vals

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
        c, nz, v = _gp(self.pari, "mul_nzv")(self.pari(self.c[:N]), self.pari(g.c[:N]), N, self.p)
        vals = [int(b) if a else None for a, b in zip(nz, v)]
        return BSeries(self.pari, self.p, c, s, self._b_at(s) + g._b_at(s), self.e + g.e, _vals=vals)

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
        a_list = [a_coeffs(n) for n in range(N)]
        out = list(_gp(pari, "compose_small")(pari(self.c), pari(a_list), N))
        a0 = a_list[0]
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
    c0 = h.c[0] - 1
    c0 = pari(0) if c0 == 0 else c0
    if c0 != 0:
        raise ValueError("inv: constant term not cancelled")
    h = BSeries(pari, g.p, [c0] + h.c[1:], h.s, h.b, h.e)
    return h.compose_unit_series(recip_coeff(pari), a_e=0).scale(1 / g0)


def const(pari, p, a, N, prec):
    """The constant series a (exact rational or p-adic)."""
    a = pari(a) + padic_zero(pari, p, prec)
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


def _flint_compose_small(pari, p, u_c, a_list, N):
    """Optional python-flint fmpz_mod_poly Horner evaluation for compose_small (exact, conservative
    minimum precision O(p^{mpr - mneg})). Returns None to fall back cleanly to PARI t_SER."""
    if _flint is None or len(a_list) < 16 or N < 8:
        return None
    ext = _gp(pari, "flint_extract")(pari(u_c), pari(a_list), p)
    if int(ext[0]) == 0:
        return None
    mpr = int(ext[1])
    mneg = int(ext[2])
    mod = p ** mpr
    ctx = _FLINT_CTX.get(mod)
    if ctx is None:
        ctx = _FLINT_CTX[mod] = _flint.fmpz_mod_poly_ctx(mod)
    up = ctx([int(x) for x in ext[3]])
    as_int = [int(x) for x in ext[4]]
    out_f = ctx([as_int[-1]])
    for n in range(len(as_int) - 2, -1, -1):
        out_f = (out_f * up).truncate(N)
        an = as_int[n]
        if an:
            out_f = out_f + an
    pz = padic_zero(pari, p, mpr)
    if mneg == 0:
        return [pari(int(out_f[k])) + pz for k in range(N)]
    pm = pari(p) ** mneg
    return [(pari(int(out_f[k])) + pz) / pm for k in range(N)]


def compose_small(u, a_coeffs, a_e=1, n_max_check=10**6, drop_constant=False, n_avail=None, a_s=0, a_b=0):
    """F(u) = sum_{n>=0} a_n u^n when EVERY coefficient of u (u_0 included) has ord >= s k + b with s >= 0,
    b > 0 and e = 0, and EVERY a_n (n >= 1) has ord >= a_s n + a_b - a_e flog(n), with b + a_s > 0.
    Then ord((u^n)_k) >= s k + n b >= n b, so every coefficient of the term n has ord >= n (b + a_s) + a_b
    - a_e flog(n), which tends to infinity. The head sums the terms n < n_stop, where n_stop is the
    first n past which every later term is below the working precision, or n_avail (the a_n known),
    whichever is smaller. The omitted terms n >= n_stop add to every coefficient an amount of ord at
    least

        omit = n_stop (b + a_s) + a_b - a_e (flog(n_stop) + 1)

    (for m >= n_stop, flog(m) <= flog(n_stop) + 1 + (m - n_stop)/(n_stop ln p) and (b + a_s) n_stop ln p
    >= a_e is checked); each returned coefficient carries O(p^floor(omit)) (review of 2026-12-23: the
    first version dropped this error)."""
    assert u.e == 0 and u.b > 0 and u.s >= 0
    pari, p, N = u.pari, u.p, u.N
    b = u.b
    beta = b + Fraction(a_s)
    if beta <= 0:
        raise ValueError("compose_small: b + a_s must be positive")
    a_b = Fraction(a_b)
    # min over all n >= 1 of n beta + a_b - a_e flog(n): on each block p^r <= n < p^(r+1) the minimum is at
    # n = p^r, and once beta p^r (p - 1) >= a_e every later block is larger (as in BSeries.env_min_from)
    nb_min, r = beta + a_b, 1
    while True:
        nb_min = min(nb_min, p**r * beta + a_b - a_e * r)
        if beta * p**r * (p - 1) >= a_e:
            break
        r += 1
    a_list = []
    n = 0
    while True:
        if n_avail is not None and n >= n_avail:
            break
        a_list.append(a_coeffs(n))
        n += 1
        # every later term has ord >= n beta + a_b - a_e flog(n) at every coefficient: stop past precision
        if n * beta + a_b - a_e * flog(p, n) > 60 + N:
            break
        if n > n_max_check:
            raise RuntimeError("compose_small: too many terms")
    n_stop = n
    if a_list:
        out = _flint_compose_small(pari, p, u.c, a_list, N)
        if out is None:
            out = list(_gp(pari, "compose_small")(pari(u.c), pari(a_list), N))
    else:
        out = [pari(0)] * N
    if a_e and beta * n_stop * math.log(p) < a_e:
        raise ValueError("compose_small: too few terms for the omitted-term bound")
    omit = n_stop * beta + a_b - a_e * (flog(p, n_stop) + 1)
    err = padic_zero(pari, p, math.floor(omit))
    out = [x + err for x in out]
    a0 = a_coeffs(0)
    if drop_constant:              # F(u) - a_0: every remaining term has n >= 1, so b = nb_min for all k
        out[0] -= a0
        b_new = Fraction(nb_min)
    else:
        b_new = min(Fraction(nb_min), u._v(a0) if a0 != 0 else Fraction(nb_min))
    r = BSeries(pari, p, out, u.s, b_new, 0)
    r.neglected_from = n_stop
    r.omitted_ord = omit
    return r


def refit_pos(f):
    """refit to the largest slope in (s, s/2, s/4, s/8) that gives b > 0 (every coefficient included)."""
    for d in (1, 2, 4, 8):
        g = refit(f, f.s / d)
        if g.b > 0:
            return g
    raise ValueError("no positive envelope: series not small enough on the disk")


class _TailErr:
    """err[n] = base + j n: the proved bound s N + b + j n on the omitted tail's contribution to h_n.
    It increases with n (j >= 0), so its minimum is err[0]."""
    __slots__ = ("base", "j")

    def __init__(self, base, j):
        self.base, self.j = base, j

    def __getitem__(self, n):
        return self.base + self.j * n


_SHIFT_MEMO = {}


def clear_shift_memo():
    _SHIFT_MEMO.clear()


def _shifted(g, a, j):
    """(coefficients, vals, tail_evals, tail_worst) of g(a + p^j U), remembered per series object."""
    key = (id(g), a, j)
    hit = _SHIFT_MEMO.get(key)
    if hit is None or hit[0] is not g:
        c, nz, v = _gp(g.pari, "shift_nzv")(g.pari(g.c), g.pari(a), j, g.pari(g.p), g.N)
        vals = [int(b) if flag else None for flag, b in zip(nz, v)]
        hit = (g, c, vals, None, None, None, False)
        _SHIFT_MEMO[key] = hit
    return hit


def _shifted_with_tail(g, a, j):
    """As _shifted, also lazily caching tail_evals, tail_worst, and k>=1 Strassmann summary
    (t_min_val, t_max_idx, t_zero_min_prec) for base-delta0 targets."""
    key = (id(g), a, j)
    hit = _SHIFT_MEMO.get(key)
    if hit is None or hit[0] is not g:
        c, nz, v = _gp(g.pari, "shift_nzv")(g.pari(g.c), g.pari(a), j, g.pari(g.p), g.N)
        vals = [int(b) if flag else None for flag, b in zip(nz, v)]
        has_tail = False
        td = None
        tw = None
        tstr = None
    else:
        _, c, vals, td, tw, tstr, has_tail = hit
    if not has_tail:
        s = g.s + j
        sn, sd = s.numerator, s.denominator
        p = g.p
        worst = None
        t_min = None
        t_max_i = None
        t_zprec = 10**9
        for k in range(1, len(vals)):
            vk = vals[k]
            if vk is None:
                zp = int(g.pari.padicprec(c[k], p))
                t_zprec = min(t_zprec, zp)
                continue
            t = sn * k - sd * vk
            if worst is None or t > worst:
                worst = t
            if t_min is None or vk < t_min:
                t_min = vk
                t_max_i = k
            elif vk == t_min:
                t_max_i = k
        tw = worst
        tstr = (t_min, t_max_i, t_zprec)
        td = _gp(g.pari, "tail_evals")(c, p)
        hit = (g, c, vals, td, tw, tstr, True)
        _SHIFT_MEMO[key] = hit
    return hit


def strassmann_shift_base(g, a, j):
    """Zero-allocation strassmann_err(p, shift(g, a, j)) for g = shift_base - shift_delta0 (e == 0).
    Returns (cnt, why, info) where info = (h0, h1, v1, vmin, td) when cnt is not None."""
    base = g.shift_base
    pari, p, N = g.pari, g.p, g.N
    a_i, j_i = int(a), int(j)
    _, base_c, base_vals, td, tw, (t_min, t_max_i, t_zprec), _ = _shifted_with_tail(base, a_i, j_i)
    h0 = base_c[0] - g.shift_delta0
    v0 = None if h0 == 0 else int(pari.valuation(h0, p))
    if v0 is None:
        vmin = t_min
    elif t_min is None:
        vmin = v0
    else:
        vmin = min(t_min, v0)
    if vmin is None:
        return None, "all zero", None
    gsn, gsd = g.s.numerator, g.s.denominator
    gbn, gbd = g.b.numerator, g.b.denominator
    if gsn * N * gbd + gbn * gsd <= vmin * gsd * gbd:
        return None, f"tail error not above {vmin}", None
    if v0 is None and int(pari.padicprec(h0, p)) <= vmin:
        return None, f"coefficient 0 not known above {vmin}", None
    if t_zprec <= vmin:
        return None, "coefficient not known above vmin", None
    # b_new after _check_head on k = 0 vs cached tail_worst tw (slope s_new = g.s + j_i)
    snew_n = gsn + j_i * gsd
    if v0 is not None:
        t0 = -gsd * v0
        worst = t0 if tw is None or t0 > tw else tw
    else:
        worst = tw
    if worst is not None and worst * gbd + gsd * gbn > 0:
        bnew_n, bnew_d = -worst, gsd
    else:
        bnew_n, bnew_d = gbn, gbd
    if snew_n * N * bnew_d + bnew_n * gsd <= vmin * gsd * bnew_d:
        return None, "tail envelope", None
    cnt = t_max_i if (t_min is not None and t_min == vmin) else 0
    v1 = base_vals[1] if len(base_vals) > 1 else None
    h1 = base_c[1] if N > 1 else None
    return cnt, "ok", (h0, h1, v1, vmin, td)


def shift(g, a, j):
    """h(U) = g(a + p^j U) for ord(a) >= 0, j >= 0, with g's envelope s k + b - e flog(k) (s > 0).
    h_n = sum_{k >= n} g_k C(k, n) a^{k-n} p^{j n}. Head: the sum over the stored k < N; the omitted k >= N
    change h_n by an amount of ord >= min_{k >= N} env(k) + j n (returned as err[n], a proved bound).
    Envelope of h: ord(h_n) >= min_{k>=n} env(k) + j n >= (s + j) n + b - e flog(n)... we use the
    conservative min over k >= n of env(k), which for s > 0 is attained near k = n up to the flog term:
    env(k) >= s n + b - e flog(k) and flog(k) is unbounded, so we bound by s k + b - e flog(k) >= s n + b - e*flog(n) - e*(...)
    -- to stay simple we require e == 0 here."""
    assert g.e == 0 and g.s > 0 and int(j) == j and j >= 0
    assert int(a) == a, "shift: the centre must be an integer (ord(a) >= 0 is used)"
    pari, p, N = g.pari, g.p, g.N
    base = getattr(g, "shift_base", None)
    a_i, j_i = int(a), int(j)
    s_new = g.s + j_i
    b_new = g.b
    if base is not None:
        # g = base - delta0 (constant): by linearity g(a + p^j U) = base(a + p^j U) - delta0, and only
        # the constant coefficient changes; base's shifts, valuations, tail_evals and tail_worst are shared
        _, base_c, base_vals, td, tw, _, _ = _shifted_with_tail(base, a_i, j_i)
        h = list(base_c)
        h0 = h[0] - g.shift_delta0
        h[0] = h0
        v0 = None if h0 == 0 else int(pari.valuation(h0, p))
        vals = [v0, *base_vals[1:]]
        sd = s_new.denominator
        if v0 is not None:
            t0 = -sd * v0
            worst = t0 if tw is None or t0 > tw else tw
        else:
            worst = tw
        if worst is not None and worst * b_new.denominator + sd * b_new.numerator > 0:
            b_new = Fraction(-worst, sd)
        tail_err = _TailErr(g.s * N + g.b, j_i)
        out = BSeries(pari, p, h, s_new, b_new, 0, _vals=vals, _skip_check=True)
        out.err = tail_err
        out._tail_evals = td
        return out
    _, base_c, base_vals, _, _, _, _ = _shifted(g, a_i, j_i)
    h = list(base_c)
    tail_err = _TailErr(g.s * N + g.b, j_i)
    out = BSeries(pari, p, h, s_new, b_new, 0, _vals=base_vals)
    out.err = tail_err
    out._pari_c = base_c
    return out
