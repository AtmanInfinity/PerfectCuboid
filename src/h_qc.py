"""Quadratic Chabauty on the genus-2 quotient H of the fiber curve, with proved root counts, + Mordell-Weil sieve.

For a primitive Pythagorean fiber (m, n) with sides U, V, W, the fiber curve C_{U,V,W} (docs/math/covering-exclusions.md)
maps to H: w^2 = (T^2 + U^2)(T^2 + V^2)(T^2 + W^2) = x^6 + a4 x^4 + a2 x^2 + a0 (x = T, w = y_U y_V y_W), the bielliptic
genus-2 quotient of the genus-3 quotients D_X (docs/math/genus3-quotients.md), with Jac(H) ~ E_2a x E_2b. When both
have rank 1, Bianchi's form of bielliptic quadratic Chabauty [bianchi2020, Thm 6.1, with Rem. 6.2] gives functions
rho_1, rho_2 on the residue disks of H(Q_p) that take a value in an explicit finite set at every rational point; the
rational points are among the roots. docs/math/h-quotient-qc.md has the argument; this file:

- builds rho on every residue disk as a BSeries with a proved bound on all coefficients (src/bseries.py), from the
  primitives of src/covering_qc_series.py (disk coordinates, lam_and_log, the sigma/t envelope, c_error) and, on the
  disks x = 0 and x = infinity (where one image point is near O), from the formal parameter on the short model;
- takes the targets from src/h_qc_localsets.py (exact sets over C_{U,V,W}(Q_q) at every bad prime);
- counts and isolates the roots by covering_qc_series's Strassmann bound, verify_roots and refine_for_k (k_i mod p^2),
  removing the double root T = 0 of the trivial points on the even disks x = 0, infinity as on its Weierstrass disks;
- sieves the labels (k1 mod M1, torsion, k2 mod M2, torsion) with the Bruin-Stoll sieve of src/cross_qc.py on the
  images of C_{U,V,W}(F_ell) in E_2a(F_ell) x E_2b(F_ell).

Generators: E_2a's comes from Q1 = (0, UVW) saturated; E_2b's from --generators (any route; checked here: on the
curve, of infinite order, saturated below sat_B by ellsaturation). The prime p must be good and ordinary for both, = 3
mod 4 (no Weierstrass disks), p < sat_B and #E_i(F_p) free of primes >= sat_B (checked). A fiber counts as excluded only
when no label survives.

usage: PYTHONPATH=src python3 src/h_qc.py JOBS.csv OUT.csv --generators GENS.csv [GENS.csv ...] [--processes N]
                                          [--deadline S]
  JOBS.csv: m, n, p.  GENS.csv: the format of data/census/generators_*.csv (m, n, curve = a-invariants of the minimal
  model, x, y on it, height, route); the row whose curve is E_2b's minimal model is used, other rows are ignored.
Output: one CSV row per job (resumable; OUT.log.jsonl as for every run_resumable script).
"""
import argparse
import csv
import itertools
import json
import math
import sys
import time
from fractions import Fraction

import covering_qc_series as cqs
from bseries import (
    BSeries,
    change_point,
    compose_small,
    const,
    inv,
    log1p_coeff,
    padic_zero,
    refit,
    sqrt1p_coeff,
)
from covering_qc import _crt_combine
from cross_qc import _BasePoleQC
from fiber_curves import (
    new_pari,
    padic_height,
    padic_log,
    run_resumable,
    seed_rand,
    sides,
)
from h_qc_localsets import bad_primes, c_rational, curves, local_sets
from qc_common import mw_tables

sys.set_int_max_str_digits(0)

FIELDS = ["m", "n", "p", "prec", "terms", "sat_B", "targets", "roots", "candidates", "M1", "M2", "final_surv",
          "sieve_primes", "seconds", "excluded", "note"]


def compose_change(c1, c2):
    """The change of variables [u, r, s, t] of c1 followed by c2 (PARI's ellchangecurve convention)."""
    u1, r1, s1, t1 = c1
    u2, r2, s2, t2 = c2
    return [u1*u2, r1 + u1**2*r2, s1 + u1*s2, t1 + u1**2*s1*r2 + u1**3*t2]


