"""Covering-class exclusion census on primitive Pythagorean fibers (m, n).

Mathematics (docs/math/covering-exclusions.md; Stoll [stoll2019]; Cipollini [cipollini2026]):

For a fiber (m, n) with U = m^2 - n^2, V = 2mn, W = m^2 + n^2 (U^2 + V^2 = W^2), any positive
perfect cuboid specialization gives a finite nonzero rational point (T, y_U, y_V, y_W) on
    C_{U,V,W}: y_U^2 = T^2 + U^2,  y_V^2 = T^2 + V^2,  y_W^2 = T^2 + W^2.

1. Five-curve 2-Selmer + good-prime sieve (PARI-free, exact over Q and F_p):
   Explicit rational half-points Q_UV, Q_UW, Q_VW, Q_A, Q_B on the five split elliptic quotients
       E_UV: Y^2 = X(X + U^2)(X + V^2),    E_UW: Y^2 = X(X + U^2)(X + W^2),
       E_VW: Y^2 = X(X + V^2)(X + W^2),    E_A:  Y^2 = (X + U^2)(X + V^2)(X + W^2),
       E_B:  Y^2 = X(X + U^4)(X + V^4)
   satisfy five exact F_2-affine cross-curve relations and positivity at R. Intersecting the
   five exact positive-witness 2-Selmer spaces (src/descent_cert.py) with those relations and
   with the exact local image delta_p(C_{U,V,W}(Q_p)) at good odd primes p not dividing
   2*U*V*W*(U^2 - V^2) yields a conservative finite survivor set of global covering classes.

2. Uniform infinity-class elimination:
   Any surviving class with d_inf = sqfree(2*U*V*delta_1(Q_B)) = 1 lifts over Q(i) to a point
   mu = (y_W + T)/(U + i*V) on the fixed CM curve E_0: w^2 = mu^4 - 1 (isomorphic to y^2 = x^3 - x).
   Since rk E_0(Q(i)) = 0 and |E_0(Q(i))| = 8 with mu in {0, inf, +-1, +-i}, no finite real T
   can lie in this class.

3. Identity-class elimination via E_+, E_-, E_tr:
   Any surviving class with d_+ = sqfree(2*delta_3(Q_A)) = 1 maps to non-Weierstrass points on
   both cross-covers C_pm: Y^2 = (s^2 - 1)(s^2 - ((U +- V)/W)^2), isomorphic over Q to
       E_pm: y^2 = (x - 2W(U +- V))(x + 2W(U +- V))(x - (W^2 + (U +- V)^2)).
   When rk E_pm(Q) = 0 and |E_pm(Q)_tors| = 8, all 8 torsion points map to degenerate values
   s in {0, inf, +-1, +-(U +- V)/W}.
   Moreover, any surviving class with delta_1(Q_B) = 1 maps over Q(i) to a point P_tr on
       E_tr: y^2 = (x + 8)(x - (8 - 8k))(x - (8 + 8k))  (k = W^2 / (U*V))
           ==_Q  Y^2 = X(X + d*(U - V)^2)(X - d*(U + V)^2),   d = sqfree(2*U*V).
   Both the Galois trace P_tr + P_tr_bar in E_tr(Q) and the Galois anti-trace
   phi(P_tr - P_tr_bar) in E_tr^{(-1)}(Q) (where E_tr^{(-1)}: Y^2 = X(X - d*(U - V)^2)(X + d*(U + V)^2))
   reduce, whenever rank == 0 and torsion == 4, to x_bar = x(P_tr + T) for T in E_tr[2](Q),
   whose four cases force either T = 0, a sign contradiction, or mn(m^2 - n^2) = square
   (excluded by Fermat's right-triangle theorem).

Output: one CSV row per input fiber, written as computed; an interrupted run resumes.

    PYTHONPATH=src python3 src/covering_census.py fibers.csv out.csv
"""
from __future__ import annotations

import argparse
import csv
from functools import partial

from descent_cert import (
    _build_selmer_matrix,
    _squarefree_part,
    certify_isogeny_graph_2selmer,
    find_local_image_witnesses,
    legendre,
    prime_factors,
    tonelli_shanks,
)
from fiber_curves import new_pari, rank_bounds, read_fibers, run_resumable, sides

