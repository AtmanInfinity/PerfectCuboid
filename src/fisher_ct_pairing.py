# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Exact Cassels-Tate pairing on Sel^(2)(E/Q) for full 2-torsion curves.

Implements Fisher's binary-quartic formula [fisher2022, Thm 3.1] (arXiv:2208.14977,
also used in long-algorithms/elliptic-descent, MIT License) using only Python,
SymPy, and ``src/pari_descent_adapter.py`` (zero SageMath, zero Magma, zero GRH).

For a curve with full rational 2-torsion ``E : y^2 = (x - e1)(x - e2)(x - e3)``:
1. Every class ``alpha = (d1, d2, d3)`` in ``Sel^(2)(E/Q)`` yields a binary
   quartic ``g_alpha(X, Z)`` by parametrizing the diagonal conic
   ``d1*z1^2 - d2*z2^2 + (e1 - e2)*z0^2 = 0`` via ``pari.qfsolve`` and
   substituting into ``d3*z3^2 = d1*z1^2 + (e1 - e3)*z0^2``.
2. The quartic is normalized to match the working invariants ``(I, J)`` of ``E``.
3. Because ``phi^3 - 3*I*phi + J`` splits completely over ``Q`` into three
   distinct rational roots, the cubic etale algebra is ``Q x Q x Q`` and the
   product square root ``m = sqrt(z(g1)*z(g2)*z(g3))`` is verified by exact
   rational square roots — zero number-field arithmetic needed!
4. The local Hilbert symbols are summed over ``{'real'} U pairing_support``
   (Fisher Remark 3.3), giving the exact, self-verifying Cassels-Tate bit.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from itertools import count, pairwise
from math import gcd, isqrt, lcm

import sympy as sp

from pari_descent_adapter import hilbert_bit, rational_conic_point

X, Z = sp.symbols("X Z")


def _to_frac(c) -> Fraction:
    if isinstance(c, Fraction):
        return c
    if isinstance(c, sp.Rational):
        return Fraction(int(c.p), int(c.q))
    return Fraction(int(c))


def _to_sp(c) -> sp.Rational:
    if isinstance(c, Fraction):
        return sp.Rational(c.numerator, c.denominator)
    return sp.Rational(c)


def quartic_invariants(f: tuple[sp.Rational, ...]) -> tuple[sp.Rational, sp.Rational]:
    """Return classical invariants (I, J) for ascending binary quartic f = (e, d, c, b, a)."""
    e, d, c, b, a = f
    I = 12 * a * e - 3 * b * d + c * c
    J = 72 * a * c * e - 27 * a * d * d - 27 * b * b * e + 9 * b * c * d - 2 * c**3
    return I, J


def curve_working_invariants(e1: int, e2: int, e3: int) -> tuple[sp.Rational, sp.Rational]:
    """Return (I, J) of y^2 = (x - e1)(x - e2)(x - e3)."""
    a2 = -(e1 + e2 + e3)
    a4 = e1 * e2 + e1 * e3 + e2 * e3
    a6 = -e1 * e2 * e3
    b2 = 4 * a2
    b4 = 2 * a4
    b6 = 4 * a6
    return sp.Rational(b2 * b2 - 24 * b4, 16), sp.Rational(-(b2**3) + 36 * b2 * b4 - 216 * b6, 32)


def binary_value(coeffs: tuple[sp.Rational, ...], x: sp.Rational, z: sp.Rational) -> sp.Rational:
    n = len(coeffs) - 1
    return sum((c * x**i * z ** (n - i) for i, c in enumerate(coeffs)), sp.S.Zero)


def change_parameters(f: tuple[sp.Rational, ...], M: sp.Matrix) -> tuple[sp.Rational, ...]:
    u, v = M * sp.Matrix((X, Z))
    form = sp.Poly(sp.expand(binary_value(f, u, v)), X, Z, domain=sp.QQ)
    return tuple(form.coeff_monomial(X**i * Z ** (4 - i)) for i in range(5))