def disk_coords0(pari, f, p, x0, N, PREC):
    """covering_qc_series.disk_coords with zero coefficients of f(x0 + pT) allowed (the disk x = 0 of an even f)."""
    T = pari("T")
    fx = pari.subst(f, "x", x0 + p * T)
    f0 = pari.subst(f, "x", x0)
    y0 = pari.sqrt(pari(f0) + padic_zero(pari, p, PREC))
    deg = int(pari.poldegree(fx, "T"))
    assert all(fx.polcoef(k) == 0 or int(pari.valuation(pari(fx.polcoef(k)), p)) >= k for k in range(1, deg + 1))
    wc = [pari(0)] + [pari(fx.polcoef(k)) / f0 + padic_zero(pari, p, PREC) for k in range(1, N)]
    Y = BSeries(pari, p, wc, 1, 0).compose_unit_series(sqrt1p_coeff(pari, p), a_e=0).scale(y0)
    Xc = [pari(x0) + padic_zero(pari, p, PREC), pari(p) + padic_zero(pari, p, PREC)] + [pari(0)] * (N - 2)
    return BSeries(pari, p, Xc, 1, 0), Y, y0


class HProved:
    """rho_i of [bianchi2020, Thm 6.1] for y^2 = x^6 + a4 x^4 + a2 x^2 + a0 (a0 a square) on E1: y^2 = x^3 + a4 x^2 +
    a2 x + a0 (phi1 = (x^2, y)) and E2: y^2 = x^3 + a2 x^2 + a4 a0 x + a0^2 (phi2 = (a0/x^2, a0 y/x^3)), Q1 = (0, sqrt a0),
    Q2 = (0, a0), as proved BSeries. With the quasi-parallelogram law lam(R+Q) + lam(R-Q) = 2 lam(Q) + 2 lam(R)
    - 2 log(x(R) - x(Q)) at p:
      affine disks (rho_1):  2 lam2(R') - 2 lam1(R) + 2 log x(R) - 2 c2 L2^2 + 2 c1 L1^2 + K1
      x = 0 disks (rho_2):   2 lam1(R) + 4 log S2(t) + 2 log(a0 (t/X)^2) - 2 off2 - 2 c1 L1^2 + 2 c2 L2^2 + K2
      x = inf disks (rho_1): 2 lam2(R') + 4 log S1(t) + 2 log((t/u)^2) - 2 off1 - 2 c2 L2^2 + 2 c1 L1^2 + K1
    (t the short-model formal parameter of the point near O, S = sigma/t, u = 1/x), K_i = 2 sum_{q != p} lam_q(Q_i)
    (exact multiples of log_p q: -2 lam_p(Q_i) + 2 h_p(Q_i) by the product of local terms), lam on the given models =
    lam on the minimal model + off_i, off_i = 2 log_p(u_i) (u_i the scaling to the minimal model). tests/test_h_qc.py
    checks rho against src/bielliptic_qc_fast.py on every kind of disk."""

    def __init__(self, pari, a4, a2, a0, p, G1, G2, bad, n_terms=18, prec=30, nt=120):
        cqs.configure(pari, n_terms, prec, nt)
        cqs.COMPARE = False
        for c in (cqs._SIGMA, cqs._DISK_QC, cqs._CURVE_CACHE, cqs._TARGETS_CACHE, cqs._K_CLASS_CACHE):
            c.clear()
        if not pari.issquare(a0) or a0 % p == 0:
            raise ValueError("need a0 a square prime to p")
        self.pari, self.p, self.N, self.PREC = pari, p, n_terms, prec
        self.a4, self.a2, self.a0 = a4, a2, a0
        E1 = pari.ellinit([0, a4, 0, a2, a0])
        E2 = pari.ellinit([0, a2, 0, a4 * a0, a0**2])
        self.E = {1: E1, 2: E2}
        self.f = pari(f"x^6 + ({a4})*x^4 + ({a2})*x^2 + ({a0})")
        self.Em, self.ch, self.chtot, self.off, self.logG, self.c_ht = {}, {}, {}, {}, {}, {}
        hp = prec - 2
        for i, G in ((1, G1), (2, G2)):
            E = self.E[i]
            if int(pari.ellglobalred(E)[0]) % p == 0 or int(pari.ellap(E, p)) % p == 0:
                raise ValueError(f"p = {p} not good ordinary for E{i}")
            Em = pari.ellminimalmodel(E)
            ch = pari("(e)->my(v); ellminimalmodel(e,&v); v")(E)
            Es, chs, _, _, _ = cqs._curve_data(Em, p)
            self.Em[i], self.ch[i] = Em, ch
            self.chtot[i] = compose_change([pari(ch[k]) for k in range(4)], [pari(chs[k]) for k in range(4)])
            if str(pari.ellchangecurve(E, self.chtot[i])[:5]) != str(Es[:5]):
                raise AssertionError("composed change of variables does not give the short model")
            self.off[i] = 2 * pari.log(pari(ch[0]) + padic_zero(pari, p, prec))
            Gm = pari.ellchangepoint(G, ch)
            self.logG[i] = padic_log(pari, Em, p, hp, Gm)
            self.c_ht[i] = padic_height(pari, Em, p, hp, Gm) / self.logG[i] ** 2
        self.D_c = min(prec - 6, hp)
        Q = {1: pari(f"[0, {pari.sqrtint(a0)}]"), 2: pari(f"[0, {a0}]")}
        self.K = {1: pari(0), 2: pari(0)}
        for q in bad:
            if q == p:
                continue
            lq = pari.log(q + padic_zero(pari, p, prec))
            for i, G in ((1, G1), (2, G2)):
                self.K[i] += 2 * pari(str(c_rational(pari, self.E[i], q, Q[i], G))) * lq

    def _c(self, a):
        return const(self.pari, self.p, a, self.N, self.PREC)

    def _formal(self, i, t):
        """(log S_i(t), L_i(t)) for t a short-model formal parameter (BSeries with t(0) = 0), as in lam_and_log."""
        pari, p = self.pari, self.p
        Es, _, _, FL, _ = cqs._curve_data(self.Em[i], p)
        Sser = cqs._sigma_over_t(Es, p)
        tsmall = refit(t, Fraction(1, 2))
        eps = cqs.sigma_envelope(p, self.PREC - 6)
        S1 = compose_small(tsmall, lambda n: Sser.polcoef(n), a_e=0, drop_constant=True, n_avail=cqs.NT - 1, a_s=-eps)
        logS = compose_small(S1, log1p_coeff(pari, p))
        z = compose_small(tsmall, lambda n: FL.polcoef(n), a_e=1, n_avail=cqs.NT - 1)
        return logS, z

    def _lam(self, i, X, Y):
        x, y = change_point(self.pari, self.p, X, Y, self.ch[i], self.PREC)
        lam, L = cqs.lam_and_log(self.p, self.Em[i], x, y)
        return lam + self._c(self.off[i]), L

    def _tail(self, L1, L2, i):
        q = (L1 * L1).scale(2 * self.c_ht[1]) - (L2 * L2).scale(2 * self.c_ht[2])
        q = q if i == 1 else q.scale(-1)
        return q + cqs.c_error(L1, self.D_c) + cqs.c_error(L2, self.D_c) + self._c(self.K[i])

    def _branch(self, Y, y0, ys):
        if int(self.pari.lift(y0 + padic_zero(self.pari, self.p, 1))) % self.p != ys % self.p:
            return Y.scale(-1)
        return Y

    def rho_affine(self, x0, ys):
        pari, p, a0 = self.pari, self.p, self.a0
        X, Y, y0 = cqs.disk_coords(pari, self.f, p, x0)
        Y = self._branch(Y, y0, ys)
        iX = inv(X)
        X2 = X * X
        l1, L1 = self._lam(1, X2, Y)
        l2, L2 = self._lam(2, (iX * iX).scale(a0), (Y * iX * iX * iX).scale(a0))
        return l2.scale(2) - l1.scale(2) + cqs.log_unit(p, X2).scale(2) + self._tail(L1, L2, 1), L1, L2

    def rho_zero(self, ys):
        pari, p, a0 = self.pari, self.p, self.a0
        X, Y, y0 = disk_coords0(pari, self.f, p, 0, self.N, self.PREC)
        Y = self._branch(Y, y0, ys)
        l1, L1 = self._lam(1, X * X, Y)
        u, r, s, t = self.chtot[2]
        A = self._c(a0) - (X * X).scale(r)                     # X^2 (x(R') - r), x(R') = a0/X^2
        den = Y.scale(a0) - (X * A).scale(s) - (X * X * X).scale(t)
        tX = (A * inv(den)).scale(-u)                          # t(R') / X, a unit series
        logS, L2 = self._formal(2, X * tX)
        rho = (l1.scale(2) + logS.scale(4) + cqs.log_unit(p, (tX * tX).scale(a0)).scale(2) - self._c(2 * self.off[2])
               + self._tail(L1, L2, 2))
        return rho, L1, L2

    def rho_inf(self, sgn):
        pari, p, a0, N, PREC = self.pari, self.p, self.a0, self.N, self.PREC
        uu = BSeries(pari, p, [pari(0), pari(p) + padic_zero(pari, p, PREC)] + [pari(0)] * (N - 2), 1, 0)
        u2 = uu * uu
        w = u2.scale(self.a4) + (u2 * u2).scale(self.a2) + (u2 * u2 * u2).scale(a0)
        rr = w.compose_unit_series(sqrt1p_coeff(pari, p), a_e=0)    # y = sgn u^-3 rr
        l2, L2 = self._lam(2, u2.scale(a0), rr.scale(sgn * a0))
        U_, rc, sc, tc = self.chtot[1]
        A = self._c(1) - u2.scale(rc)
        den = rr.scale(sgn) - (uu * A).scale(sc) - (u2 * uu).scale(tc)
        tu = (A * inv(den)).scale(-U_)                         # t(R) / u, a unit series
        logS, L1 = self._formal(1, uu * tu)
        rho = (l2.scale(2) + logS.scale(4) + cqs.log_unit(p, tu * tu).scale(2) - self._c(2 * self.off[1])
               + self._tail(L1, L2, 1))
        return rho, L1, L2

    def classes(self, rho, L1, L2, targets, even):
        """Per target: proved root classes and (k1, k2) mod p^2 (covering_qc_series._eval_targets_collapsed)."""
        pari, p = self.pari, self.p
        precs = [int(pari.padicprec(t, p)) if str(pari.type(t)) == "t_PADIC" else 10**9 for t in targets]
        vals = [None if t == 0 else int(pari.valuation(t, p)) for t in targets]
        entry = {"targets": targets, "buckets": {}, "gp_vec": None, "prec_min": min(precs), "precs": precs,
                 "all_int": all(v is None or v >= 0 for v in vals)}
        return cqs._eval_targets_collapsed(p, rho, [L1, L2], [self.logG[1], self.logG[2]], targets, entry,
                                           is_weierstrass=even)