TIMEOUT_S = 60
GOOD_PRIMES_LIMIT = 30
EXPECTED_TORSION = {"e_plus": 8, "e_minus": 8, "e_tr": 4, "e_tr_m1": 4}
COVERING_CURVES = ("e_plus", "e_minus", "e_tr", "e_tr_m1")

FIELDS = [
    "m",
    "n",
    "selmer_dim",
    "good_primes_used",
    "survivors",
    "id_classes",
    "inf_classes",
    "other_classes",
    "e_plus_torsion",
    "e_plus_pf_rank0",
    "e_plus_iso_size",
    "e_plus_iso_upper",
    "e_plus_rank0",
    "e_minus_torsion",
    "e_minus_pf_rank0",
    "e_minus_iso_size",
    "e_minus_iso_upper",
    "e_minus_rank0",
    "e_tr_torsion",
    "e_tr_pf_rank0",
    "e_tr_iso_size",
    "e_tr_iso_upper",
    "e_tr_rank0",
    "e_tr_m1_torsion",
    "e_tr_m1_pf_rank0",
    "e_tr_m1_iso_size",
    "e_tr_m1_iso_upper",
    "e_tr_m1_rank0",
    "excluded_by",
    "excluded",
]


def _f2_affine_solutions(eqs: list[tuple[int, int]], ncols: int) -> tuple[int, list[int]] | None:
    """Solve A x = b over F_2 where eqs is [(row_bitmask, rhs_bit)]."""
    pivots: dict[int, tuple[int, int]] = {}
    for mask, rhs in eqs:
        x, r = mask, rhs & 1
        while x:
            lsb = x & -x
            col = lsb.bit_length() - 1
            if col in pivots:
                pm, pr = pivots[col]
                x ^= pm
                r ^= pr
            else:
                pivots[col] = (x, r)
                break
        if x == 0 and r == 1:
            return None
    for c in sorted(pivots.keys(), reverse=True):
        pm, pr = pivots[c]
        for c2 in list(pivots.keys()):
            if c2 != c:
                m2, r2 = pivots[c2]
                if (m2 >> c) & 1:
                    pivots[c2] = (m2 ^ pm, r2 ^ pr)
    part = 0
    for pc, (_, pr) in pivots.items():
        if pr:
            part |= 1 << pc
    free_cols = [c for c in range(ncols) if c not in pivots]
    basis = []
    for fc in free_cols:
        vec = 1 << fc
        for pc, (pm, _) in pivots.items():
            if (pm >> fc) & 1:
                vec |= 1 << pc
        basis.append(vec)
    return part, basis


def _int_to_bits(val: int, gens: list[int]) -> list[int]:
    sf = _squarefree_part(val)
    bits = [0] * len(gens)
    if sf < 0:
        bits[0] = 1
        sf = -sf
    for i in range(1, len(gens)):
        if sf % gens[i] == 0:
            bits[i] = 1
            sf //= gens[i]
    if sf != 1:
        raise ValueError(f"Prime factor {sf} of {val} not in generator basis {gens}")
    return bits


def _bits_to_int(bits: list[int], gens: list[int]) -> int:
    val = 1
    for b, g in zip(bits, gens):
        if b:
            val *= g
    return val


def _is_small_odd_prime(p: int) -> bool:
    if p < 3 or p % 2 == 0:
        return False
    d = 3
    while d * d <= p:
        if p % d == 0:
            return False
        d += 2
    return True


