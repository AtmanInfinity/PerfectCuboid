"""Covering bielliptic quadratic Chabauty + Mordell-Weil sieve on Pythagorean fibers (m, n).

On any primitive Pythagorean fiber (m, n) with U = m^2 - n^2, V = 2mn, W = m^2 + n^2 whose
5-curve 2-Selmer + good-prime sieve has already proved `other_classes == 0`
(src/covering_census.py, docs/math/covering-exclusions.md), any positive perfect cuboid point
(T, y_U, y_V, y_W) on C_{U,V,W} satisfies d_+(P) = 1 and maps to a non-Weierstrass rational
point (Y != 0) on all three bielliptic genus-2 covering curves:

  X_pm  : Y^2 =  2 (x^2 - R_+^2)(x^2 + R_+^2)(x^2 - R_-^2)     (quotients ~ E_+, E_-)
  X_puv : Y^2 = -  (x^2 - W^2)(x^2 - R_-^2)(x^2 - 2 W^2)       (quotients ~ E_+, E_UV)
  X_muv : Y^2 = -  (x^2 - W^2)(x^2 - R_+^2)(x^2 - 2 W^2)       (quotients ~ E_-, E_UV)

where R_+ = U + V and R_- = U - V. Each curve has the form Y^2 = c (x^2 - r_1)(x^2 - r_2)(x^2 - r_3)
with exactly four rational Weierstrass points (two pairs +-a, +-b) and no rational points at x = 0
or x = inf. At any good ordinary prime p == 3 (mod 8), X(Q_p) likewise has no x = 0, x = inf, or
non-rational Weierstrass disks.

2-torsion translated quadratic Chabauty (docs/math/covering-bielliptic-qc.md):
For a distinguished root r_k, translating the quotient maps phi_1: X -> E_1 and phi_2: X -> E_2 by
T_1 = (c r_k, 0) in E_1[2] and T_2 = (-c r_i r_j, 0) in E_2[2] satisfies
    X(P_2 + T_2) + c r_i r_j = x^2 (X(P_1 + T_1) - c r_k),
cancelling all poles at x = 0, x = inf, and x^2 = r_k, and cancelling every odd bad prime where
both E_{1m} and E_{2m} have bad reduction. When rk E_1(Q) = rk E_2(Q) = 1 with B-saturated
generators G_1, G_2, the Coleman function
    rho(P) = [lam_p(P_{1m} + T_{1m}) - c_1 Log(P_{1m})^2]
           - [lam_p(P_{2m} + T_{2m}) - c_2 Log(P_{2m})^2]
takes values in an explicit, provably finite target set W computed from Bianchi's minimal-model
local height tables (no q-adic sampling). Combining the p-adic roots (modulo p^2) with reduction
modulo p in E_{im}(F_p) and a Bruin-Stoll Mordell-Weil sieve on the full Mordell-Weil group
E_{im}(Q) = Z G_i + E_{im}(Q)_tors (using homomorphisms factoring through E_{im}(F_ell)/M_i)
proves X(Q) contains only the four rational Weierstrass points, rigorously excluding the fiber.

Dependency: PARI/GP through cypari2.
"""
from __future__ import annotations

import argparse
import csv
import math
import os
import time
from fractions import Fraction

from fiber_curves import (
    new_pari,
    padic_height,
    padic_log,
    read_fibers,
    run_resumable,
    seed_rand,
    sides,
)
from local_heights import plog, psi, sigma_series, w_table_minimal

FAMILIES = ("X_pm", "X_puv", "X_muv")

FIELDS = [
    "m",
    "n",
    "family",
    "p",
    "prec",
    "terms",
    "sat_B",
    "effort",
    "targets_A",
    "targets_B",
    "raw_roots",
    "init_surv",
    "final_M1",
    "final_M2",
    "final_surv",
    "sieve_primes",
    "seconds",
    "excluded",
    "note",
]


def curve_spec(m: int, n: int, family: str):
    """Return (c, (r1, r2, r3), (kA, kB), (w_a, w_b)) for X_pm, X_puv, or X_muv."""
    U, V, W = sides(m, n)
    Rp, Rm = U + V, U - V
    if family == "X_pm":
        return 2, (Rp * Rp, -(Rp * Rp), Rm * Rm), (0, 2), (abs(Rp), abs(Rm))
    if family == "X_puv":
        return -1, (W * W, Rm * Rm, 2 * W * W), (0, 1), (W, abs(Rm))
    if family == "X_muv":
        return -1, (W * W, Rp * Rp, 2 * W * W), (0, 1), (W, abs(Rp))
    raise ValueError(f"Unknown family {family!r}")


def build_quotients(pari, c: int, roots: tuple[int, int, int]):
    """Build quotients E_1, E_2 of Y^2 = c(x^2-r1)(x^2-r2)(x^2-r3) and their minimal models."""
    r1, r2, r3 = roots
    E1 = pari.ellinit([
        0,
        -c * (r1 + r2 + r3),
        0,
        c * c * (r1 * r2 + r1 * r3 + r2 * r3),
        -(c**3) * r1 * r2 * r3,
    ])
    E2 = pari.ellinit([
        0,
        c * (r2 * r3 + r1 * r3 + r1 * r2),
        0,
        c * c * r1 * r2 * r3 * (r1 + r2 + r3),
        (c**3) * (r1 * r2 * r3) ** 2,
    ])
    E1m = pari.ellminimalmodel(E1)
    ch1 = pari("(e)->my(v); ellminimalmodel(e,&v); v")(E1)
    E2m = pari.ellminimalmodel(E2)
    ch2 = pari("(e)->my(v); ellminimalmodel(e,&v); v")(E2)
    return E1, E1m, ch1, E2, E2m, ch2


_EXTRA_POINTS = None