def disks(pari, f, p):
    """Residue disks of H(Q_p) with points: (kind, x0, y0 mod p) for x0 mod p, and ('inf', None, +-1)."""
    out = []
    for x0 in range(p):
        fx = int(pari.subst(f, "x", x0)) % p
        if fx == 0:
            raise ValueError(f"Weierstrass disk at x = {x0} mod {p}: choose p = 3 mod 4")
        if pari.kronecker(fx, p) != 1:
            continue
        y0 = int(pari.sqrt(pari.Mod(fx, p)).lift())
        out += [("zero" if x0 == 0 else "affine", x0, y0), ("zero" if x0 == 0 else "affine", x0, p - y0)]
    return out + [("inf", None, 1), ("inf", None, -1)]


def targets(pari, p, ls, prec):
    """{1: targets of rho_1, 2: targets of rho_2} as p-adic numbers: sum_q d_q log_p q over all choices d_q in the local
    sets (rho_2: kappa_q - d_q)."""
    qs = sorted(ls)
    lg = {q: pari.log(q + padic_zero(pari, p, prec)) for q in qs}
    out = {}
    for i in (1, 2):
        vals = set()
        for combo in itertools.product(*[[Fraction(x) for x in ls[q][0]] for q in qs]):
            s = pari(0) + padic_zero(pari, p, prec)
            for q, d in zip(qs, combo, strict=True):
                c = d if i == 1 else Fraction(ls[q][1]) - d
                if c:
                    s += pari(f"{c.numerator}/{c.denominator}") * lg[q]
            vals.add(str(s))
        out[i] = [pari(v) for v in sorted(vals)]
    return out