def good_prime_image(U: int, V: int, W: int, p: int) -> set[tuple[int, ...]]:
    """Exact local image delta_p(C_{U,V,W}(Q_p)) in F_2^10 for odd good prime p nmid 2UVW(U^2-V^2).

    Covers all three exhaustive cases for T in Q_p:
      1. v_p(T) = 0 (finite nonzero T mod p, including branch points where y_i = 0 mod p);
      2. v_p(T) > 0 (reduces to T = 0 mod p, exact leading T^2 terms when c_ij vanishes mod p);
      3. v_p(T) < 0 (reduces to T = inf, exact leading 1/T terms where 1/T^2 cancels cleanly).
    """
    seen: set[tuple[int, ...]] = set()

    def leg_bit(val: int) -> int:
        r = val % p
        if r == 0:
            raise AssertionError(f"Unexpected zero residue mod {p}")
        return 0 if legendre(r, p) == 1 else 1

    U2, V2, W2 = (U * U) % p, (V * V) % p, (W * W) % p
    for T in range(1, p):
        T2 = (T * T) % p
        sU = (T2 + U2) % p
        if sU != 0 and legendre(sU, p) != 1:
            continue
        sV = (T2 + V2) % p
        if sV != 0 and legendre(sV, p) != 1:
            continue
        sW = (T2 + W2) % p
        if sW != 0 and legendre(sW, p) != 1:
            continue
        rU = 0 if sU == 0 else tonelli_shanks(sU, p)
        rV = 0 if sV == 0 else tonelli_shanks(sV, p)
        rW = 0 if sW == 0 else tonelli_shanks(sW, p)
        optsU = (0,) if rU == 0 else (rU, p - rU)
        optsV = (0,) if rV == 0 else (rV, p - rV)
        optsW = (0,) if rW == 0 else (rW, p - rW)
        for yU in optsU:
            a1 = (T + yU) % p
            for yV in optsV:
                a2 = (T + yV) % p
                b12 = (yU + yV) % p
                c12 = (U * yV + V * yU) % p
                for yW in optsW:
                    a3 = (T + yW) % p
                    b13 = (yU + yW) % p
                    b23 = (yV + yW) % p
                    c13 = (U * yW + W * yU) % p
                    c23 = (V * yW + W * yV) % p
                    seen.add((
                        leg_bit(a1 * a2),
                        leg_bit(a1 * b12),
                        leg_bit(a1 * a3),
                        leg_bit(a1 * b13),
                        leg_bit(a2 * a3),
                        leg_bit(a2 * b23),
                        leg_bit(b12 * b13),
                        leg_bit(b12 * b23),
                        leg_bit(U * V * c13 * c23),
                        leg_bit(U * W * c23 * c12),
                    ))

    # Case 2: v_p(T) > 0 (reduces to T = 0 mod p)
    for sU in (1, -1):
        for sV in (1, -1):
            for sW in (1, -1):
                yU, yV, yW = sU * U, sV * V, sW * W
                a1, a2, a3 = yU, yV, yW
                b12, b13, b23 = yU + yV, yU + yW, yV + yW
                c12 = (V * yU + U * yV) if sU == sV else sU * 2 * U * V * (V * V - U * U)
                c13 = (W * yU + U * yW) if sU == sW else sU * 2 * U * W
                c23 = (W * yV + V * yW) if sV == sW else sV * 2 * V * W
                vals = (
                    a1 * a2, a1 * b12, a1 * a3, a1 * b13, a2 * a3, a2 * b23,
                    b12 * b13, b12 * b23, U * V * c13 * c23, U * W * c23 * c12,
                )
                seen.add(tuple(leg_bit(x) for x in vals))

    # Case 3: v_p(T) < 0 (reduces to T = inf; uniformizer squares cancel in all 10 products)
    for sU in (1, -1):
        for sV in (1, -1):
            for sW in (1, -1):
                a1 = 2 if sU == 1 else -2
                a2 = 2 if sV == 1 else -2
                a3 = 2 if sW == 1 else -2
                b12 = (2 * sU) if sU == sV else sU * 2 * (U * U - V * V)
                b13 = (2 * sU) if sU == sW else sU * 2 * (U * U - W * W)
                b23 = (2 * sV) if sV == sW else sV * 2 * (V * V - W * W)
                c12 = U * sV + V * sU
                c13 = U * sW + W * sU
                c23 = V * sW + W * sV
                vals = (
                    a1 * a2, a1 * b12, a1 * a3, a1 * b13, a2 * a3, a2 * b23,
                    b12 * b13, b12 * b23, U * V * c13 * c23, U * W * c23 * c12,
                )
                seen.add(tuple(leg_bit(x) for x in vals))
    return seen