def extra_point(pari, Em):
    """A non-torsion point of Em from the tables named by PC_EXTRA_GENERATORS (paths joined by os.pathsep; CSV
    columns min_curve, x, y, with min_curve the minimal model 'a1 a2 a3 a4 a6' and the point on it), or None.
    It only supplies a point where ellrank proved the rank bound but found none: the point is checked on Em
    and of infinite order here, and the caller saturates it as it does ellrank's own points."""
    global _EXTRA_POINTS
    if _EXTRA_POINTS is None:
        _EXTRA_POINTS = {}
        for path in [q for q in os.environ.get("PC_EXTRA_GENERATORS", "").split(os.pathsep) if q]:
            try:
                with open(path, newline="") as f:
                    for r in csv.DictReader(f):
                        if r.get("min_curve") and r.get("x") and r.get("y"):
                            _EXTRA_POINTS.setdefault(r["min_curve"], (r["x"], r["y"]))
            except (OSError, csv.Error):
                continue
    xy = _EXTRA_POINTS.get(" ".join(str(int(a)) for a in Em[:5]))
    if xy is None:
        return None
    P = [pari(xy[0]), pari(xy[1])]
    if not pari.ellisoncurve(Em, P) or int(pari.ellorder(Em, P)) != 0:
        return None
    return P


def find_saturated_generator(pari, Em, max_effort: int = 0, sat_B: int = 500):
    """Prove rk(Em) == 1 (via Em or its Q-isogeny class) and return (upper_bound, B-saturated G, effort_used)."""
    seed_rand(pari, unseeded_by_default=True)
    for effort in range(max_effort + 1):
        rk = pari.ellrank(Em, effort)
        lo, up = int(rk[0]), int(rk[1])
        pts = list(rk[3])
        if lo >= 2:
            return up, None, effort
        if up > 1:
            iso = list(pari.ellisomat(Em)[0])
            for entry in iso[1:]:
                Ec = pari.ellminimalmodel(pari.ellinit(entry[0]))
                r2 = pari.ellrank(Ec, effort)
                up = min(up, int(r2[1]))
                if up == 0:
                    return 0, None, effort
        if up == 0:
            return 0, None, effort
        if up != 1:
            return up, None, effort
        if not pts:
            iso = list(pari.ellisomat(Em)[0])
            for entry in iso[1:]:
                Ec = pari.ellinit(entry[0])
                ch_c = pari("(e)->my(v); ellminimalmodel(e,&v); v")(Ec)
                Ec_m = pari.ellminimalmodel(Ec)
                r2 = pari.ellrank(Ec_m, effort)
                if len(r2[3]) > 0:
                    P_orig = pari.ellchangepointinv(r2[3][0], ch_c)
                    P_tr = pari.ellisogenyapply(entry[2], P_orig)
                    if list(P_tr) != [0] and int(pari.ellorder(Em, P_tr)) == 0:
                        pts = [P_tr]
                        break
        if not pts:
            P_extra = extra_point(pari, Em)
            if P_extra is not None:
                pts = [P_extra]
        if pts:
            sat = pari.ellsaturation(Em, [pts[0]], sat_B)
            G = sat[0]
            if int(pari.ellorder(Em, G)) != 0:
                raise RuntimeError("ellsaturation returned torsion point")
            return 1, G, effort
    return up, None, max_effort


def exact_local_W_q(pari, E1m, ch1, E2m, ch2, c: int, roots: tuple[int, int, int], k_idx: int, q: int):
    """Provable finite superset of {lam_q(P1m+T1m) - lam_q(P2m+T2m) : P in X(Q_q)} as multiples of log q."""
    rk = roots[k_idx]
    ri, rj = [roots[i] for i in range(3) if i != k_idx]
    T1m = pari.ellchangepoint([c * rk, 0], ch1)
    T2m = pari.ellchangepoint([-c * ri * rj, 0], ch2)
    vu1 = int(pari.valuation(ch1[0], q))
    vu2 = int(pari.valuation(ch2[0], q))
    vrk = int(pari.valuation(rk, q))
    A_num = int(pari.valuation(c * (rk - ri) * (rk - rj), q))
    A1 = A_num - 2 * vu1
    A2 = A_num + vrk - 2 * vu2
    pole_diff = 2 * vu1 - 2 * vu2 + vrk

    if q == 2:
        if not (A1 >= 0 and A2 >= 0 and vrk == 0):
            raise ValueError(f"q=2 out of proved scope: A=({A1},{A2}), vrk={vrk}")
        if T1m[0] != 0 and int(pari.valuation(T1m[0], 2)) < 0:
            raise ValueError("T1m not 2-integral")
        if T2m[0] != 0 and int(pari.valuation(T2m[0], 2)) < 0:
            raise ValueError("T2m not 2-integral")
        w1 = w_table_minimal(pari, E1m, 2) | {Fraction(0)}
        w2 = w_table_minimal(pari, E2m, 2) | {Fraction(0)}
        out = {a - b for a in w1 for b in w2} | {Fraction(A2 - A1)}
        if A1 < A2:
            for j in range(1, A2 - A1 + 1):
                for b in w2:
                    out.add(Fraction(j) - b)
        elif A2 < A1:
            for j in range(1, A1 - A2 + 1):
                for a in w1:
                    out.add(a - Fraction(j))
        return sorted(out)

    lr1 = pari.elllocalred(E1m, q)
    lr2 = pari.elllocalred(E2m, q)
    kod1, kod2 = int(lr1[1]), int(lr2[1])
    if kod1 == 1 and kod2 == 1:
        if not (pole_diff == 0 and A1 == 0 and A2 == 0):
            raise ValueError(f"good odd prime q={q} unexpected pole_diff={pole_diff}, A=({A1},{A2})")
        return [Fraction(0)]
    if kod1 > 1 and kod2 > 1:
        if not (vu1 == 0 and vu2 == 0 and vrk == 0 and pole_diff == 0):
            raise ValueError(f"shared bad prime q={q} unexpected vu=({vu1},{vu2}), vrk={vrk}")
        return [Fraction(0)]
    if kod1 == 1 and kod2 > 1:
        w2 = w_table_minimal(pari, E2m, q) | {Fraction(0)}
        if pole_diff == 0:
            if not (vu1 == 0 and vu2 == 0 and vrk == 0 and A1 == 0 and A2 == 0):
                raise ValueError(f"Case C1(good,bad) q={q} out of scope")
            return sorted({-b for b in w2})
        if not (pole_diff > 0 and pole_diff % 2 == 0 and vu1 == 0 and vu2 == 0 and vrk == pole_diff):
            raise ValueError(f"Case C2(good,bad) q={q} out of scope: pole_diff={pole_diff}")
        e = pole_diff // 2
        out = {Fraction(2 * e)}
        for s in range(0, 2 * e + 1, 2):
            for b in w2:
                out.add(Fraction(s) - b)
        return sorted(out)
    if kod1 > 1 and kod2 == 1:
        w1 = w_table_minimal(pari, E1m, q) | {Fraction(0)}
        if pole_diff == 0:
            if not (vu1 == 0 and vrk == 2 * vu2 and A1 == A2 and A1 == 2 * vu2):
                raise ValueError(f"Case C1(bad,good) q={q} out of scope")
            return sorted(w1)
        if not (pole_diff < 0 and pole_diff % 2 == 0 and vu1 == 0 and vrk == 0 and 2 * vu2 == -pole_diff):
            raise ValueError(f"Case C2(bad,good) q={q} out of scope: pole_diff={pole_diff}")
        e = -pole_diff // 2
        out = {Fraction(-2 * e)}
        for j in range(e + 1):
            for a in w1:
                out.add(a - Fraction(2 * j))
        return sorted(out)
    raise AssertionError(f"unreachable Kodaira codes ({kod1}, {kod2}) at q={q}")