class CSieve(_BasePoleQC):
    """The sieve of cross_qc._BasePoleQC on E1 = E_2a, E2 = E_2b (given models, good at every sieve prime) with the
    images of C_{U,V,W}(F_ell): (T^2, y_U y_V y_W) and (a0/T^2, a0 y_U y_V y_W/T^3), T = infinity giving (O, (0, +-a0))."""

    def __init__(self, pari, U, V, W, E1, E2, G1, G2, sat_B):
        self.pari, self.U, self.V, self.W, self.sat_B = pari, U, V, W, sat_B
        self.Em, self.G = {1: E1, 2: E2}, {1: G1, 2: G2}
        self.tors, self.tors_neg = {}, {}
        for i in (1, 2):
            tinfo = pari.elltors(self.Em[i])
            pts = [pari("[0]")]
            for cyc, gt in zip([int(x) for x in tinfo[1]], list(tinfo[2]), strict=True):
                new, cur = [], pari("[0]")
                for _ in range(cyc):
                    new += [pari.elladd(self.Em[i], pt, cur) for pt in pts]
                    cur = pari.elladd(self.Em[i], cur, gt)
                pts = new
            self.tors[i] = pts
            idx = {str(pt): j for j, pt in enumerate(pts)}
            self.tors_neg[i] = [idx[str(pari.ellneg(self.Em[i], pt))] for pt in pts]
        self.a0 = (U * V * W) ** 2

    def image_mod_ell(self, ell, El):
        pari, a0 = self.pari, self.a0
        sq = {}
        for y in range(ell):
            sq.setdefault(y * y % ell, []).append(y)

        def mod(a):
            return pari.Mod(a % ell, ell)
        out = set()
        for T in range(ell):
            ys = [sq.get((T * T + d * d) % ell, []) for d in (self.U, self.V, self.W)]
            if not all(ys):
                continue
            for yu, yv, yw in itertools.product(*ys):
                Y = yu * yv * yw % ell
                P1 = [mod(T * T), mod(Y)]
                if T == 0:
                    P2 = pari("[0]")
                else:
                    ti = pow(T, -1, ell)
                    P2 = [mod(a0 * ti * ti), mod(a0 * Y * ti**3)]
                out.add((str(P1), str(P2)))
        for e in (1, -1):
            out.add((str(pari("[0]")), str([mod(0), mod(e * a0)])))
        return [(pari(a), pari(b)) for a, b in out]


