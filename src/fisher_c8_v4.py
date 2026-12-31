# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Clean-room biquadratic (V_4) C_4 -> C_8 descent via P^3 quadric intersection.

Every C_4 binary quartic F(alpha, beta) produced by src/fisher_c4_descent.py on our
split-square curves E : y^2 = x(x - s1^2)(x - s2^2) has Galois group V_4 = C_2 x C_2
(verified 5/5 on the high-height benchmark misses).

Writing the monic model Fm(T) = T^4 + c1*T^3 + c2*c0*T^2 + c3*c0^2*T + c4*c0^3 with
T = c0*alpha/beta and L = Q[theta]/(Fm(theta)), a point (alpha, beta) on C_4 satisfies

    c0*alpha - beta*theta = delta * (x0 + x1*theta + x2*theta^2 + x3*theta^3)^2

in L for some delta in L^x with N_{L/Q}(delta) in c0*(Q^x)^2. Expanding the RHS in the
power basis {1, theta, theta^2, theta^3} gives four 4x4 symmetric quadratic forms
Q0, Q1, Q2, Q3 over Q:

    Q2(x) = 0,   Q3(x) = 0          (C_8 curve in P^3, half the digit length of C_4)
    (alpha : beta) = (Q0(x) : -c0 * Q1(x)).

