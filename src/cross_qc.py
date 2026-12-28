"""Pole-at-T=0 Quadratic Chabauty + C_{U,V,W}(F_ell) Mordell-Weil sieve on Pythagorean fibers.

Implements two complementary pole-at-T=0 Quadratic Chabauty methods on a primitive Pythagorean
fiber (m, n) with U = m^2 - n^2, V = 2mn, W = m^2 + n^2 (U^2 + V^2 = W^2):

1. CrossQC (4-translate cross-curve QC, guarded by other_classes == 0 from covering_census.py):
   Pairs a covering curve E_pm (pm in {'e_plus', 'e_minus'}, R = U +- V, R' = U -+ V) with a
   pair curve E_ij (ij in {'uv', 'uw', 'vw'}, side pair (d_i, d_j)) via:
       s = (U y_V - V y_U) / (W T),
       q_pm^2 = (s^2 - 1)(s^2 - (R / W)^2),
       X(P_pm) = (2 R^2 + 2 R W q_pm) / s^2,  Y(P_pm) = s (X(P_pm)^2 - 4 W^2 R^2) / (2 R),
       P_ij = (d_i^2 d_j^2 / T^2,  d_i^2 d_j^2 y_i y_j / T^3).
   Both the 4-translate orbit sum sum_{T_k in E_pm[2]} lam_q(P_{pm,m} + T_k) and lam_q(P_{ij,m})
   have a pole of order 2 at EVERY branch above T = 0 and no poles elsewhere on C_{U,V,W}, so
       Delta_q(P) = sum_{T_k in E_pm[2]} lam_q(P_{pm,m} + T_k) - lam_q(P_{ij,m}) == 0
   identically at every good prime q not dividing 2*U*V*W*R_+*R_-, and lies in an explicit
   provable finite set W_q at every bad prime q (including q = 2).

2. DualT2QC (unconditional pole-at-T=0 QC on C_{U,V,W} pairing E_ij with E_2b):
   Pairs E_ij (ij in {'uv', 'uw', 'vw'}) with
       E_2b: Y^2 = (X + V^2 W^2)(X + U^2 W^2)(X + U^2 V^2),
       P_2b = (U^2 V^2 W^2 / T^2,  U^2 V^2 W^2 y_U y_V y_W / T^3).
   Both P_ij and P_2b have a pole of order 2 at T = 0 and no poles elsewhere, so
       Delta_q(P) = lam_q(P_{ij,m}) - lam_q(P_{2b,m}) == 0
   at every good prime q and has exact closed-form odd-prime sets (0 at all q | W and simple
   q | (U^2 - V^2)) and a provable finite set at q = 2.

Dependency: PARI/GP through cypari2.
"""
from __future__ import annotations

import argparse
import logging
import math
import time
from fractions import Fraction
from functools import partial

from bseries import padic_zero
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
from qc_common import mw_tables, reduce_point

LOG = logging.getLogger(__name__)

CROSS_PAIRS = (
    ("e_plus", "vw"),
    ("e_minus", "vw"),
    ("e_plus", "uw"),
    ("e_minus", "uw"),
    ("e_plus", "uv"),
    ("e_minus", "uv"),
)

DUAL_T2_PAIRS = (
    ("uw", "e2b"),
    ("vw", "e2b"),
    ("uv", "e2b"),
)