def check_generator(pari, E, P, sat_B):
    if not pari.ellisoncurve(E, P) or int(pari.ellorder(E, P)) != 0:
        raise ValueError("generator not on the curve or of finite order")
    return pari.ellsaturation(E, [P], sat_B)[0]


def prove(pari, m, n, p, P2, sat_B=200, prec=30, n_terms=18, ell_max=5000, max_primes=80):
    """One job: the row of FIELDS. P2: a point of infinite order on E_2b (given model)."""
    t0 = time.time()
    U, V, W = sides(m, n)
    a4, a2, a0, E1, E2 = curves(pari, U, V, W)
    seed_rand(pari, unseeded_by_default=True)
    r1 = pari.ellrank(E1)
    r2 = pari.ellrank(E2)
    if int(r1[1]) != 1 or int(r2[1]) != 1:
        raise ValueError(f"rank bounds not 1: E_2a {list(r1[:2])}, E_2b {list(r2[:2])}")
    G1 = check_generator(pari, E1, pari(f"[0, {U * V * W}]"), sat_B)
    G2 = check_generator(pari, E2, P2, sat_B)
    if p >= sat_B or p % 4 != 3:
        raise ValueError("need p = 3 mod 4 and p < sat_B")
    for E in (E1, E2):
        card = int(pari.ellcard(E, p))
        if max(int(q) for q in pari.factor(card)[0]) >= sat_B:
            raise ValueError(f"#E(F_{p}) = {card} has a prime >= sat_B")
    bad = bad_primes(pari, U, V, W)
    if p in bad:
        raise ValueError(f"p = {p} is a bad prime")
    ls = local_sets(pari, U, V, W, G2)
    hp = HProved(pari, a4, a2, a0, p, G1, G2, bad, n_terms=n_terms, prec=prec)
    tg = targets(pari, p, ls, prec)
    S = CSieve(pari, U, V, W, E1, E2, G1, G2, sat_B)
    Ep = {i: pari.ellinit(S.Em[i], p) for i in (1, 2)}
    _, ord_Gp, pt_to_kt = mw_tables(pari, Ep, S.G, S.tors, p)
    pe = p * p
    M1, M2 = math.lcm(pe, ord_Gp[1]), math.lcm(pe, ord_Gp[2])
    cands, nroot, unproved = set(), 0, 0
    for kind, x0, ys in disks(pari, hp.f, p):
        if kind == "inf":
            P1p, P2p = pari("[0]"), [pari.Mod(0, p), pari.Mod(ys * a0 % p, p)]
        else:
            P1p = [pari.Mod(x0 * x0 % p, p), pari.Mod(ys, p)]
            P2p = pari("[0]") if x0 == 0 else [pari.Mod(a0 * pow(x0, -2, p) % p, p),
                                                 pari.Mod(a0 * ys * pow(x0, -3, p) % p, p)]
        kt1, kt2 = pt_to_kt[1].get(str(P1p), []), pt_to_kt[2].get(str(P2p), [])
        if not kt1 or not kt2:
            continue      # no point of E_i(Q) reduces there
        if kind == "affine":
            (rho, L1, L2), i = hp.rho_affine(x0, ys), 1
        elif kind == "zero":
            (rho, L1, L2), i = hp.rho_zero(ys), 2
        else:
            (rho, L1, L2), i = hp.rho_inf(ys), 1
        for t in hp.classes(rho, L1, L2, tg[i], even=(kind != "affine")):
            if t["classes"] is None or t["bound"] is None:
                unproved += 1
                continue
            for k1, k2 in t["k_pairs"]:
                nroot += 1
                if k1 is None or k2 is None:
                    continue     # k not integral: not a rational point
                for a1, t1 in _crt_combine(k1 % pe, pe, kt1, ord_Gp[1], M1):
                    for a2_, t2 in _crt_combine(k2 % pe, pe, kt2, ord_Gp[2], M2):
                        S._add_4signs(cands, a1, t1, a2_, t2, M1, M2)
    if unproved:
        raise ValueError(f"{unproved} targets without a proved root count")
    fM1, fM2, surv, used = S._sieve_loop(M1, M2, set(cands), S.image_mod_ell, max_ell=ell_max, max_primes=max_primes)
    return {"m": m, "n": n, "p": p, "prec": prec, "terms": n_terms, "sat_B": sat_B,
            "targets": f"{len(tg[1])} {len(tg[2])}", "roots": nroot, "candidates": len(cands), "M1": fM1, "M2": fM2,
            "final_surv": len(surv), "sieve_primes": " ".join(map(str, used)), "seconds": round(time.time() - t0, 1),
            "excluded": len(surv) == 0, "note": json.dumps(sorted(map(list, surv))[:8]) if surv else ""}


