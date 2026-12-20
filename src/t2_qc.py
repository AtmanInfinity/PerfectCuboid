"""Unified X = T^2 Quadratic Chabauty + C_{U,V,W}(F_ell) Mordell-Weil sieve on Pythagorean fibers.

On any primitive Pythagorean fiber (m, n) with U = m^2 - n^2, V = 2mn, W = m^2 + n^2
(U^2 + V^2 = W^2, U, W odd, V even), every positive perfect cuboid produces a finite nonzero
rational point P = (T, y_U, y_V, y_W) on the genus-5 curve

    C_{U,V,W}:  y_U^2 = T^2 + U^2,   y_V^2 = T^2 + V^2,   y_W^2 = T^2 + W^2.

P maps to four split elliptic quotients with the EXACT SAME X-coordinate X = T^2:
  - uv  : E_UV : Y^2 = X(X + U^2)(X + V^2),           R_UV  = (T^2, T y_U y_V) = 2 Q_UV + (0, 0)
  - uw  : E_UW : Y^2 = X(X + U^2)(X + W^2),           R_UW  = (T^2, T y_U y_W) = 2 Q_UW + (0, 0)
  - vw  : E_VW : Y^2 = X(X + V^2)(X + W^2),           R_VW  = (T^2, T y_V y_W) = 2 Q_VW + (0, 0)
  - e2a : E_2a : Y^2 = (X + U^2)(X + V^2)(X + W^2),   R_2a  = (T^2, y_U y_V y_W) = 2 Q_A.

For ANY pair (A, B) of distinct curves in {uv, uw, vw, e2a} with rk E_A(Q) = rk E_B(Q) = 1 and
B-saturated generators G_A, G_B on minimal models E_Am, E_Bm:
  1. At every good prime q != p (with v_q(u_A) = v_q(u_B) = 0), the common X-coordinate T^2 makes
     lam_q(R_Am) - lam_q(R_Bm) == 0 identically on C_{U,V,W}(Q_q).
  2. At every odd prime q | (U^2 - V^2), both R_Am and R_Bm lie on the identity component (uw, vw
     are good; uv, e2a have I_{2e} and R = 2 Q + T_0 with T_0 on E^0), so Delta_q == 0 identically.
  3. At every odd prime q | U V W (with v_q(u_A) = v_q(u_B) = 0), shared colliding-root pairs
     cancel identically, and non-shared pairs have exact even-index I_{4e} local height sets
     (and q == 3 mod 4 rules out y_U = 0 or y_V = 0 mod q).
  4. At q = 2, Delta_2 lies in a small explicit provable finite set from minimal-model tables.
  5. At any good ordinary prime p == 3 (mod 4), -U^2, -V^2, -W^2 are non-squares mod p, so
     C_{U,V,W}(Q_p) has NO branch disks (only affine T_0, T = 0, and T = inf).
     Combining the p-adic Coleman roots (mod p^2) + reduction mod p in E_Am(F_p) x E_Bm(F_p)
     with a Bruin-Stoll Mordell-Weil sieve on C_{U,V,W}(F_ell) -> E_Am(F_ell) x E_Bm(F_ell)
     (using the full Mordell-Weil group E_im(Q) = Z G_i + E_im(Q)_tors and projections factoring
     through E_im(F_ell)/M_i) rigorously excludes the fiber with ZERO covering-class assumptions.

Dependency: PARI/GP through cypari2.
"""
from __future__ import annotations

import argparse
import math
import time
from fractions import Fraction
from functools import partial

from covering_qc import _crt_combine, _max_prime_factor, find_saturated_generator
from fiber_curves import (
    new_pari,
    padic_height,
    padic_log,
    read_fibers,
    run_resumable,
    sides,
)
from local_heights import plog, psi, sigma_series, w_table_minimal

T2_PAIRS = (
    ("uv", "uw"),
    ("uv", "vw"),
    ("uw", "e2a"),
    ("vw", "e2a"),
    ("uv", "e2a"),
    ("uw", "vw"),
)