def verify_covering_classes(m: int, n: int, good_primes_limit: int = GOOD_PRIMES_LIMIT) -> dict:
    """PARI-free 5-curve 2-Selmer coupling + good-prime sieve on C_{U,V,W}.

    Returns a dictionary summarizing the exact affine Selmer dimension, good primes applied,
    and survivor classification into:
      - id_classes:    d_+ = sqfree(2*delta_3(Q_A)) == 1 AND delta_1(Q_B) == 1
      - inf_classes:   d_inf = sqfree(2*U*V*delta_1(Q_B)) == 1
      - other_classes: any class outside those two (must be 0 to conclude covering exclusion)
    """
    U, V, W = sides(m, n)
    curve_specs = (
        (0, -U * U, -V * V),
        (0, -U * U, -W * W),
        (0, -V * V, -W * W),
        (-U * U, -V * V, -W * W),
        (0, -(U ** 4), -(V ** 4)),
    )
    odd_set: set[int] = set()
    for x in (U, V, W, abs(U - V), U + V, U + W, V + W):
        for p in prime_factors(x):
            if p > 2:
                odd_set.add(p)
    odd_primes = sorted(odd_set)
    gens = [-1, 2] + odd_primes
    ng = len(gens)
    ncols = 10 * ng
    eqs: list[tuple[int, int]] = []

    for c_idx, (e1, e2, e3) in enumerate(curve_specs):
        d12, d13, d23 = e2 - e1, e3 - e1, e3 - e2
        c_odd = sorted({p for d in (d12, d13, d23) for p in prime_factors(abs(d)) if p > 2})
        c_gens = [-1, 2] + c_odd
        c_ng = len(c_gens)
        local_vecs = {}
        for p in [0, 2] + c_odd:
            _, vecs = find_local_image_witnesses(e1, e2, e3, p)
            local_vecs[p] = vecs
        _, rows = _build_selmer_matrix(e1, e2, e3, c_odd, local_vecs)
        g_map = [gens.index(g) for g in c_gens]
        for row in rows:
            mask = 0
            for idx_c in range(c_ng):
                g_glob = g_map[idx_c]
                if row[idx_c]:
                    mask |= 1 << ((2 * c_idx) * ng + g_glob)
                if row[c_ng + idx_c]:
                    mask |= 1 << ((2 * c_idx + 1) * ng + g_glob)
            if mask:
                eqs.append((mask, 0))
        c_odd_set = set(c_odd)
        for g_glob, gval in enumerate(gens):
            if gval > 2 and gval not in c_odd_set:
                eqs.append((1 << ((2 * c_idx) * ng + g_glob), 0))
                eqs.append((1 << ((2 * c_idx + 1) * ng + g_glob), 0))
        # Positivity at R: for positive (T, y_U, y_V, y_W), all half-point coordinates are > 0.
        eqs.append((1 << ((2 * c_idx) * ng + 0), 0))
        eqs.append((1 << ((2 * c_idx + 1) * ng + 0), 0))

    def add_vec_eq(terms: list[tuple[int, int]], const_val: int = 1) -> None:
        cbits = _int_to_bits(const_val, gens)
        for g in range(ng):
            mask = 0
            for c_idx, coord in terms:
                if coord == 0:
                    mask ^= 1 << ((2 * c_idx) * ng + g)
                elif coord == 1:
                    mask ^= 1 << ((2 * c_idx + 1) * ng + g)
                else:
                    mask ^= 1 << ((2 * c_idx) * ng + g)
                    mask ^= 1 << ((2 * c_idx + 1) * ng + g)
            eqs.append((mask, cbits[g]))

    add_vec_eq([(0, 0), (1, 0), (2, 0)], 1)
    add_vec_eq([(0, 1), (1, 1), (3, 0)], 1)
    add_vec_eq([(0, 2), (2, 1), (3, 1)], 1)
    add_vec_eq([(4, 0), (1, 1), (2, 1)], 2 * U * V)
    add_vec_eq([(4, 1), (0, 1), (2, 2)], U * W * (U + V) * (V + W))

    sol = _f2_affine_solutions(eqs, ncols)
    if sol is None:
        raise RuntimeError(f"Empty 5-curve Selmer space on ({m},{n}); boundary points must survive")
    part, basis = sol
    survivors: list[tuple[int, ...]] = []
    for mask_b in range(1 << len(basis)):
        v = part
        for j, bvec in enumerate(basis):
            if (mask_b >> j) & 1:
                v ^= bvec
        vals10 = tuple(
            _bits_to_int([(v >> (slot * ng + g)) & 1 for g in range(ng)], gens)
            for slot in range(10)
        )
        survivors.append(vals10)

    bad = odd_set | {2}
    p = 3
    primes_used: list[int] = []
    while len(primes_used) < good_primes_limit and len(survivors) > 2:
        if p not in bad and _is_small_odd_prime(p):
            img = good_prime_image(U, V, W, p)
            survivors = [
                s for s in survivors
                if tuple(0 if legendre(x % p, p) == 1 else 1 for x in s) in img
            ]
            primes_used.append(p)
        p += 2

    id_classes = inf_classes = other_classes = 0
    for s in survivors:
        d3A = _squarefree_part(s[6] * s[7])
        d1B = s[8]
        d_plus = _squarefree_part(2 * d3A)
        d_inf = _squarefree_part(2 * U * V * d1B)
        if d_plus == 1 and d1B == 1:
            id_classes += 1
        elif d_inf == 1:
            inf_classes += 1
        else:
            other_classes += 1

    return {
        "selmer_dim": len(basis),
        "good_primes_used": primes_used,
        "survivors": len(survivors),
        "id_classes": id_classes,
        "inf_classes": inf_classes,
        "other_classes": other_classes,
    }


