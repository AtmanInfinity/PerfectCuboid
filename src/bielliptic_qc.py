"""Bielliptic quadratic Chabauty for X: y^2 = x^6 + a4 x^4 + a2 x^2 + a0 (a6 = 1), after Balakrishnan-Dogra and Bianchi
[bianchi2020, Thm 6.1 with the Remark 6.2 fix]. A known method; this is our own implementation in PARI.

Quotients E1: y^2 = x^3 + a4 x^2 + a2 x + a0 (phi1(x, y) = (x^2, y)), E2: y^2 = x^3 + a2 x^2 + a4 a0 x + a0^2
(phi2(x, y) = (a0/x^2, a0 y/x^3)); Q1 = (0, sqrt a0), Q2 = (0, a0). For i in {1, 2}, j = 3 - i:

  rho_i(z) = 2 lam_p^{Ej}(phi_j z) - lam_p^{Ei}(phi_i z + Q_i) - lam_p^{Ei}(phi_i z - Q_i)
             - 2 c_j Log^{Ej}(phi_j z)^2 + 2 c_i Log^{Ei}(phi_i z)^2 + 2 h_p^{Ei}(Q_i)

lies in the finite set W^i for every rational z outside phi_i^{-1}(+-Q_i). Here we compute rho_i as a power series on each
residue disk of X(Q_p) and its roots for each target value; the rational points are among the roots.

Scope (checked in code, never silently skipped): p good and ordinary for E1 and E2, p odd, p not dividing a0; disks with
y = 0 mod p (Weierstrass disks) are not handled and raise an error, so choose p with none (e.g. p = 3 mod 4 for cuboid curves).
"""
from bseries import padic_zero
from local_heights import psi, sigma_series