FIELDS = [
    "m",
    "n",
    "mode",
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


def _side_pair(U: int, V: int, W: int, ij: str) -> tuple[int, int]:
    if ij == "uv":
        return U, V
    if ij == "uw":
        return U, W
    if ij == "vw":
        return V, W
    raise ValueError(f"Unknown pair curve {ij!r}")


def pm_curve(pari, U: int, V: int, W: int, pm: str):
    """Return (E_orig, E_min, ch, R, Rp) for pm in {'e_plus', 'e_minus'}."""
    if pm == "e_plus":
        R, Rp = U + V, U - V
    elif pm == "e_minus":
        R, Rp = U - V, U + V
    else:
        raise ValueError(f"Unknown covering curve {pm!r}")
    e1, e2, e3 = 2 * W * R, -2 * W * R, W * W + R * R
    a2 = -(e1 + e2 + e3)
    a4 = e1 * e2 + e1 * e3 + e2 * e3
    a6 = -e1 * e2 * e3
    Eo = pari.ellinit([0, a2, 0, a4, a6])
    Em = pari.ellminimalmodel(Eo)
    ch = pari("(e)->my(v); ellminimalmodel(e,&v); v")(Eo)
    return Eo, Em, ch, R, Rp


def ij_curve(pari, U: int, V: int, W: int, ij: str):
    """Return (E_orig, E_min, ch) for ij in {'uv', 'uw', 'vw'} in Y^2 = X(X+d_i^2)(X+d_j^2)."""
    di, dj = _side_pair(U, V, W, ij)
    Eo = pari.ellinit([0, di * di + dj * dj, 0, di * di * dj * dj, 0])
    Em = pari.ellminimalmodel(Eo)
    ch = pari("(e)->my(v); ellminimalmodel(e,&v); v")(Eo)
    return Eo, Em, ch


def e2b_curve(pari, U: int, V: int, W: int):
    """Return (E_orig, E_min, ch) for E_2b: Y^2 = (X + V^2 W^2)(X + U^2 W^2)(X + U^2 V^2)."""
    p1, p2, p3 = V * V * W * W, U * U * W * W, U * U * V * V
    Eo = pari.ellinit([0, p1 + p2 + p3, 0, p1 * p2 + p1 * p3 + p2 * p3, p1 * p2 * p3])
    Em = pari.ellminimalmodel(Eo)
    ch = pari("(e)->my(v); ellminimalmodel(e,&v); v")(Eo)
    return Eo, Em, ch


def lam_q_2tors(pari, Em, q: int, Tm) -> Fraction:
    """Exact lam_q(T)/log(q) for a nontrivial rational 2-torsion point T on minimal model Em.

    Since 2*T = O, we have 3*T = T and lam_q(3*T) = 9*lam_q(T) + 2*v_q(psi_3(T))*log(q),
    hence lam_q(T)/log(q) = -v_q(psi_3(T))/4 identically at EVERY prime q (including q = 2).
    """
    ps3 = psi(pari, Em, 3, Tm)
    return Fraction(-int(pari.valuation(ps3, q)), 4)


def _even_in_values(n: int) -> set[Fraction]:
    """Values of lam_q / log(q) for even node index j in {0, 2, ..., n//2} on an I_n fiber."""
    return {Fraction(-j * (n - j), n) for j in range(0, n // 2 + 1, 2)}


def _orbit_sums_pm_in(n: int) -> set[Fraction]:
    """Exact finite-point 4-translate orbit sums on an I_n fiber where 2 nontrivial 2-torsion points
    sit at component n/2 and 1 sits at component 0."""
    assert n % 2 == 0
    half = n // 2
    out = set()
    for j in range(half + 1):
        val_j = Fraction(-j * (n - j), n)
        val_jh = Fraction(-(half - j) * (half + j), n)
        out.add(2 * val_j + 2 * val_jh)
    return out


def _orbit_sums_pm_odd(pari, Epm_m, q: int) -> set[Fraction]:
    """Exact finite-point 4-translate orbit sums on E_pm at an odd prime q (I_0 or I_n)."""
    kod = int(pari.elllocalred(Epm_m, q)[1])
    if kod == 1:
        return {Fraction(0)}
    if kod < 5:
        raise ValueError(f"Unexpected additive reduction kod={kod} at odd q={q}")
    return _orbit_sums_pm_in(kod - 4)


def exact_cross_W_q(pari, U: int, V: int, W: int, pm: str, Epm_m, ch_pm, ij: str, Eij_m, ch_ij, q: int):
    """Provable finite superset of {sum_{T_k in E_pm[2]} lam_q(P_{pm,m}+T_k) - lam_q(P_{ij,m})}
    as multiples of log(q), over all P in C_{U,V,W}(Q_q) in the identity covering class (d_+ = 1)."""
    R = U + V if pm == "e_plus" else U - V
    Rp = U - V if pm == "e_plus" else U + V
    di, dj = _side_pair(U, V, W, ij)

    nu1 = int(pari.valuation(ch_pm[0], q))
    nu2 = int(pari.valuation(ch_ij[0], q))
    r1, r2 = ch_pm[1], ch_ij[1]
    if nu1 < 0 or nu2 < 0:
        raise ValueError(f"Negative minimal scaling valuation at q={q}: ({nu1},{nu2})")
    if (r1 != 0 and int(pari.valuation(r1, q)) < 0) or (r2 != 0 and int(pari.valuation(r2, q)) < 0):
        raise ValueError(f"Non-integral r_ch at q={q}")

    e1, e2, e3 = 2 * W * R, -2 * W * R, W * W + R * R
    T2_m = [pari.ellchangepoint([e, 0], ch_pm) for e in (e1, e2, e3)]
    C_tors = sum(lam_q_2tors(pari, Epm_m, q, Tm) for Tm in T2_m)

    def vq(val: int) -> int:
        return int(pari.valuation(abs(val), q))

    # Exact asymptotic values for v_q(T) >> 0:
    # - s_U = +s_V: X(P_pm) ~ 16 U^2 V^2 W^2 / (R'^2 T^2)
    # - s_U = -s_V (both signs of q_pm = +-s^2): (W -+ R)^2 cancels identically in the
    #   2-torsion translation formula, leaving X(P_pm + (+-2WR, 0)) ~ 4 W^2 s^2 ~ 16 U^2 V^2 / T^2!
    A_plus = C_tors + 2 * nu1 - 2 * nu2 + 2 * vq(di * dj) - vq(16 * U * U * V * V * W * W) + 2 * vq(Rp)
    A_minus = C_tors + 2 * nu1 - 2 * nu2 + 2 * vq(di * dj) - vq(16 * U * U * V * V)
    asymp = {A_plus, A_minus}

    if q == 2:
        # Exact 2-adic valuation exclusions on C_{U,V,W}(Q_2) with d_+ = 1:
        # 1. v_2(T) < 0: v_2((s^2 - 1)(s^2 - (R/W)^2)) is odd => impossible!
        # 2. v_2(T) in {0, 1}: T^2 + U^2 == 2 (mod 4) or 5 (mod 8) => impossible!
        # 3. v_2(T) in {vV - 1, vV, vV + 1}: T^2 + V^2 == 5*2^{2t}, 2*2^{2vV}, or 5*2^{2vV} => impossible!
        # 4. v_2(T) == 2 when vV >= 4: (s^2-1)(s^2-(R/W)^2) == sq*(1 +- 4) == 5*sq (mod 8) => impossible!
        # 5. v_2(T) >= vV + 2: asymptotic regime holds identically (exact values in asymp)!
        # Therefore ONLY 3 <= t <= vV - 2 (possible only if vV >= 5) can lie outside asymp!
        vV = vq(V)
        out = set(asymp)
        if vV < 5:
            return sorted(out)
        # For 3 <= t <= vV - 2, E_pm has multiplicative reduction I_n (n = 4*vV - 12 >= 8) at q = 2,
        # and E_ij has I_m (for uw: I_m^*; for vw/uv: I_m).
        kod1 = int(pari.elllocalred(Epm_m, 2)[1])
        kod2 = int(pari.elllocalred(Eij_m, 2)[1])
        if kod1 >= 5:
            # Multiplicative I_n at q=2: finite 4-translate orbit sums plus bounded formal group
            s4_mid = _orbit_sums_pm_in(kod1 - 4) | {C_tors + Fraction(2 * k) for k in range(1, nu1 + 1)}
        elif kod1 == 1:
            s4_mid = {Fraction(0), C_tors} | {C_tors + Fraction(2 * k) for k in range(1, nu1 + 1)}
        else:
            w1_base = w_table_minimal(pari, Epm_m, 2) | {Fraction(0)} | {lam_q_2tors(pari, Epm_m, 2, Tm) for Tm in T2_m}
            w1_list = sorted(w1_base)
            s4_mid = {
                w1_list[i1] + w1_list[i2] + w1_list[i3] + w1_list[i4]
                for i1 in range(len(w1_list))
                for i2 in range(i1, len(w1_list))
                for i3 in range(i2, len(w1_list))
                for i4 in range(i3, len(w1_list))
            } | {C_tors + Fraction(2 * k) for k in range(1, nu1 + 2)}
        w2_fin = _even_in_values(kod2 - 4) if kod2 >= 5 else (w_table_minimal(pari, Eij_m, 2) | {Fraction(0)})
        for t in range(3, vV - 1):
            vx2 = 2 * vq(di * dj) - 2 * nu2 - 2 * t
            l2_opts = {Fraction(-vx2)} if vx2 < 0 else w2_fin
            for a in s4_mid:
                for b in l2_opts:
                    out.add(a - b)
        return sorted(out)

    # Odd prime q
    if nu1 != 0 or nu2 != 0:
        w1_base = w_table_minimal(pari, Epm_m, q) | {Fraction(0)} | {lam_q_2tors(pari, Epm_m, q, Tm) for Tm in T2_m}
        w2_base = w_table_minimal(pari, Eij_m, q) | {Fraction(0)}
        B_q = max(vq(U), vq(V), vq(W), vq(R), vq(Rp), nu1, nu2) + 1
        w1_list = sorted(w1_base)
        s4_all = {
            w1_list[i1] + w1_list[i2] + w1_list[i3] + w1_list[i4]
            for i1 in range(len(w1_list))
            for i2 in range(i1, len(w1_list))
            for i3 in range(i2, len(w1_list))
            for i4 in range(i3, len(w1_list))
        } | {C_tors + Fraction(2 * k) for k in range(1, 2 * B_q + nu1 + 2)}
        l2_all = w2_base | {Fraction(2 * k) for k in range(1, 2 * B_q + nu2 + 2)}
        return sorted(asymp | {a - b for a in s4_all for b in l2_all})

    # Odd prime q with nu1 == nu2 == 0: exact 5-case classification!
    if Rp % q == 0:
        e = vq(Rp)
        s4_le0 = {Fraction(2 * k) for k in range(e + 1)}
        l2_le0 = _even_in_values(2 * e) if ij == "uv" else {Fraction(0)}
        return sorted(asymp | {a - b for a in s4_le0 for b in l2_le0})

    if R % q == 0:
        e = vq(R)
        s4_le0 = _orbit_sums_pm_odd(pari, Epm_m, q)
        l2_le0 = _even_in_values(2 * e) if ij == "uv" else {Fraction(0)}
        return sorted(asymp | {a - b for a in s4_le0 for b in l2_le0})

    orbs1 = _orbit_sums_pm_odd(pari, Epm_m, q)

    if W % q == 0:
        e = vq(W)
        # v_q(T) > e => asymptotic.
        # v_q(T) <= 0: v_q(s) = -e => S4 in orbs1.
        #   On E_ij (uw, vw): v_q(X(P_ij)) = 2e - 2*v_q(T) >= 2e => node index j = 2e => lam = -e!
        #   (On uv: E_uv is good => lam = 0.)
        l2_le0 = {Fraction(-e)} if (di * dj) % q == 0 else {Fraction(0)}
        out = set(asymp) | {a - b for a in orbs1 for b in l2_le0}
        # 1 <= t <= e:
        for t in range(1, e + 1):
            if (di * dj) % q == 0:
                # v_q(X(P_ij)) = 2*(e - t); if t == e and q == 3 mod 4, y_W = sqrt(T^2+W^2) has v_q = e -> lam = 0!
                if t == e and q % 4 == 3:
                    l2_t = {Fraction(0)}
                else:
                    l2_t = _even_in_values(4 * e)
            else:
                l2_t = {Fraction(2 * t)}
            s4_t = orbs1 | {C_tors + Fraction(2 * t)}
            for a in s4_t:
                for b in l2_t:
                    out.add(a - b)
        return sorted(out)

    if U % q == 0 or V % q == 0:
        e = vq(U) if U % q == 0 else vq(V)
        # v_q(T) > e => asymptotic.
        # v_q(T) <= 0: v_q(s) = 0 and s^2 == 1 (mod q^e) => v_q(q_pm) >= e => P_pm sits on component
        #   j in {e, e+1, ..., 2e} of I_{4e}! For e = 1, j in {1, 2}, wait: when v_q(T) <= 0 and v_q(y_side) = 0,
        #   v_q(s^2 - 1) = e and v_q(s^2 - (R/W)^2) = e => v_q(q_pm) = e => j = e (S4 = -3e)!!
        #   Check: for general e >= 1, j = e gives -3e; conservatively allow j in range(e, 2*e + 1) if e > 1!
        if e == 1:
            s4_le0 = {Fraction(-3)}
        else:
            n = 4 * e
            s4_le0 = {
                2 * Fraction(-j * (n - j), n) + 2 * Fraction(-(2 * e - j) * (2 * e + j), n)
                for j in range(e, 2 * e + 1)
            }
        # On E_ij for v_q(T) <= 0:
        # - If q | di*dj (e.g. q|V on vw, q|U on uw): v_q(X(P_ij)) = 2e - 2*v_q(T) >= 2e => j = 2e => lam = -e!
        # - If q nmid di*dj (e.g. q|U on vw, q|V on uw): node is at y_other = 0, impossible if q == 3 mod 4 (lam = 0),
        #   else _even_in_values(4*e)!
        if (di * dj) % q == 0:
            l2_le0 = {Fraction(-e)}
        else:
            l2_le0 = {Fraction(0)} if q % 4 == 3 else _even_in_values(4 * e)
        out = set(asymp) | {a - b for a in s4_le0 for b in l2_le0}
        # 1 <= t <= e:
        for t in range(1, e + 1):
            if (di * dj) % q == 0:
                if t == e and q % 4 == 3:
                    l2_t = {Fraction(0)}
                else:
                    l2_t = _even_in_values(4 * e)
            else:
                l2_t = {Fraction(2 * t)}
            # For t == e and q == 3 mod 4: y_side^2 = T^2 + side^2 = q^{2e}(t0^2+s0^2) has v_q(y_side) = e,
            # so v_q(s) = 0 identically (no formal-group translate!) and S4 in orbs1!
            if t == e and q % 4 == 3:
                s4_t = orbs1
            else:
                s4_t = orbs1 | {C_tors + Fraction(2 * k) for k in range(1, t + 1)}
            for a in s4_t:
                for b in l2_t:
                    out.add(a - b)
        return sorted(out)

    return [Fraction(0)]


def exact_cross_2b_W_q(pari, U: int, V: int, W: int, pm: str, Epm_m, ch_pm, Eij_m, ch_ij, q: int):
    """Provable finite superset of {sum_{T_k in E_pm[2]} lam_q(P_{pm,m}+T_k) - lam_q(P_{2b,m})}
    as multiples of log(q), over all P in C_{U,V,W}(Q_q) in the identity covering class (d_+ = 1).

    Same regimes in v_q(T) as exact_cross_W_q, which gives the E_pm orbit sums per regime; the E_2b values per
    regime are those of exact_dual_t2_W_q (P_2b = (c/T^2, ...), c = U^2 V^2 W^2, plays the part of P_ij with
    d_i d_j replaced by UVW). Here Eij_m, ch_ij are the minimal model of E_2b and its change of variables."""
    R = U + V if pm == "e_plus" else U - V
    Rp = U - V if pm == "e_plus" else U + V
    di, dj = U * V * W, 1  # P_2b = (c / T^2, ...) with c = (UVW)^2 = (di dj)^2

    nu1 = int(pari.valuation(ch_pm[0], q))
    nu2 = int(pari.valuation(ch_ij[0], q))
    r1, r2 = ch_pm[1], ch_ij[1]
    if nu1 < 0 or nu2 < 0:
        raise ValueError(f"Negative minimal scaling valuation at q={q}: ({nu1},{nu2})")
    if (r1 != 0 and int(pari.valuation(r1, q)) < 0) or (r2 != 0 and int(pari.valuation(r2, q)) < 0):
        raise ValueError(f"Non-integral r_ch at q={q}")

    e1, e2, e3 = 2 * W * R, -2 * W * R, W * W + R * R
    T2_m = [pari.ellchangepoint([e, 0], ch_pm) for e in (e1, e2, e3)]
    C_tors = sum(lam_q_2tors(pari, Epm_m, q, Tm) for Tm in T2_m)

    def vq(val: int) -> int:
        return int(pari.valuation(abs(val), q))

    # Exact asymptotic values for v_q(T) >> 0:
    # - s_U = +s_V: X(P_pm) ~ 16 U^2 V^2 W^2 / (R'^2 T^2)
    # - s_U = -s_V (both signs of q_pm = +-s^2): (W -+ R)^2 cancels identically in the
    #   2-torsion translation formula, leaving X(P_pm + (+-2WR, 0)) ~ 4 W^2 s^2 ~ 16 U^2 V^2 / T^2!
    A_plus = C_tors + 2 * nu1 - 2 * nu2 + 2 * vq(di * dj) - vq(16 * U * U * V * V * W * W) + 2 * vq(Rp)
    A_minus = C_tors + 2 * nu1 - 2 * nu2 + 2 * vq(di * dj) - vq(16 * U * U * V * V)
    asymp = {A_plus, A_minus}

    if q == 2:
        # Exact 2-adic valuation exclusions on C_{U,V,W}(Q_2) with d_+ = 1:
        # 1. v_2(T) < 0: v_2((s^2 - 1)(s^2 - (R/W)^2)) is odd => impossible!
        # 2. v_2(T) in {0, 1}: T^2 + U^2 == 2 (mod 4) or 5 (mod 8) => impossible!
        # 3. v_2(T) in {vV - 1, vV, vV + 1}: T^2 + V^2 == 5*2^{2t}, 2*2^{2vV}, or 5*2^{2vV} => impossible!
        # 4. v_2(T) == 2 when vV >= 4: (s^2-1)(s^2-(R/W)^2) == sq*(1 +- 4) == 5*sq (mod 8) => impossible!
        # 5. v_2(T) >= vV + 2: asymptotic regime holds identically (exact values in asymp)!
        # Therefore ONLY 3 <= t <= vV - 2 (possible only if vV >= 5) can lie outside asymp!
        vV = vq(V)
        out = set(asymp)
        if vV < 5:
            return sorted(out)
        # For 3 <= t <= vV - 2, E_pm has multiplicative reduction I_n (n = 4*vV - 12 >= 8) at q = 2,
        kod1 = int(pari.elllocalred(Epm_m, 2)[1])
        kod2 = int(pari.elllocalred(Eij_m, 2)[1])
        if kod1 >= 5:
            # Multiplicative I_n at q=2: finite 4-translate orbit sums plus bounded formal group
            s4_mid = _orbit_sums_pm_in(kod1 - 4) | {C_tors + Fraction(2 * k) for k in range(1, nu1 + 1)}
        elif kod1 == 1:
            s4_mid = {Fraction(0), C_tors} | {C_tors + Fraction(2 * k) for k in range(1, nu1 + 1)}
        else:
            w1_base = w_table_minimal(pari, Epm_m, 2) | {Fraction(0)} | {lam_q_2tors(pari, Epm_m, 2, Tm) for Tm in T2_m}
            w1_list = sorted(w1_base)
            s4_mid = {
                w1_list[i1] + w1_list[i2] + w1_list[i3] + w1_list[i4]
                for i1 in range(len(w1_list))
                for i2 in range(i1, len(w1_list))
                for i3 in range(i2, len(w1_list))
                for i4 in range(i3, len(w1_list))
            } | {C_tors + Fraction(2 * k) for k in range(1, nu1 + 2)}
        w2_fin = _even_in_values(kod2 - 4) if kod2 >= 5 else (w_table_minimal(pari, Eij_m, 2) | {Fraction(0)})
        for t in range(3, vV - 1):
            vx2 = 2 * vq(di * dj) - 2 * nu2 - 2 * t
            l2_opts = {Fraction(-vx2)} if vx2 < 0 else w2_fin
            for a in s4_mid:
                for b in l2_opts:
                    out.add(a - b)
        return sorted(out)

    # Odd prime q
    if nu1 != 0 or nu2 != 0:
        w1_base = w_table_minimal(pari, Epm_m, q) | {Fraction(0)} | {lam_q_2tors(pari, Epm_m, q, Tm) for Tm in T2_m}
        w2_base = w_table_minimal(pari, Eij_m, q) | {Fraction(0)}
        B_q = max(vq(U), vq(V), vq(W), vq(R), vq(Rp), nu1, nu2) + 1
        w1_list = sorted(w1_base)
        s4_all = {
            w1_list[i1] + w1_list[i2] + w1_list[i3] + w1_list[i4]
            for i1 in range(len(w1_list))
            for i2 in range(i1, len(w1_list))
            for i3 in range(i2, len(w1_list))
            for i4 in range(i3, len(w1_list))
        } | {C_tors + Fraction(2 * k) for k in range(1, 2 * B_q + nu1 + 2)}
        l2_all = w2_base | {Fraction(2 * k) for k in range(1, 2 * B_q + nu2 + 2)}
        return sorted(asymp | {a - b for a in s4_all for b in l2_all})

    # Odd prime q with nu1 == nu2 == 0: exact 5-case classification!
    if Rp % q == 0:
        e = vq(Rp)
        s4_le0 = {Fraction(2 * k) for k in range(e + 1)}
        l2_le0 = _even_in_values(2 * e)  # lambda(P_2b) for v_q(T) <= 0, q | U^2 - V^2 (exact_dual_t2_W_q)
        return sorted(asymp | {a - b for a in s4_le0 for b in l2_le0})

    if R % q == 0:
        e = vq(R)
        s4_le0 = _orbit_sums_pm_odd(pari, Epm_m, q)
        l2_le0 = _even_in_values(2 * e)
        return sorted(asymp | {a - b for a in s4_le0 for b in l2_le0})

    orbs1 = _orbit_sums_pm_odd(pari, Epm_m, q)

    if W % q == 0:
        e = vq(W)
        # v_q(T) > e => asymptotic. For v_q(T) <= e, lambda(P_2b) lies in _even_in_values(4e) (exact_dual_t2_W_q with
        # ij = uv, where lambda(P_uv) is known exactly in each regime).
        l2_ev = _even_in_values(4 * e)
        out = set(asymp) | {a - b for a in orbs1 for b in l2_ev}
        for t in range(1, e + 1):
            s4_t = orbs1 | {C_tors + Fraction(2 * t)}
            for a in s4_t:
                for b in l2_ev:
                    out.add(a - b)
        return sorted(out)

    if U % q == 0 or V % q == 0:
        e = vq(U) if U % q == 0 else vq(V)
        if e == 1:
            s4_le0 = {Fraction(-3)}
        else:
            n = 4 * e
            s4_le0 = {
                2 * Fraction(-j * (n - j), n) + 2 * Fraction(-(2 * e - j) * (2 * e + j), n)
                for j in range(e, 2 * e + 1)
            }
        # lambda(P_2b), from exact_dual_t2_W_q with the pair curve not divisible by q (q nmid d_i d_j):
        # v_q(T) <= 0: {-3e/2} if q == 3 mod 4, else in _even_in_values(8e); 1 <= t <= e: 0 if t == e and q == 3 mod 4,
        # else in _even_in_values(8e).
        l2_le0 = {Fraction(-3 * e, 2)} if q % 4 == 3 else _even_in_values(8 * e)
        out = set(asymp) | {a - b for a in s4_le0 for b in l2_le0}
        for t in range(1, e + 1):
            l2_t = {Fraction(0)} if (t == e and q % 4 == 3) else _even_in_values(8 * e)
            if t == e and q % 4 == 3:
                s4_t = orbs1
            else:
                s4_t = orbs1 | {C_tors + Fraction(2 * k) for k in range(1, t + 1)}
            for a in s4_t:
                for b in l2_t:
                    out.add(a - b)
        return sorted(out)

    return [Fraction(0)]


def exact_dual_t2_W_q(pari, U: int, V: int, W: int, ij: str, Eij_m, ch_ij, E2b_m, ch_2b, q: int):
    """Provable finite superset of {lam_q(P_{ij,m}) - lam_q(P_{2b,m})} as multiples of log(q)
    for P in C_{U,V,W}(Q_q), where P_ij = (d_i^2 d_j^2/T^2, ...) and P_2b = (U^2 V^2 W^2/T^2, ...)."""
    di, dj = _side_pair(U, V, W, ij)
    sides_set = {"u": U, "v": V, "w": W}
    k_char = ({"u", "v", "w"} - set(ij)).pop()
    dk = sides_set[k_char]

    nu1 = int(pari.valuation(ch_ij[0], q))
    nu2 = int(pari.valuation(ch_2b[0], q))
    r1, r2 = ch_ij[1], ch_2b[1]
    if nu1 < 0 or nu2 < 0:
        raise ValueError(f"Negative minimal scaling valuation at q={q}: ({nu1},{nu2})")
    if (r1 != 0 and int(pari.valuation(r1, q)) < 0) or (r2 != 0 and int(pari.valuation(r2, q)) < 0):
        raise ValueError(f"Non-integral r_ch at q={q}")

    def vq(val: int) -> int:
        return int(pari.valuation(abs(val), q))

    A_inf = Fraction(2 * (nu1 - nu2) + 2 * vq(dk))

    if q == 2:
        # On C_{U,V,W}(Q_2): v_2(T) in {0, 1, vV-1, vV, vV+1} are ALL IMPOSSIBLE!
        # - v_2(T) <= -1: neither P_{ij,m} nor P_{2b,m} enters formal group!
        # - v_2(T) >= vV + 2: exact asymptotic A_inf!
        # - 2 <= t <= vV - 2 (only if vV >= 4): finite check per t!
        vV = vq(V)
        kod1 = int(pari.elllocalred(Eij_m, 2)[1])
        kod2 = int(pari.elllocalred(E2b_m, 2)[1])
        w1 = _even_in_values(kod1 - 4) if kod1 >= 5 else (w_table_minimal(pari, Eij_m, 2) | {Fraction(0)})
        w2 = _even_in_values(kod2 - 4) if kod2 >= 5 else (w_table_minimal(pari, E2b_m, 2) | {Fraction(0)})
        out = {A_inf}
        for a in w1:
            for b in w2:
                out.add(a - b)
        for t in range(2, vV - 1):
            vx1 = 2 * vq(di * dj) - 2 * nu1 - 2 * t
            vx2 = 2 * vq(U * V * W) - 2 * nu2 - 2 * t
            l1_t = {Fraction(-vx1)} if vx1 < 0 else w1
            l2_t = {Fraction(-vx2)} if vx2 < 0 else w2
            for a in l1_t:
                for b in l2_t:
                    out.add(a - b)
        return sorted(out)

    if nu1 != 0 or nu2 != 0:
        w1 = w_table_minimal(pari, Eij_m, q) | {Fraction(0)}
        w2 = w_table_minimal(pari, E2b_m, q) | {Fraction(0)}
        Bq = max(vq(U * V * W) - nu2, vq(di * dj) - nu1, 0) + 1
        l1_all = w1 | {Fraction(2 * k) for k in range(1, Bq + nu1 + 2)}
        l2_all = w2 | {Fraction(2 * k) for k in range(1, Bq + nu2 + 2)}
        return sorted({A_inf} | {a - b for a in l1_all for b in l2_all})

    if (U * U - V * V) % q == 0:
        e = vq(U * U - V * V)
        l2_le0 = _even_in_values(2 * e)
        l1_le0 = _even_in_values(2 * e) if ij == "uv" else {Fraction(0)}
        return sorted({A_inf} | {a - b for a in l1_le0 for b in l2_le0})

    if W % q == 0:
        e = vq(W)
        if ij in ("uw", "vw"):
            return [Fraction(0)]
        l2_ev = _even_in_values(4 * e)
        out = {A_inf} | {-b for b in l2_ev}
        for t in range(1, e + 1):
            for b in l2_ev:
                out.add(Fraction(2 * t) - b)
        return sorted(out)

    if U % q == 0 or V % q == 0:
        e = vq(U) if U % q == 0 else vq(V)
        if (di * dj) % q == 0:
            if q % 4 == 3:
                return sorted({Fraction(j * j, 8 * e) for j in range(0, 2 * e + 1, 2)})
            l1_ev = _even_in_values(4 * e)
            l2_ev = _even_in_values(8 * e)
            return sorted({A_inf} | {a - b for a in l1_ev for b in l2_ev})
        else:
            l1_le0 = {Fraction(0)} if q % 4 == 3 else _even_in_values(4 * e)
            l2_le0 = {Fraction(-3 * e, 2)} if q % 4 == 3 else _even_in_values(8 * e)
            out = {A_inf} | {a - b for a in l1_le0 for b in l2_le0}
            for t in range(1, e + 1):
                if t == e and q % 4 == 3:
                    l2_t = {Fraction(0)}
                else:
                    l2_t = _even_in_values(8 * e)
                for b in l2_t:
                    out.add(Fraction(2 * t) - b)
            return sorted(out)

    return [Fraction(0)]


class _TargetIndex:
    """Exact meet-in-the-middle p-adic target set index over Z / p^{prec+4} Z.

    Represents W = {-sum_{q != p} c_q * log_p(q)} without materializing the full Cartesian product:
    splits per-prime factor lists into two balanced halves (L, R) of size ~sqrt(|W|), indexes R
    by residue mod p, p^2, p^3, and returns all exact PARI p-adic targets matching c0 mod p^k.
    100% mathematically equivalent to scanning all |W| targets.
    """

    def __init__(self, pari, per_q: list[tuple[int, list[Fraction]]], p: int, prec: int):
        self.pari = pari
        self.p = p
        self.prec = prec
        self.mod_exp = prec + 4
        self.P = p ** self.mod_exp
        self.per_q = per_q
        self.total = math.prod(len(wq) for _, wq in per_q) if per_q else 1

        # Convert each factor's negated terms (-c_q * log_p(q)) to exact ints mod p^{prec+4}
        factors: list[list[int]] = []
        for q, wq in per_q:
            logq = plog(pari, q, p, self.mod_exp)
            vals_int: list[int] = []
            for v in wq:
                if v == 0:
                    vals_int.append(0)
                    continue
                pv = -(pari(v.numerator) / pari(v.denominator)) * logq
                if pv != 0 and int(pari.valuation(pv, p)) < 0:
                    raise ValueError(f"negative p-adic valuation in target term at q={q}, p={p}")
                vals_int.append(int(pari.lift(pv + padic_zero(pari, p, self.mod_exp))) % self.P)
            factors.append(sorted(set(vals_int)))

        # Balance-partition factors into two halves L and R (greedy by size descending)
        left_f, right_f = [], []
        lsz, rsz = 1, 1
        for fac in sorted(factors, key=len, reverse=True):
            if lsz <= rsz:
                left_f.append(fac)
                lsz *= len(fac)
            else:
                right_f.append(fac)
                rsz *= len(fac)

        def expand(facs: list[list[int]]) -> list[int]:
            cur = [0]
            P = self.P
            for fac in facs:
                cur = [(a + b) % P for a in cur for b in fac]
            return sorted(set(cur))

        self.L = expand(left_f)
        self.R = expand(right_f)
        # Index R by mod p, p^2, p^3, p^4
        self.R_by_mod: dict[int, dict[int, list[int]]] = {}
        for k in (1, 2, 3, 4):
            pk = p ** k
            bk: dict[int, list[int]] = {}
            for r in self.R:
                bk.setdefault(r % pk, []).append(r)
            self.R_by_mod[k] = bk

    def matching_targets(self, c0, v_tail: int) -> list:
        """Return deduplicated PARI p-adic targets t in W with t == c0 (mod p^min(v_tail, 4))."""
        pari, p, P = self.pari, self.p, self.P
        k = min(v_tail, 4)
        matches_int: set[int] = set()
        c0_int_ok = (c0 == 0) or (int(pari.valuation(c0, p)) >= 0)
        if k >= 1 and c0_int_ok:
            pk = p ** k
            c0_mod = 0 if c0 == 0 else int(pari.lift(c0 + padic_zero(pari, p, k))) % pk
            bk = self.R_by_mod[k]
            for l_val in self.L:
                need = (c0_mod - l_val) % pk
                r_list = bk.get(need)
                if r_list:
                    for r_val in r_list:
                        matches_int.add((l_val + r_val) % P)
        else:
            for l_val in self.L:
                for r_val in self.R:
                    matches_int.add((l_val + r_val) % P)
        oh = padic_zero(pari, p, self.mod_exp)
        return [pari(val) + oh for val in matches_int]


def build_cross_per_q(pari, U: int, V: int, W: int, pm: str, Epm_m, ch_pm, ij: str, Eij_m, ch_ij, p: int):
    """Return non-trivial [(q, W_q)] list for CrossQC (excluding p)."""
    prod = abs(2 * U * V * W * (U + V) * (U - V))
    primes = [int(q) for q in pari.factor(prod)[0] if int(q) != p]
    per_q = []
    for q in primes:
        wq = exact_cross_W_q(pari, U, V, W, pm, Epm_m, ch_pm, ij, Eij_m, ch_ij, q)
        if wq != [Fraction(0)]:
            per_q.append((q, wq))
    return per_q


def build_dual_t2_per_q(pari, U: int, V: int, W: int, ij: str, Eij_m, ch_ij, E2b_m, ch_2b, p: int):
    """Return non-trivial [(q, W_q)] list for DualT2QC (excluding p)."""
    prod = abs(2 * U * V * W * (U + V) * (U - V))
    primes = [int(q) for q in pari.factor(prod)[0] if int(q) != p]
    per_q = []
    for q in primes:
        wq = exact_dual_t2_W_q(pari, U, V, W, ij, Eij_m, ch_ij, E2b_m, ch_2b, q)
        if wq != [Fraction(0)]:
            per_q.append((q, wq))
    return per_q


def build_cross_2b_per_q(pari, U: int, V: int, W: int, pm: str, Epm_m, ch_pm, E2b_m, ch_2b, p: int):
    """Return non-trivial [(q, W_q)] list for CrossQC pairing E_pm with E_2b (excluding p)."""
    prod = abs(2 * U * V * W * (U + V) * (U - V))
    primes = [int(q) for q in pari.factor(prod)[0] if int(q) != p]
    per_q = []
    for q in primes:
        wq = exact_cross_2b_W_q(pari, U, V, W, pm, Epm_m, ch_pm, E2b_m, ch_2b, q)
        if wq != [Fraction(0)]:
            per_q.append((q, wq))
    return per_q


def build_cross_targets(pari, U: int, V: int, W: int, pm: str, Epm_m, ch_pm, ij: str, Eij_m, ch_ij,
                        p: int, prec: int):
    """Build exact _TargetIndex for CrossQC (ij = "e2b": E_pm paired with E_2b, see build_cross_2b_per_q)."""
    if ij == "e2b":
        per_q = build_cross_2b_per_q(pari, U, V, W, pm, Epm_m, ch_pm, Eij_m, ch_ij, p)
    else:
        per_q = build_cross_per_q(pari, U, V, W, pm, Epm_m, ch_pm, ij, Eij_m, ch_ij, p)
    return _TargetIndex(pari, per_q, p, prec), per_q


def build_dual_t2_targets(pari, U: int, V: int, W: int, ij: str, Eij_m, ch_ij, E2b_m, ch_2b,
                          p: int, prec: int):
    """Build exact _TargetIndex for DualT2QC."""
    per_q = build_dual_t2_per_q(pari, U, V, W, ij, Eij_m, ch_ij, E2b_m, ch_2b, p)
    return _TargetIndex(pari, per_q, p, prec), per_q


def choose_good_primes(pari, U: int, V: int, W: int, Em1, Em2, limit: int = 200, count: int = 4,
                       prefer_mod8_3: bool = False):
    """Good ordinary primes p == 3 (mod 4) not dividing 2*U*V*W*(U^2-V^2)."""
    bad = abs(2 * U * V * W * (U + V) * (U - V))
    p3, p7 = [], []
    for p in range(3, limit, 4):
        if not pari.isprime(p) or bad % p == 0:
            continue
        if int(pari.ellap(Em1, p)) % p == 0 or int(pari.ellap(Em2, p)) % p == 0:
            continue
        if p % 8 == 3:
            p3.append(p)
        else:
            p7.append(p)
    ordered = (p3 + p7) if prefer_mod8_3 else sorted(p3 + p7)
    return ordered[:count]


class _BasePoleQC:
    """Shared Coleman + p-adic height + Mordell-Weil sieve engine for pole-at-T=0 QC."""

    def __init__(self, pari, U: int, V: int, W: int, E1o, E1m, ch1, E2o, E2m, ch2, p: int,
                 prec: int = 14, terms: int = 18, sat_B: int = 100, gens=None):
        self.pari = pari
        self.U, self.V, self.W = U, V, W
        self.p, self.prec, self.terms, self.sat_B = p, prec, terms, sat_B
        if p % 4 != 3:
            raise ValueError(f"need p == 3 (mod 4), got {p}")
        self.E_orig = {1: E1o, 2: E2o}
        self.Em = {1: E1m, 2: E2m}
        self.ch = {1: ch1, 2: ch2}
        for i in (1, 2):
            if int(pari.ellap(self.Em[i], p)) % p == 0:
                raise ValueError(f"p={p} not ordinary for curve {i}")
            card_p = int(pari.ellcard(self.Em[i], p))
            if _max_prime_factor(pari, card_p) >= sat_B:
                raise ValueError(f"#E_{i}(F_{p})={card_p} has prime >= sat_B={sat_B}")
        if p >= sat_B:
            raise ValueError(f"p={p} >= sat_B={sat_B}")

        if gens is None:
            self.G = {}
            for i in (1, 2):
                u, G, _ = find_saturated_generator(pari, self.Em[i], max_effort=3, sat_B=sat_B)
                if u != 1 or G is None:
                    raise ValueError(f"need rank 1 with generator for curve {i}")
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
        out = pari.log(c0 / pari(p) ** v + padic_zero(pari, p, self.prec + 4))
        return out + pari.log(f / c0) if is_ser else out

    def _lam_log_min(self, i: int, Pm, m_use: int | None = None):
        pari, Em = self.pari, self.Em[i]
        m = m_use if m_use is not None else int(pari.ellcard(Em, self.p))
        R = pari.ellmul(Em, Pm, m) if m > 1 else Pm
        L, G = self.S[i]
        from qc_eval import eval_formal_log_qp
        z = eval_formal_log_qp(pari, L, -R[0] / R[1], self.p, self.prec, var="t")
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

    def _lam_log_formal_pole(self, i: int, Pm):
        """For a point Pm in the formal group with z(T) = c*T + O(T^2), return (lam_reg, L)
        where lam_p(Pm) = lam_reg - 2*log(T) (the -2*log(T) cancels between curve 1 and curve 2!)."""
        pari = self.pari
        L_ser, G_ser = self.S[i]
        t_ser = -Pm[0] / Pm[1]
        z = pari.subst(pari.truncate(L_ser), "t", t_ser)
        if int(pari.valuation(z, "T")) != 1:
            raise ValueError(f"expected simple pole at T=0, got v_T(z)={int(pari.valuation(z, 'T'))}")
        lam_reg = -2 * (self._slog(z / pari("T")) - pari.subst(pari.truncate(G_ser), "z", z))
        return lam_reg, z

    def roots_of_series(self, series, target, precomp=None):
        pari, p = self.pari, self.p
        if precomp is not None:
            g_tr, c0, vals_pos, vmin_pos = precomp
            d0 = c0 - target
            v0 = int(pari.valuation(d0, p)) if d0 != 0 else 10**6
            vmin = min(vmin_pos, v0)
            if vals_pos[-1] <= vmin + 1 or vals_pos[-2] <= vmin or vals_pos[-3] <= vmin:
                raise ValueError("series too short to bound roots; raise terms")
            bound = 0
            for idx in range(len(vals_pos) - 1, -1, -1):
                if vals_pos[idx] == vmin:
                    bound = idx + 1
                    break
            g = g_tr - target
        else:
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

    def _setup_red_p(self):
        pari, p = self.pari, self.p
        Ep = {i: pari.ellinit(self.Em[i], p) for i in (1, 2)}

        red_pt, ord_Gp, pt_to_kt = mw_tables(pari, Ep, self.G, self.tors, p)
        return Ep, red_pt, ord_Gp, pt_to_kt

    def _sieve_loop(self, M1: int, M2: int, surv: set[tuple[int, int, int, int]],
                    image_fn, max_ell: int = 4000, max_primes: int = 60):
        """Bruin-Stoll Mordell-Weil sieve factoring through E_1(F_ell)/M1 x E_2(F_ell)/M2."""
        pari = self.pari
        U, V, W = self.U, self.V, self.W
        bad = abs(2 * U * V * W * (U + V) * (U - V))
        used_primes: list[int] = []
        ell = 3
        while surv and ell <= max_ell and len(used_primes) < max_primes:
            if not pari.isprime(ell) or bad % ell == 0:
                ell += 2
                continue
            El = {i: pari.ellinit(self.Em[i], ell) for i in (1, 2)}

            ord_l = {i: int(pari.ellorder(El[i], reduce_point(pari, self.G[i], ell))) for i in (1, 2)}
            g1, g2 = math.gcd(M1, ord_l[1]), math.gcd(M2, ord_l[2])
            if g1 == 1 and g2 == 1:
                ell += 2
                continue

            # Map F_ell curve points to all (k mod ord_l, ti) pairs: k G_l + T_l
            _red_l, _ord, pt_to_kt = mw_tables(pari, El, self.G, self.tors, ell)

            img_pts = image_fn(ell, El)
            allowed_g: set[tuple[int, int, int, int]] = set()
            for P1_l, P2_l in img_pts:
                l1 = pt_to_kt[1].get(str(P1_l))
                if not l1:
                    continue
                l2 = pt_to_kt[2].get(str(P2_l))
                if not l2:
                    continue
                for k1, t1 in l1:
                    for k2, t2 in l2:
                        allowed_g.add((k1 % g1, t1, k2 % g2, t2))

            new_surv = {
                (a1, t1, a2, t2)
                for (a1, t1, a2, t2) in surv
                if (a1 % g1, t1, a2 % g2, t2) in allowed_g
            }
            if len(new_surv) < len(surv):
                surv = new_surv
                used_primes.append(ell)
            elif (len(surv) <= 400 and len(used_primes) < 16
                  and _max_prime_factor(pari, ord_l[1]) < self.sat_B
                  and _max_prime_factor(pari, ord_l[2]) < self.sat_B):
                # Try lifting M1, M2 if all prime factors of ord_l are < sat_B and lcm stays manageable!
                nM1 = math.lcm(M1, ord_l[1]) if math.lcm(M1, ord_l[1]) <= 200000 else M1
                nM2 = math.lcm(M2, ord_l[2]) if math.lcm(M2, ord_l[2]) <= 200000 else M2
                if (nM1 != M1 or nM2 != M2) and len(surv) * (nM1 // M1) * (nM2 // M2) <= 50000:
                    # Build exact lifted allowed set
                    allowed_full: set[tuple[int, int, int, int]] = set()
                    for P1_l, P2_l in img_pts:
                        l1 = pt_to_kt[1].get(str(P1_l))
                        if not l1:
                            continue
                        l2 = pt_to_kt[2].get(str(P2_l))
                        if not l2:
                            continue
                        for k1, t1 in l1:
                            for k2, t2 in l2:
                                allowed_full.add((k1, t1, k2, t2))
                    lifted = set()
                    r1_max, r2_max = nM1 // M1, nM2 // M2
                    for a1, t1, a2, t2 in surv:
                        c1 = [a1 + r * M1 for r in range(r1_max) if (a1 + r * M1) % ord_l[1] in {x[0] for x in allowed_full if x[1] == t1}]
                        if not c1:
                            continue
                        c2 = [a2 + r * M2 for r in range(r2_max)]
                        for na1 in c1:
                            k1m = na1 % ord_l[1]
                            for na2 in c2:
                                if (k1m, t1, na2 % ord_l[2], t2) in allowed_full:
                                    lifted.add((na1, t1, na2, t2))
                    if len(lifted) <= 20000:
                        M1, M2, surv = nM1, nM2, lifted
                        used_primes.append(ell)
            ell += 2
        return M1, M2, surv, used_primes

    def _add_4signs(self, candidates, a1, t1, a2, t2, M1, M2):
        na1, nt1 = (-a1) % M1, self.tors_neg[1][t1]
        na2, nt2 = (-a2) % M2, self.tors_neg[2][t2]
        candidates.add((a1 % M1, t1, a2 % M2, t2))
        candidates.add((a1 % M1, t1, na2, nt2))
        candidates.add((na1, nt1, a2 % M2, t2))
        candidates.add((na1, nt1, na2, nt2))

    def _extract_k_mod_pe(self, L_ser, rt, i, r_prec, pe):
        pari, p = self.pari, self.p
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
        return int(pari.lift(k_pad + padic_zero(pari, p, 2))) % pe

    def _process_disk(self, rho, L1, L2, P1_0_list, P2_0, target_idx, pt_to_kt,
                      ord_Gp, M1, M2, pe, candidates, skip_zero=False):
        pari, p = self.pari, self.p
        kt2_list = pt_to_kt[2].get(str(P2_0), [])
        if not kt2_list:
            return 0
        kt1_list = []
        for P1_0 in P1_0_list:
            kt1_list.extend(pt_to_kt[1].get(str(P1_0), []))
        if not kt1_list:
            return 0
        g_tr = pari.truncate(rho)
        c0 = g_tr.polcoef(0)
        vals_pos = [
            int(pari.valuation(ck, p)) if (ck := g_tr.polcoef(k)) != 0 else 10**6
            for k in range(1, self.terms)
        ]
        vmin_pos = min(vals_pos) if vals_pos else self.prec
        v_tail = vmin_pos if vals_pos and vmin_pos < 10**6 else self.prec
        precomp = (g_tr, c0, vals_pos, vmin_pos)
        active_targs = target_idx.matching_targets(c0, v_tail)
        raw_roots_added = 0
        for targ in active_targs:
            _, rts, r_prec = self.roots_of_series(rho, targ, precomp=precomp)
            for rt in rts:
                if skip_zero and (rt == 0 or int(pari.valuation(rt, p)) >= r_prec - 1):
                    continue
                raw_roots_added += 1
                k1_pe = self._extract_k_mod_pe(L1, rt, 1, r_prec, pe)
                k2_pe = self._extract_k_mod_pe(L2, rt, 2, r_prec, pe)
                if k1_pe is None or k2_pe is None:
                    continue
                c1s = _crt_combine(k1_pe, pe, kt1_list, ord_Gp[1], M1)
                c2s = _crt_combine(k2_pe, pe, kt2_list, ord_Gp[2], M2)
                for a1, t1 in c1s:
                    for a2, t2 in c2s:
                        self._add_4signs(candidates, a1, t1, a2, t2, M1, M2)
        return raw_roots_added

    def _mod_change_map(self, idx: int, ell: int):
        """Return X, Y -> ellchangepoint([Mod(X, ell), Mod(Y, ell)], ch[idx] mod ell)."""
        pari = self.pari
        ch_mod = [pari.Mod(c, ell) if c != 0 else pari.Mod(0, ell) for c in self.ch[idx]]

        def to_m(X, Y):
            return pari.ellchangepoint([pari.Mod(X % ell, ell), pari.Mod(Y % ell, ell)], ch_mod)

        return to_m

    def _solve_common(self, mode: str, pair: str, max_ell: int = 4000, max_primes: int = 60):
        t0 = time.time()
        M1, M2, init_surv, meta = self.run_qc()
        fM1, fM2, fsurv, used = self._sieve_loop(
            M1, M2, set(init_surv), self.image_mod_ell, max_ell=max_ell, max_primes=max_primes
        )
        return {
            "mode": mode,
            "pair": pair,
            "p": self.p,
            "prec": self.prec,
            "terms": self.terms,
            "sat_B": self.sat_B,
            "targets": meta["targets"],
            "raw_roots": meta["raw_roots"],
            "init_surv": len(init_surv),
            "final_M1": fM1,
            "final_M2": fM2,
            "final_surv": len(fsurv),
            "sieve_primes": " ".join(map(str, used)),
            "seconds": round(time.time() - t0, 2),
            "excluded": len(fsurv) == 0,
            "survivors": fsurv,
        }


class CrossQC(_BasePoleQC):
    """4-translate Cross-Curve QC pairing E_pm (e_plus/e_minus) with E_ij (uv/uw/vw)."""

    def __init__(self, pari, U: int, V: int, W: int, pm: str, ij: str, p: int,
                 prec: int = 14, terms: int = 18, sat_B: int = 100, gens=None,
                 require_yW: bool = True):
        self.pm, self.ij = pm, ij
        self.require_yW = require_yW
        E1o, E1m, ch1, R, Rp = pm_curve(pari, U, V, W, pm)
        if ij == "e2b":
            if not require_yW:
                raise ValueError("pairing with E_2b needs y_W")
            self.di = self.dj = None
            E2o, E2m, ch2 = e2b_curve(pari, U, V, W)
        else:
            self.di, self.dj = _side_pair(U, V, W, ij)
            E2o, E2m, ch2 = ij_curve(pari, U, V, W, ij)
        self.R, self.Rp = R, Rp
        super().__init__(pari, U, V, W, E1o, E1m, ch1, E2o, E2m, ch2, p,
                         prec=prec, terms=terms, sat_B=sat_B, gens=gens)
        # 2-torsion points on E_pm_m (exact list of 4)
        e1, e2, e3 = 2 * W * R, -2 * W * R, W * W + R * R
        self.T2_pm_m = [pari("[0]")] + [pari.ellchangepoint([e, 0], self.ch[1]) for e in (e1, e2, e3)]
        self.T2_pm_orig = [None, [e1, 0], [e2, 0], [e3, 0]]

    def _s4_lam_log_affine(self, Ppm_m):
        """Sum_{T_k in E_pm[2]} lam_p(Ppm_m + T_k) and common Log(Ppm_m) on an affine disk."""
        pari = self.pari
        l_sum = 0
        L_ref = None
        for Tk in self.T2_pm_m:
            Q = Ppm_m if list(Tk) == [0] else pari.elladd(self.Em[1], Ppm_m, Tk)
            l_k, L_k = self._lam_log_min(1, Q)
            l_sum = l_sum + l_k
            if L_ref is None:
                L_ref = L_k
        return l_sum, L_ref

    def _pm_orig_from_s_q(self, s_val, q_val):
        R, W = self.R, self.W
        Xp = (2 * R * R + 2 * R * W * q_val) / (s_val * s_val)
        Yp = s_val * (Xp * Xp - 4 * W * W * R * R) / (2 * R)
        return Xp, Yp

    def _pm_from_s_q(self, s_val, q_val):
        Xp, Yp = self._pm_orig_from_s_q(s_val, q_val)
        return self.pari.ellchangepoint([Xp, Yp], self.ch[1])

    def _pm_orig_add_2tors(self, Xp, Yp, k_idx: int):
        """Exact 2-torsion addition (Xp, Yp) + (e_k, 0) on E_orig (k_idx in {1, 2, 3}), avoiding pole cancellation."""
        R, W = self.R, self.W
        roots = (2 * W * R, -2 * W * R, W * W + R * R)
        ek = roots[k_idx - 1]
        others = [roots[j] for j in range(3) if j != k_idx - 1]
        num = (ek - others[0]) * (ek - others[1])
        dx = Xp - ek
        Xq = ek + num / dx
        Yq = -num * Yp / (dx * dx)
        return Xq, Yq

    def _lam_near_2tors_from_pole(self, Qm, L_pole):
        """Exact lam_p(Qm) for Qm = P_pole + T_k (where P_pole is in the formal group with z = L_pole = O(T)).

        Since 2*Qm = 2*P_pole has formal parameter z2 = 2*L_pole = O(T) and psi_2(Qm) = O(T),
        the -2*log(T) and +2*log(T) cancel identically!
        """
        pari, Em = self.pari, self.Em[1]
        _, G_ser = self.S[1]
        z2 = 2 * L_pole
        ps2 = 2 * Qm[1] + Em[0] * Qm[0] + Em[2]
        if int(pari.valuation(z2, "T")) != 1 or int(pari.valuation(ps2, "T")) != 1:
            raise ValueError(
                f"unexpected zero-disk orders: v_T(z2)={int(pari.valuation(z2, 'T'))}, "
                f"v_T(ps2)={int(pari.valuation(ps2, 'T'))}"
            )
        lam_2Q_reg = -2 * (self._slog(z2 / pari("T")) - pari.subst(pari.truncate(G_ser), "z", z2))
        return (lam_2Q_reg + 2 * self._slog(ps2 / pari("T"))) / 4

    def _ij_from_T(self, Tv, yU, yV, yW):
        if self.ij == "e2b":
            c = (self.U * self.V * self.W) ** 2
            return self.pari.ellchangepoint([c / (Tv * Tv), c * yU * yV * yW / (Tv ** 3)], self.ch[2])
        yi = yU if self.ij[0] == "u" else yV
        yj = yV if self.ij[1] == "v" else yW
        d2 = self.di * self.di * self.dj * self.dj
        return self.pari.ellchangepoint([d2 / (Tv * Tv), d2 * yi * yj / (Tv ** 3)], self.ch[2])

    def run_qc(self):
        pari, p = self.pari, self.p
        U, V, W, R = self.U, self.V, self.W, self.R
        target_idx, per_q = build_cross_targets(
            pari, U, V, W, self.pm, self.Em[1], self.ch[1],
            self.ij, self.Em[2], self.ch[2], p, self.prec,
        )
        pe = p * p
        _Ep, red_pt, ord_Gp, pt_to_kt = self._setup_red_p()
        M1 = math.lcm(pe, ord_Gp[1])
        M2 = math.lcm(pe, ord_Gp[2])

        T_var = pari("T") + pari(f"O(T^{self.terms})")
        pp = pari(p) + padic_zero(pari, p, self.prec + 5)
        pz_p4 = padic_zero(pari, p, self.prec + 4)
        pz_1 = padic_zero(pari, p, 1)
        candidates: set[tuple[int, int, int, int]] = set()
        raw_roots_count = 0

        def process_disk(rho, L1, L2, P1_0_list, P2_0, skip_zero=False):
            nonlocal raw_roots_count
            raw_roots_count += self._process_disk(
                rho, L1, L2, P1_0_list, P2_0, target_idx, pt_to_kt,
                ord_Gp, M1, M2, pe, candidates, skip_zero=skip_zero,
            )

        # 1. Affine disks: T0 in 1..(p-1)//2
        for T0 in range(1, (p - 1) // 2 + 1):
            t2 = (T0 * T0) % p
            sU, sV, sW = (t2 + U * U) % p, (t2 + V * V) % p, (t2 + W * W) % p
            if pari.kronecker(sU, p) != 1 or pari.kronecker(sV, p) != 1:
                continue
            if self.require_yW and pari.kronecker(sW, p) != 1:
                continue
            Tv = pari(T0) + pz_p4 + pp * T_var
            yU0 = pari.sqrt(Tv**2 + U * U)
            yV0 = pari.sqrt(Tv**2 + V * V)
            yW0 = pari.sqrt(Tv**2 + W * W) if self.require_yW else None
            P2m = self._ij_from_T(Tv, yU0, yV0, yW0)
            l2, L2 = self._lam_log_min(2, P2m)
            P2_0 = red_pt(2, [P2m[0].polcoef(0), P2m[1].polcoef(0)])
            for sV_sgn in (1, -1):
                s_ser = (U * (sV_sgn * yV0) - V * yU0) / (W * Tv)
                rhs_ser = (s_ser * s_ser - 1) * (s_ser * s_ser - pari(R * R) / (W * W))
                rhs0 = int(pari.lift(rhs_ser.polcoef(0) + pz_1)) % p
                if pari.kronecker(rhs0, p) != 1:
                    continue
                q_ser = pari.sqrt(rhs_ser)
                P1m = self._pm_from_s_q(s_ser, q_ser)
                s4, L1 = self._s4_lam_log_affine(P1m)
                rho = (s4 - 4 * self.c_ht[1] * L1**2) - (l2 - self.c_ht[2] * L2**2)
                P1_0_a = red_pt(1, [P1m[0].polcoef(0), P1m[1].polcoef(0)])
                P1_0_b_pt = pari.elladd(self.Em[1], [P1m[0].polcoef(0), P1m[1].polcoef(0)], self.T2_pm_m[3])
                P1_0_b = red_pt(1, [P1_0_b_pt[0], P1_0_b_pt[1]])
                process_disk(rho, L1, L2, [P1_0_a, P1_0_b], P2_0, skip_zero=False)

        # 2. Zero disk: T = p * tau (skip trivial root tau = 0)
        Tv = pp * T_var
        yU0 = pari(U) * pari.sqrt(1 + (Tv / U) ** 2)
        yV0 = pari(V) * pari.sqrt(1 + (Tv / V) ** 2)
        yW0 = pari(W) * pari.sqrt(1 + (Tv / W) ** 2) if self.require_yW else None
        P2m = self._ij_from_T(Tv, yU0, yV0, yW0)
        l2_reg, L2 = self._lam_log_formal_pole(2, P2m)
        P2_0 = pari("[0]")

        # Branch 2a: s_U = +s_V => s = O(T), P1m in formal group!
        s_ser = (U * yV0 - V * yU0) / (W * Tv)
        q_ser = (pari(R) / W) * pari.sqrt((1 - s_ser**2) * (1 - (pari(W) / R) ** 2 * s_ser**2))
        Xp_a, Yp_a = self._pm_orig_from_s_q(s_ser, q_ser)
        P1m = pari.ellchangepoint([Xp_a, Yp_a], self.ch[1])
        l1_0_reg, L1 = self._lam_log_formal_pole(1, P1m)
        s4_reg = l1_0_reg
        for k_idx in (1, 2, 3):
            Xq, Yq = self._pm_orig_add_2tors(Xp_a, Yp_a, k_idx)
            Qm = pari.ellchangepoint([Xq, Yq], self.ch[1])
            s4_reg = s4_reg + self._lam_near_2tors_from_pole(Qm, L1)
        rho = (s4_reg - 4 * self.c_ht[1] * L1**2) - (l2_reg - self.c_ht[2] * L2**2)
        P1_0_list = [pari("[0]"), red_pt(1, self.T2_pm_m[3])]
        process_disk(rho, L1, L2, P1_0_list, P2_0, skip_zero=True)

        # Branch 2b: s_U = -s_V => w = 1/s = O(T), P1m_b + T1 in formal group!
        w_ser = (W * Tv) / (-U * yV0 - V * yU0)
        q_w = pari.sqrt((1 - w_ser**2) * (1 - (pari(R) / W) ** 2 * w_ser**2))
        Xp_b = 2 * R * R * w_ser**2 + 2 * R * W * q_w
        Yp_b = (Xp_b**2 - 4 * W * W * R * R) / (2 * R * w_ser)
        # Q_sing = P1_b + T1 is in formal group! Compute directly via exact 2-torsion formula!
        Xq_sing, Yq_sing = self._pm_orig_add_2tors(Xp_b, Yp_b, 1)
        Q_sing_m = pari.ellchangepoint([Xq_sing, Yq_sing], self.ch[1])
        l1_sing_reg, L1_b = self._lam_log_formal_pole(1, Q_sing_m)
        s4_b_reg = l1_sing_reg
        # The other 3 translates are Q_sing + T1 (= P1_b), Q_sing + T2, Q_sing + T3!
        for k_idx in (1, 2, 3):
            Xq, Yq = self._pm_orig_add_2tors(Xq_sing, Yq_sing, k_idx)
            Qm = pari.ellchangepoint([Xq, Yq], self.ch[1])
            s4_b_reg = s4_b_reg + self._lam_near_2tors_from_pole(Qm, L1_b)
        rho_b = (s4_b_reg - 4 * self.c_ht[1] * L1_b**2) - (l2_reg - self.c_ht[2] * L2**2)
        P1_0_list_b = [red_pt(1, self.T2_pm_m[1]), red_pt(1, self.T2_pm_m[2])]
        process_disk(rho_b, L1_b, L2, P1_0_list_b, P2_0, skip_zero=True)

        # 3. Infinity disk: u = 1/T = p * tau (ONLY non-empty if p == 7 mod 8, i.e., 2 is a square mod p!)
        if pari.kronecker(2, p) == 1:
            u = pp * T_var
            rU = pari.sqrt(1 + (U * u) ** 2)
            rV = pari.sqrt(1 + (V * u) ** 2)
            rW = pari.sqrt(1 + (W * u) ** 2) if self.require_yW else None
            if self.ij == "e2b":
                # P_2b at u = 1/T: X = c u^2, Y = c r_U r_V r_W (an affine point (0, c) at u = 0, not torsion)
                c = (U * self.V * W) ** 2
                P2m_inf = pari.ellchangepoint([c * u * u, c * rU * rV * rW], self.ch[2])
                l2_inf, L2_inf = self._lam_log_min(2, P2m_inf)
                P2_0_inf = red_pt(2, pari.ellchangepoint([0, c], self.ch[2]))
            else:
                # P_ij at u = 1/T: X = d_i^2 d_j^2 u^2, Y = d_i^2 d_j^2 r_i r_j u
                ri = rU if self.ij[0] == "u" else rV
                rj = rV if self.ij[1] == "v" else rW
                d2 = self.di * self.di * self.dj * self.dj
                P2m_inf = pari.ellchangepoint([d2 * u * u, d2 * ri * rj * u], self.ch[2])
                l2_inf, L2_inf = self._lam_log_min(2, P2m_inf, m_use=2)
                P2_0_inf = red_pt(2, pari.ellchangepoint([0, 0], self.ch[2]))

            # Two branches at T = inf: sV_sgn in (+1, -1)
            for sV_sgn in (1, -1):
                s_inf = (U * (sV_sgn * rV) - V * rU) / W
                # Check if s_inf^2 - (R/W)^2 vanishes at u=0 (order u^2!)
                diff_R = s_inf * s_inf - pari(R * R) / (W * W)
                if int(pari.valuation(diff_R, "T")) >= 2:
                    # Smooth double zero: q_pm = u * sqrt((s^2 - 1) * (diff_R / u^2))
                    inner = (s_inf * s_inf - 1) * (diff_R / (u * u))
                    if not pari.issquare(inner.polcoef(0)):
                        continue
                    q_inf = u * pari.sqrt(inner)
                else:
                    rad = (s_inf * s_inf - 1) * diff_R
                    if not pari.issquare(rad.polcoef(0)):
                        continue
                    q_inf = pari.sqrt(rad)
                P1m_inf = self._pm_from_s_q(s_inf, q_inf)
                s4_inf, L1_inf = self._s4_lam_log_affine(P1m_inf)
                rho_inf = (s4_inf - 4 * self.c_ht[1] * L1_inf**2) - (l2_inf - self.c_ht[2] * L2_inf**2)
                P1_0_a = red_pt(1, [P1m_inf[0].polcoef(0), P1m_inf[1].polcoef(0)])
                P1_0_b_pt = pari.elladd(self.Em[1], [P1m_inf[0].polcoef(0), P1m_inf[1].polcoef(0)], self.T2_pm_m[3])
                P1_0_b = red_pt(1, [P1_0_b_pt[0], P1_0_b_pt[1]])
                process_disk(rho_inf, L1_inf, L2_inf, [P1_0_a, P1_0_b], P2_0_inf, skip_zero=True)

        return M1, M2, candidates, {"targets": target_idx.total, "raw_roots": raw_roots_count, "per_q": per_q}

    def image_mod_ell(self, ell: int, El) -> set[tuple]:
        """Exact image of nondegenerate C_{U,V,W}(F_ell) (in identity class d_+=1) in E_pm(F_ell) x E_ij(F_ell)."""
        pari = self.pari
        U, V, W, R = self.U, self.V, self.W, self.R
        U2, V2, W2 = (U * U) % ell, (V * V) % ell, (W * W) % ell
        R2_W2 = (R * R * pow(W * W, ell - 2, ell)) % ell
        invW = pow(W % ell, ell - 2, ell)
        inv2R = pow((2 * R) % ell, ell - 2, ell)
        e2b = self.ij == "e2b"
        d2 = (U * V * W) ** 2 % ell if e2b else (self.di * self.di * self.dj * self.dj) % ell

        to_m1 = self._mod_change_map(1, ell)
        to_m2 = self._mod_change_map(2, ell)

        # Precompute square roots mod ell
        sq = {}
        for x in range(ell):
            sq[(x * x) % ell] = x

        pts = set()
        # 1. Affine T in 1..ell-1
        for T in range(1, ell):
            T2 = (T * T) % ell
            rU = sq.get((T2 + U2) % ell)
            if rU is None:
                continue
            rV = sq.get((T2 + V2) % ell)
            if rV is None:
                continue
            if self.require_yW:
                rW = sq.get((T2 + W2) % ell)
                if rW is None:
                    continue
            else:
                rW = 0
            invT = pow(T, ell - 2, ell)
            invT2 = (invT * invT) % ell
            invT3 = (invT2 * invT) % ell
            X2 = (d2 * invT2) % ell
            # Loop over signs of (yU, yV, yW)
            optsU = (0,) if rU == 0 else (rU, ell - rU)
            optsV = (0,) if rV == 0 else (rV, ell - rV)
            optsW = (0,) if (not self.require_yW or rW == 0) else (rW, ell - rW)
            for yU in optsU:
                for yV in optsV:
                    s = ((U * yV - V * yU) * invW * invT) % ell
                    if s == 0:
                        continue  # impossible for good ell and T != 0
                    s2 = (s * s) % ell
                    rhs = ((s2 - 1) * (s2 - R2_W2)) % ell
                    rq = sq.get(rhs)
                    if rq is None:
                        continue
                    invs2 = pow(s2, ell - 2, ell)
                    optsQ = (0,) if rq == 0 else (rq, ell - rq)
                    pm_pts = []
                    for qv in optsQ:
                        X1 = ((2 * R * R + 2 * R * W * qv) * invs2) % ell
                        Y1 = (s * (X1 * X1 - 4 * W * W * R * R) * inv2R) % ell
                        pm_pts.append(to_m1(X1, Y1))
                    for yW in optsW:
                        if e2b:
                            Y2 = (d2 * yU * yV * yW * invT3) % ell
                        else:
                            yi = yU if self.ij[0] == "u" else yV
                            yj = yV if self.ij[1] == "v" else yW
                            Y2 = (d2 * yi * yj * invT3) % ell
                        P2 = to_m2(X2, Y2)
                        for P1 in pm_pts:
                            pts.add((P1, P2))

        # 2. T = 0 mod ell: P_ij -> O, P_pm -> E_pm[2]
        P2_O = pari("[0]")
        for Tk in self.T2_pm_m:
            pts.add((pari(reduce_point(pari, Tk, ell)), P2_O))

        # 3. T = inf mod ell (only if 2 is a square mod ell!)
        if pari.kronecker(2, ell) == 1:
            # P_ij -> (0, 0); P_2b -> (0, +-c) (both signs kept: a superset of the image is sound)
            P2_infs = [to_m2(0, d2), to_m2(0, (-d2) % ell)] if e2b else [to_m2(0, 0)]
            # s = +- (U +- V)/W:
            # s = +- R'/W -> rhs = 8 U^2 V^2 / W^4
            Rp = self.Rp
            for sgn_s in (1, -1):
                s = (sgn_s * Rp * invW) % ell
                s2 = (s * s) % ell
                rhs = ((s2 - 1) * (s2 - R2_W2)) % ell
                rq = sq.get(rhs)
                if rq is not None:
                    invs2 = pow(s2, ell - 2, ell)
                    for qv in ((0,) if rq == 0 else (rq, ell - rq)):
                        X1 = ((2 * R * R + 2 * R * W * qv) * invs2) % ell
                        Y1 = (s * (X1 * X1 - 4 * W * W * R * R) * inv2R) % ell
                        for P2_inf in P2_infs:
                            pts.add((to_m1(X1, Y1), P2_inf))
                # s = +- R/W -> q = 0 -> X1 = 2 W^2, Y1 = +- 2 W (W^2 - R^2) (4-torsion!)
                s_b = (sgn_s * R * invW) % ell
                X1 = (2 * W * W) % ell
                Y1 = (s_b * (X1 * X1 - 4 * W * W * R * R) * inv2R) % ell
                for P2_inf in P2_infs:
                    pts.add((to_m1(X1, Y1), P2_inf))
        return pts

    def solve(self, max_ell: int = 4000, max_primes: int = 60):
        mode = "cross_2b" if self.ij == "e2b" else "cross"
        return self._solve_common(mode, f"{self.pm}_{self.ij}", max_ell=max_ell, max_primes=max_primes)


class DualT2QC(_BasePoleQC):
    """Unconditional pole-at-T=0 QC pairing E_ij (uv/uw/vw) with E_2b on C_{U,V,W}."""

    def __init__(self, pari, U: int, V: int, W: int, ij: str, p: int,
                 prec: int = 14, terms: int = 18, sat_B: int = 100, gens=None):
        self.ij = ij
        self.di, self.dj = _side_pair(U, V, W, ij)
        E1o, E1m, ch1 = ij_curve(pari, U, V, W, ij)
        E2o, E2m, ch2 = e2b_curve(pari, U, V, W)
        super().__init__(pari, U, V, W, E1o, E1m, ch1, E2o, E2m, ch2, p,
                         prec=prec, terms=terms, sat_B=sat_B, gens=gens)

    def _p1_from_T(self, Tv, yU, yV, yW):
        yi = yU if self.ij[0] == "u" else yV
        yj = yV if self.ij[1] == "v" else yW
        d2 = self.di * self.di * self.dj * self.dj
        return self.pari.ellchangepoint([d2 / (Tv * Tv), d2 * yi * yj / (Tv ** 3)], self.ch[1])

    def _p2_from_T(self, Tv, yU, yV, yW):
        c2 = (self.U * self.V * self.W) ** 2
        return self.pari.ellchangepoint([c2 / (Tv * Tv), c2 * yU * yV * yW / (Tv ** 3)], self.ch[2])

    def run_qc(self):
        pari, p = self.pari, self.p
        U, V, W = self.U, self.V, self.W
        target_idx, per_q = build_dual_t2_targets(
            pari, U, V, W, self.ij, self.Em[1], self.ch[1],
            self.Em[2], self.ch[2], p, self.prec,
        )
        pe = p * p
        _Ep, red_pt, ord_Gp, pt_to_kt = self._setup_red_p()
        M1 = math.lcm(pe, ord_Gp[1])
        M2 = math.lcm(pe, ord_Gp[2])

        T_var = pari("T") + pari(f"O(T^{self.terms})")
        pp = pari(p) + padic_zero(pari, p, self.prec + 5)
        pz_p4 = padic_zero(pari, p, self.prec + 4)
        candidates: set[tuple[int, int, int, int]] = set()
        raw_roots_count = 0

        def process_disk(rho, L1, L2, P1_0, P2_0, skip_zero=False):
            nonlocal raw_roots_count
            raw_roots_count += self._process_disk(
                rho, L1, L2, [P1_0], P2_0, target_idx, pt_to_kt,
                ord_Gp, M1, M2, pe, candidates, skip_zero=skip_zero,
            )

        # 1. Affine disks: T0 in 1..(p-1)//2
        for T0 in range(1, (p - 1) // 2 + 1):
            t2 = (T0 * T0) % p
            if (pari.kronecker((t2 + U * U) % p, p) != 1
                    or pari.kronecker((t2 + V * V) % p, p) != 1
                    or pari.kronecker((t2 + W * W) % p, p) != 1):
                continue
            Tv = pari(T0) + pz_p4 + pp * T_var
            yU, yV, yW = pari.sqrt(Tv**2 + U * U), pari.sqrt(Tv**2 + V * V), pari.sqrt(Tv**2 + W * W)
            P1m = self._p1_from_T(Tv, yU, yV, yW)
            P2m = self._p2_from_T(Tv, yU, yV, yW)
            l1, L1 = self._lam_log_min(1, P1m)
            l2, L2 = self._lam_log_min(2, P2m)
            rho = (l1 - self.c_ht[1] * L1**2) - (l2 - self.c_ht[2] * L2**2)
            P1_0 = red_pt(1, [P1m[0].polcoef(0), P1m[1].polcoef(0)])
            P2_0 = red_pt(2, [P2m[0].polcoef(0), P2m[1].polcoef(0)])
            process_disk(rho, L1, L2, P1_0, P2_0, skip_zero=False)

        # 2. Zero disk: T = p * tau (both in formal group, -2*log(T) cancels!)
        Tv = pp * T_var
        yU = pari(U) * pari.sqrt(1 + (Tv / U) ** 2)
        yV = pari(V) * pari.sqrt(1 + (Tv / V) ** 2)
        yW = pari(W) * pari.sqrt(1 + (Tv / W) ** 2)
        P1m = self._p1_from_T(Tv, yU, yV, yW)
        P2m = self._p2_from_T(Tv, yU, yV, yW)
        l1_reg, L1 = self._lam_log_formal_pole(1, P1m)
        l2_reg, L2 = self._lam_log_formal_pole(2, P2m)
        rho = (l1_reg - self.c_ht[1] * L1**2) - (l2_reg - self.c_ht[2] * L2**2)
        process_disk(rho, L1, L2, pari("[0]"), pari("[0]"), skip_zero=True)

        # 3. Infinity disk: u = 1/T = p * tau
        u = pp * T_var
        rU, rV, rW = pari.sqrt(1 + (U * u) ** 2), pari.sqrt(1 + (V * u) ** 2), pari.sqrt(1 + (W * u) ** 2)
        ri = rU if self.ij[0] == "u" else rV
        rj = rV if self.ij[1] == "v" else rW
        d2 = self.di * self.di * self.dj * self.dj
        c2 = (U * V * W) ** 2
        P1m_inf = pari.ellchangepoint([d2 * u * u, d2 * ri * rj * u], self.ch[1])
        P2m_inf = pari.ellchangepoint([c2 * u * u, c2 * rU * rV * rW], self.ch[2])
        l1_inf, L1_inf = self._lam_log_min(1, P1m_inf, m_use=2)
        l2_inf, L2_inf = self._lam_log_min(2, P2m_inf)
        rho_inf = (l1_inf - self.c_ht[1] * L1_inf**2) - (l2_inf - self.c_ht[2] * L2_inf**2)
        P1_0_inf = red_pt(1, pari.ellchangepoint([0, 0], self.ch[1]))
        P2_0_inf = red_pt(2, pari.ellchangepoint([0, c2], self.ch[2]))
        process_disk(rho_inf, L1_inf, L2_inf, P1_0_inf, P2_0_inf, skip_zero=True)

        return M1, M2, candidates, {"targets": target_idx.total, "raw_roots": raw_roots_count, "per_q": per_q}

    def image_mod_ell(self, ell: int, El) -> set[tuple]:
        pari = self.pari
        U, V, W = self.U, self.V, self.W
        U2, V2, W2 = (U * U) % ell, (V * V) % ell, (W * W) % ell
        d2 = (self.di * self.di * self.dj * self.dj) % ell
        c2 = pow((U * V * W) % ell, 2, ell)
        to_m1 = self._mod_change_map(1, ell)
        to_m2 = self._mod_change_map(2, ell)

        sq = {}
        for x in range(ell):
            sq[(x * x) % ell] = x

        pts = set()
        for T in range(1, ell):
            T2 = (T * T) % ell
            rU, rV, rW = sq.get((T2 + U2) % ell), sq.get((T2 + V2) % ell), sq.get((T2 + W2) % ell)
            if rU is None or rV is None or rW is None:
                continue
            invT = pow(T, ell - 2, ell)
            invT2 = (invT * invT) % ell
            invT3 = (invT2 * invT) % ell
            X1, X2 = (d2 * invT2) % ell, (c2 * invT2) % ell
            ri = rU if self.ij[0] == "u" else rV
            rj = rV if self.ij[1] == "v" else rW
            Y1 = (d2 * ri * rj * invT3) % ell
            Y2 = (c2 * rU * rV * rW * invT3) % ell
            for s1 in (1, -1):
                P1 = to_m1(X1, (s1 * Y1) % ell)
                for s2 in (1, -1):
                    P2 = to_m2(X2, (s2 * Y2) % ell)
                    pts.add((P1, P2))
        # T = 0: (O, O)
        pts.add((pari("[0]"), pari("[0]")))
        # T = inf: P1 -> (0, 0), P2 -> (0, +-c2)
        P1_inf = to_m1(0, 0)
        pts.add((P1_inf, to_m2(0, c2)))
        pts.add((P1_inf, to_m2(0, (-c2) % ell)))
        return pts

    def solve(self, max_ell: int = 4000, max_primes: int = 60):
        return self._solve_common("dual_t2", f"{self.ij}_e2b", max_ell=max_ell, max_primes=max_primes)


def evaluate_fiber(job: tuple[int, int], max_effort: int = 3, sat_B: int = 100,
                   prec: int = 14, terms: int = 18, max_targets: int = 100000) -> dict:
    """Attempt DualT2QC (unconditional) and CrossQC (guarded by other_classes == 0),
    ordering candidate (mode, pair, p) runs by smallest estimated work (tot / p) first."""
    m, n = job
    U, V, W = sides(m, n)
    pari = new_pari()
    t0 = time.time()

    cache: dict[str, tuple] = {}

    def get_gen(name: str):
        if name in cache:
            return cache[name]
        if name in ("e_plus", "e_minus"):
            Eo, Em, ch, _, _ = pm_curve(pari, U, V, W, name)
        elif name in ("uv", "uw", "vw"):
            Eo, Em, ch = ij_curve(pari, U, V, W, name)
        elif name == "e2b":
            Eo, Em, ch = e2b_curve(pari, U, V, W)
        else:
            raise ValueError(name)
        u, G, eff = find_saturated_generator(pari, Em, max_effort=max_effort, sat_B=sat_B)
        cache[name] = (Eo, Em, ch, u, G, eff)
        return cache[name]

    candidates: list[tuple[float, str, tuple, int, object, object, int]] = []

    # 1. Collect DualT2QC candidates (prefer slightly since unconditional)
    for ij, _ in DUAL_T2_PAIRS:
        _, Em1, ch1, u1, G1, eff1 = get_gen(ij)
        if u1 != 1 or G1 is None:
            continue
        _, Em2, ch2, u2, G2, eff2 = get_gen("e2b")
        if u2 != 1 or G2 is None:
            continue
        primes = choose_good_primes(pari, U, V, W, Em1, Em2, limit=sat_B, count=5)
        for p in primes:
            if _max_prime_factor(pari, int(pari.ellcard(Em1, p))) >= sat_B or _max_prime_factor(pari, int(pari.ellcard(Em2, p))) >= sat_B:
                continue
            per_q = build_dual_t2_per_q(pari, U, V, W, ij, Em1, ch1, Em2, ch2, p)
            tot = math.prod(len(w) for _, w in per_q) if per_q else 1
            if tot <= max_targets:
                candidates.append((tot / p, "dual_t2", (ij,), p, G1, G2, max(eff1, eff2)))

    # 2. Collect CrossQC candidates
    for pm, ij in CROSS_PAIRS:
        _, Em1, ch1, u1, G1, eff1 = get_gen(pm)
        if u1 != 1 or G1 is None:
            continue
        _, Em2, ch2, u2, G2, eff2 = get_gen(ij)
        if u2 != 1 or G2 is None:
            continue
        primes = choose_good_primes(pari, U, V, W, Em1, Em2, limit=sat_B, count=5, prefer_mod8_3=True)
        for p in primes:
            if _max_prime_factor(pari, int(pari.ellcard(Em1, p))) >= sat_B or _max_prime_factor(pari, int(pari.ellcard(Em2, p))) >= sat_B:
                continue
            per_q = build_cross_per_q(pari, U, V, W, pm, Em1, ch1, ij, Em2, ch2, p)
            tot = math.prod(len(w) for _, w in per_q) if per_q else 1
            if tot <= max_targets:
                # Slight bonus for p == 3 mod 8 (empty infinity disk)
                score = (tot / p) * (0.85 if p % 8 == 3 else 1.0)
                candidates.append((score, "cross", (pm, ij), p, G1, G2, max(eff1, eff2)))

    candidates.sort(key=lambda x: x[0])
    # Try up to 4 fastest (mode, pair, p) combinations
    for _, mode, pair_info, p, G1, G2, eff in candidates[:4]:
        try:
            if mode == "dual_t2":
                (ij,) = pair_info
                qc = DualT2QC(pari, U, V, W, ij, p, prec=prec, terms=terms, sat_B=sat_B, gens={1: G1, 2: G2})
                res = qc.solve()
                if res["excluded"]:
                    res.pop("survivors", None)
                    return {"m": m, "n": n, "effort": eff, "note": "dual_t2_excluded", **res}
            else:
                pm, ij = pair_info
                qc = CrossQC(pari, U, V, W, pm, ij, p, prec=prec, terms=terms, sat_B=sat_B, gens={1: G1, 2: G2})
                res = qc.solve()
                if res["excluded"]:
                    res.pop("survivors", None)
                    return {"m": m, "n": n, "effort": eff, "note": "cross_qc_excluded", **res}
        except Exception:
            LOG.exception("cross_qc: effort %s failed on fiber (%s, %s); trying the next effort", eff, m, n)
            continue

    return {
        "m": m, "n": n, "mode": "", "pair": "", "p": 0, "prec": prec, "terms": terms,
        "sat_B": sat_B, "effort": max_effort, "targets": 0, "raw_roots": 0, "init_surv": 0,
        "final_M1": 0, "final_M2": 0, "final_surv": -1, "sieve_primes": "",
        "seconds": round(time.time() - t0, 2), "excluded": False, "note": "no_pair_excluded",
    }


def main() -> None:
    from fiber_curves import (
        add_run_control_args,
        apply_common_filters,
        default_processes,
        parse_args_with_config,
        run_control_kwargs,
    )

    ap = argparse.ArgumentParser(description="Pole-at-T=0 CrossQC + DualT2QC census.")
    ap.add_argument("fibers_csv", help="CSV file with m,n columns")
    ap.add_argument("out_csv", help="Output CSV path (resumable)")
    ap.add_argument("--processes", type=int, default=0,
                    help="worker count (0 = auto from CPU and available RAM)")
    ap.add_argument("--max-effort", type=int, default=3)
    ap.add_argument("--sat-B", type=int, default=100)
    ap.add_argument("--max-targets", type=int, default=100000)
    ap.add_argument("--timeout", "--deadline", dest="timeout", type=int, default=180,
                    help="per-job deadline in seconds (default: 180)")
    ap.add_argument("--open", dest="open_csv", default=None,
                    help="keep only fibers listed as open in this (m,n) or fiber_status CSV")
    ap.add_argument("--memory-gb", type=float, default=None,
                    help="limit concurrent jobs by estimated RAM (~1.0 GB per worker)")
    ap.add_argument("--skip-settled", action="store_true",
                    help="skip fibers already marked excluded=True in out_csv")
    ap.add_argument("--cheapest-first", action="store_true",
                    help="sort fibers by v2(2*m*n) then m^2+n^2 (lowest open rate first)")
    ap.add_argument(
        "--max-consecutive-failures",
        "--max-failures-in-a-row",
        dest="max_failures_in_a_row",
        type=int,
        default=10,
        help="abort after this many consecutive failures/timeouts (default: 10)",
    )
    add_run_control_args(ap)
    args = parse_args_with_config(ap)
    jobs = apply_common_filters(
        read_fibers(args.fibers_csv),
        open_csv=args.open_csv, m_range=args.m_range, limit=args.limit,
    )
    if args.skip_settled:
        from pathlib import Path as _Path
        if _Path(args.out_csv).exists():
            import csv as _csv
            with open(args.out_csv, newline="") as _f:
                _done = {(int(r["m"]), int(r["n"])) for r in _csv.DictReader(_f) if r.get("excluded") == "True"}
            jobs = [j for j in jobs if j not in _done]
    if args.cheapest_first:
        from qc_eval import cheapest_first_key
        jobs.sort(key=cheapest_first_key)

    def _on_timeout(job, outcome="timeout"):
        return {
            "m": job[0], "n": job[1], "mode": "", "pair": "", "p": 0, "prec": 14, "terms": 18,
            "sat_B": args.sat_B, "effort": args.max_effort, "targets": 0, "raw_roots": 0,
            "init_surv": 0, "final_M1": 0, "final_M2": 0, "final_surv": -1, "sieve_primes": "",
            "seconds": float(args.timeout), "excluded": False, "note": str(outcome),
        }

    weight = (lambda _j: 1.0) if args.memory_gb else None
    run_resumable(
        jobs, ("m", "n"),
        partial(evaluate_fiber, max_effort=args.max_effort, sat_B=args.sat_B, max_targets=args.max_targets),
        args.out_csv, FIELDS,
        processes=default_processes(args.processes, mem_per_worker_gb=1.0),
        deadline=args.timeout, on_timeout=_on_timeout, progress=5,
        weight=weight, capacity=args.memory_gb,
        max_failures_in_a_row=args.max_failures_in_a_row,
        **run_control_kwargs(args),
    )


if __name__ == "__main__":
    main()