Zero Magma, zero GRH reliance for soundness (every recovered point is verified directly
on E(Q) and checked for infinite order via PARI).
"""
from __future__ import annotations

from fractions import Fraction
from math import gcd, isqrt

from fisher_2power_tower import Quad4, bqf_eval, parametrize_conic_abc, quad4_eval
from fisher_c4_descent import _lll_reduce_bqf_triple, _strip_square_content
from fisher_four_descent_search import (
    _bqf_square,
    is_infinite_order,
    verify_point_on_curve,
)


def _lcm(a: int, b: int) -> int:
    return abs(a * b) // gcd(a, b) if a and b else 0


def _rat_matrix_to_int(M: list[list[Fraction]]) -> Quad4:
    """Clear denominators and common content from a 4x4 symmetric matrix of Fractions."""
    den = 1
    for i in range(4):
        for j in range(4):
            den = _lcm(den, M[i][j].denominator)
    int_m = [[int(M[i][j] * den) for j in range(4)] for i in range(4)]
    g = 0
    for i in range(4):
        for j in range(4):
            g = gcd(g, abs(int_m[i][j]))
    if g > 1:
        if any((int_m[i][i] // g) % 2 != 0 for i in range(4)):
            g //= 2
        if g > 1:
            int_m = [[int_m[i][j] // g for j in range(4)] for i in range(4)]
    if any(int_m[i][i] % 2 != 0 for i in range(4)):
        int_m = [[int_m[i][j] * 2 for j in range(4)] for i in range(4)]
    return tuple(tuple(row) for row in int_m)  # type: ignore[return-value]


def c4_monic_quartic(pari, s1: int, s2: int, cs: tuple[int, int, int, int]):
    """Build the reduced C_4 binary quartic and its monic polynomial Fm(x).

    Returns (coeffs_desc, c0, Fm, f, gq) where coeffs_desc = [c0, c1, c2, c3, c4]
    satisfies F(al, be) = sum(coeffs_desc[i] * al^(4-i) * be^i).
    """
    c1, c2, c3, c4 = cs
    A1, C1, D1 = (s2 + s1) * c3, (s2 - s1) * c4, 2 * s2 * c1
    A2, C2, D2 = (s2 - s1) * c3, (s2 + s1) * c4, 2 * s2 * c2
    par1 = parametrize_conic_abc(A1, 0, C1, pari, D=D1)
    if par1 is None:
        return None
    f1, g1, _ = _lll_reduce_bqf_triple(*par1, pari)
    f, gq, A_q, C_q, D_q = f1, g1, A2, C2, D2
    par2 = parametrize_conic_abc(A2, 0, C2, pari, D=D2)
    if par2 is not None:
        f2p, g2p, _ = _lll_reduce_bqf_triple(*par2, pari)
        if max(abs(c) for q in (f2p, g2p) for c in q) < max(abs(c) for q in (f1, g1) for c in q):
            f, gq, A_q, C_q, D_q = f2p, g2p, A1, C1, D1
    f2, g2 = _bqf_square(f), _bqf_square(gq)
    # _bqf_square returns ascending [be^4, al*be^3, ..., al^4]; reverse to descending.
    coeffs_desc = _strip_square_content([D_q * (A_q * f2[i] + C_q * g2[i]) for i in range(5)], pari=pari)[::-1]
    c0, c1q, c2q, c3q, c4q = coeffs_desc
    Fm = pari(f"x^4 + ({c1q})*x^3 + ({c2q * c0})*x^2 + ({c3q * c0 * c0})*x + ({c4q * c0 * c0 * c0})")
    return coeffs_desc, c0, Fm, f, gq


def v4_c8_quadrics(
    pari, Fm, delta
) -> tuple[Quad4, Quad4, Quad4, Quad4, list[list[Fraction]], list[list[Fraction]]]:
    """Expand delta * (x0 + x1*t + x2*t^2 + x3*t^3)^2 mod Fm into 4 doubled Gram matrices.

    Returns (Q0_int, Q1_int, Q2_int, Q3_int, mats0, mats1) where Q2_int(x) = Q3_int(x) = 0
    define the C_8 curve in P^3 and (al : be) = (Q0(x) : -c0 * Q1(x)) uses the exact
    unscaled rational coefficient matrices mats0, mats1.
    """
    mod_delta = pari.Mod(delta, Fm)
    basis = [pari.Mod(pari(f"x^{i}"), Fm) for i in range(4)]
    mats: list[list[list[Fraction]]] = [
        [[Fraction(0) for _ in range(4)] for _ in range(4)] for _ in range(4)
    ]
    for i in range(4):
        for j in range(i, 4):
            prod = pari.lift(mod_delta * basis[i] * basis[j])
            for k in range(4):
                c = Fraction(str(pari.polcoef(prod, k)))
                val = 2 * c
                mats[k][i][j] = val
                mats[k][j][i] = val
    return (
        _rat_matrix_to_int(mats[0]),
        _rat_matrix_to_int(mats[1]),
        _rat_matrix_to_int(mats[2]),
        _rat_matrix_to_int(mats[3]),
        mats[0],
        mats[1],
    )


def c8_recover_alpha_beta(
    mats0: list[list[Fraction]],
    mats1: list[list[Fraction]],
    c0: int,
    xvec: tuple[int, int, int, int],
) -> tuple[int, int] | None:
    """Recover primitive (alpha, beta) from a point xvec on Q2(x) = Q3(x) = 0."""
    q0 = Fraction(0)
    q1 = Fraction(0)
    for i in range(4):
        q0 += (mats0[i][i] / 2) * xvec[i] * xvec[i]
        q1 += (mats1[i][i] / 2) * xvec[i] * xvec[i]
        for j in range(i + 1, 4):
            q0 += mats0[i][j] * xvec[i] * xvec[j]
            q1 += mats1[i][j] * xvec[i] * xvec[j]
    if q1 == 0:
        return None
    ratio = q0 / (-c0 * q1)
    al, be = ratio.numerator, ratio.denominator
    g = gcd(abs(al), abs(be))
    if g > 1:
        al //= g
        be //= g
    return al, be


def c8_verify_xvec(
    pari,
    a: int,
    b: int,
    s2: int,
    c3: int,
    c4: int,
    f,
    gq,
    c0: int,
    mats0: list[list[Fraction]],
    mats1: list[list[Fraction]],
    Q2: Quad4,
    Q3: Quad4,
    xvec: tuple[int, int, int, int],
) -> tuple[Fraction, Fraction, int, int] | None:
    """Verify xvec on Q2 = Q3 = 0 and map to a verified infinite-order point on E(Q)."""
    if quad4_eval(Q2, xvec) != 0 or quad4_eval(Q3, xvec) != 0:
        return None
    ab = c8_recover_alpha_beta(mats0, mats1, c0, xvec)
    if ab is None:
        return None
    al, be = ab
    t3 = bqf_eval(f, al, be)
    t4 = bqf_eval(gq, al, be)
    u_num = c3 * t3 * t3 + c4 * t4 * t4
    v_num = c4 * t4 * t4 - c3 * t3 * t3
    if v_num == 0:
        return None
    u_over_v = Fraction(s2 * u_num, v_num)
    x = u_over_v * u_over_v
    y2 = x * (x * x + a * x + b)
    if y2 >= 0:
        rn, rd = isqrt(y2.numerator), isqrt(y2.denominator)
        if rn * rn == y2.numerator and rd * rd == y2.denominator:
            y = Fraction(rn, rd)
            if verify_point_on_curve(a, b, x, y) and is_infinite_order(pari, a, b, x, y):
                return x, y, al, be
    return None


def _f2_solve_norm_coset(
    norm_vecs: list[int],
    target_vec: int,
    n_bits: int,
) -> tuple[int, list[int]] | None:
    """Solve sum_j x_j * norm_vecs[j] == target_vec over GF(2).

    Each vector is an integer bitmask of length n_bits. Returns (particular_mask, basis_masks)
    where each mask selects a subset of generators, or None if no solution exists.
    """
    n_vars = len(norm_vecs)
    rows: list[tuple[int, int]] = []
    for b in range(n_bits):
        row = 0
        for j in range(n_vars):
            if (norm_vecs[j] >> b) & 1:
                row |= 1 << j
        rhs = (target_vec >> b) & 1
        rows.append((row, rhs))

    pivots: dict[int, tuple[int, int]] = {}
    for row, rhs in rows:
        for col in sorted(pivots.keys(), reverse=True):
            if (row >> col) & 1:
                prow, prhs = pivots[col]
                row ^= prow
                rhs ^= prhs
        if row == 0:
            if rhs:
                return None
            continue
        col = row.bit_length() - 1
        pivots[col] = (row, rhs)

    # Back-substitute
    for col in sorted(pivots.keys()):
        prow, prhs = pivots[col]
        for ocol in list(pivots.keys()):
            if ocol != col and ((pivots[ocol][0] >> col) & 1):
                orow, orhs = pivots[ocol]
                pivots[ocol] = (orow ^ prow, orhs ^ prhs)

    part = 0
    for col, (_prow, prhs) in pivots.items():
        if prhs:
            part |= 1 << col
    pivot_cols = set(pivots.keys())
    basis: list[int] = []
    for free in range(n_vars):
        if free in pivot_cols:
            continue
        vec = 1 << free
        for col, (prow, _prhs) in pivots.items():
            if (prow >> free) & 1:
                vec |= 1 << col
        basis.append(vec)
    return part, basis


def c4_polredbest_field(pari, Fm):
    """Return (G, g_to_fm) where G = polredbest(Fm) and G(g_to_fm) == 0 mod Fm."""
    G, fm_to_g = pari.polredbest(Fm, 1)
    g_to_fm = pari.lift(pari.modreverse(pari.Mod(fm_to_g, G)))
    return G, pari.Mod(g_to_fm, Fm)


def _log_emb_on_roots(pari, roots: list, poly_lift) -> list[float] | None:
    """Return [log|sigma_v(poly_lift)|] across roots, or None if any embedding vanishes."""
    out: list[float] = []
    for r in roots:
        val = pari.abs(pari.subst(poly_lift, "x", r))
        if pari.sign(val) <= 0:
            return None
        out.append(float(pari.log(val)))
    return out


def _solve_least_squares_int(cols: list[list[float]], target: list[float], *, step: int = 1) -> list[int]:
    """Solve min ||target - sum_k (step * c_k) * cols[k]||_2^2 and round c_k to integers."""
    r = len(cols)
    if r == 0:
        return []
    m = len(target)
    scaled = [[step * v for v in c] for c in cols]
    A = [[sum(scaled[i][k] * scaled[j][k] for k in range(m)) for j in range(r)] for i in range(r)]
    b = [sum(scaled[i][k] * target[k] for k in range(m)) for i in range(r)]
    for i in range(r):
        piv = max(range(i, r), key=lambda k: abs(A[k][i]))
        A[i], A[piv] = A[piv], A[i]
        b[i], b[piv] = b[piv], b[i]
        if abs(A[i][i]) < 1e-18:
            continue
        for j in range(i + 1, r):
            f = A[j][i] / A[i][i]
            for k in range(i, r):
                A[j][k] -= f * A[i][k]
            b[j] -= f * b[i]
    x = [0.0] * r
    for i in range(r - 1, -1, -1):
        if abs(A[i][i]) < 1e-18:
            continue
        x[i] = (b[i] - sum(A[i][k] * x[k] for k in range(i + 1, r))) / A[i][i]
    return [round(v) for v in x]


def _poly_max_num_digits(pari, poly_lift, deg: int = 4) -> int:
    return max(len(str(abs(int(pari.numerator(pari.polcoef(poly_lift, k)))))) for k in range(deg))


def enumerate_v4_c8_deltas(
    pari,
    Fm,
    c0: int,
    bad_primes: list[int],
    *,
    max_deltas: int = 256,
    reduce_log_units: bool = True,
) -> list:
    """Enumerate candidate delta in L(S, 2) with N_{L/Q}(delta) == c0 mod (Q^x)^2.

    Uses polredbest(Fm) for compact bnfinit + bnfsunit over the degree-4 V_4 field,
    reduces S-unit generators modulo the fundamental unit log-lattice (preserving
    <-1, fu, su> exactly and cutting coefficient bloat by up to 65 digits), maps
    generators back to Q[x]/(Fm(x)), and solves the exact GF(2) norm-parity system.
    """
    G, red_map = c4_polredbest_field(pari, Fm)
    B = pari.bnfinit(G, 1)
    primes = sorted({int(p) for p in bad_primes if p > 1})
    S = []
    for p in primes:
        S.extend(pari.idealprimedec(B, p))
    su = pari.bnfsunit(B, S)
    fu = list(pari("B -> B.fu")(B))

    fu_alg = [pari.lift(pari.nfbasistoalg(B, u)) for u in fu]
    su_alg = [pari.lift(pari.nfbasistoalg(B, g)) for g in su[0]]

    if reduce_log_units and fu_alg and su_alg:
        max_cdig = max(
            [_poly_max_num_digits(pari, u) for u in fu_alg]
            + [_poly_max_num_digits(pari, g) for g in su_alg]
        )
        need_bits = max(512, min(4096, int(10 * max_cdig) + 256))
        g_roots = list(pari.polroots(G, precision=need_bits))
        fu_logs_raw = [_log_emb_on_roots(pari, g_roots, u) for u in fu_alg]
        if all(fl is not None for fl in fu_logs_raw):
            fu_logs: list[list[float]] = [fl for fl in fu_logs_raw if fl is not None]
            fu_mod = [pari.Mod(u, G) for u in fu_alg]
            reduced_su = []
            for alg in su_alg:
                gl = _log_emb_on_roots(pari, g_roots, alg)
                if gl is None:
                    reduced_su.append(alg)
                    continue
                exps = _solve_least_squares_int(fu_logs, gl, step=1)
                if not any(exps):
                    reduced_su.append(alg)
                    continue
                cur = pari.Mod(alg, G)
                for e, u in zip(exps, fu_mod):
                    if e != 0:
                        cur = cur * (u ** (-e))
                cand = pari.lift(cur)
                if _poly_max_num_digits(pari, cand) < _poly_max_num_digits(pari, alg):
                    reduced_su.append(cand)
                else:
                    reduced_su.append(alg)
            su_alg = reduced_su

    def _alg_to_fm(alg):
        return pari.Mod(pari.subst(alg, "x", red_map), Fm)

    all_gens = (
        [pari.Mod(pari(-1), Fm)]
        + [_alg_to_fm(u) for u in fu_alg]
        + [_alg_to_fm(g) for g in su_alg]
    )

    # Collect prime basis for norm parity: -1 plus all primes dividing c0 or any generator norm
    norm_ints: list[int] = []
    prime_set: set[int] = set()
    c0_abs = abs(c0)
    if c0_abs > 1:
        for p in pari.factor(c0_abs)[0]:
            prime_set.add(int(p))
    for g in all_gens:
        nv_gen = pari.norm(g)
        nv = int(pari.numerator(nv_gen)) * int(pari.denominator(nv_gen))
        norm_ints.append(nv)
        if abs(nv) > 1:
            for p in pari.factor(abs(nv))[0]:
                prime_set.add(int(p))
    prime_list = sorted(prime_set)
    p_idx = {p: i + 1 for i, p in enumerate(prime_list)}
    n_bits = 1 + len(prime_list)

    def _mask(val: int) -> int:
        m = 1 if val < 0 else 0
        av = abs(val)
        if av > 1:
            fac = pari.factor(av)
            for i in range(len(fac[0])):
                if int(fac[1][i]) % 2 == 1:
                    p = int(fac[0][i])
                    if p in p_idx:
                        m |= 1 << p_idx[p]
        return m

    norm_vecs = [_mask(nv) for nv in norm_ints]
    target = _mask(c0)
    sol = _f2_solve_norm_coset(norm_vecs, target, n_bits)
    if sol is None:
        return []
    part, basis = sol

    def _build(mask: int):
        d = pari.Mod(pari(1), Fm)
        for j, gen in enumerate(all_gens):
            if (mask >> j) & 1:
                d *= gen
        return pari.lift(d)

    out = []
    n_emit = min(max_deltas, 1 << min(len(basis), 16))
    for idx in range(n_emit):
        mask = part
        for b_i, bvec in enumerate(basis):
            if (idx >> b_i) & 1:
                mask ^= bvec
        out.append(_build(mask))
    return out


def _real_sign_pattern(pari, roots: list, poly) -> tuple[int, ...] | None:
    """Return tuple of signs (+1/-1) of poly evaluated at sorted real roots."""
    out: list[int] = []
    for r in roots:
        sgn = int(pari.sign(pari.real(pari.subst(poly, "x", r))))
        if sgn == 0:
            return None
        out.append(sgn)
    return tuple(out)


def _is_valid_real_c8_sign(signs: tuple[int, ...], c0: int) -> bool:
    """Check whether signs match c0*al - be*r_i for sorted real roots r_1 < ... < r_n.

    Valid sign sequences are strictly monotonic (all +1 then all -1, or vice versa),
    and the sign product must match the sign of c0 (since F(al,be) > 0).
    """
    if not signs:
        return True
    prod = 1
    for s in signs:
        prod *= s
    if (c0 > 0 and prod < 0) or (c0 < 0 and prod > 0):
        return False
    changes = sum(1 for i in range(len(signs) - 1) if signs[i] != signs[i + 1])
    return changes <= 1


def search_v4_c8_tuple(
    pari,
    a: int,
    b: int,
    s1: int,
    s2: int,
    cs: tuple[int, int, int, int],
    *,
    qi_bound: int = 80,
    max_deltas: int = 64,
    max_seconds: float = 15.0,
    sieve_primes: tuple[int, ...] = (5, 7, 11, 13, 17, 19, 23, 29, 31, 37),
) -> tuple[Fraction, Fraction, int, int] | None:
    """End-to-end V_4 biquadratic C_4 -> C_8 search for one (c1, c2, c3, c4) tuple."""
    import time

    from descent_cert import prime_factors
    from qi_point_search import search_qi_points_p3

    t0 = time.time()
    res = c4_monic_quartic(pari, s1, s2, cs)
    if res is None:
        return None
    _coeffs_desc, c0, Fm, f, gq = res
    c0_ps = [int(p) for p in pari.factor(abs(c0))[0]] if abs(c0) > 1 else []
    bad = sorted(set(c0_ps + prime_factors(2 * s1 * s2 * (s1 - s2) * (s1 + s2))))
    deltas = enumerate_v4_c8_deltas(pari, Fm, c0, bad, max_deltas=max_deltas)
    if not deltas:
        return None
    raw_roots = list(pari.polrootsreal(Fm))
    real_roots = sorted(raw_roots, key=float)
    c3, c4 = cs[2], cs[3]
    for delta in deltas:
        if time.time() - t0 > max_seconds:
            break
        if real_roots:
            sgns = _real_sign_pattern(pari, real_roots, delta)
            if sgns is not None and not _is_valid_real_c8_sign(sgns, c0):
                continue
        _Q0, _Q1, Q2, Q3, mats0, mats1 = v4_c8_quadrics(pari, Fm, delta)
        rQ2, rQ3, U = reduce_c8_quadrics_minkowski(pari, Fm, delta, Q2, Q3)
        if max(abs(v) for q in (rQ2, rQ3) for row in q for v in row) < max(
            abs(v) for q in (Q2, Q3) for row in q for v in row
        ):
            use_q2, use_q3 = rQ2, rQ3
        else:
            use_q2, use_q3 = Q2, Q3
            U = [[1 if i == j else 0 for j in range(4)] for i in range(4)]
        pts = search_qi_points_p3(use_q2, use_q3, bound=qi_bound, max_points=4, sieve_primes=sieve_primes)
        for yvec in pts:
            xvec = tuple(sum(U[i][j] * yvec[j] for j in range(4)) for i in range(4))
            hit = c8_verify_xvec(
                pari, a, b, s2, c3, c4, f, gq, c0, mats0, mats1, Q2, Q3, xvec  # type: ignore[arg-type]
            )
            if hit is not None:
                return hit
    return None


def _mat_congruence_4x4(Q: Quad4, U: list[list[int]]) -> Quad4:
    """Compute U^T * Q * U for 4x4 integer matrices."""
    tmp = [[sum(Q[i][k] * U[k][j] for k in range(4)) for j in range(4)] for i in range(4)]
    res = [[sum(U[k][i] * tmp[k][j] for k in range(4)) for j in range(4)] for i in range(4)]
    return tuple(tuple(row) for row in res)  # type: ignore[return-value]


def _lll_reduce_gram_4x4(G_in: list[list[float]], *, delta: float = 0.75, max_iter: int = 200) -> list[list[int]]:
    """Pure-Python 4x4 Gram-matrix LLL returning unimodular U in GL_4(Z) (columns = basis).

    Operates directly on a positive-definite 4x4 Gram matrix using Python Decimal so it
    never allocates on the PARI stack or triggers libpari gunclone_deep aborts.
    """
    from decimal import Decimal, localcontext

    with localcontext() as ctx:
        ctx.prec = 80
        G = [[Decimal(str(G_in[i][j])) for j in range(4)] for i in range(4)]
        U = [[1 if i == j else 0 for j in range(4)] for i in range(4)]
        del_d = Decimal(str(delta))

        def _gs():
            mu = [[Decimal(0) for _ in range(4)] for _ in range(4)]
            B = [Decimal(0) for _ in range(4)]
            for i in range(4):
                for j in range(i):
                    if B[j] <= 0:
                        mu[i][j] = Decimal(0)
                        continue
                    s = G[i][j] - sum(mu[i][k] * mu[j][k] * B[k] for k in range(j))
                    mu[i][j] = s / B[j]
                B[i] = G[i][i] - sum(mu[i][j] * mu[i][j] * B[j] for j in range(i))
            return mu, B

        def _recompute_g():
            Gin = [[Decimal(str(G_in[i][j])) for j in range(4)] for i in range(4)]
            tmp = [[sum(Gin[i][r] * U[r][j] for r in range(4)) for j in range(4)] for i in range(4)]
            return [[sum(U[r][i] * tmp[r][j] for r in range(4)) for j in range(4)] for i in range(4)]

        k = 1
        it = 0
        while k < 4 and it < max_iter:
            it += 1
            G = _recompute_g()
            mu, B = _gs()
            if B[k - 1] <= 0 or B[k] <= 0:
                break
            for j in range(k - 1, -1, -1):
                if abs(mu[k][j]) > Decimal("0.5"):
                    q = round(mu[k][j])
                    if q != 0:
                        for i in range(4):
                            U[i][k] -= q * U[i][j]
                        G = _recompute_g()
                        mu, B = _gs()
            if B[k] >= (del_d - mu[k][k - 1] * mu[k][k - 1]) * B[k - 1]:
                k += 1
            else:
                for i in range(4):
                    U[i][k], U[i][k - 1] = U[i][k - 1], U[i][k]
                k = max(1, k - 1)
        return U


def reduce_c8_quadrics_minkowski(
    pari,
    Fm,
    delta,
    Q2: Quad4,
    Q3: Quad4,
    *,
    Q0: Quad4 | None = None,
    Q1: Quad4 | None = None,
) -> tuple[Quad4, Quad4, list[list[int]]]:
    """LLL-reduce C_8 quadrics Q2, Q3 with respect to T(x) = sum_v |sigma_v(delta)| |sigma_v(x)|^2.

    Uses pure-Python Decimal Gram-matrix LLL (zero PARI stack overflow / double-free risk).
    Returns (rQ2, rQ3, U) where rQ = U^T * Q * U.
    """
    cdig = max(len(str(abs(int(pari.numerator(pari.polcoef(delta, k)))))) for k in range(4))
    need_bits = max(384, int(10 * cdig) + 256)
    roots = list(pari.polroots(Fm, precision=need_bits))
    d_abs = [pari.abs(pari.subst(delta, "x", r)) for r in roots]
    log_ds = [pari.log(x) for x in d_abs]
    scale = sum(log_ds[1:], log_ds[0]) / len(log_ds)
    weights = [pari.exp(lx - scale) for lx in log_ds]
    from decimal import Decimal, localcontext

    with localcontext() as ctx:
        ctx.prec = 120
        T = [[Decimal(0) for _ in range(4)] for _ in range(4)]
        for w, r in zip(weights, roots):
            rp = [r**k for k in range(4)]
            for i in range(4):
                for j in range(4):
                    val_s = str(pari.real(w * rp[i] * pari.conj(rp[j]))).replace(" ", "")
                    T[i][j] += Decimal(val_s)
        max_diag = max(T[i][i] for i in range(4))
        if max_diag <= 0:
            ident = [[1 if i == j else 0 for j in range(4)] for i in range(4)]
            return Q2, Q3, ident
        # Keep exact Decimal representation for _lll_reduce_gram_4x4 via string conversion
        T_dec = [[T[i][j] / max_diag for j in range(4)] for i in range(4)]
        for i in range(4):
            T_dec[i][i] += Decimal("1e-60")
        U = _lll_reduce_gram_4x4([[str(T_dec[i][j]) for j in range(4)] for i in range(4)])  # type: ignore[arg-type]
    return _mat_congruence_4x4(Q2, U), _mat_congruence_4x4(Q3, U), U


def padic_split_parities(pari, Fm, c0: int, p: int, prec: int = 30):
    r"""Return (parity_vectors, p-adic_roots) for a prime p where Fm splits completely in Q_p.

    Returns None if Fm does not split into linear factors over Q_p. Each parity vector
    encodes the possible mod-2 valuations v_{P_i}(c0*alpha - beta*theta) over primitive
    (alpha, beta) in Z_p^2 \ p*Z_p^2.
    """
    fp = pari.factorpadic(Fm, p, prec)
    facs = list(fp[0])
    degs = [int(pari.poldegree(g)) for g in facs]
    if any(d != 1 for d in degs):
        return None
    roots = [-pari.polcoef(g, 0) / pari.polcoef(g, 1) for g in facs]
    n = len(roots)
    v_c0 = 0
    tmp = abs(c0)
    while tmp % p == 0:
        v_c0 += 1
        tmp //= p

    def _vp(z) -> int:
        v = pari.valuation(z, p)
        return 10**6 if v == pari("oo") else int(v)

    v_r = [_vp(r) for r in roots]
    max_diff = max([_vp(roots[i] - roots[j]) for i in range(n) for j in range(i + 1, n)] + [0])
    opts: set[tuple[int, ...]] = set()
    # Case A: p | beta, p !| alpha
    for vb in range(1, max(v_c0 + 2, 3)):
        opts.add(tuple(min(v_c0, vb + v_r[i]) % 2 for i in range(n)))
    # Case B: p !| beta, t = c0*alpha/beta not congruent mod p to any root
    opts.add(tuple(0 for _ in range(n)))
    # Case C: p !| beta, t close to root r_k
    for k in range(n):
        for m in range(1, max_diff + 3):
            opts.add(tuple((m if i == k else min(m, _vp(roots[k] - roots[i]))) % 2 for i in range(n)))
    # Case D: v_c0 > 0 and alpha = 0 mod p
    if v_c0 > 0:
        for va in range(max(v_r) + 2):
            opts.add(tuple(min(v_c0 + va, v_r[i]) % 2 for i in range(n)))
    return sorted(opts), roots


def build_c8_is_candidates(
    pari,
    B,
    G,
    Fm,
    fm_to_g,
    c0: int,
    bad_primes: list[int],
    *,
    prec: int = 30,
) -> list[tuple[list[tuple[int, tuple[int, ...]]], object, list[int]]]:
    """Enumerate norm-compatible odd-valuation ideals I_S with cl(I_S) in 2*Cl(L).

    Uses factorpadic(Fm, p, prec) at split bad primes and bijective max-idealval matching
    from p-adic roots to idealprimedec(B, p) so colliding roots mod p map to distinct primes.
    Sorted by ideal norm ascending.
    """
    from itertools import product

    th_m = pari.Mod(fm_to_g, G)
    per_prime_ideals = []
    for p in sorted({int(q) for q in bad_primes if q > 1}):
        res = padic_split_parities(pari, Fm, c0, p, prec=prec)
        if res is None:
            continue
        opts, roots = res
        P_list = list(pari.idealprimedec(B, p))
        root_to_P = []
        for r in roots:
            r_int = int(pari.lift(r))
            elem_r = pari.lift(th_m - pari.Mod(r_int, G))
            best_p = max(P_list, key=lambda pr: int(pari.idealval(B, elem_r, pr)))
            root_to_P.append(best_p)
        if len({str(pr) for pr in root_to_P}) != len(P_list):
            continue
        v_c0 = 0
        tmp = abs(c0)
        while tmp % p == 0:
            v_c0 += 1
            tmp //= p
        seen_opts = []
        for vec in opts:
            if sum(vec) % 2 != v_c0 % 2:
                continue
            id_p = pari.idealhnf(B, 1)
            for bit, pr in zip(vec, root_to_P):
                if bit:
                    id_p = pari.idealmul(B, id_p, pr)
            seen_opts.append((p, vec, id_p))
        if seen_opts:
            per_prime_ideals.append(seen_opts)

    if not per_prime_ideals:
        I_one = pari.idealhnf(B, 1)
        cl_one = [int(x) for x in pari.bnfisprincipal(B, I_one)[0]]
        return [([], I_one, cl_one)] if all(ek % 2 == 0 for ek in cl_one) else []

    out = []
    for combo in product(*per_prime_ideals):
        I_S = pari.idealhnf(B, 1)
        meta: list[tuple[int, tuple[int, ...]]] = []
        for p, vec, idp in combo:
            I_S = pari.idealmul(B, I_S, idp)
            meta.append((p, vec))
        cl_IS = [int(x) for x in pari.bnfisprincipal(B, I_S)[0]]
        if any(ek % 2 != 0 for ek in cl_IS):
            continue
        out.append((meta, I_S, cl_IS))
    out.sort(key=lambda t: int(pari.idealnorm(B, t[1])))
    return out


def c8_jinv_lll_quadrics(
    pari,
    G,
    M_th_inv,
    d_cur,
    g_roots: list,
    basis_vals: list[list],
    MJ_p,
    dj: int,
    *,
    dec_prec: int = 1000,
    scale_exp: int = 400,
) -> tuple[Quad4, Quad4, list[list[Fraction]], list[list[Fraction]]] | None:
    """Build Q2, Q3 in the pari.qflll-reduced Z-basis of J_red^-1 weighted by sqrt(|sigma_v(d_cur)|).

    Returns (Q2, Q3, mats0, mats1) with guaranteed even diagonal entries, or None if an
    embedding underflows at the current precision.
    """
    from decimal import Decimal, localcontext

    dl_cur = pari.lift(d_cur)
    w_g = [pari.abs(pari.subst(dl_cur, "x", r)) for r in g_roots]
    if any(pari.sign(w) <= 0 for w in w_g):
        return None
    logs_w = [pari.log(w) for w in w_g]
    sc = sum(logs_w[1:], logs_w[0]) / len(logs_w)
    ws_sqrt = [pari.sqrt(pari.exp(lw - sc)) for lw in logs_w]
    with localcontext() as ctx:
        ctx.prec = dec_prec
        M_dec = [
            [Decimal(str(pari.real(ws * v)).replace(" ", "")) for v in bv]
            for ws, bv in zip(ws_sqrt, basis_vals)
        ]
        mx = max(abs(M_dec[v][j]) for v in range(4) for j in range(4))
        if mx <= 0:
            return None
        scale_i = Decimal(10) ** scale_exp
        M_int = [[int((M_dec[v][j] / mx) * scale_i) for j in range(4)] for v in range(4)]
    M_p = pari(f"[{';'.join(','.join(str(v) for v in row) for row in M_int)}]")
    U_J = pari.qflll(M_p)
    B_red = (MJ_p * U_J) / pari(dj)
    b_mod = [
        pari.Mod(sum((B_red[i, j] * pari(f"x^{i}") for i in range(4)), pari(0)), G)
        for j in range(4)
    ]
    mats: list[list[list[Fraction]]] = [
        [[Fraction(0) for _ in range(4)] for _ in range(4)] for _ in range(4)
    ]
    for i in range(4):
        for j in range(i, 4):
            prod = pari.lift(d_cur * b_mod[i] * b_mod[j])
            pv = pari(f"[{';'.join(str(pari.polcoef(prod, k)) for k in range(4))}]")
            tv = M_th_inv * pv
            for k in range(4):
                val = 2 * Fraction(str(tv[k, 0]))
                mats[k][i][j] = val
                mats[k][j][i] = val
    return _rat_matrix_to_int(mats[2]), _rat_matrix_to_int(mats[3]), mats[0], mats[1]


def search_v4_c8_tuple_blind(
    pari,
    a: int,
    b: int,
    s1: int,
    s2: int,
    cs: tuple[int, int, int, int],
    *,
    qi_bound: int = 20,
    max_seconds: float = 300.0,
    real_bit_prec: int = 2500,
    sieve_primes: tuple[int, ...] = (5, 7, 11, 13, 17, 19, 23, 29, 31, 37),
) -> tuple[Fraction, Fraction, int, int] | None:
    """Exact blind V_4 biquadratic C_4 -> C_8 search using I_S * J_0^2 + Cl(L)[2] + <-1,fu>.

    Works in the pari.qflll-reduced Z-basis of J_red^-1, reducing 226-digit quadrics to
    ~16-digit quadrics and 100-digit points to max|y| < 20 on the (204, 149) benchmark.
    """
    import time
    from math import lcm

    from descent_cert import prime_factors
    from qi_point_search import search_qi_points_p3

    t0 = time.time()
    prev_prec = pari.default("realbitprecision")
    try:
        pari.default("realbitprecision", real_bit_prec)
        res = c4_monic_quartic(pari, s1, s2, cs)
        if res is None:
            return None
        _coeffs_desc, c0, Fm, f, gq = res
        c0_ps = [int(p) for p in pari.factor(abs(c0))[0]] if abs(c0) > 1 else []
        bad = sorted(set(c0_ps + prime_factors(2 * s1 * s2 * (s1 - s2) * (s1 + s2))))
        G, red_map = c4_polredbest_field(pari, Fm)
        fm_to_g = pari.lift(pari.modreverse(red_map))
        B = pari.bnfinit(G, 1)
        cyc = [int(x) for x in pari("B -> B.clgp.cyc")(B)]
        cl_gens = list(pari("B -> B.clgp.gen")(B))
        fu_mod = [pari.Mod(pari.lift(pari.nfbasistoalg(B, u)), G) for u in list(pari("B -> B.fu")(B))]
        fu_alg = [pari.lift(u) for u in fu_mod]
        g_roots = list(pari.polroots(G, precision=real_bit_prec))
        g_roots_real_sorted = sorted(
            g_roots, key=lambda r: float(pari.real(pari.subst(fm_to_g, "x", r)))
        )
        fu_logs_raw = [_log_emb_on_roots(pari, g_roots, u) for u in fu_alg]
        if any(fl is None for fl in fu_logs_raw):
            return None
        fu_logs: list[list[float]] = [fl for fl in fu_logs_raw if fl is not None]

        th_m = pari.Mod(fm_to_g, G)
        cols_th = [pari.lift(th_m**k) for k in range(4)]
        M_th = pari(f"[{';'.join(','.join(str(pari.polcoef(cols_th[j], i)) for j in range(4)) for i in range(4))}]")
        M_th_inv = pari.matinverseimage(M_th, pari.matid(4))
        zk = list(pari("B -> B.zk")(B))
        M_zk = [[Fraction(str(pari.polcoef(zk[j], i))) for j in range(4)] for i in range(4)]

        is_list = build_c8_is_candidates(pari, B, G, Fm, fm_to_g, c0, bad)
        even_cl_idx = [i for i, ci in enumerate(cyc) if ci % 2 == 0]
        cl2_masks = list(range(1 << len(even_cl_idx)))
        unit_gens = [pari.Mod(pari(-1), G)] + fu_mod
        n_u = len(unit_gens)
        c3, c4 = cs[2], cs[3]

        def _valid_real_signs_g(d_g) -> bool:
            dl = pari.lift(d_g)
            sgns: list[int] = []
            for r in g_roots_real_sorted:
                s = int(pari.sign(pari.real(pari.subst(dl, "x", r))))
                if s == 0:
                    return False
                sgns.append(s)
            return _is_valid_real_c8_sign(tuple(sgns), c0)

        for _meta, I_S, cl_IS in is_list:
            if time.time() - t0 > max_seconds:
                break
            cl_J0 = [((-ek) // 2) % ck for ck, ek in zip(cyc, cl_IS)]
            for kmask in cl2_masks:
                if time.time() - t0 > max_seconds:
                    break
                J_cls = pari.idealhnf(B, 1)
                for idx_c, (ck, gk, e0) in enumerate(zip(cyc, cl_gens, cl_J0)):
                    ek = (
                        (ck // 2)
                        if (idx_c in even_cl_idx and ((kmask >> even_cl_idx.index(idx_c)) & 1))
                        else 0
                    )
                    ej = (e0 + ek) % ck
                    if ej:
                        J_cls = pari.idealmul(B, J_cls, pari.idealpow(B, gk, ej))
                J_red = pari.idealred(B, [J_cls, 1])[0]
                prod_id = pari.idealmul(B, I_S, pari.idealpow(B, J_red, 2))
                d_g = pari.Mod(pari.lift(pari.nfbasistoalg(B, pari.bnfisprincipal(B, prod_id, 3)[1])), G)
                d_logs = _log_emb_on_roots(pari, g_roots, pari.lift(d_g))
                if d_logs is None:
                    continue
                exps2 = _solve_least_squares_int(fu_logs, d_logs, step=2)
                for e, u in zip(exps2, fu_mod):
                    if e != 0:
                        d_g = d_g * (u ** (-2 * e))

                J_inv = pari.idealinv(B, J_red)
                Jinv_hnf = [[Fraction(str(J_inv[i, j])) for j in range(4)] for i in range(4)]
                M_Jinv = [[sum(M_zk[i][k] * Jinv_hnf[k][j] for k in range(4)) for j in range(4)] for i in range(4)]
                dj = 1
                for i in range(4):
                    for j in range(4):
                        dj = lcm(dj, M_Jinv[i][j].denominator)
                MJ_int = [[int(M_Jinv[i][j] * dj) for j in range(4)] for i in range(4)]
                MJ_p = pari(f"[{';'.join(','.join(str(v) for v in row) for row in MJ_int)}]")
                basis_polys = [
                    sum((pari(MJ_int[i][j]) * pari(f"x^{i}") for i in range(4)), pari(0))
                    for j in range(4)
                ]
                basis_vals = [[pari.subst(bp, "x", r) for bp in basis_polys] for r in g_roots]

                for umask in range(1 << n_u):
                    if time.time() - t0 > max_seconds:
                        break
                    d_cur = d_g
                    for ui in range(n_u):
                        if (umask >> ui) & 1:
                            d_cur = d_cur * unit_gens[ui]
                    if not _valid_real_signs_g(d_cur):
                        continue
                    qres = c8_jinv_lll_quadrics(pari, G, M_th_inv, d_cur, g_roots, basis_vals, MJ_p, dj)
                    if qres is None:
                        continue
                    Q2, Q3, mats0, mats1 = qres
                    pts = search_qi_points_p3(
                        Q2, Q3, bound=qi_bound, max_points=4, sieve_primes=sieve_primes
                    )
                    for pt in pts:
                        ab = c8_recover_alpha_beta(mats0, mats1, c0, pt)
                        if ab is None:
                            continue
                        al, be = ab
                        t3 = bqf_eval(f, al, be)
                        t4 = bqf_eval(gq, al, be)
                        u_num = c3 * t3 * t3 + c4 * t4 * t4
                        v_num = c4 * t4 * t4 - c3 * t3 * t3
                        if v_num == 0:
                            continue
                        x = Fraction(s2 * u_num, v_num) ** 2
                        y2 = x * (x * x + a * x + b)
                        if (
                            y2 >= 0
                            and isqrt(y2.numerator) ** 2 == y2.numerator
                            and isqrt(y2.denominator) ** 2 == y2.denominator
                        ):
                            y = Fraction(isqrt(y2.numerator), isqrt(y2.denominator))
                            if verify_point_on_curve(a, b, x, y) and is_infinite_order(pari, a, b, x, y):
                                return x, y, al, be
        return None
    finally:
        pari.default("realbitprecision", prev_prec)