def quartic_z(f: tuple[sp.Rational, ...]) -> tuple[sp.Rational, sp.Rational, sp.Rational]:
    """Cubic-algebra invariant z(g) = ((3b^2 - 8ac)/3, 4a/3, 0) in Q[phi]/(phi^3 - 3I*phi + J)."""
    _e, _d, c, b, a = f
    return (sp.Rational(3 * b * b - 8 * a * c, 3), sp.Rational(4 * a, 3), sp.S.Zero)


def quartic_hessian(f: tuple[sp.Rational, ...]) -> tuple[sp.Rational, ...]:
    e, d, c, b, a = f
    return (
        3 * d * d - 8 * c * e,
        4 * (c * d - 6 * b * e),
        2 * (2 * c * c - 24 * a * e - 3 * b * d),
        4 * (b * c - 6 * a * d),
        3 * b * b - 8 * a * c,
    )


def quartic_H(f: tuple[sp.Rational, ...]) -> tuple[sp.Expr, sp.Expr, sp.Expr]:
    I, _ = quartic_invariants(f)
    g = binary_value(f, X, Z)
    h = binary_value(quartic_hessian(f), X, Z)
    return (
        sp.expand(sp.diff(h, X, 2) / 36 + 2 * I * Z * Z / 9),
        sp.expand(sp.diff(g, X, 2) / 9),
        -sp.Rational(2, 9) * Z * Z,
    )


def _split_cubic_roots(I: sp.Rational, J: sp.Rational) -> tuple[sp.Rational, sp.Rational, sp.Rational]:
    """Return the three rational roots of phi^3 - 3*I*phi + J = 0."""
    phi = sp.Symbol("phi")
    poly = sp.Poly(phi**3 - 3 * I * phi + J, phi, domain=sp.QQ)
    roots = sp.roots(poly, phi)
    out: list[sp.Rational] = []
    for r, mult in roots.items():
        if not isinstance(r, sp.Rational):
            raise TypeError("cubic does not split over Q")
        out.extend([r] * mult)
    if len(out) != 3 or len(set(out)) != 3:
        raise ValueError(f"expected 3 distinct rational roots, got {out}")
    return (out[0], out[1], out[2])


def _eval_at_roots(
    triple: tuple[sp.Expr, sp.Expr, sp.Expr],
    roots: tuple[sp.Rational, sp.Rational, sp.Rational],
) -> tuple[sp.Expr, sp.Expr, sp.Expr]:
    c0, c1, c2 = triple
    return tuple(c0 + c1 * r + c2 * r * r for r in roots)  # type: ignore[return-value]


def _rat_sqrt(q: sp.Rational) -> sp.Rational:
    q = sp.Rational(q)
    if q < 0:
        raise ValueError(f"negative rational has no Q sqrt: {q}")
    np, nq = int(q.p), int(q.q)
    sp_, sq_ = isqrt(np), isqrt(nq)
    if sp_ * sp_ != np or sq_ * sq_ != nq:
        raise ValueError(f"not a rational square: {q}")
    return sp.Rational(sp_, sq_)


def _lagrange_phi2_coeff(
    vals: tuple[sp.Expr, sp.Expr, sp.Expr],
    roots: tuple[sp.Rational, sp.Rational, sp.Rational],
) -> sp.Expr:
    """Coefficient of phi^2 in the unique quadratic interpolating (roots[i], vals[i])."""
    r0, r1, r2 = roots
    v0, v1, v2 = vals
    return (
        v0 / ((r0 - r1) * (r0 - r2))
        + v1 / ((r1 - r0) * (r1 - r2))
        + v2 / ((r2 - r0) * (r2 - r1))
    )