FIELDS = [
    "m",
    "n",
    "pair",
    "p",
    "prec",
    "terms",
    "sat_B",
    "effort",
    "targets",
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


def t2_curve(pari, U: int, V: int, W: int, name: str):
    """Return (E_orig, E_min, ch) for name in {'uv', 'uw', 'vw', 'e2a'} in X = T^2 coordinates."""
    if name == "uv":
        a, b = U * U, V * V
        E = pari.ellinit([0, a + b, 0, a * b, 0])
    elif name == "uw":
        a, b = U * U, W * W
        E = pari.ellinit([0, a + b, 0, a * b, 0])
    elif name == "vw":
        a, b = V * V, W * W
        E = pari.ellinit([0, a + b, 0, a * b, 0])
    elif name == "e2a":
        a, b, c = U * U, V * V, W * W
        E = pari.ellinit([0, a + b + c, 0, a * b + a * c + b * c, a * b * c])
    else:
        raise ValueError(f"Unknown T^2 curve {name!r}")
    Em = pari.ellminimalmodel(E)
    ch = pari("(e)->my(v); ellminimalmodel(e,&v); v")(E)
    return E, Em, ch


def _node_condition(name: str, prime_tag: str) -> str:
    """For an odd prime dividing U, V, or W on a Pythagorean triple (U^2 + V^2 = W^2), return
    which coordinate must vanish mod q to hit the singular node of E_name: 'T', 'yU', 'yV', or 'good'."""
    table = {
        ("uv", "U"): "T",
        ("uv", "V"): "T",
        ("uv", "W"): "good",
        ("uw", "U"): "T",
        ("uw", "V"): "yU",
        ("uw", "W"): "T",
        ("vw", "U"): "yV",
        ("vw", "V"): "T",
        ("vw", "W"): "T",
        ("e2a", "U"): "yV",
        ("e2a", "V"): "yU",
        ("e2a", "W"): "good",
    }
    return table[(name, prime_tag)]


def _even_i4e_values(e: int) -> set[Fraction]:
    """Values of lambda_q / log q for even node index j in {0, 2, ..., 2e} on an I_{4e} fiber."""
    n = 4 * e
    return {Fraction(-j * (n - j), n) for j in range(0, 2 * e + 1, 2)}


def exact_t2_W_q(pari, U: int, V: int, W: int, nameA: str, EAm, chA, nameB: str, EBm, chB, q: int,
                 is_pythagorean: bool = True):
    """Provable finite superset of {lam_q(R_Am) - lam_q(R_Bm) : P in C_{U,V,W}(Q_q)} as multiples of log q."""
    vuA = int(pari.valuation(chA[0], q))
    vuB = int(pari.valuation(chB[0], q))
    rA, rB = chA[1], chB[1]

    if q == 2:
        if (rA != 0 and int(pari.valuation(rA, 2)) < 0) or (rB != 0 and int(pari.valuation(rB, 2)) < 0):
            raise ValueError("r_ch not 2-integral")
        if vuA < 0 or vuB < 0:
            raise ValueError(f"negative vu at q=2: ({vuA},{vuB})")
        wA = w_table_minimal(pari, EAm, 2) | {Fraction(0)} | {Fraction(2 * k) for k in range(1, vuA + 1)}
        wB = w_table_minimal(pari, EBm, 2) | {Fraction(0)} | {Fraction(2 * k) for k in range(1, vuB + 1)}
        out = {a - b for a in wA for b in wB} | {Fraction(2 * (vuA - vuB))}
        return sorted(out)

    # Odd prime q
    if vuA != 0 or vuB != 0:
        # Conservative fallback if q^3 | U, V, or W forces a non-trivial minimal scaling at odd q
        if (rA != 0 and int(pari.valuation(rA, q)) < 0) or (rB != 0 and int(pari.valuation(rB, q)) < 0):
            raise ValueError(f"r_ch not q-integral at odd q={q}")
        if vuA < 0 or vuB < 0:
            raise ValueError(f"negative vu at odd q={q}")
        wA = w_table_minimal(pari, EAm, q) | {Fraction(0)} | {Fraction(2 * k) for k in range(1, vuA + 1)}
        wB = w_table_minimal(pari, EBm, q) | {Fraction(0)} | {Fraction(2 * k) for k in range(1, vuB + 1)}
        return sorted({a - b for a in wA for b in wB} | {Fraction(2 * (vuA - vuB))})

    lrA, lrB = int(pari.elllocalred(EAm, q)[1]), int(pari.elllocalred(EBm, q)[1])
    if lrA == 1 and lrB == 1:
        return [Fraction(0)]

    if not is_pythagorean:
        wA = w_table_minimal(pari, EAm, q) | {Fraction(0)}
        wB = w_table_minimal(pari, EBm, q) | {Fraction(0)}
        return sorted({a - b for a in wA for b in wB})

    # Pythagorean triple (U^2 + V^2 = W^2, coprime): classify odd prime q
    if (U * U - V * V) % q == 0:
        # Both R_A and R_B are guaranteed on E^0(Q_q) (uw/vw good; uv/e2a have I_{2e} and R = 2Q + T_0 with T_0 in E^0)
        assert U % q != 0 and V % q != 0 and W % q != 0
        return [Fraction(0)]

    tag = None
    e = 0
    for t, val in (("U", U), ("V", V), ("W", W)):
        if val % q == 0:
            tag = t
            e = int(pari.valuation(val, q))
            break
    if tag is None:
        raise ValueError(f"unexpected bad odd prime q={q} not dividing UVW(U^2-V^2)")

    cA = _node_condition(nameA, tag)
    cB = _node_condition(nameB, tag)
    if cA == cB:
        # Identical colliding-root node condition (both 'T', both 'yU', both 'yV', or both 'good')
        return [Fraction(0)]

    # Distinct node conditions on a primitive triple are mutually exclusive (T=0 vs y_i=0 mod q)!
    # Moreover, y_U=0 (T^2 = -U^2) or y_V=0 (T^2 = -V^2) is impossible mod q when q == 3 (mod 4).
    def active_vals(cond: str) -> set[Fraction]:
        if cond == "good":
            return {Fraction(0)}
        if cond in ("yU", "yV") and q % 4 == 3:
            return {Fraction(0)}
        return _even_i4e_values(e)

    vA = active_vals(cA)
    vB = active_vals(cB)
    # Since cA != cB, at least one of (R_A, R_B) is on the identity component (val = 0)!
    out = {a for a in vA} | {-b for b in vB}
    return sorted(out)


def build_t2_targets(pari, U: int, V: int, W: int, nameA: str, EAm, chA, nameB: str, EBm, chB,
                     p: int, prec: int, is_pythagorean: bool = True):
    """Build exact p-adic target set W = {-sum_{q!=p} Delta_q} for X = T^2 QC."""
    prod = abs(2 * U * V * W * (U * U - V * V) * (W * W - U * U) * (W * W - V * V))
    primes = [int(q) for q in pari.factor(prod)[0] if int(q) != p]
    per_q = []
    for q in primes:
        wq = exact_t2_W_q(pari, U, V, W, nameA, EAm, chA, nameB, EBm, chB, q, is_pythagorean=is_pythagorean)
        if wq != [Fraction(0)]:
            logq = plog(pari, q, p, prec + 4)
            per_q.append((q, wq, [pari(f"{v.numerator}/{v.denominator}") * logq for v in wq]))
    targets = [pari(0) + pari(f"O({p}^{prec + 4})")]
    for q, wq, vals in per_q:
        targets = [t - v for t in targets for v in vals]
    return targets, [(q, wq) for q, wq, _ in per_q]


def choose_t2_primes(pari, U: int, V: int, W: int, EAm, EBm, limit: int = 200, count: int = 3):
    """Smallest good ordinary primes p == 3 (mod 4) not dividing bad discriminant factors."""
    bad = abs(2 * U * V * W * (U * U - V * V) * (W * W - U * U) * (W * W - V * V))
    out = []
    for p in range(3, limit, 4):
        if not pari.isprime(p) or bad % p == 0:
            continue
        if int(pari.ellap(EAm, p)) % p == 0 or int(pari.ellap(EBm, p)) % p == 0:
            continue
        out.append(p)
        if len(out) >= count:
            break
    return out


class T2QC:
    """Unified X = T^2 Quadratic Chabauty on C_{U,V,W} for a pair (nameA, nameB) in {uv, uw, vw, e2a}."""

    def __init__(self, pari, U: int, V: int, W: int, nameA: str, nameB: str, p: int,
                 prec: int = 14, terms: int = 18, sat_B: int = 500, gens=None,
                 is_pythagorean: bool = True):
        self.pari = pari
        self.U, self.V, self.W = U, V, W
        self.names = {1: nameA, 2: nameB}
        self.p, self.prec, self.terms, self.sat_B = p, prec, terms, sat_B
        self.is_pythagorean = is_pythagorean
        if p % 4 != 3:
            raise ValueError(f"need p == 3 (mod 4), got {p}")

        self.E_orig, self.Em, self.ch = {}, {}, {}
        for i, nm in self.names.items():
            Eo, Em, ch = t2_curve(pari, U, V, W, nm)
            self.E_orig[i], self.Em[i], self.ch[i] = Eo, Em, ch
            if int(pari.ellap(Em, p)) % p == 0:
                raise ValueError(f"p={p} not ordinary for {nm}")
            card_p = int(pari.ellcard(Em, p))
            if _max_prime_factor(pari, card_p) >= sat_B:
                raise ValueError(f"#E(F_{p})={card_p} has prime >= sat_B")
        if p >= sat_B:
            raise ValueError(f"p={p} >= sat_B={sat_B}")

        if gens is None:
            self.G = {}
            for i in (1, 2):
                u, G, _ = find_saturated_generator(pari, self.Em[i], max_effort=0, sat_B=sat_B)
                if u != 1 or G is None:
                    raise ValueError(f"need rank 1 with generator for {self.names[i]}")
                self.G[i] = G
        else:
            self.G = {1: gens[1], 2: gens[2]}

        self.S = {i: sigma_series(pari, self.Em[i], p, prec, 4 * terms + 20) for i in (1, 2)}
        self.logG = {i: padic_log(pari, self.Em[i], p, prec + 4, self.G[i]) for i in (1, 2)}
        self.v_logG = {i: int(pari.valuation(self.logG[i], p)) for i in (1, 2)}
        self.hG = {i: padic_height(pari, self.Em[i], p, prec + 4, self.G[i]) for i in (1, 2)}
        self.c_ht = {i: self.hG[i] / (self.logG[i] ** 2) for i in (1, 2)}

        self.tors, self.tors_neg = {}, {}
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

    def _y_coord(self, name: str, T_val, yU, yV, yW):
        if name == "uv":
            return T_val * yU * yV
        if name == "uw":
            return T_val * yU * yW
        if name == "vw":
            return T_val * yV * yW
        if name == "e2a":
            return yU * yV * yW
        raise ValueError(name)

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

    def run_qc(self):
        """Compute all non-trivial p-adic roots on C_{U,V,W}(Q_p) and return (M1, M2, surv, meta)."""
        pari, p = self.pari, self.p
        U, V, W = self.U, self.V, self.W
        targets, _ = build_t2_targets(
            pari, U, V, W, self.names[1], self.Em[1], self.ch[1],
            self.names[2], self.Em[2], self.ch[2], p, self.prec,
            is_pythagorean=self.is_pythagorean,
        )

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

        pe = p * p
        M1 = math.lcm(pe, ord_Gp[1])
        M2 = math.lcm(pe, ord_Gp[2])

        T_var = pari("T") + pari(f"O(T^{self.terms})")
        pp = pari(p) + pari(f"O({p}^{self.prec + 5})")
        candidates: set[tuple[int, int, int, int]] = set()
        raw_roots_count = 0

        def add_4signs(a1, t1, a2, t2):
            # All 4 sign flips (+-R1, +-R2) from (+-T, +-yU, +-yV, +-yW)
            na1, nt1 = (-a1) % M1, self.tors_neg[1][t1]
            na2, nt2 = (-a2) % M2, self.tors_neg[2][t2]
            candidates.add((a1 % M1, t1, a2 % M2, t2))
            candidates.add((a1 % M1, t1, na2, nt2))
            candidates.add((na1, nt1, a2 % M2, t2))
            candidates.add((na1, nt1, na2, nt2))

        def extract_k_mod_pe(L_ser, rt, i, r_prec):
            val = pari.subst(pari.truncate(L_ser), "T", rt)
            k_pad = val / self.logG[i]
            if k_pad == 0:
                if r_prec - self.v_logG[i] < 2:
                    raise ValueError(f"insufficient precision for k_{i} mod p^2")
                return 0
            if int(pari.valuation(k_pad, p)) < 0:
                return None
            if int(pari.padicprec(k_pad, p)) < 2:
                raise ValueError(f"k_{i} p-adic precision < 2; raise prec")
            return int(pari.lift(k_pad + pari(f"O({p}^2)"))) % pe

        def process_disk(rho, L1, L2, P1_0, P2_0, skip_zero=False):
            nonlocal raw_roots_count
            kt1_list = pt_to_kt[1].get(str(P1_0), [])
            kt2_list = pt_to_kt[2].get(str(P2_0), [])
            if not kt1_list or not kt2_list:
                return
            for targ in targets:
                _, rts, r_prec = self.roots_of_series(rho, targ)
                for rt in rts:
                    if skip_zero and (rt == 0 or int(pari.valuation(rt, p)) >= r_prec - 1):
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
                            add_4signs(a1, t1, a2, t2)

        # 1. Affine disks: T0 in 1..(p-1)//2 where T0^2 + U^2, T0^2 + V^2, T0^2 + W^2 are ALL squares mod p
        for T0 in range(1, (p - 1) // 2 + 1):
            t2 = (T0 * T0) % p
            sU, sV, sW = (t2 + U * U) % p, (t2 + V * V) % p, (t2 + W * W) % p
            if pari.kronecker(sU, p) != 1 or pari.kronecker(sV, p) != 1 or pari.kronecker(sW, p) != 1:
                continue
            Tv = pari(T0) + pari(f"O({p}^{self.prec + 4})") + pp * T_var
            yU = pari.sqrt(Tv**2 + U * U)
            yV = pari.sqrt(Tv**2 + V * V)
            yW = pari.sqrt(Tv**2 + W * W)
            R1m = pari.ellchangepoint([Tv**2, self._y_coord(self.names[1], Tv, yU, yV, yW)], self.ch[1])
            R2m = pari.ellchangepoint([Tv**2, self._y_coord(self.names[2], Tv, yU, yV, yW)], self.ch[2])
            l1, L1 = self._lam_log_min(1, R1m)
            l2, L2 = self._lam_log_min(2, R2m)
            rho = (l1 - self.c_ht[1] * L1**2) - (l2 - self.c_ht[2] * L2**2)
            P1_0 = red_pt(1, [R1m[0].polcoef(0), R1m[1].polcoef(0)])
            P2_0 = red_pt(2, [R2m[0].polcoef(0), R2m[1].polcoef(0)])
            process_disk(rho, L1, L2, P1_0, P2_0, skip_zero=False)

        # 2. Zero disk: T = p * tau (skip trivial root tau = 0)
        Tv = pp * T_var
        # Exact constant terms U, V, W keep T^0 exact so psi_2 cancellation works cleanly!
        yU = pari(U) * pari.sqrt(1 + (Tv / U) ** 2)
        yV = pari(V) * pari.sqrt(1 + (Tv / V) ** 2)
        yW = pari(W) * pari.sqrt(1 + (Tv / W) ** 2)
        X0 = Tv**2
        R1m = pari.ellchangepoint([X0, self._y_coord(self.names[1], Tv, yU, yV, yW)], self.ch[1])
        R2m = pari.ellchangepoint([X0, self._y_coord(self.names[2], Tv, yU, yV, yW)], self.ch[2])
        m1_zero = 2 if self.names[1] != "e2a" else None
        m2_zero = 2 if self.names[2] != "e2a" else None
        l1, L1 = self._lam_log_min(1, R1m, m_use=m1_zero)
        l2, L2 = self._lam_log_min(2, R2m, m_use=m2_zero)
        rho = (l1 - self.c_ht[1] * L1**2) - (l2 - self.c_ht[2] * L2**2)
        P1_0 = red_pt(1, pari.ellchangepoint([0, 0 if self.names[1] != "e2a" else U * V * W], self.ch[1]))
        P2_0 = red_pt(2, pari.ellchangepoint([0, 0 if self.names[2] != "e2a" else U * V * W], self.ch[2]))
        process_disk(rho, L1, L2, P1_0, P2_0, skip_zero=True)

        # 3. Infinity disk: u = 1/T = p * tau (both R1m, R2m in formal group; log(tau) cancels!)
        u = pp * T_var
        rU = pari.sqrt(1 + (U * u) ** 2)
        rV = pari.sqrt(1 + (V * u) ** 2)
        rW = pari.sqrt(1 + (W * u) ** 2)

        def formal_t_inf(i: int):
            nm = self.names[i]
            u_ch, r_ch, s_ch, t_ch = [self.ch[i][j] for j in range(4)]
            # X = 1/u^2, Y = prod_r / u^3
            prod_r = rU * rV if nm == "uv" else (rU * rW if nm == "uw" else (rV * rW if nm == "vw" else rU * rV * rW))
            # Xm = (1 - r_ch * u^2) / (u_ch^2 * u^2)
            # Ym = (prod_r - s_ch * u * (1 - r_ch * u^2) - t_ch * u^3) / (u_ch^3 * u^3)
            # t = -Xm / Ym = -u_ch * u * (1 - r_ch * u^2) / (prod_r - s_ch * u * (1 - r_ch * u^2) - t_ch * u^3)
            num = -u_ch * u * (1 - r_ch * u**2)
            den = prod_r - s_ch * u * (1 - r_ch * u**2) - t_ch * u**3
            return num / den

        t1_inf = formal_t_inf(1)
        t2_inf = formal_t_inf(2)
        L1_s, G1_s = self.S[1]
        L2_s, G2_s = self.S[2]
        z1 = pari.subst(pari.truncate(L1_s), "t", t1_inf)
        z2 = pari.subst(pari.truncate(L2_s), "t", t2_inf)
        # lam_p(R1) - lam_p(R2) = -2*(slog(z1/T) - G1(z1)) + 2*(slog(z2/T) - G2(z2))
        lam_diff = -2 * (self._slog(z1 / pari("T")) - pari.subst(pari.truncate(G1_s), "z", z1)) \
                   + 2 * (self._slog(z2 / pari("T")) - pari.subst(pari.truncate(G2_s), "z", z2))
        rho_inf = lam_diff - self.c_ht[1] * z1**2 + self.c_ht[2] * z2**2
        process_disk(rho_inf, z1, z2, pari("[0]"), pari("[0]"), skip_zero=True)

        meta = {
            "targets": len(targets),
            "raw_roots": raw_roots_count,
            "ord_Gp": ord_Gp,
        }
        return M1, M2, candidates, meta


def t2_mw_sieve(qc: T2QC, M1: int, M2: int, surv: set[tuple[int, int, int, int]],
                ell_max: int = 8000, max_surv_lift: int = 40000):
    """Rigorous Bruin-Stoll Mordell-Weil sieve using C_{U,V,W}(F_ell) -> E_1m(F_ell) x E_2m(F_ell)."""
    pari = qc.pari
    U, V, W = qc.U, qc.V, qc.W
    bad = abs(2 * U * V * W * (U * U - V * V) * (W * W - U * U) * (W * W - V * V))
    u1, r_ch1, s_ch1, t_ch1 = [qc.ch[1][j] for j in range(4)]
    u2, r_ch2, s_ch2, t_ch2 = [qc.ch[2][j] for j in range(4)]
    nm1, nm2 = qc.names[1], qc.names[2]

    primes_ell = [int(q) for q in pari.primes([3, ell_max]) if bad % int(q) != 0 and int(q) != qc.p]
    cards = {ell: (int(pari.ellcard(qc.Em[1], ell)), int(pari.ellcard(qc.Em[2], ell))) for ell in primes_ell}

    def sieve_at_ell(ell: int, M1_cur: int, M2_cur: int, surv_cur: set):
        E1l = pari.ellinit(qc.Em[1], ell)
        E2l = pari.ellinit(qc.Em[2], ell)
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

        def y_mod(nm, T_i, yU, yV, yW):
            if nm == "uv":
                return (T_i * yU * yV) % ell
            if nm == "uw":
                return (T_i * yU * yW) % ell
            if nm == "vw":
                return (T_i * yV * yW) % ell
            return (yU * yV * yW) % ell

        # Build COMPLETE image of C_{U,V,W}(F_ell) (including T = 0, T = inf, and branch points y_i = 0)
        img = set()
        # 1. T = inf -> (O, O)
        img.add((None, None))
        # 2. T = 0 -> R_1(0), R_2(0) (both signs if e2a)
        U2, V2, W2 = (U * U) % ell, (V * V) % ell, (W * W) % ell
        P1_0 = to_m1(0, 0 if nm1 != "e2a" else (U * V * W) % ell)
        P2_0 = to_m2(0, 0 if nm2 != "e2a" else (U * V * W) % ell)
        Q1_0, Q2_0 = pari.ellmul(E1l, P1_0, s1), pari.ellmul(E2l, P2_0, s2)
        for a in (pt_key(Q1_0), pt_key(pari.ellneg(E1l, Q1_0))):
            for b in (pt_key(Q2_0), pt_key(pari.ellneg(E2l, Q2_0))):
                img.add((a, b))
        # 3. Finite T in 1..(ell-1)//2 (all 4 sign combos cover -T and +-y_U, +-y_V, +-y_W!)
        for T_i in range(1, (ell + 1) // 2):
            t2 = (T_i * T_i) % ell
            sU = (t2 + U2) % ell
            if sU != 0 and pari.kronecker(sU, ell) != 1:
                continue
            sV = (t2 + V2) % ell
            if sV != 0 and pari.kronecker(sV, ell) != 1:
                continue
            sW = (t2 + W2) % ell
            if sW != 0 and pari.kronecker(sW, ell) != 1:
                continue
            yU = 0 if sU == 0 else int(pari.sqrt(pari(f"Mod({sU},{ell})")).lift())
            yV = 0 if sV == 0 else int(pari.sqrt(pari(f"Mod({sV},{ell})")).lift())
            yW = 0 if sW == 0 else int(pari.sqrt(pari(f"Mod({sW},{ell})")).lift())
            Q1 = pari.ellmul(E1l, to_m1(t2, y_mod(nm1, T_i, yU, yV, yW)), s1)
            Q2 = pari.ellmul(E2l, to_m2(t2, y_mod(nm2, T_i, yU, yV, yW)), s2)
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

    def run_pass(M1_c, M2_c, surv_c, min_ratio=0.05, max_primes=60, ell_cap=None):
        scored = []
        for ell, (c1, c2) in cards.items():
            if ell_cap is not None and ell > ell_cap:
                continue
            score = math.gcd(M1_c, c1) * math.gcd(M2_c, c2) / ell
            if score >= min_ratio:
                # Prefer high filtering ratio at smaller primes ell (much faster!)
                scored.append((score / math.log(ell + 2), ell))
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
    # Fast pass on ell <= 2500 first; only use larger primes if needed
    surv, used = run_pass(M1, M2, surv, min_ratio=0.08, max_primes=40, ell_cap=2500)
    all_used.extend(used)
    if not surv:
        return M1, M2, surv, all_used
    surv, used = run_pass(M1, M2, surv, min_ratio=0.12, max_primes=30, ell_cap=ell_max)
    all_used.extend(used)
    if not surv:
        return M1, M2, surv, all_used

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
        lifted, used = run_pass(M1_new, M2_new, lifted, min_ratio=0.25, max_primes=35, ell_cap=3000)
        if lifted:
            lifted, used2 = run_pass(M1_new, M2_new, lifted, min_ratio=0.35, max_primes=20, ell_cap=ell_max)
            used.extend(used2)
        if not lifted or len(lifted) < len(surv):
            M1, M2, surv = M1_new, M2_new, lifted
            all_used.extend(used)
    return M1, M2, surv, all_used


def prove_fiber_t2(pari, m: int, n: int, pairs=T2_PAIRS, max_effort: int = 0, sat_B: int = 500,
                   prec: int = 14, terms: int = 18, ell_max: int = 8000, max_primes_try: int = 2):
    """Attempt to exclude fiber (m, n) via unified X = T^2 QC + C_{U,V,W} MW sieve."""
    t0 = time.time()
    U, V, W = sides(m, n)
    curve_cache = {}
    for nm in ("uv", "uw", "vw", "e2a"):
        _, Em, ch = t2_curve(pari, U, V, W, nm)
        u, G, eff = find_saturated_generator(pari, Em, max_effort=max_effort, sat_B=sat_B)
        curve_cache[nm] = (Em, ch, u, G, eff)

    # Order available rank-1 pairs by smallest target set |W|!
    avail = []
    for nm1, nm2 in pairs:
        Em1, ch1, u1, G1, e1 = curve_cache[nm1]
        Em2, ch2, u2, G2, e2 = curve_cache[nm2]
        if u1 != 1 or G1 is None or u2 != 1 or G2 is None:
            continue
        p_cands = choose_t2_primes(pari, U, V, W, Em1, Em2, limit=250, count=max_primes_try)
        if not p_cands:
            continue
        t_est, _ = build_t2_targets(pari, U, V, W, nm1, Em1, ch1, nm2, Em2, ch2, p_cands[0], prec, True)
        avail.append((len(t_est), p_cands[0], nm1, nm2, p_cands, G1, G2, max(e1, e2)))
    avail.sort(key=lambda x: (x[0], x[1]))

    best_row = None
    for _, _, nm1, nm2, p_cands, G1, G2, effort_used in avail:
        for p in p_cands:
            for cur_prec, cur_terms in ((prec, terms), (prec + 4, terms + 4)):
                try:
                    qc = T2QC(pari, U, V, W, nm1, nm2, p=p, prec=cur_prec, terms=cur_terms,
                              sat_B=sat_B, gens={1: G1, 2: G2}, is_pythagorean=True)
                    M1, M2, surv, meta = qc.run_qc()
                    M1f, M2f, surv_f, used = t2_mw_sieve(qc, M1, M2, surv, ell_max=ell_max)
                    row = {
                        "m": m, "n": n, "pair": f"{nm1}_{nm2}", "p": p,
                        "prec": cur_prec, "terms": cur_terms, "sat_B": sat_B, "effort": effort_used,
                        "targets": meta["targets"], "raw_roots": meta["raw_roots"],
                        "init_surv": len(surv), "final_M1": M1f, "final_M2": M2f,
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
                        "m": m, "n": n, "pair": f"{nm1}_{nm2}", "p": p,
                        "prec": cur_prec, "terms": cur_terms, "sat_B": sat_B, "effort": effort_used,
                        "targets": "", "raw_roots": "", "init_surv": "",
                        "final_M1": "", "final_M2": "", "final_surv": "", "sieve_primes": "",
                        "seconds": round(time.time() - t0, 2), "excluded": False,
                        "note": str(exc)[:180],
                    }
                    if "precision" in str(exc) or "short" in str(exc):
                        continue
                    break
    if best_row is not None:
        return best_row
    return {
        "m": m, "n": n, "pair": "", "p": "", "prec": prec, "terms": terms, "sat_B": sat_B,
        "effort": max_effort, "targets": "", "raw_roots": "", "init_surv": "",
        "final_M1": "", "final_M2": "", "final_surv": "", "sieve_primes": "",
        "seconds": round(time.time() - t0, 2), "excluded": False, "note": "no_rank1_pair",
    }


def _work(job, max_effort=0, sat_B=500, ell_max=8000):
    m, n = job
    pari = new_pari()
    return prove_fiber_t2(pari, m, n, max_effort=max_effort, sat_B=sat_B, ell_max=ell_max)


def _on_timeout(job, kind):
    m, n = job
    return {
        "m": m, "n": n, "pair": "", "p": "", "prec": "", "terms": "", "sat_B": "",
        "effort": "", "targets": "", "raw_roots": "", "init_surv": "", "final_M1": "",
        "final_M2": "", "final_surv": "", "sieve_primes": "", "seconds": "",
        "excluded": False, "note": kind,
    }


def main():
    a = argparse.ArgumentParser(description="Unified X = T^2 QC + C_{U,V,W} MW sieve census.")
    a.add_argument("fibers_csv", help="CSV with columns m,n")
    a.add_argument("out_csv", help="Output CSV (resumable)")
    a.add_argument("--processes", type=int, default=4)
    a.add_argument("--effort", type=int, default=0)
    a.add_argument("--sat-B", type=int, default=500)
    a.add_argument("--ell-max", type=int, default=8000)
    a.add_argument("--deadline", type=int, default=300)
    x = a.parse_args()

    jobs = read_fibers(x.fibers_csv)
    run_resumable(
        jobs,
        ("m", "n"),
        partial(_work, max_effort=x.effort, sat_B=x.sat_B, ell_max=x.ell_max),
        x.out_csv,
        FIELDS,
        processes=x.processes,
        progress=5,
        deadline=x.deadline,
        on_timeout=_on_timeout,
    )


if __name__ == "__main__":
    main()