GENS = {}


def e2b_point(pari, m, n, rows):
    """The point of infinite order on E_2b (model of h_qc_localsets.curves) from generators rows of fiber (m, n),
    whose curve column holds the a-invariants of a minimal model; None if no row is on E_2b's minimal model."""
    U, V, W = sides(m, n)
    E2 = curves(pari, U, V, W)[4]
    E2m, ch = pari("(e)->my(v); my(f = ellminimalmodel(e, &v)); [f, v]")(E2)
    key = " ".join(str(int(a)) for a in E2m[:5])
    for r in rows:
        if " ".join(r["curve"].split()) == key:
            return pari.ellchangepointinv(pari(f"[{r['x']}, {r['y']}]"), ch)
    return None


def _work(job):
    m, n, p = job
    pari = new_pari(3 * 10**9, 38)
    P2 = e2b_point(pari, m, n, GENS[(m, n)])
    if P2 is None:
        raise ValueError("no generators row on the minimal model of E_2b")
    return prove(pari, m, n, p, P2)


def _on_timeout(job, kind):
    m, n, p = job
    return {"m": m, "n": n, "p": p, **{k: "" for k in FIELDS[3:-2]}, "excluded": False, "note": kind}


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("jobs")
    a.add_argument("out")
    a.add_argument("--generators", required=True, nargs="+")
    a.add_argument("--processes", type=int, default=1)
    a.add_argument("--deadline", type=int, default=3600)
    x = a.parse_args(argv)
    for g in x.generators:
        with open(g, newline="") as fh:
            for r in csv.DictReader(fh):
                GENS.setdefault((int(r["m"]), int(r["n"])), []).append(r)
    with open(x.jobs, newline="") as fh:
        jobs = [(int(r["m"]), int(r["n"]), int(r["p"])) for r in csv.DictReader(fh) if (int(r["m"]), int(r["n"])) in GENS]
    run_resumable(jobs, ("m", "n", "p"), _work, x.out, FIELDS, processes=x.processes, deadline=x.deadline,
                  on_timeout=_on_timeout)


if __name__ == "__main__":
    main()