def _parametrize_diagonal_conic(
    c0: Fraction, c1: Fraction, c2: Fraction, P: tuple[Fraction, Fraction, Fraction]
) -> tuple[sp.Expr, sp.Expr, sp.Expr]:
    """Parametrize c0*z0^2 + c1*z1^2 + c2*z2^2 = 0 from nonzero point P = (p0, p1, p2).

    Sets z = X*P + Z*Q where Q is chosen so P^T C Q != 0; the second intersection
    of the line through P in direction Q with the conic gives homogeneous degree-2
    forms (z0(X,Z), z1(X,Z), z2(X,Z)).
    """
    coeffs = (_to_sp(c0), _to_sp(c1), _to_sp(c2))
    Ps = tuple(_to_sp(x) for x in P)
    # Pick standard basis vector Q not tangent to conic at P
    Q: tuple[sp.Rational, sp.Rational, sp.Rational] | None = None
    for idx in range(3):
        cand = tuple(sp.S.One if i == idx else sp.S.Zero for i in range(3))
        if sum(coeffs[i] * Ps[i] * cand[i] for i in range(3)) != 0:
            Q = cand  # type: ignore[assignment]
            break
    assert Q is not None
    # On line t*P + s*Q: t^2 * 0 + 2*t*s*(P.Q) + s^2*(Q.Q) = 0
    # So t = -(Q.Q)*Z, s = 2*(P.Q)*X gives z(X, Z) = -(Q.Q)*Z*P + 2*(P.Q)*X*Q?
    # Wait: use (X*P + Z*Q) plugged into quadratic? That leaves t = -Q.Q*Z^2, s = 2*(P.Q)*X*Z + ...
    # Standard stereographic parametrization: pick R independent of P, Q with Q on tangent plane:
    # Let (A, B) be a line at infinity in (u, v): z = (P.L)*L_pt - ...
    # Simplest general formula: pick R with P^T C R != 0, then project from P to plane R^T C z = 0:
    # For any (X, Z) parameterizing the tangent-complement line, z(X,Z) = 2*(P.W)*W - (W.W)*P
    # where W = X*W1 + Z*W2 spans a 2D plane not containing P!
    if Ps[0] != 0:
        W1 = (sp.S.Zero, sp.S.One, sp.S.Zero)
        W2 = (sp.S.Zero, sp.S.Zero, sp.S.One)
    elif Ps[1] != 0:
        W1 = (sp.S.One, sp.S.Zero, sp.S.Zero)
        W2 = (sp.S.Zero, sp.S.Zero, sp.S.One)
    else:
        W1 = (sp.S.One, sp.S.Zero, sp.S.Zero)
        W2 = (sp.S.Zero, sp.S.One, sp.S.Zero)
    W = tuple(X * W1[i] + Z * W2[i] for i in range(3))
    pw = sum(coeffs[i] * Ps[i] * W[i] for i in range(3))
    ww = sum(coeffs[i] * W[i] * W[i] for i in range(3))
    zs = tuple(sp.expand(2 * pw * W[i] - ww * Ps[i]) for i in range(3))
    assert sp.expand(sum(coeffs[i] * zs[i] ** 2 for i in range(3))) == 0
    return zs  # type: ignore[return-value]