def covering_curve_roots(m: int, n: int, name: str) -> tuple[int, int, int]:
    """Integer roots (e1, e2, e3) of Y^2 = (X - e1)(X - e2)(X - e3) for E_+, E_-, E_tr, or E_tr^{(-1)}."""
    U, V, W = sides(m, n)
    if name == "e_plus":
        R = U + V
        return (2 * W * R, -2 * W * R, W * W + R * R)
    if name == "e_minus":
        R = U - V
        return (2 * W * R, -2 * W * R, W * W + R * R)
    if name == "e_tr":
        d = _squarefree_part(2 * U * V)
        return (0, -d * ((U - V) ** 2), d * ((U + V) ** 2))
    if name == "e_tr_m1":
        d = _squarefree_part(2 * U * V)
        return (0, d * ((U - V) ** 2), -d * ((U + V) ** 2))
    raise ValueError(f"Unknown covering curve {name!r}")


def covering_ell_curve(pari, m: int, n: int, name: str):
    """PARI minimal ellinit structure for E_+, E_-, E_tr, or E_tr^{(-1)}."""
    e1, e2, e3 = covering_curve_roots(m, n, name)
    a2 = -(e1 + e2 + e3)
    a4 = e1 * e2 + e1 * e3 + e2 * e3
    a6 = -e1 * e2 * e3
    return pari.ellminimalmodel(pari.ellinit([0, a2, 0, a4, a6]))


def isogeny_class_bounds(
    pari, E, seconds: int = TIMEOUT_S, stop_on_zero: bool = False
) -> tuple[int, list[int], list[int]]:
    """Return (class_size, lower_bounds, upper_bounds) over the Q-isogeny class of E.

    When stop_on_zero=True, stop scanning the class as soon as a curve reaches upper bound 0."""
    curves = list(pari("(E)->apply(c->ellinit(c), ellisomat(E,,1)[1])")(E))
    lows, ups = [], []
    for Ec in curves:
        lo, up = rank_bounds(pari, Ec, seconds)
        lows.append(lo)
        ups.append(up)
        if stop_on_zero and up == 0:
            break
    return len(curves), lows, ups


ETR_FIELDS = [
    "m",
    "n",
    "other_classes",
    "e_tr_torsion",
    "e_tr_pf_rank0",
    "e_tr_iso_size",
    "e_tr_iso_upper",
    "e_tr_rank0",
    "e_tr_m1_torsion",
    "e_tr_m1_pf_rank0",
    "e_tr_m1_iso_size",
    "e_tr_m1_iso_upper",
    "e_tr_m1_rank0",
    "excluded_by",
    "excluded",
]