def build_W_targets(pari, m: int, n: int, E1m, ch1, E2m, ch2, c: int, roots: tuple[int, int, int],
                    k_idx: int, p: int, prec: int):
    """Build exact p-adic target set W = {-sum_{q!=p} Delta_q}."""
    U, V, W = sides(m, n)
    Rp, Rm = U + V, U - V
    primes = [int(q) for q in pari.factor(abs(2 * U * V * W * Rp * Rm))[0] if int(q) != p]
    per_q = []
    for q in primes:
        wq = exact_local_W_q(pari, E1m, ch1, E2m, ch2, c, roots, k_idx, q)
        if wq != [Fraction(0)]:
            logq = plog(pari, q, p, prec + 4)
            per_q.append((q, wq, [pari(f"{v.numerator}/{v.denominator}") * logq for v in wq]))
    targets = [pari(0) + pari(f"O({p}^{prec + 4})")]
    for q, wq, vals in per_q:
        targets = [t - v for t in targets for v in vals]
    return targets, [(q, wq) for q, wq, _ in per_q]


def _crt_combine(a_pe: int, pe: int, kt_list: list[tuple[int, int]], ord_g: int, M: int):
    out = []
    g = math.gcd(pe, ord_g)
    inv = pow(pe // g, -1, ord_g // g) if ord_g > g else 0
    for k_o, ti in kt_list:
        if (a_pe - k_o) % g != 0:
            continue
        t = (((k_o - a_pe) // g) * inv) % (ord_g // g) if ord_g > g else 0
        out.append(((a_pe + pe * t) % M, ti))
    return out


def _max_prime_factor(pari, val: int) -> int:
    if val <= 1:
        return 1
    return max(int(q) for q in pari.factor(val)[0])


def choose_good_ordinary_primes(pari, m: int, n: int, E1m, E2m, limit: int = 200, count: int = 3):
    """Smallest good ordinary primes p == 3 (mod 8) not dividing 2UVW(U+V)(U-V)."""
    U, V, W = sides(m, n)
    bad = abs(2 * U * V * W * (U + V) * (U - V))
    out = []
    for p in range(3, limit, 8):
        if not pari.isprime(p) or bad % p == 0:
            continue
        if int(pari.ellap(E1m, p)) % p == 0 or int(pari.ellap(E2m, p)) % p == 0:
            continue
        out.append(p)
        if len(out) >= count:
            break
    return out


class CoveringQC:
    """2-torsion translated bielliptic quadratic Chabauty on X_pm, X_puv, or X_muv."""

    def __init__(self, pari, m: int, n: int, family: str, p: int, prec: int = 14, terms: int = 18,
                 sat_B: int = 500, gens=None):
        self.pari = pari
        self.m, self.n, self.family = m, n, family
        self.p, self.prec, self.terms, self.sat_B = p, prec, terms, sat_B
        if p % 8 != 3:
            raise ValueError(f"need p == 3 (mod 8), got {p}")
        self.c, self.roots, self.k_pair, self.w_xs = curve_spec(m, n, family)
        self.E1, self.E1m, self.ch1, self.E2, self.E2m, self.ch2 = build_quotients(pari, self.c, self.roots)
        self.Em = {1: self.E1m, 2: self.E2m}
        self.ch = {1: self.ch1, 2: self.ch2}
        U, V, W = sides(m, n)
        if abs(2 * U * V * W * (U + V) * (U - V)) % p == 0:
            raise ValueError(f"p={p} divides bad product")
        for i in (1, 2):
            if int(pari.ellap(self.Em[i], p)) % p == 0:
                raise ValueError(f"p={p} not ordinary for E_{i}")
            card_p = int(pari.ellcard(self.Em[i], p))
            if _max_prime_factor(pari, card_p) >= sat_B:
                raise ValueError(f"#E_{i}(F_{p})={card_p} has prime factor >= sat_B={sat_B}")
        if p >= sat_B:
            raise ValueError(f"p={p} >= sat_B={sat_B}")

        if gens is None:
            u1, G1, _ = find_saturated_generator(pari, self.E1m, max_effort=0, sat_B=sat_B)
            u2, G2, _ = find_saturated_generator(pari, self.E2m, max_effort=0, sat_B=sat_B)
            if u1 != 1 or u2 != 1 or G1 is None or G2 is None:
                raise ValueError(f"need rank 1 with generators: u=({u1},{u2})")
            self.G = {1: G1, 2: G2}
        else:
            self.G = {1: gens[1], 2: gens[2]}

        self.S = {i: sigma_series(pari, self.Em[i], p, prec, 4 * terms + 20) for i in (1, 2)}
        self.logG = {i: padic_log(pari, self.Em[i], p, prec + 4, self.G[i]) for i in (1, 2)}
        self.v_logG = {i: int(pari.valuation(self.logG[i], p)) for i in (1, 2)}
        self.hG = {i: padic_height(pari, self.Em[i], p, prec + 4, self.G[i]) for i in (1, 2)}
        self.c_ht = {i: self.hG[i] / (self.logG[i] ** 2) for i in (1, 2)}
        self.f = self.c * (pari("x^2") - self.roots[0]) * (pari("x^2") - self.roots[1]) * (pari("x^2") - self.roots[2])

        # Enumerate full rational torsion subgroup and negation index map on E1m, E2m
        self.tors = {}
        self.tors_neg = {}
        for i in (1, 2):
            tinfo = pari.elltors(self.Em[i])
            cycs = [int(x) for x in tinfo[1]]
            gens_t = list(tinfo[2])
            pts_t = [pari("[0]")]
            for cyc, gt in zip(cycs, gens_t):
                new_pts = []
                cur = pari("[0]")
                for _ in range(cyc):
                    for pt in pts_t:
                        new_pts.append(pari.elladd(self.Em[i], pt, cur))
                    cur = pari.elladd(self.Em[i], cur, gt)
                pts_t = new_pts
            self.tors[i] = pts_t
            idx_map = {str(pt): idx for idx, pt in enumerate(pts_t)}
            self.tors_neg[i] = [idx_map[str(pari.ellneg(self.Em[i], pt))] for pt in pts_t]

    def _slog(self, f):
        pari, p = self.pari, self.p
        is_ser = str(pari.type(f)) == "t_SER"
        c0 = f.polcoef(0) if is_ser else f
        v = int(pari.valuation(c0, p))
        out = pari.log(c0 / pari(p) ** v + pari(f"O({p}^{self.prec + 4})"))
        return out + pari.log(f / c0) if is_ser else out

    def _lam_log_min(self, i: int, Pm, m_use: int | None = None):
        pari, Em = self.pari, self.Em[i]
        m = m_use if m_use is not None else int(pari.ellcard(Em, self.p))
        R = pari.ellmul(Em, Pm, m) if m > 1 else Pm
        L, G = self.S[i]
        z = pari.subst(pari.truncate(L), "t", -R[0] / R[1])
        ps = (2 * Pm[1] + Em[0] * Pm[0] + Em[2]) if m == 2 else psi(pari, Em, m, Pm)
        if str(pari.type(z)) == "t_SER" and int(pari.valuation(z, "T")) > 0:
            a, b = int(pari.valuation(z, "T")), int(pari.valuation(ps, "T"))
            if a != b:
                raise ValueError(f"singular orders differ: z={a}, psi={b}")
            Ta = pari("T") ** a
            lam_r = -2 * (self._slog(z / Ta) - pari.subst(pari.truncate(G), "z", z))
            return (lam_r + 2 * self._slog(ps / Ta)) / (m * m), z / m
        lam_r = -2 * (self._slog(z) - pari.subst(pari.truncate(G), "z", z))
        return (lam_r + 2 * self._slog(ps)) / (m * m), z / m

    def _T_pts(self, k_idx: int):
        c, roots = self.c, self.roots
        rk = roots[k_idx]
        ri, rj = [roots[i] for i in range(3) if i != k_idx]
        return (
            self.pari.ellchangepoint([c * rk, 0], self.ch1),
            self.pari.ellchangepoint([-c * ri * rj, 0], self.ch2),
        )

    def eval_rho_and_logs(self, X, Y, k_idx: int, is_weierstrass: bool = False):
        pari, c, roots = self.pari, self.c, self.roots
        r1, r2, r3 = roots
        P1m = pari.ellchangepoint([c * X**2, c * Y], self.ch1)
        P2m = pari.ellchangepoint([-c * r1 * r2 * r3 / X**2, c * r1 * r2 * r3 * Y / X**3], self.ch2)
        T1m, T2m = self._T_pts(k_idx)
        Q1m = pari.elladd(self.E1m, P1m, T1m)
        Q2m = pari.elladd(self.E2m, P2m, T2m)
        m_use = 2 if is_weierstrass else None
        l1, L1 = self._lam_log_min(1, Q1m, m_use=m_use)
        l2, L2 = self._lam_log_min(2, Q2m, m_use=m_use)
        rho = (l1 - self.c_ht[1] * L1**2) - (l2 - self.c_ht[2] * L2**2)
        return rho, L1, L2

    def roots_of_series(self, series, target):
        pari, p = self.pari, self.p
        g = pari.truncate(series - target)
        coeffs = [g.polcoef(k) for k in range(self.terms)]
        vals = [int(pari.valuation(c, p)) if c != 0 else 10**6 for c in coeffs]
        vmin = min(vals)
        bound = max(k for k, v in enumerate(vals) if v == vmin)
        if vals[-1] <= vmin + 1 or any(v <= vmin for v in vals[-3:]):
            raise ValueError("series too short to bound roots; raise terms")
        if bound == 0:
            return 0, [], self.prec
        r_prec = self.prec - vmin - 2
        if r_prec < 3:
            raise ValueError(f"insufficient p-adic root precision {r_prec}; raise prec")
        poly = g / pari(p) ** vmin
        rts = [r for r in pari.polrootspadic(poly, p, r_prec) if int(pari.valuation(r, p)) >= 0]
        return bound, rts, r_prec

    def run_qc(self, use_symmetry: bool = True):
        """Compute all non-Weierstrass p-adic roots on X(Q_p) and return (M1, M2, surv, meta)."""
        pari, p = self.pari, self.p
        kA, kB = self.k_pair
        targets_A, _ = build_W_targets(pari, self.m, self.n, self.E1m, self.ch1, self.E2m, self.ch2,
                                       self.c, self.roots, kA, p, self.prec)
        targets_B, _ = build_W_targets(pari, self.m, self.n, self.E1m, self.ch1, self.E2m, self.ch2,
                                       self.c, self.roots, kB, p, self.prec)

        Ep = {i: pari.ellinit(self.Em[i], p) for i in (1, 2)}

        def red_pt(i, P):
            if list(P) == [0]:
                return pari("[0]")
            if (P[0] != 0 and int(pari.valuation(P[0], p)) < 0) or (P[1] != 0 and int(pari.valuation(P[1], p)) < 0):
                return pari("[0]")
            return [
                pari(f"Mod({int(pari.lift(P[0] + pari(f'O({p})'))) % p},{p})"),
                pari(f"Mod({int(pari.lift(P[1] + pari(f'O({p})'))) % p},{p})"),
            ]

        Gp = {i: red_pt(i, self.G[i]) for i in (1, 2)}
        ord_Gp = {i: int(pari.ellorder(Ep[i], Gp[i])) for i in (1, 2)}
        tors_p = {i: [red_pt(i, T) for T in self.tors[i]] for i in (1, 2)}

        pt_to_kt = {1: {}, 2: {}}
        for i in (1, 2):
            cur = pari("[0]")
            for k in range(ord_Gp[i]):
                for ti, tp in enumerate(tors_p[i]):
                    Q = pari.elladd(Ep[i], cur, tp)
                    pt_to_kt[i].setdefault(str(Q), []).append((k, ti))
                cur = pari.elladd(Ep[i], cur, Gp[i])

        # Verify x = 0 and x = inf have NO Q_p points (guaranteed for p == 3 mod 8)
        f0 = int(pari.subst(self.f, "x", 0)) % p
        if f0 == 0 or pari.kronecker(f0, p) != -1:
            raise ValueError("x=0 has Q_p points")
        if pari.kronecker(self.c % p, p) != -1:
            raise ValueError("x=inf has Q_p points")

        pe = p * p
        M1 = math.lcm(pe, ord_Gp[1])
        M2 = math.lcm(pe, ord_Gp[2])

        T_var = pari("T") + pari(f"O(T^{self.terms})")
        pp = pari(p) + pari(f"O({p}^{self.prec + 5})")
        candidates: set[tuple[int, int, int, int]] = set()
        raw_roots_count = 0

        w_a, w_b = self.w_xs
        w_map = {}
        for xw, k_use in ((w_a, kB), (-w_a, kB), (w_b, kA), (-w_b, kA)):
            w_map[xw % p] = (xw, k_use)

        def add_candidate(a1, t1, a2, t2, sym_x=False, sym_y=False):
            candidates.add((a1 % M1, t1, a2 % M2, t2))
            if sym_y:
                # (x, -Y): P1 -> -P1, P2 -> -P2
                candidates.add(((-a1) % M1, self.tors_neg[1][t1], (-a2) % M2, self.tors_neg[2][t2]))
            if sym_x:
                # (-x, Y): P1 -> P1, P2 -> -P2
                candidates.add((a1 % M1, t1, (-a2) % M2, self.tors_neg[2][t2]))
                if sym_y:
                    # (-x, -Y): P1 -> -P1, P2 -> P2
                    candidates.add(((-a1) % M1, self.tors_neg[1][t1], a2 % M2, t2))

        def extract_k_mod_pe(L_ser, rt, i, r_prec):
            val = pari.subst(pari.truncate(L_ser), "T", rt)
            k_pad = val / self.logG[i]
            if k_pad == 0:
                if r_prec - self.v_logG[i] < 2:
                    raise ValueError(f"insufficient precision for k_{i} mod p^2")
                return 0
            if int(pari.valuation(k_pad, p)) < 0:
                return None
            # Check actual p-adic precision of k_pad >= 2
            eff_prec = int(pari.padicprec(k_pad, p))
            if eff_prec < 2:
                raise ValueError(f"k_{i} p-adic precision {eff_prec} < 2; raise prec")
            return int(pari.lift(k_pad + pari(f"O({p}^2)"))) % pe

        x_end = (p - 1) // 2 + 1 if use_symmetry else p
        for x0 in range(1, x_end):
            fx = int(pari.subst(self.f, "x", x0)) % p
            if fx == 0:
                if x0 not in w_map:
                    raise ValueError(f"unexpected Weierstrass disk at x0={x0} mod {p}")
                x_exact, k_use = w_map[x0]
                targets = targets_A if k_use == kA else targets_B
                Y = pp * T_var
                X = pari(x_exact) + 0 * T_var
                fprime = pari.deriv(self.f, "x")
                for _ in range(6):
                    X = X - (pari.subst(self.f, "x", X) - Y**2) / pari.subst(fprime, "x", X)
                X = pari(x_exact) + (X - X.polcoef(0))
                rho, L1, L2 = self.eval_rho_and_logs(X, Y, k_use, is_weierstrass=True)
                P1_0 = red_pt(1, pari.ellchangepoint([self.c * x_exact**2, 0], self.ch1))
                P2_0 = red_pt(2, pari.ellchangepoint([
                    -self.c * (self.roots[0] * self.roots[1] * self.roots[2] // (x_exact**2)), 0
                ], self.ch2))
                kt1_list = pt_to_kt[1].get(str(P1_0), [])
                kt2_list = pt_to_kt[2].get(str(P2_0), [])
                if not kt1_list or not kt2_list:
                    continue
                for targ in targets:
                    _, rts, r_prec = self.roots_of_series(rho, targ)
                    for rt in rts:
                        # Exclude only the trivial Weierstrass point T = 0 (Y = 0)
                        if rt == 0 or int(pari.valuation(rt, p)) >= r_prec - 1:
                            continue
                        raw_roots_count += 1
                        k1_pe = extract_k_mod_pe(L1, rt, 1, r_prec)
                        k2_pe = extract_k_mod_pe(L2, rt, 2, r_prec)
                        if k1_pe is None or k2_pe is None:
                            continue
                        c1s = _crt_combine(k1_pe, pe, kt1_list, ord_Gp[1], M1)
                        c2s = _crt_combine(k2_pe, pe, kt2_list, ord_Gp[2], M2)
                        for a1, t1 in c1s:
                            for a2, t2 in c2s:
                                # On Weierstrass disk, T and -T are both included in rts,
                                # so only mirror x -> -x when use_symmetry=True.
                                add_candidate(a1, t1, a2, t2, sym_x=use_symmetry, sym_y=False)
            else:
                if pari.kronecker(fx, p) != 1:
                    continue
                y0 = int(pari.sqrt(pari(f"Mod({fx},{p})")).lift())
                sgns = (1,) if use_symmetry else (1, -1)
                for sgn in sgns:
                    ys = (sgn * y0) % p
                    X = pari(x0) + pari(f"O({p}^{self.prec + 4})") + pp * T_var
                    Y = pari.sqrt(pari.subst(self.f, "x", X))
                    if int(pari.valuation(Y.polcoef(0) - ys, p)) < 1:
                        Y = -Y
                    rho, L1, L2 = self.eval_rho_and_logs(X, Y, kA, is_weierstrass=False)
                    P1_0 = red_pt(1, pari.ellchangepoint([self.c * x0**2, self.c * ys], self.ch1))
                    prod_r = self.roots[0] * self.roots[1] * self.roots[2]
                    P2_0 = red_pt(2, pari.ellchangepoint([
                        -self.c * prod_r * pow(x0, -2, p),
                        self.c * prod_r * ys * pow(x0, -3, p),
                    ], self.ch2))
                    kt1_list = pt_to_kt[1].get(str(P1_0), [])
                    kt2_list = pt_to_kt[2].get(str(P2_0), [])
                    if not kt1_list or not kt2_list:
                        continue
                    for targ in targets_A:
                        _, rts, r_prec = self.roots_of_series(rho, targ)
                        for rt in rts:
                            raw_roots_count += 1
                            k1_pe = extract_k_mod_pe(L1, rt, 1, r_prec)
                            k2_pe = extract_k_mod_pe(L2, rt, 2, r_prec)
                            if k1_pe is None or k2_pe is None:
                                continue
                            c1s = _crt_combine(k1_pe, pe, kt1_list, ord_Gp[1], M1)
                            c2s = _crt_combine(k2_pe, pe, kt2_list, ord_Gp[2], M2)
                            for a1, t1 in c1s:
                                for a2, t2 in c2s:
                                    add_candidate(a1, t1, a2, t2, sym_x=use_symmetry, sym_y=use_symmetry)

        meta = {
            "targets_A": len(targets_A),
            "targets_B": len(targets_B),
            "raw_roots": raw_roots_count,
            "ord_Gp": ord_Gp,
        }
        return M1, M2, candidates, meta


def mw_sieve(qc: CoveringQC, M1: int, M2: int, surv: set[tuple[int, int, int, int]],
             ell_max: int = 5000, max_surv_lift: int = 40000):
    """Rigorous Bruin-Stoll Mordell-Weil sieve on E1m(Q) x E2m(Q) via E_im(F_ell)/M_i."""
    pari = qc.pari
    c, roots = qc.c, qc.roots
    r1, r2, r3 = roots
    U, V, W = sides(qc.m, qc.n)
    bad = abs(2 * U * V * W * (U + V) * (U - V))
    u1, r_ch1, s_ch1, t_ch1 = [qc.ch1[j] for j in range(4)]
    u2, r_ch2, s_ch2, t_ch2 = [qc.ch2[j] for j in range(4)]

    # Precompute E1m, E2m cardinalities at all good primes <= ell_max once
    primes_ell = [int(q) for q in pari.primes([3, ell_max]) if bad % int(q) != 0 and int(q) != qc.p]
    cards = {ell: (int(pari.ellcard(qc.E1m, ell)), int(pari.ellcard(qc.E2m, ell))) for ell in primes_ell}

    def sieve_at_ell(ell: int, M1_cur: int, M2_cur: int, surv_cur: set):
        E1l = pari.ellinit(qc.E1m, ell)
        E2l = pari.ellinit(qc.E2m, ell)
        d1 = int(pari.ellgroup(E1l)[0])
        d2 = int(pari.ellgroup(E2l)[0])
        g1, g2 = math.gcd(M1_cur, d1), math.gcd(M2_cur, d2)
        if g1 * g2 <= 4:
            return surv_cur, False
        s1, s2 = d1 // g1, d2 // g2

        def red_l(P):
            if list(P) == [0]:
                return pari("[0]")
            if (P[0] != 0 and int(pari.valuation(P[0], ell)) < 0) or (P[1] != 0 and int(pari.valuation(P[1], ell)) < 0):
                return pari("[0]")
            return [
                pari(f"Mod({int(pari.lift(P[0] + pari(f'O({ell})'))) % ell},{ell})"),
                pari(f"Mod({int(pari.lift(P[1] + pari(f'O({ell})'))) % ell},{ell})"),
            ]

        G1p = pari.ellmul(E1l, red_l(qc.G[1]), s1)
        G2p = pari.ellmul(E2l, red_l(qc.G[2]), s2)
        T1p = [pari.ellmul(E1l, red_l(T), s1) for T in qc.tors[1]]
        T2p = [pari.ellmul(E2l, red_l(T), s2) for T in qc.tors[2]]

        c_l = c % ell
        r1_l, r2_l, r3_l = r1 % ell, r2 % ell, r3 % ell
        prod_r_l = (r1_l * r2_l * r3_l) % ell

        def mod_frac(v):
            return (int(pari.numerator(v)) % ell) * pow(int(pari.denominator(v)) % ell, -1, ell) % ell

        u1m, r1m, s1m, t1m = mod_frac(u1), mod_frac(r_ch1), mod_frac(s_ch1), mod_frac(t_ch1)
        u2m, r2m, s2m, t2m = mod_frac(u2), mod_frac(r_ch2), mod_frac(s_ch2), mod_frac(t_ch2)
        iu1_2, iu1_3 = pow(u1m, -2, ell), pow(u1m, -3, ell)
        iu2_2, iu2_3 = pow(u2m, -2, ell), pow(u2m, -3, ell)
        su1_2 = (s1m * u1m * u1m) % ell
        su2_2 = (s2m * u2m * u2m) % ell

        def to_m1(X, Y):
            Xm = ((X - r1m) * iu1_2) % ell
            Ym = ((Y - su1_2 * Xm - t1m) * iu1_3) % ell
            return [pari(f"Mod({Xm},{ell})"), pari(f"Mod({Ym},{ell})")]

        def to_m2(X, Y):
            Xm = ((X - r2m) * iu2_2) % ell
            Ym = ((Y - su2_2 * Xm - t2m) * iu2_3) % ell
            return [pari(f"Mod({Xm},{ell})"), pari(f"Mod({Ym},{ell})")]

        def pt_key(Q):
            if list(Q) == [0]:
                return None
            return (int(Q[0].lift()), int(Q[1].lift()))

        img = set()
        if pari.kronecker(c_l, ell) == 1:
            rc = int(pari.sqrt(pari(f"Mod({c_l},{ell})")).lift())
            P2 = to_m2(0, (c_l * prod_r_l * rc) % ell)
            Q2 = pari.ellmul(E2l, P2, s2)
            img.add((None, pt_key(Q2)))
            img.add((None, pt_key(pari.ellneg(E2l, Q2))))
        f0 = (-c_l * prod_r_l) % ell
        if pari.kronecker(f0, ell) == 1:
            r0 = int(pari.sqrt(pari(f"Mod({f0},{ell})")).lift())
            P1 = to_m1(0, (c_l * r0) % ell)
            Q1 = pari.ellmul(E1l, P1, s1)
            img.add((pt_key(Q1), None))
            img.add((pt_key(pari.ellneg(E1l, Q1)), None))

        for x in range(1, (ell + 1) // 2):
            x2 = (x * x) % ell
            rhs = (c_l * (x2 - r1_l) * (x2 - r2_l) * (x2 - r3_l)) % ell
            if rhs == 0:
                P1 = to_m1((c_l * x2) % ell, 0)
                ix2 = pow(x2, -1, ell)
                P2 = to_m2((-c_l * prod_r_l * ix2) % ell, 0)
                img.add((pt_key(pari.ellmul(E1l, P1, s1)), pt_key(pari.ellmul(E2l, P2, s2))))
                continue
            if pari.kronecker(rhs, ell) != 1:
                continue
            y = int(pari.sqrt(pari(f"Mod({rhs},{ell})")).lift())
            P1 = to_m1((c_l * x2) % ell, (c_l * y) % ell)
            ix = pow(x, -1, ell)
            ix2 = (ix * ix) % ell
            ix3 = (ix2 * ix) % ell
            P2 = to_m2((-c_l * prod_r_l * ix2) % ell, (c_l * prod_r_l * y * ix3) % ell)
            Q1 = pari.ellmul(E1l, P1, s1)
            Q2 = pari.ellmul(E2l, P2, s2)
            k1, k1n = pt_key(Q1), pt_key(pari.ellneg(E1l, Q1))
            k2, k2n = pt_key(Q2), pt_key(pari.ellneg(E2l, Q2))
            img.add((k1, k2))
            img.add((k1, k2n))
            img.add((k1n, k2))
            img.add((k1n, k2n))

        cache1 = {}
        for a1, t1, _, _ in surv_cur:
            key = (a1 % g1, t1)
            if key not in cache1:
                cache1[key] = pt_key(pari.elladd(E1l, pari.ellmul(E1l, G1p, key[0]), T1p[t1]))
        cache2 = {}
        for _, _, a2, t2 in surv_cur:
            key = (a2 % g2, t2)
            if key not in cache2:
                cache2[key] = pt_key(pari.elladd(E2l, pari.ellmul(E2l, G2p, key[0]), T2p[t2]))

        new_surv = {tup for tup in surv_cur if (cache1[(tup[0] % g1, tup[1])], cache2[(tup[2] % g2, tup[3])]) in img}
        return new_surv, (len(new_surv) < len(surv_cur))

    def run_pass(M1_c, M2_c, surv_c, min_ratio=0.15, max_primes=40):
        scored = []
        for ell, (c1, c2) in cards.items():
            score = math.gcd(M1_c, c1) * math.gcd(M2_c, c2) / ell
            if score >= min_ratio:
                scored.append((score, ell))
        scored.sort(reverse=True)
        used = []
        for _, ell in scored[:max_primes]:
            before = len(surv_c)
            surv_c, changed = sieve_at_ell(ell, M1_c, M2_c, surv_c)
            if changed:
                used.append((ell, before, len(surv_c)))
            if not surv_c:
                return surv_c, used
        return surv_c, used

    all_used = []
    surv, used = run_pass(M1, M2, surv, min_ratio=0.15, max_primes=50)
    all_used.extend(used)
    if not surv:
        return M1, M2, surv, all_used

    # Lift M1, M2 by small prime factors (< sat_B) to unlock denser sieve primes
    for q1, q2 in ((2, 2), (3, 3), (2, 2), (5, 5), (2, 1), (1, 2), (7, 7), (3, 3), (11, 11)):
        if not surv:
            break
        if q1 >= qc.sat_B or q2 >= qc.sat_B:
            continue
        if len(surv) * q1 * q2 > max_surv_lift:
            continue
        M1_new, M2_new = M1 * q1, M2 * q2
        lifted = {
            (a1 + j1 * M1, t1, a2 + j2 * M2, t2)
            for (a1, t1, a2, t2) in surv
            for j1 in range(q1)
            for j2 in range(q2)
        }
        lifted, used = run_pass(M1_new, M2_new, lifted, min_ratio=0.35, max_primes=45)
        if not lifted or len(lifted) < len(surv):
            M1, M2, surv = M1_new, M2_new, lifted
            all_used.extend(used)
    return M1, M2, surv, all_used


def prove_fiber(pari, m: int, n: int, families=FAMILIES, max_effort: int = 0, sat_B: int = 500,
                prec: int = 14, terms: int = 18, ell_max: int = 5000, max_primes_try: int = 2):
    """Attempt to exclude fiber (m, n) via covering bielliptic QC + MW sieve across families."""
    t0 = time.time()
    best_row = None
    for fam in families:
        c, roots, _, _ = curve_spec(m, n, fam)
        _, E1m, _, _, E2m, _ = build_quotients(pari, c, roots)
        u1, G1, e1 = find_saturated_generator(pari, E1m, max_effort=max_effort, sat_B=sat_B)
        if u1 != 1 or G1 is None:
            continue
        u2, G2, e2 = find_saturated_generator(pari, E2m, max_effort=max_effort, sat_B=sat_B)
        if u2 != 1 or G2 is None:
            continue
        effort_used = max(e1, e2)
        p_cands = choose_good_ordinary_primes(pari, m, n, E1m, E2m, limit=250, count=max_primes_try)
        for p in p_cands:
            for cur_prec, cur_terms in ((prec, terms), (prec + 4, terms + 4)):
                try:
                    qc = CoveringQC(pari, m, n, fam, p=p, prec=cur_prec, terms=cur_terms,
                                    sat_B=sat_B, gens={1: G1, 2: G2})
                    M1, M2, surv, meta = qc.run_qc(use_symmetry=True)
                    M1f, M2f, surv_f, used = mw_sieve(qc, M1, M2, surv, ell_max=ell_max)
                    row = {
                        "m": m,
                        "n": n,
                        "family": fam,
                        "p": p,
                        "prec": cur_prec,
                        "terms": cur_terms,
                        "sat_B": sat_B,
                        "effort": effort_used,
                        "targets_A": meta["targets_A"],
                        "targets_B": meta["targets_B"],
                        "raw_roots": meta["raw_roots"],
                        "init_surv": len(surv),
                        "final_M1": M1f,
                        "final_M2": M2f,
                        "final_surv": len(surv_f),
                        "sieve_primes": " ".join(str(x[0]) for x in used),
                        "seconds": round(time.time() - t0, 2),
                        "excluded": len(surv_f) == 0,
                        "note": "" if len(surv_f) == 0 else f"surv={len(surv_f)}",
                    }
                    if len(surv_f) == 0:
                        return row
                    best_row = row
                    break
                except ValueError as exc:
                    best_row = {
                        "m": m, "n": n, "family": fam, "p": p, "prec": cur_prec, "terms": cur_terms,
                        "sat_B": sat_B, "effort": effort_used, "targets_A": "", "targets_B": "",
                        "raw_roots": "", "init_surv": "", "final_M1": "", "final_M2": "",
                        "final_surv": "", "sieve_primes": "", "seconds": round(time.time() - t0, 2),
                        "excluded": False, "note": str(exc)[:180],
                    }
                    if "precision" in str(exc) or "short" in str(exc):
                        continue
                    break
    if best_row is not None:
        return best_row
    return {
        "m": m, "n": n, "family": "", "p": "", "prec": prec, "terms": terms, "sat_B": sat_B,
        "effort": max_effort, "targets_A": "", "targets_B": "", "raw_roots": "", "init_surv": "",
        "final_M1": "", "final_M2": "", "final_surv": "", "sieve_primes": "",
        "seconds": round(time.time() - t0, 2), "excluded": False, "note": "no_rank1_pair",
    }


def _work(job, max_effort=0, sat_B=500, ell_max=5000):
    m, n = job
    pari = new_pari()
    return prove_fiber(pari, m, n, max_effort=max_effort, sat_B=sat_B, ell_max=ell_max)


def _on_timeout(job, kind):
    m, n = job
    return {
        "m": m, "n": n, "family": "", "p": "", "prec": "", "terms": "", "sat_B": "",
        "effort": "", "targets_A": "", "targets_B": "", "raw_roots": "", "init_surv": "",
        "final_M1": "", "final_M2": "", "final_surv": "", "sieve_primes": "",
        "seconds": "", "excluded": False, "note": kind,
    }


def main():
    a = argparse.ArgumentParser(description="Covering bielliptic QC + MW sieve census.")
    a.add_argument("fibers_csv", help="CSV with columns m,n (must already have other_classes == 0)")
    a.add_argument("out_csv", help="Output CSV (resumable)")
    a.add_argument("--covering", required=True, help="Covering census CSV to verify other_classes == 0")
    a.add_argument("--processes", type=int, default=4)
    a.add_argument("--effort", type=int, default=0)
    a.add_argument("--sat-B", type=int, default=500)
    a.add_argument("--ell-max", type=int, default=5000)
    a.add_argument("--deadline", type=int, default=300)
    x = a.parse_args()

    cov_ok = set()
    with open(x.covering, newline="") as f:
        for r in csv.DictReader(f):
            if r.get("other_classes") == "0":
                cov_ok.add((int(r["m"]), int(r["n"])))

    jobs = read_fibers(x.fibers_csv)
    bad_jobs = [mn for mn in jobs if mn not in cov_ok]
    if bad_jobs:
        raise SystemExit(f"Fibers missing other_classes == 0 proof in {x.covering}: {bad_jobs[:5]}")

    from functools import partial
    run_resumable(
        jobs,
        ("m", "n"),
        partial(_work, max_effort=x.effort, sat_B=x.sat_B, ell_max=x.ell_max),
        x.out_csv,
        FIELDS,
        processes=x.processes,
        progress=10,
        deadline=x.deadline,
        on_timeout=_on_timeout,
    )


if __name__ == "__main__":
    main()