def quartic_for_selmer_class(
    e1: int, e2: int, e3: int, alpha: tuple[int, int, int], pari
) -> tuple[sp.Rational, ...]:
    """Construct a binary quartic g_alpha(X, Z) with the exact invariants (I, J) of E."""
    d1, d2, d3 = alpha
    # Conic: (e1 - e2)*z0^2 + d1*z1^2 - d2*z2^2 = 0
    c0, c1, c2 = Fraction(e1 - e2), Fraction(d1), Fraction(-d2)
    P = rational_conic_point(pari, [[c0, 0, 0], [0, c1, 0], [0, 0, c2]])
    z0, z1, _z2 = _parametrize_diagonal_conic(c0, c1, c2, P)
    # Substitute into w^2 = d3 * (d1*z1^2 + (e1 - e3)*z0^2)
    poly_expr = sp.expand(sp.Integer(d3) * (sp.Integer(d1) * z1**2 + sp.Integer(e1 - e3) * z0**2))
    poly = sp.Poly(poly_expr, X, Z, domain=sp.QQ)
    f0 = tuple(poly.coeff_monomial(X**i * Z ** (4 - i)) for i in range(5))

    # Match target invariants (I_E, J_E) by scaling X, Z or Y!
    # Check ratio I0 / I_E and J0 / J_E: for a 2-covering obtained by substituting into
    # d3*z3^2 = d1*z1^2 + (e1-e3)*z0^2, I0 = u^4 * I_E and J0 = u^6 * J_E for some rational u!
    I_t, J_t = curve_working_invariants(e1, e2, e3)
    I0, J0 = quartic_invariants(f0)
    # Wait: scale f0 by a rational square s^2 so (I_s, J_s) = (s^4 I0, s^6 J0) matches (I_t, J_t)
    # Actually, compute u^2 = (J0 / J_t) / (I0 / I_t) (when I_t != 0 and J_t != 0)!
    if I_t != 0 and J_t != 0:
        u2 = (J0 / J_t) / (I0 / I_t)
        u = _rat_sqrt(u2)
        f_scaled = tuple(c / (u * u) for c in f0)
    elif J_t == 0:
        # I0 / I_t = u^4
        u2 = _rat_sqrt(I0 / I_t)
        u = _rat_sqrt(u2)
        f_scaled = tuple(c / (u * u) for c in f0)
    else:
        raise ValueError("I_t == 0 not supported in this helper")

    # Wait: scaling Y -> Y/u multiplies f by u^2, which multiplies I by u^4 and J by u^6
    # Verify invariants directly, and flip sign/factor if needed
    # Also ensure f[4] != 0 and norm(z(f)) != 0 via determinant-1 SL_2(Z) change
    If, Jf = quartic_invariants(f_scaled)
    if (If, Jf) != (I_t, J_t):
        # Try multiplying by u^2 instead? Wait: u^2 = J0*I_t / (J_t*I0) -> scale X -> X/u, or f -> f/u^2
        # For f_new = s * f_0, I_new = s^2 I0, J_new = s^3 J0
        s = (J_t / J0) / (I_t / I0)
        # s must be a rational square to preserve the curve isomorphism class!
        sr = _rat_sqrt(s)
        f_scaled = tuple(c * (sr * sr) for c in f0)
        If, Jf = quartic_invariants(f_scaled)
        if (If, Jf) != (I_t, J_t):
            # Try determinant scaling: X -> (1/det)*X, which scales I by det^4, J by det^6
            f_scaled = change_parameters(f0, sp.diag(sp.S.One / sr, sp.S.One))
            If, Jf = quartic_invariants(f_scaled)
            assert (If, Jf) == (I_t, J_t), f"invariant mismatch: {(If, Jf)} vs {(I_t, J_t)}"

    roots = _split_cubic_roots(I_t, J_t)
    for k in count(-1):
        M = sp.eye(2) if k == -1 else sp.Matrix([[k, -1], [1, 0]])
        fc = change_parameters(f_scaled, M)
        if not fc[4]:
            continue
        z_vals = _eval_at_roots(quartic_z(fc), roots)
        if all(v != 0 for v in z_vals):
            assert quartic_invariants(fc) == (I_t, J_t)
            return fc
    raise RuntimeError("unreachable")


def _pairing_support(g: tuple[sp.Rational, ...], gamma: tuple[sp.Rational, ...], hilb_param: sp.Rational, pari) -> tuple[int, ...]:
    t = sp.Symbol("t")
    disc = sp.discriminant(sum(c * t**i for i, c in enumerate(g)), t)
    denom = lcm(*(int(c.q) for c in gamma))
    content = gcd(*(abs(int(c * denom)) for c in gamma))
    nums = [2, 3, 5, 7, abs(int(sp.Rational(disc).p)), abs(int(sp.Rational(disc).q)),
            abs(int(hilb_param.p)), abs(int(hilb_param.q)), denom, content]
    nums.extend(int(c.q) for c in g)
    primes: set[int] = set()
    for n in nums:
        if n and n > 1:
            fac = pari.factor(n)
            for i in range(fac.nrows()):
                primes.add(int(fac[i, 0]))
    return tuple(sorted(primes))