def _eval_curves(pari, m: int, n: int, sieve: dict, curves: tuple[str, ...], row: dict,
                 seconds: int, fast: bool) -> dict:
    """Evaluate a tuple of covering curves onto row; fast=True runs PARI-free 2-Selmer first
    and skips PARI isogeny_class_bounds whenever already excluded or rank-0 certified."""
    if not fast:
        excluded_by: list[str] = []
        for cname in curves:
            roots = covering_curve_roots(m, n, cname)
            pf_cert = certify_isogeny_graph_2selmer(*roots)
            pf_r0 = bool(pf_cert["proved_rank0"])

            E = covering_ell_curve(pari, m, n, cname)
            tors = int(pari.elltors(E)[0])

            csize, lows, ups = isogeny_class_bounds(pari, E, seconds=seconds)
            iso_r0 = 0 in ups
            if pf_r0 and any(lo > 0 for lo in lows):
                raise RuntimeError(
                    f"Contradiction on ({m},{n}) {cname}: PARI-free rank 0 vs PARI lower bound {lows}"
                )

            rank0 = pf_r0 or iso_r0
            row[f"{cname}_torsion"] = tors
            row[f"{cname}_pf_rank0"] = pf_r0
            row[f"{cname}_iso_size"] = csize
            row[f"{cname}_iso_upper"] = " ".join(map(str, ups))
            row[f"{cname}_rank0"] = rank0

            if sieve["other_classes"] == 0 and rank0 and tors == EXPECTED_TORSION[cname]:
                excluded_by.append(cname)
        row["excluded_by"] = " ".join(excluded_by)
        row["excluded"] = bool(excluded_by)
        return row

    # fast=True: run PARI-free 2-Selmer across all curves first, then skip PARI rank bounds
    # whenever a curve already excludes the fiber (or is already PARI-free rank 0).
    pf_map: dict[str, bool] = {}
    ell_map: dict[str, object] = {}
    tors_map: dict[str, int] = {}
    excluded_by = []
    for cname in curves:
        roots = covering_curve_roots(m, n, cname)
        pf_r0 = bool(certify_isogeny_graph_2selmer(*roots)["proved_rank0"])
        pf_map[cname] = pf_r0
        E = covering_ell_curve(pari, m, n, cname)
        tors = int(pari.elltors(E)[0])
        ell_map[cname] = E
        tors_map[cname] = tors
        row[f"{cname}_torsion"] = tors
        row[f"{cname}_pf_rank0"] = pf_r0
        row[f"{cname}_iso_size"] = ""
        row[f"{cname}_iso_upper"] = ""
        row[f"{cname}_rank0"] = pf_r0
        if sieve["other_classes"] == 0 and pf_r0 and tors == EXPECTED_TORSION[cname]:
            excluded_by.append(cname)

    if not excluded_by:
        for cname in curves:
            if pf_map[cname]:
                continue
            csize, _lows, ups = isogeny_class_bounds(
                pari, ell_map[cname], seconds=seconds, stop_on_zero=True
            )
            iso_r0 = 0 in ups
            row[f"{cname}_iso_size"] = csize
            row[f"{cname}_iso_upper"] = " ".join(map(str, ups))
            row[f"{cname}_rank0"] = iso_r0
            if sieve["other_classes"] == 0 and iso_r0 and tors_map[cname] == EXPECTED_TORSION[cname]:
                excluded_by.append(cname)
                break

    row["excluded_by"] = " ".join(excluded_by)
    row["excluded"] = bool(excluded_by)
    return row


def evaluate_etr_only(job: tuple[int, int], seconds: int = TIMEOUT_S, fast: bool = False) -> dict:
    """Run corrected E_tr and Galois anti-trace E_tr^{(-1)} 2-descent audit on a fiber (m, n)."""
    m, n = job
    sieve = verify_covering_classes(m, n)
    pari = new_pari()
    row: dict = {"m": m, "n": n, "other_classes": sieve["other_classes"]}
    return _eval_curves(pari, m, n, sieve, ("e_tr", "e_tr_m1"), row, seconds=seconds, fast=fast)