class BiellipticQC:
    def __init__(self, pari, a4, a2, a0, p, n=12, terms=16, gens=None):
        self.pari, self.p, self.n, self.terms = pari, p, n, terms
        self.a4, self.a2, self.a0 = pari(a4), pari(a2), pari(a0)
        if a0 == 0 or int(pari.valuation(self.a0, p)) != 0:
            raise ValueError("need p not dividing a0")
        if not pari.issquare(self.a0):
            raise ValueError("need a0 a square (Q1 rational)")
        r = pari.sqrtint(self.a0)
        self.E = {1: pari.ellinit([0, self.a4, 0, self.a2, self.a0]), 2: pari.ellinit([0, self.a2, 0, self.a4 * self.a0, self.a0**2])}
        self.Q = {1: [0, r], 2: [0, self.a0]}
        for i in (1, 2):
            Ei = self.E[i]
            N = int(pari.ellglobalred(Ei)[0])
            if N % p == 0 or int(pari.ellap(Ei, p)) % p == 0:
                raise ValueError(f"p={p} must be good ordinary for E{i}")
        from fiber_curves import padic_height, padic_log, seed_rand

        self.S = {i: sigma_series(pari, self.E[i], p, n, 4 * terms + 20) for i in (1, 2)}
        self.c = {}
        if not gens:
            seed_rand(pari, unseeded_by_default=True)
        for i in (1, 2):
            G = gens[i] if gens else pari.ellrank(self.E[i])[3][0]
            self.gen = getattr(self, "gen", {})
            self.gen[i] = G
            self.c[i] = padic_height(pari, self.E[i], p, n, G) / padic_log(pari, self.E[i], p, n, G) ** 2
        self.hQ = {i: padic_height(pari, self.E[i], p, n, self.Q[i]) for i in (1, 2)}
        self.f = pari("x^6") + self.a4 * pari("x^4") + self.a2 * pari("x^2") + self.a0

    # --- p-adic logarithm of a series (Iwasawa branch on the constant term) ---
    def _slog(self, f):
        pari, p = self.pari, self.p
        is_ser = str(pari.type(f)) == "t_SER"
        c0 = f.polcoef(0) if is_ser else f
        v = int(pari.valuation(c0, p))
        # force a p-adic number: an exact rational constant would give a REAL log (t_REAL + t_PADIC error seen)
        out = pari.log(c0 / pari(p) ** v + padic_zero(pari, p, self.n + 4))
        return out + pari.log(f / c0) if is_ser else out

    def _lam_log(self, i, P):
        """(lam_p, Log) at a point P whose coordinates are series in T (or p-adic numbers), not reducing to O mod p."""
        pari, Ei = self.pari, self.E[i]
        m = int(pari.ellcard(Ei, self.p))
        if all(str(pari.type(pari(c))) in ("t_INT", "t_FRAC") for c in P):
            if int(pari.ellorder(Ei, P)) > 0:
                # rational torsion point (e.g. Q2 = (0, a0) on E_2b): h_p(P) = 0, so lam_p(P) = -sum_q lam_q(P)
                # with the exact local heights; its Log is 0.
                return self._lam_torsion(i, P), 0
            # smallest m putting P in the kernel of reduction (m = 1 if P already reduces to O): a larger m loses
            # p-adic precision and can round mP to O (IndexError seen on (100,49))
            if pari(P[0]) != 0 and int(pari.valuation(P[0], self.p)) < 0:
                m = 1
            else:
                Ep = pari.ellinit(Ei, self.p)
                m = int(pari.ellorder(Ep, [pari.Mod(c, self.p) for c in P]))
            # do the multiple in p-adic arithmetic: exact rational multiples of a large point blow up (segfault seen)
            pz12 = padic_zero(pari, self.p, self.n + 12)
            P = [pari(c) if pari(c) == 0 else
                 pari(c) + pz12 * (pari(self.p) ** min(0, int(pari.valuation(c, self.p))))
                 for c in P]
        R = pari.ellmul(Ei, P, m) if m > 1 else P
        L, G = self.S[i]
        z = pari.subst(pari.truncate(L), "t", -R[0] / R[1])
        ps = psi(pari, Ei, m, P)
        if str(pari.type(z)) == "t_SER" and int(pari.valuation(z, "T")) > 0:
            # the disk passes through a torsion point (e.g. phi_2 = Q2 at a point at infinity): mP(0) = O, so log z and
            # log psi_m are both singular at T = 0; their T-orders must agree, and then the singular parts cancel.
            a, b = int(pari.valuation(z, "T")), int(pari.valuation(ps, "T"))
            if a != b:
                raise ValueError(f"singular orders differ (z: {a}, psi: {b}); formula does not apply")
            Ta = pari("T") ** a
            lam_r = -2 * (self._slog(z / Ta) - pari.subst(pari.truncate(G), "z", z))
            return (lam_r + 2 * self._slog(ps / Ta)) / (m * m), z / m
        lam_r = -2 * (self._slog(z) - pari.subst(pari.truncate(G), "z", z))
        return (lam_r + 2 * self._slog(ps)) / (m * m), z / m

    def _lam_torsion(self, i, P):
        """lam_p at a rational torsion point P, from the local quasi-parallelogram law (tested) with the generator G:
        lam(P) = (lam(G+P) + lam(G-P) - 2 lam(G) + 2 log(x(G) - x(P))) / 2. (PARI's ellnonsingularmultiple crashed on a
        torsion point, so the exact-lambda_q route is not used here.)"""
        pari, Ei, G = self.pari, self.E[i], self.gen[i]
        lam = lambda R: self._lam_log(i, R)[0]
        d = pari(G[0]) - pari(P[0])
        v = int(pari.valuation(d, self.p))
        logd = pari.log(d / pari(self.p) ** v + padic_zero(pari, self.p, self.n + 4))
        return (lam(pari.elladd(Ei, G, P)) + lam(pari.ellsub(Ei, G, P)) - 2 * lam(G) + 2 * logd) / 2

    def _lam_log_formal(self, i, t):
        """(lam_p, Log) at a point of the formal group given by its parameter t (series in T, divisible by p)."""
        pari = self.pari
        L, G = self.S[i]
        z = pari.subst(pari.truncate(L), "t", t)
        return -2 * (self._slog(z) - pari.subst(pari.truncate(G), "z", z)), z

    def _lam_Q(self, i):
        if not hasattr(self, "_lamQ"):
            self._lamQ = {}
        if i not in self._lamQ:
            self._lamQ[i] = self._lam_log(i, self.Q[i])[0]
        return self._lamQ[i]

    def rho(self, i, Pi, Pj, near_O=None, use_qpl=True):
        """rho_i from points Pi on E_i and Pj on E_j (series or numbers). near_O = (k, t): the point on E_k is near O and
        is given by its formal parameter t instead (then Pk is ignored).

        When use_qpl=True and x(Pi) - x(Q_i) is a p-adic unit, uses the local quasi-parallelogram law
        lam(Pi+Q) + lam(Pi-Q) = 2 lam(Q) + 2 lam(Pi) - 2 log(x(Pi) - x(Q)) (2 fewer _lam_log calls)."""
        pari, j = self.pari, 3 - i
        Ei, Q = self.E[i], self.Q[i]
        if near_O and near_O[0] == j:
            lj, Lj = self._lam_log_formal(j, near_O[1])
        else:
            lj, Lj = self._lam_log(j, Pj)
        if near_O and near_O[0] == i:
            # phi_i(z) = R near O, given by its formal parameter t. Use the local quasi-parallelogram law (tested):
            #   lam(R+Q) + lam(R-Q) = 2 lam(Q) + 2 lam(R) - 2 log(x(R) - x(Q)),
            # and write 2 lam(R) - 2 log(x(R) - x(Q)) = -4 log(L(t)/t) + 4 G(L(t)) - 2 log(t^2 (x(t) - x(Q))), all regular at t = 0.
            t = near_O[1]
            L, G = self.S[i]
            Xs = pari.ellformalpoint(Ei, 4 * self.terms, "t")[0]
            z = pari.subst(pari.truncate(L), "t", t)
            z_over_t = pari.subst(pari.truncate(L) / pari("t"), "t", t)
            u = pari.subst(pari("t^2") * (Xs - Q[0]), "t", t)
            lam_q = self._lam_Q(i)
            la_plus_lb = (2 * lam_q - 4 * self._slog(z_over_t) + 4 * pari.subst(pari.truncate(G), "z", z)
                          - 2 * self._slog(u))
            Li = z
        else:
            li, Li = self._lam_log(i, Pi)
            dx = Pi[0] - Q[0]
            d0 = dx.polcoef(0) if str(pari.type(dx)) == "t_SER" else dx
            if use_qpl and d0 != 0 and int(pari.valuation(d0, self.p)) == 0:
                la_plus_lb = 2 * self._lam_Q(i) + 2 * li - 2 * self._slog(dx)
            else:
                la_plus_lb = self._lam_log(i, pari.elladd(Ei, Pi, Q))[0] + self._lam_log(i, pari.ellsub(Ei, Pi, Q))[0]
        return 2 * lj - la_plus_lb - 2 * self.c[j] * Lj**2 + 2 * self.c[i] * Li**2 + 2 * self.hQ[i]

    def disks(self, use_symmetry=False):
        """Residue disks of X(Q_p) as (label, kind, data). kinds: 'affine' (x0 != 0), 'zero' (x = 0), 'inf'.

        When use_symmetry=True, uses the (x, y) -> (+-x, +-y) automorphisms of y^2 = x^6 + a4 x^4 + a2 x^2 + a0
        to emit one representative per orbit (~4x fewer disks)."""
        pari, p = self.pari, self.p
        out = []
        x_end = (p - 1) // 2 + 1 if use_symmetry else p
        for x0 in range(x_end):
            fx = pari.subst(self.f, "x", x0) % p
            if fx == 0:
                raise ValueError(f"Weierstrass disk at x = {x0} mod {p}: not handled; choose another p")
            if pari.kronecker(int(fx), p) != 1:
                continue
            y0 = int(pari.sqrt(pari.Mod(int(fx), p)).lift())
            sgns = (1,) if use_symmetry else (1, -1)
            for s in sgns:
                out.append((f"x={x0},y={s * y0 % p}", "zero" if x0 == 0 else "affine", (x0, s * y0 % p)))
        out += [("inf+", "inf", 1)] if use_symmetry else [("inf+", "inf", 1), ("inf-", "inf", -1)]
        return out

    def rho_series(self, i, kind, data, use_qpl=True):
        """rho_i on a disk as a power series in T (T in Z_p)."""
        pari, p, n = self.pari, self.p, self.n
        T = pari("T") + pari(f"O(T^{self.terms})")
        if kind in ("affine", "zero"):
            x0, y0 = data
            # an exact 0 constant term for the x = 0 disk (a p-adic "O(p^k)" constant makes PARI treat the series as having
            # an unknown leading term, and later logs of such series fail)
            pp = pari(p) + padic_zero(pari, p, n + 5)      # p-adic p: keeps coefficients p-adic (exact rationals blow up)
            X = (pari(x0) + padic_zero(pari, p, n + 4) + pp * T) if x0 else pp * T
            Y = pari.sqrt(pari.subst(self.f, "x", X))
            if (Y.polcoef(0) - y0).valuation(p) < 1:
                Y = -Y
            P1 = [X**2, Y]
            if kind == "affine":
                return self.rho(i, *((P1, self._phi2(X, Y)) if i == 1 else (self._phi2(X, Y), P1)), use_qpl=use_qpl)
            # x = 0 disk: phi2(z) near O, formal parameter t2 = -x/y on E2 = -(a0/X^2)/(a0 Y/X^3) = -X/Y
            t2 = -X / Y
            return self.rho(i, *((P1, None) if i == 1 else (None, P1)), near_O=(2, t2), use_qpl=use_qpl)
        # infinity disks: u = 1/x = p*T, y = s * u^-3 * sqrt(1 + a4 u^2 + a2 u^4 + a0 u^6)
        s = data
        u = (pari(p) + padic_zero(pari, p, n + 5)) * T
        r = pari.sqrt(1 + self.a4 * u**2 + self.a2 * u**4 + self.a0 * u**6)
        # phi1(z) = (x^2, y) near O on E1 with t1 = -x^2/y = -u^-2 / (s u^-3 r) = -s u / r
        t1 = -s * u / r
        P2 = [self.a0 * u**2, s * self.a0 * r]            # phi2(z) = (a0/x^2, a0 y/x^3)
        return self.rho(i, *((None, P2) if i == 1 else (P2, None)), near_O=(1, t1), use_qpl=use_qpl)

    def _phi2(self, X, Y):
        return [self.a0 / X**2, self.a0 * Y / X**3]

    def which_rho(self, kind):
        """rho_i is defined on C^{(i)} = C minus phi_i^{-1}(+-Q_i): x = 0 points need i = 2, infinity points i = 1."""
        return {"zero": (2,), "inf": (1,), "affine": (1, 2)}[kind]

    def roots(self, series, target):
        """T in Z_p with series(T) = target: Strassmann bound and the roots found by polrootspadic (to precision)."""
        pari, p = self.pari, self.p
        g = pari.truncate(series - target)
        coeffs = [g.polcoef(k) for k in range(self.terms)]
        vals = [int(pari.valuation(c, p)) if c != 0 else 10**6 for c in coeffs]
        vmin = min(vals)
        bound = max(k for k, v in enumerate(vals) if v == vmin)
        if vals[-1] <= vmin + 1 or any(v <= vmin for v in vals[-3:]):
            raise ValueError("series too short to bound the number of roots; raise terms")
        # roots in Z_p of the truncated polynomial, scaled to remove the common p-power
        poly = g / pari(p) ** vmin
        rts = [r for r in pari.polrootspadic(poly, p, self.n - vmin - 2) if pari.valuation(r, p) >= 0] if bound else []
        return bound, rts