def _local_samples(place: str | int, g: tuple[sp.Rational, ...]):
    if place == "real":
        t = sp.Symbol("t")
        poly = sp.Poly(sum(c * t**i for i, c in enumerate(g)), t, domain=sp.QQ)
        intervals = [list(I) for I, _ in poly.intervals()]
        for i in range(len(intervals) - 1):
            while intervals[i][1] >= intervals[i + 1][0]:
                for j in (i, i + 1):
                    a, b = intervals[j]
                    if a != b:
                        intervals[j] = list(poly.refine_root(a, b, steps=1))
        if not intervals:
            gaps = [(sp.Integer(-1), sp.Integer(1))]
        else:
            gaps = [(intervals[0][0] - 2, intervals[0][0] - 1)]
            gaps += [(a[1], b[0]) for a, b in pairwise(intervals)]
            gaps += [(intervals[-1][1] + 1, intervals[-1][1] + 2)]
        for a, b in gaps:
            for n in (1, 2, 3):
                yield sp.Rational((4 - n) * a + n * b, 4), sp.S.One
        return
    p = int(place)
    yield sp.S.One, sp.S.Zero
    for n in range(-8, 9):
        yield sp.Integer(n), sp.S.One
        if n:
            yield sp.S.One, sp.Integer(p * n)
    for height in range(1, 65):
        for b in range(1, height + 1):
            nums = range(-height, height + 1) if b == height else (-height, height)
            for a in nums:
                if gcd(a, b) == 1:
                    yield sp.Integer(a), sp.Integer(b)
    for n in count(9):
        yield sp.Integer(n), sp.S.One
        yield sp.Integer(-n), sp.S.One
        yield sp.S.One, sp.Integer(p * n)
        yield sp.S.One, sp.Integer(-p * n)