def evaluate_fiber(job: tuple[int, int], seconds: int = TIMEOUT_S, fast: bool = False) -> dict:
    """Run full covering-class exclusion check on a single fiber (m, n)."""
    m, n = job
    sieve = verify_covering_classes(m, n)
    pari = new_pari()

    row: dict = {
        "m": m,
        "n": n,
        "selmer_dim": sieve["selmer_dim"],
        "good_primes_used": " ".join(map(str, sieve["good_primes_used"])),
        "survivors": sieve["survivors"],
        "id_classes": sieve["id_classes"],
        "inf_classes": sieve["inf_classes"],
        "other_classes": sieve["other_classes"],
    }
    return _eval_curves(pari, m, n, sieve, COVERING_CURVES, row, seconds=seconds, fast=fast)


def main() -> None:
    from fiber_curves import (
        add_run_control_args,
        apply_common_filters,
        default_processes,
        parse_args_with_config,
        run_control_kwargs,
        write_open_fibers,
    )

    ap = argparse.ArgumentParser(description="Covering-class exclusion census on (m, n) fibers.")
    ap.add_argument("fibers_csv", help="CSV file with m,n columns")
    ap.add_argument("out_csv", help="Output CSV path (resumable)")
    ap.add_argument("--processes", type=int, default=0,
                    help="Parallel worker count (0 = auto from CPU and available RAM)")
    ap.add_argument("--timeout", type=int, default=TIMEOUT_S, help="Per-curve PARI ellrank timeout")
    ap.add_argument("--etr-only", action="store_true", help="Evaluate only corrected E_tr and E_tr^{(-1)}")
    ap.add_argument("--fast", action="store_true",
                    help="Run PARI-free 2-Selmer first and short-circuit PARI ellrank once excluded")
    ap.add_argument("--open", dest="open_csv", default=None,
                    help="keep only fibers listed as open in this (m,n) or fiber_status CSV")
    ap.add_argument("--deadline", type=int, default=None,
                    help="per-job deadline in seconds (passed to run_resumable)")
    ap.add_argument("--write-open", dest="write_open", default=None,
                    help="write still-open (m, n) fibers to this CSV after the run finishes")
    ap.add_argument("--write-settled", dest="write_settled", default=None,
                    help="write settled (m, n) fibers to this CSV after the run finishes")
    add_run_control_args(ap)
    args = parse_args_with_config(ap)

    jobs = apply_common_filters(
        read_fibers(args.fibers_csv),
        open_csv=args.open_csv, m_range=args.m_range, limit=args.limit,
    )
    worker = partial(evaluate_etr_only if args.etr_only else evaluate_fiber,
                     seconds=args.timeout, fast=args.fast)
    fields = ETR_FIELDS if args.etr_only else FIELDS

    run_resumable(
        jobs,
        ("m", "n"),
        worker,
        args.out_csv,
        fields,
        processes=default_processes(args.processes),
        progress=25,
        deadline=args.deadline,
        **run_control_kwargs(args),
    )
    if args.dry_run:
        return

    with open(args.out_csv, newline="") as f:
        rows = list(csv.DictReader(f))
    n_excl = sum(1 for r in rows if r["excluded"] == "True")
    n_pf = sum(
        1 for r in rows
        if r["excluded"] == "True"
        and any(r[f"{c}_pf_rank0"] == "True" for c in r["excluded_by"].split())
    )
    print(f"Total rows: {len(rows)}, excluded: {n_excl}, PARI-free certified subset: {n_pf}")
    if args.write_open:
        still = [(int(r["m"]), int(r["n"])) for r in rows if r["excluded"] != "True"]
        print(f"wrote {write_open_fibers(args.write_open, still)} open fibers to {args.write_open}")
    if args.write_settled:
        settled = [(int(r["m"]), int(r["n"])) for r in rows if r["excluded"] == "True"]
        print(f"wrote {write_open_fibers(args.write_settled, settled)} settled fibers to {args.write_settled}")


if __name__ == "__main__":
    main()