def _is_local_square(val: sp.Rational, place: str | int, pari) -> bool:
    if val == 0:
        return False
    if place == "real":
        return bool(val > 0)
    # Exact test: val is a square in Q_p^* iff its p-adic valuation is even and its unit part is a
    # square (a quadratic residue mod p for odd p, 1 mod 8 for p = 2). A fixed O(p^k) precision
    # would wrongly report a square once the valuation reaches k (e.g. 3 * 2^20 over Q_2).
    p = int(place)
    num, den = int(val.p), int(val.q)
    v = 0
    while num % p == 0:
        num //= p
        v += 1
    while den % p == 0:
        den //= p
        v -= 1
    if v % 2:
        return False
    unit = num * den  # same square class as num / den
    if p == 2:
        return unit % 8 == 1
    return pow(unit % p, (p - 1) // 2, p) == 1


@dataclass(frozen=True)
class FisherPairingResult:
    alpha: tuple[int, int, int]
    beta: tuple[int, int, int]
    bit: int
    support: tuple[int, ...]
    local_bits: tuple[tuple[str | int, int], ...]


def _mul_triple(u: tuple[int, int, int], v: tuple[int, int, int]) -> tuple[int, int, int]:
    from qc_eval import squarefree_part

    return (
        squarefree_part(u[0] * v[0]),
        squarefree_part(u[1] * v[1]),
        squarefree_part(u[2] * v[2]),
    )


def fisher_ct_pair(
    e1: int,
    e2: int,
    e3: int,
    alpha: tuple[int, int, int],
    beta: tuple[int, int, int],
    pari,
    *,
    max_local_trials: int = 50000,
) -> FisherPairingResult:
    """Compute exact Cassels-Tate pairing bit <alpha, beta>_CT via Fisher Theorem 3.1."""
    from qc_eval import squarefree_part

    # Shift each Selmer label by T_3 = (e3-e1, e3-e2, (e3-e1)(e3-e2)) so that
    # z(g_alpha) in Q[phi]/(phi^3 - 3I*phi + J) carries the exact canonical label.
    T3 = (
        squarefree_part(e3 - e1),
        squarefree_part(e3 - e2),
        squarefree_part((e3 - e1) * (e3 - e2)),
    )
    a_s = _mul_triple(alpha, T3)
    b_s = _mul_triple(beta, T3)
    c_s = _mul_triple(_mul_triple(alpha, beta), T3)
    I_t, J_t = curve_working_invariants(e1, e2, e3)
    roots = _split_cubic_roots(I_t, J_t)

    g1 = quartic_for_selmer_class(e1, e2, e3, a_s, pari)
    g2 = quartic_for_selmer_class(e1, e2, e3, b_s, pari)
    g3 = quartic_for_selmer_class(e1, e2, e3, c_s, pari)

    z1 = _eval_at_roots(quartic_z(g1), roots)
    z2 = _eval_at_roots(quartic_z(g2), roots)
    z3 = _eval_at_roots(quartic_z(g3), roots)
    m = tuple(_rat_sqrt(z1[i] * z2[i] * z3[i]) for i in range(3))

    H1_vals = _eval_at_roots(quartic_H(g1), roots)
    gamma_vals = tuple((z2[i] * z3[i] / m[i]) * H1_vals[i] for i in range(3))
    gamma_expr = sp.expand(_lagrange_phi2_coeff(gamma_vals, roots))
    gamma_poly = sp.Poly(gamma_expr, X, Z, domain=sp.QQ)
    gamma = tuple(gamma_poly.coeff_monomial(X**i * Z ** (2 - i)) for i in range(3))
    if not any(gamma):
        raise ArithmeticError("Fisher quadratic gamma is identically zero")

    hilb_param = g2[4]
    support = _pairing_support(g1, gamma, hilb_param, pari)
    local_bits: list[tuple[str | int, int]] = []
    for place in ("real", *support):
        if _is_local_square(hilb_param, place, pari):
            local_bits.append((place, 0))
            continue
        found = False
        for trials, (a, b) in enumerate(_local_samples(place, g1), start=1):
            if trials > max_local_trials:
                raise RuntimeError(f"exceeded {max_local_trials} local trials at place={place}")
            val = binary_value(g1, a, b)
            gval = binary_value(gamma, a, b)
            if val and gval and _is_local_square(val, place, pari):
                bit = hilbert_bit(pari, _to_frac(hilb_param), _to_frac(gval), place)
                local_bits.append((place, bit))
                found = True
                break
        if not found:
            raise ArithmeticError(f"no local point found at place={place}")

    total = sum(b for _, b in local_bits) % 2
    return FisherPairingResult(alpha, beta, total, support, tuple(local_bits))


def sel2_basis(e1: int, e2: int, e3: int) -> list[tuple[int, int, int]]:
    """Return a basis of Sel^(2)(E/Q) as squarefree triples (d1, d2, d3)."""
    import descent_cert
    from qc_eval import squarefree_part

    d12, d13, d23 = e2 - e1, e3 - e1, e3 - e2
    odd_primes = sorted(
        set(
            descent_cert.prime_factors(d12)
            + descent_cert.prime_factors(d13)
            + descent_cert.prime_factors(d23)
        )
        - {2}
    )
    S = [-1, 2] + odd_primes
    local_vecs = {}
    for q in [0, 2] + odd_primes:
        _, vecs = descent_cert.find_local_image_witnesses(e1, e2, e3, q)
        local_vecs[q] = vecs
    ncols, rows = descent_cert._build_selmer_matrix(e1, e2, e3, odd_primes, local_vecs)
    A = [list(r) for r in rows]
    piv = []
    r = 0
    for c in range(ncols):
        found = next((i for i in range(r, len(A)) if A[i][c]), None)
        if found is None:
            continue
        A[r], A[found] = A[found], A[r]
        for i in range(len(A)):
            if i != r and A[i][c]:
                for j in range(c, ncols):
                    A[i][j] ^= A[r][j]
        piv.append(c)
        r += 1
    free = [c for c in range(ncols) if c not in piv]
    k = len(S)
    basis: list[tuple[int, int, int]] = []
    for fc in free:
        v = [0] * ncols
        v[fc] = 1
        for i, pc in enumerate(piv):
            if A[i][fc]:
                v[pc] = 1
        d1, d2 = 1, 1
        for j, q in enumerate(S):
            if v[j]:
                d1 *= q
            if v[k + j]:
                d2 *= q
        basis.append((d1, d2, squarefree_part(d1 * d2)))
    return basis


def cassels_tate_matrix(e1: int, e2: int, e3: int, pari) -> dict:
    """Compute the full symmetric alternating Cassels-Tate matrix on Sel^(2)(E/Q)."""
    import descent_cert

    basis = sel2_basis(e1, e2, e3)
    d = len(basis)
    mat = [[0] * d for _ in range(d)]
    for i in range(d):
        for j in range(d):
            if i == j:
                continue
            mat[i][j] = fisher_ct_pair(e1, e2, e3, basis[i], basis[j], pari).bit
    ct_rank = descent_cert.f2_rank(mat)
    return {
        "roots": [e1, e2, e3],
        "basis": [list(b) for b in basis],
        "selmer_dim": d,
        "matrix": mat,
        "ct_rank": ct_rank,
        "rank_upper_before_ct": d - 2,
        "rank_upper_after_ct": d - 2 - ct_rank,
    }
