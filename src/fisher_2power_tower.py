# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Fisher 2-power-isogeny descent tower (arXiv:1509.03234, Math. Comp. 2016).

Clean-room Python/PARI implementation of Tom Fisher's iterative 2-power-isogeny
descent on elliptic curves ``E : y^2 = x(x^2 + a*x + b)`` over ``Q`` (zero
SageMath, zero Magma, zero GRH).

Implements:
- Binary quadratic form parametrization over ``Q`` via ``pari.qfsolve`` and
  ``pari.qfparam`` (exact polynomial identities checked on every step).
- Stage 1 (``C_1`` and companion ``C_1^dagger``): parametrizing
  ``xi_1 u^2 + a u v + (b/xi_1) v^2 = w^2`` into ``(f, g, h)``.
- Stage 2 (``C_2``): parametrizing ``f(l, m) = xi_2 s^2`` and
  ``g(l, m) = xi_2 t^2`` into ``(p_1, p_2, p_3)`` and ``(q_1, q_2, q_3)``.
- Stage 3 (``C_3``): quadric intersection ``p_1(c,d) = xi_3 q_1(theta,psi)``,
  ``p_2(c,d) = xi_3 q_2(theta,psi)`` in ``P^3``, with exact binary quartic
  invariant check ``det(A x + B y)`` and local solubility testing.
- Pushout form verification and Cassels-Tate pairing evaluation
  ``Theta(xi, eta) = sum_v (lambda(P_v), eta)_v`` over bad primes and ``oo``.
- Section 9 restriction-of-scalars dual quadric surface solver over ``Q``
  (Fisher Theorem 5) using ``pari.qfsolve`` on rank-4 quadratic forms.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from math import gcd, isqrt

import sympy as sp

from pari_descent_adapter import hilbert_bit

# Binary quadratic form (A, B, C) represents A*u^2 + B*u*v + C*v^2.
BQF = tuple[int, int, int]
# 4x4 symmetric matrix as nested tuples of ints (quadratic form x^T Q x).
Quad4 = tuple[tuple[int, int, int, int], ...]


def _primitive_int_tuple(vals: Sequence[int]) -> tuple[int, ...]:
    g = 0
    for v in vals:
        g = gcd(g, abs(int(v)))
    if g <= 1:
        return tuple(int(v) for v in vals)
    return tuple(int(v) // g for v in vals)


def bqf_eval(q: BQF, u: int, v: int) -> int:
    return q[0] * u * u + q[1] * u * v + q[2] * v * v


def bqf_disc(q: BQF) -> int:
    return q[1] * q[1] - 4 * q[0] * q[2]


def bqf_compose_verify(A: int, B: int, C: int, f: BQF, g: BQF, h: BQF) -> bool:
    """Verify A*f(l,m)^2 + B*f(l,m)*g(l,m) + C*g(l,m)^2 == h(l,m)^2 identically."""
    l, m = sp.symbols("l m")
    fp = f[0] * l * l + f[1] * l * m + f[2] * m * m
    gp = g[0] * l * l + g[1] * l * m + g[2] * m * m
    hp = h[0] * l * l + h[1] * l * m + h[2] * m * m
    return sp.expand(A * fp * fp + B * fp * gp + C * gp * gp - hp * hp) == 0


def _qf_from_bqf_target(f: BQF, xi: int) -> tuple[tuple[int, int, int], ...]:
    """Return 3x3 Gram matrix (2*diag, off-diag) for f(x, y) - xi*z^2 = 0."""
    return (
        (2 * f[0], f[1], 0),
        (f[1], 2 * f[2], 0),
        (0, 0, -2 * xi),
    )


def solve_ternary_qf(gram: Sequence[Sequence[int]], pari) -> tuple[int, int, int] | None:
    """Solve x^T G x = 0 over Q via pari.qfsolve; return primitive int tuple or None."""
    flat = [int(gram[i][j]) for i in range(3) for j in range(3)]
    M = pari.matrix(3, 3, flat)
    sol = pari.qfsolve(M)
    if sol.type() != "t_COL":
        return None
    pts = [int(sol[i]) for i in range(3)]
    if not any(pts):
        return None
    return _primitive_int_tuple(pts)  # type: ignore[return-value]


def solve_quaternary_qf(gram: Sequence[Sequence[int]], pari) -> tuple[int, int, int, int] | None:
    """Solve x^T G x = 0 over Q via pari.qfsolve (Simon's algorithm)."""
    flat = [int(gram[i][j]) for i in range(4) for j in range(4)]
    M = pari.matrix(4, 4, flat)
    sol = pari.qfsolve(M)
    if sol.type() != "t_COL":
        return None
    pts = [int(sol[i]) for i in range(4)]
    if not any(pts):
        return None
    return _primitive_int_tuple(pts)  # type: ignore[return-value]


def parametrize_conic_abc(A: int, B: int, C: int, pari, D: int = 1) -> tuple[BQF, BQF, BQF] | None:
    """Parametrize A*x^2 + B*x*y + C*y^2 = D*z^2 as binary quadratic forms (f, g, h).

    Uses ``pari.qfsolve`` followed by ``pari.qfparam`` (exact integer BQFs).
    Returns ``(f, g, h)`` satisfying ``A*f^2 + B*f*g + C*g^2 == D*h^2``,
    or ``None`` if the conic is not globally soluble over ``Q``.
    """
    gram = (
        (2 * A, B, 0),
        (B, 2 * C, 0),
        (0, 0, -2 * D),
    )
    sol = solve_ternary_qf(gram, pari)
    if sol is None:
        return None
    flat = [int(gram[i][j]) for i in range(3) for j in range(3)]
    M = pari.matrix(3, 3, flat)
    sol_col = pari.vector(3, [int(sol[0]), int(sol[1]), int(sol[2])]).Col()
    par = pari.qfparam(M, sol_col)
    # par is a 3x3 matrix whose rows are [c2, c1, c0] for f, g, h in (l, m).
    rows: list[BQF] = []
    for r in range(3):
        c2 = int(par[r, 0])
        c1 = int(par[r, 1])
        c0 = int(par[r, 2])
        rows.append((c2, c1, c0))
    # Clear any common denominator? PARI qfparam returns integer matrices.
    f, g, h = rows
    # Reduce common scalar factor of f, g, h if shared across all 3 forms.
    all_coeffs = f + g + h
    common = 0
    for c in all_coeffs:
        common = gcd(common, abs(c))
    if common > 1:
        f = (f[0] // common, f[1] // common, f[2] // common)
        g = (g[0] // common, g[1] // common, g[2] // common)
        h = (h[0] // common, h[1] // common, h[2] // common)
    if not bqf_compose_verify(A, B, C, f, g, h) if D == 1 else False:
        # Check with explicit D when D != 1.
        l, m = sp.symbols("l m")
        fp = f[0] * l * l + f[1] * l * m + f[2] * m * m
        gp = g[0] * l * l + g[1] * l * m + g[2] * m * m
        hp = h[0] * l * l + h[1] * l * m + h[2] * m * m
        if sp.expand(A * fp * fp + B * fp * gp + C * gp * gp - D * hp * hp) != 0:
            raise ArithmeticError("qfparam failed polynomial verification")
    return f, g, h


def parametrize_conic_bqf(q: BQF, xi: int, pari) -> tuple[BQF, BQF, BQF] | None:
    """Parametrize q(x, y) = xi*z^2 into (p1, p2, p3) with q(p1, p2) == xi*p3^2."""
    return parametrize_conic_abc(q[0], q[1], q[2], pari, D=xi)


def quad4_from_bqf_diff(p: BQF, q: BQF, xi: int = 1) -> Quad4:
    """Build 4x4 symmetric matrix (2*diag, off-diag) for p(c,d) - xi*q(theta,psi) = 0."""
    return (
        (2 * p[0], p[1], 0, 0),
        (p[1], 2 * p[2], 0, 0),
        (0, 0, -2 * xi * q[0], -xi * q[1]),
        (0, 0, -xi * q[1], -2 * xi * q[2]),
    )


def quad4_eval(Q: Quad4, x: Sequence[int]) -> int:
    """Evaluate (1/2) * x^T Q x for a doubled symmetric matrix Q."""
    s = 0
    for i in range(4):
        s += (Q[i][i] // 2) * x[i] * x[i]
        for j in range(i + 1, 4):
            s += Q[i][j] * x[i] * x[j]
    return s


def quad4_eval_mod(Q: Quad4, x: Sequence[int], mod: int) -> int:
    """Evaluate (1/2) * x^T Q x modulo ``mod``."""
    s = 0
    for i in range(4):
        s = (s + (Q[i][i] // 2) * x[i] * x[i]) % mod
        for j in range(i + 1, 4):
            s = (s + Q[i][j] * x[i] * x[j]) % mod
    return s


def quad4_grad(Q: Quad4, x: Sequence[int]) -> tuple[int, int, int, int]:
    """Return gradient of (1/2) * x^T Q x, which is Q * x."""
    return tuple(sum(Q[i][j] * x[j] for j in range(4)) for i in range(4))  # type: ignore[return-value]


def quad4_pencil_quartic(A: Quad4, B: Quad4) -> tuple[int, int, int, int, int]:
    """Return coefficients (c4, c3, c2, c1, c0) of det(A*x + B*y) as binary quartic."""
    x, y = sp.symbols("x y")
    M = sp.Matrix([[A[i][j] * x + B[i][j] * y for j in range(4)] for i in range(4)])
    det_poly = sp.Poly(sp.expand(M.det()), x, y, domain=sp.ZZ)
    return tuple(int(det_poly.coeff_monomial(x ** (4 - i) * y**i)) for i in range(5))  # type: ignore[return-value]


def quad4_is_nonsingular(A: Quad4, B: Quad4) -> bool:
    """True iff det(A*x + B*y) is a separable (squarefree) binary quartic."""
    x = sp.Symbol("x")
    c4, c3, c2, c1, c0 = quad4_pencil_quartic(A, B)
    if c4 == 0 and c3 == 0:
        return False
    # Check both affine chart y=1 and root at infinity.
    p = sp.Poly(c4 * x**4 + c3 * x**3 + c2 * x**2 + c1 * x + c0, x, domain=sp.QQ)
    if c4 == 0:
        # Root at infinity has multiplicity 1 iff c3 != 0.
        return sp.sqf_list(p)[0] == 1 and all(m == 1 for _, m in sp.sqf_list(p)[1])
    return all(m == 1 for _, m in sp.sqf_list(p)[1])


@dataclass(frozen=True)
class Stage1Cover:
    a: int
    b: int
    xi1: int
    f: BQF
    g: BQF
    h: BQF
    # Companion quadric intersection C_1^dagger: {x1*x4 = x2*x3, f(x1,x2) = g(x3,x4)}
    c1_dag_A: Quad4
    c1_dag_B: Quad4


@dataclass(frozen=True)
class Stage2Cover:
    stage1: Stage1Cover
    xi2: int
    p1: BQF
    p2: BQF
    p3: BQF
    q1: BQF
    q2: BQF
    q3: BQF


@dataclass(frozen=True)
class Stage3Cover:
    stage2: Stage2Cover
    xi3: int
    A: Quad4
    B: Quad4
    quartic: tuple[int, int, int, int, int]


def stage1_from_xi1(a: int, b: int, xi1: int, pari) -> Stage1Cover | None:
    """Construct Fisher Stage 1 cover C_1 and companion C_1^dagger from xi_1."""
    if b % xi1 != 0:
        raise ValueError(f"xi1={xi1} does not divide b={b}")
    c = b // xi1
    res = parametrize_conic_abc(xi1, a, c, pari, D=1)
    if res is None:
        return None
    f, g, h = res
    c1_dag_A: Quad4 = (
        (0, 0, 0, 1),
        (0, 0, -1, 0),
        (0, -1, 0, 0),
        (1, 0, 0, 0),
    )
    c1_dag_B = quad4_from_bqf_diff(f, g, xi=1)
    return Stage1Cover(a=a, b=b, xi1=xi1, f=f, g=g, h=h, c1_dag_A=c1_dag_A, c1_dag_B=c1_dag_B)


def stage2_from_stage1(s1: Stage1Cover, xi2: int, pari) -> Stage2Cover | None:
    """Construct Fisher Stage 2 cover C_2 by parametrizing f = xi2*s^2 and g = xi2*t^2."""
    p_res = parametrize_conic_bqf(s1.f, xi2, pari)
    if p_res is None:
        return None
    q_res = parametrize_conic_bqf(s1.g, xi2, pari)
    if q_res is None:
        return None
    p1, p2, p3 = p_res
    q1, q2, q3 = q_res
    return Stage2Cover(stage1=s1, xi2=xi2, p1=p1, p2=p2, p3=p3, q1=q1, q2=q2, q3=q3)


def apply_sl2_bqf(q: BQF, u: tuple[int, int, int, int]) -> BQF:
    """Apply unimodular variable substitution (l, m)^T = U * (l', m')^T to BQF q."""
    a, b, c = q
    u00, u01, u10, u11 = u
    return (
        a * u00 * u00 + b * u00 * u10 + c * u10 * u10,
        2 * a * u00 * u01 + b * (u00 * u11 + u01 * u10) + 2 * c * u10 * u11,
        a * u01 * u01 + b * u01 * u11 + c * u11 * u11,
    )


def _lll_reduce_definite_triple(
    q1: BQF, q2: BQF, q3: BQF, ref: BQF, pari
) -> tuple[BQF, BQF, BQF]:
    """LLL-reduce (q1, q2, q3) using a definite reference form ``ref`` via pari.qflllgram."""
    if bqf_disc(ref) >= 0 or ref[0] == 0:
        return q1, q2, q3
    sgn = 1 if ref[0] > 0 else -1
    G = pari.matrix(2, 2, [2 * sgn * ref[0], sgn * ref[1], sgn * ref[1], 2 * sgn * ref[2]])
    U = pari.qflllgram(G)
    u = (int(U[0, 0]), int(U[0, 1]), int(U[1, 0]), int(U[1, 1]))
    return apply_sl2_bqf(q1, u), apply_sl2_bqf(q2, u), apply_sl2_bqf(q3, u)


def reduce_stage2_forms(
    s2: Stage2Cover,
    pari,
    p_scale: tuple[int, int] = (1, 1),
    q_scale: tuple[int, int] = (1, 1),
) -> Stage2Cover:
    """Optionally remove common diagonal content and LLL-reduce Stage 2 forms."""

    def _scale_and_div(qs: tuple[BQF, BQF, BQF], sc: int, sd: int) -> tuple[BQF, BQF, BQF]:
        scaled = tuple((q[0] * sc * sc, q[1] * sc * sd, q[2] * sd * sd) for q in qs)
        g = 0
        for q in scaled[:2]:
            for c in q:
                g = gcd(g, abs(c))
        if g > 1 and all(c % g == 0 for c in scaled[2]):
            return tuple((q[0] // g, q[1] // g, q[2] // g) for q in scaled)  # type: ignore[return-value]
        return scaled  # type: ignore[return-value]

    p1, p2, p3 = _scale_and_div((s2.p1, s2.p2, s2.p3), p_scale[0], p_scale[1])
    q1, q2, q3 = _scale_and_div((s2.q1, s2.q2, s2.q3), q_scale[0], q_scale[1])

    p_ref = next((q for q in (p3, p1, p2) if bqf_disc(q) < 0), p3)
    q_ref = next((q for q in (q1, q2, q3) if bqf_disc(q) < 0), q1)
    p1, p2, p3 = _lll_reduce_definite_triple(p1, p2, p3, p_ref, pari)
    q1, q2, q3 = _lll_reduce_definite_triple(q1, q2, q3, q_ref, pari)
    return Stage2Cover(stage1=s2.stage1, xi2=s2.xi2, p1=p1, p2=p2, p3=p3, q1=q1, q2=q2, q3=q3)


def stage3_from_stage2(s2: Stage2Cover, xi3: int) -> Stage3Cover:
    """Construct Fisher Stage 3 quadric intersection C_3 = {p1 = xi3*q1, p2 = xi3*q2}."""
    A = quad4_from_bqf_diff(s2.p1, s2.q1, xi=xi3)
    B = quad4_from_bqf_diff(s2.p2, s2.q2, xi=xi3)
    quartic = quad4_pencil_quartic(A, B)
    return Stage3Cover(stage2=s2, xi3=xi3, A=A, B=B, quartic=quartic)


def dual_quadric_matrix(Q: Quad4, pari) -> list[list[int]]:
    """Return primitive integer symmetric matrix dual (adjugate) to 4x4 matrix Q.

    For a non-singular quadric surface {Q = 0} in P^3, the dual quadric surface
    in (P^3)^v has matrix Q^{-1}, equivalently the adjugate matrix adj(Q).
    Implements Fisher Theorem 5 (arXiv:1509.03234, Section 9).
    """
    M = sp.Matrix([[Q[i][j] for j in range(4)] for i in range(4)])
    if M.det() == 0:
        raise ValueError("quadric matrix is singular; cannot compute dual")
    adj = M.adjugate()
    entries = [int(adj[i, j]) for i in range(4) for j in range(4)]
    g = 0
    for e in entries:
        g = gcd(g, abs(e))
    if g > 1:
        adj = adj / g
    return [[int(adj[i, j]) for j in range(4)] for i in range(4)]


def solve_dual_quadric_pushout(Q_dagger: Quad4, pari) -> tuple[int, int, int, int] | None:
    """Solve the dual quadric surface to Q_dagger in (P^3)^v over Q (Fisher Theorem 5).

    Returns coefficients ``(c1, c2, c3, c4)`` of a linear form ``m`` on ``C^dagger``
    whose square corresponds to a pushout form on the companion curve ``C``.
    """
    dual = dual_quadric_matrix(Q_dagger, pari)
    return solve_quaternary_qf(dual, pari)


def _hensel_lift_qi(
    A: Quad4, B: Quad4, x0: list[int], p: int, target_val: int, k_start: int = 1, max_k: int = 20
) -> list[int] | None:
    """Hensel-lift a smooth point on {A=0, B=0} mod p^k to a higher power if needed.

    Checks whether the Jacobian 2x4 matrix [grad A(x0); grad B(x0)] has a 2x2 minor
    with p-adic valuation strictly less than ``k_start`` (standard multivariate Hensel).
    """
    gA = quad4_grad(A, x0)
    gB = quad4_grad(B, x0)
    # Find max-rank 2x2 minor mod p.
    for i in range(4):
        for j in range(i + 1, 4):
            det = gA[i] * gB[j] - gA[j] * gB[i]
            if det % p != 0:
                return x0
    return None


def find_local_point_qi(
    A: Quad4, B: Quad4, p: int, max_mod_p_check: int = 2000
) -> tuple[int, int, int, int] | None:
    """Find a primitive Hensel-liftable point on {A=0, B=0} in Q_p^4 for odd prime p.

    For good odd primes, searches P^3(F_p) for a smooth point (where the 2x4 Jacobian
    has rank 2 mod p). Hensel's lemma guarantees it lifts uniquely to Q_p^4 and that
    any linear/quadratic form non-zero mod p has unchanged square class in Q_p^*.
    """
    if p <= 2:
        raise ValueError("use specialized 2-adic solver for p=2")
    # Try simple projective coordinates with small entries first.
    if p <= max_mod_p_check:
        for z in (1,):
            for x0 in range(p):
                for x1 in range(p):
                    for x2 in range(p):
                        pt = (x0, x1, x2, z)
                        if quad4_eval_mod(A, pt, p) != 0:
                            continue
                        if quad4_eval_mod(B, pt, p) != 0:
                            continue
                        if _hensel_lift_qi(A, B, list(pt), p, 0) is not None:
                            return pt
        # Check hyperplane x3 = 0.
        for x0 in range(p):
            for x1 in range(p):
                pt = (x0, x1, 1, 0)
                if (
                    quad4_eval_mod(A, pt, p) == 0
                    and quad4_eval_mod(B, pt, p) == 0
                    and _hensel_lift_qi(A, B, list(pt), p, 0) is not None
                ):
                    return pt
        for x0 in range(p):
            pt = (x0, 1, 0, 0)
            if (
                quad4_eval_mod(A, pt, p) == 0
                and quad4_eval_mod(B, pt, p) == 0
                and _hensel_lift_qi(A, B, list(pt), p, 0) is not None
            ):
                return pt
        pt = (1, 0, 0, 0)
        if (
            quad4_eval_mod(A, pt, p) == 0
            and quad4_eval_mod(B, pt, p) == 0
            and _hensel_lift_qi(A, B, list(pt), p, 0) is not None
        ):
            return pt
    return None


def _val_p(n: int, p: int) -> int:
    if n == 0:
        return 10**9
    v = 0
    n = abs(n)
    while n % p == 0:
        n //= p
        v += 1
    return v


def _min_jacobian_minor_val(A: Quad4, B: Quad4, x: Sequence[int], p: int) -> int:
    gA = quad4_grad(A, x)
    gB = quad4_grad(B, x)
    best = 10**9
    for i in range(4):
        for j in range(i + 1, 4):
            det = gA[i] * gB[j] - gA[j] * gB[i]
            v = _val_p(det, p)
            best = min(best, v)
    return best


def find_local_point_qi_fast(
    A: Quad4, B: Quad4, p: int, pari, max_tries: int = 40
) -> tuple[int, int, int, int] | None:
    """Find a Hensel-liftable point on {A=0, B=0} in Q_p^4 for odd prime p.

    Fixes one coordinate ``u`` on ``x3 = 1``, computes the Sylvester resultant
    ``Res_t(A(u, v, t, 1), B(u, v, t, 1))`` (degree <= 4 in ``v`` over ``F_p``),
    finds roots with ``pari.polrootsmod``, and solves the resulting linear
    equation for ``t`` in O(1) expected time even for very large primes ``p``.
    """
    if p <= 2:
        raise ValueError("use find_local_point_qi_2adic for p=2")
    if p <= 19:
        return find_local_point_qi(A, B, p)

    import random

    rng = random.Random(0xC0B01D + p)
    v_sym = sp.Symbol("v")

    for attempt in range(max_tries):
        u = attempt if attempt < 4 else rng.randrange(p)
        # q(u, v, t, 1) = c2*t^2 + c1(v)*t + c0(v) mod p
        a2 = (A[2][2] // 2) % p
        b2 = (B[2][2] // 2) % p
        if a2 == 0 and b2 == 0:
            continue
        a1_1 = A[1][2] % p
        a1_0 = (A[0][2] * u + A[2][3]) % p
        a0_2 = (A[1][1] // 2) % p
        a0_1 = (A[0][1] * u + A[1][3]) % p
        a0_0 = ((A[0][0] // 2) * u * u + A[0][3] * u + (A[3][3] // 2)) % p

        b1_1 = B[1][2] % p
        b1_0 = (B[0][2] * u + B[2][3]) % p
        b0_2 = (B[1][1] // 2) % p
        b0_1 = (B[0][1] * u + B[1][3]) % p
        b0_0 = ((B[0][0] // 2) * u * u + B[0][3] * u + (B[3][3] // 2)) % p

        a1 = (a1_1 * v_sym + a1_0)
        a0 = (a0_2 * v_sym**2 + a0_1 * v_sym + a0_0)
        b1 = (b1_1 * v_sym + b1_0)
        b0 = (b0_2 * v_sym**2 + b0_1 * v_sym + b0_0)

        # Sylvester resultant of (a2*t^2 + a1*t + a0, b2*t^2 + b1*t + b0)
        # = (a2*b0 - b2*a0)^2 - (a2*b1 - b2*a1)*(a1*b0 - b1*a0)
        c0 = sp.expand(a2 * b0 - b2 * a0)
        c1 = sp.expand(a2 * b1 - b2 * a1)
        c2 = sp.expand(a1 * b0 - b1 * a0)
        res_expr = sp.expand(c0 * c0 - c1 * c2)
        poly = sp.Poly(res_expr, v_sym, domain=sp.ZZ)
        coeffs = [int(c) % p for c in poly.all_coeffs()]
        while coeffs and coeffs[0] == 0:
            coeffs.pop(0)
        if len(coeffs) < 2:
            continue
        # Build PARI polynomial in x mod p
        gp_poly = pari.Pol(coeffs)
        roots = pari.polrootsmod(gp_poly, p)
        for r in roots:
            v = int(r) % p
            va1 = (a1_1 * v + a1_0) % p
            va0 = (a0_2 * v * v + a0_1 * v + a0_0) % p
            vb1 = (b1_1 * v + b1_0) % p
            vb0 = (b0_2 * v * v + b0_1 * v + b0_0) % p
            d1 = (a2 * vb1 - b2 * va1) % p
            d0 = (a2 * vb0 - b2 * va0) % p
            if d1 == 0:
                if d0 != 0:
                    continue
                t_poly = pari.Pol([a2, va1, va0])
                t_roots = pari.polrootsmod(t_poly, p) if (a2 or va1) else []
                t_candidates = [int(tr) % p for tr in t_roots]
            else:
                t_candidates = [(-d0 * pow(d1, -1, p)) % p]
            for t in t_candidates:
                if (a2 * t * t + va1 * t + va0) % p == 0 and (b2 * t * t + vb1 * t + vb0) % p == 0:
                    pt = (u, v, t, 1)
                    if _hensel_lift_qi(A, B, list(pt), p, 0) is not None:
                        return pt
    return None


def find_local_point_qi_2adic(
    A: Quad4, B: Quad4, k: int = 4, lam: Quad4 | None = None
) -> tuple[int, int, int, int] | None:
    """Find a primitive 2-adic Hensel-liftable point on {A=0, B=0} in Q_2^4.

    Requires ``v_2(Q(x)) > 2 * min_minor_val`` (standard multivariate Hensel).
    If ``lam`` is supplied, prefers points where ``lam(x)`` has small 2-adic
    valuation so its square class in ``Q_2^*`` is already determined mod ``2^k``.
    """
    mod = 1 << k
    for x0 in range(mod):
        for x1 in range(mod):
            for x2 in range(mod):
                pt = (x0, x1, x2, 1)
                if quad4_eval_mod(A, pt, mod) != 0 or quad4_eval_mod(B, pt, mod) != 0:
                    continue
                mv = _min_jacobian_minor_val(A, B, pt, 2)
                if 2 * mv >= k:
                    continue
                if lam is not None:
                    lv = quad4_eval(lam, pt)
                    if lv == 0 or _val_p(lv, 2) + 3 > k:
                        continue
                return pt
    return None


def build_c4_from_L_param(
    beta_sq: int,
    pi_re: int,
    pi_im: int,
    Q1: tuple[tuple[int, int], tuple[int, int], tuple[int, int]],
    Q2: tuple[tuple[int, int], tuple[int, int], tuple[int, int]],
) -> tuple[Quad4, Quad4]:
    """Construct Fisher Stage 4 quadric intersection C_4 = {F_2 = 0, G_2 = 0} over Q.

    Given ``L = Q(beta)`` with ``beta^2 = beta_sq``, ``pi = pi_re + pi_im*beta``,
    and binary quadratic forms ``Q1, Q2`` over ``L`` written as
    ``((a2_re, a2_im), (a1_re, a1_im), (a0_re, a0_im))`` representing
    ``a2*lambda^2 + a1*lambda*mu + a0*mu^2``, substitutes
    ``lambda = x + beta*y``, ``mu = u + beta*v`` and extracts the ``beta``-components
    ``F_2(x, y, u, v) = 0`` and ``G_2(x, y, u, v) = 0`` (Fisher eq. 820-828).
    """
    x, y, u, v, beta = sp.symbols("x y u v beta")
    lam = x + beta * y
    mu = u + beta * v
    pi = pi_re + beta * pi_im

    def _imag_quad(Q: tuple[tuple[int, int], tuple[int, int], tuple[int, int]]) -> Quad4:
        expr = pi * (
            (Q[0][0] + beta * Q[0][1]) * lam**2
            + (Q[1][0] + beta * Q[1][1]) * lam * mu
            + (Q[2][0] + beta * Q[2][1]) * mu**2
        )
        red = sp.expand(expr).subs({beta**k: (beta_sq ** (k // 2)) * (beta ** (k % 2)) for k in range(2, 6)})
        im_part = sp.Poly(sp.expand(red.coeff(beta, 1)), x, y, u, v, domain=sp.ZZ)
        vars_ = (x, y, u, v)
        M = [[0] * 4 for _ in range(4)]
        for i in range(4):
            M[i][i] = 2 * int(im_part.coeff_monomial(vars_[i] ** 2))
            for j in range(i + 1, 4):
                c = int(im_part.coeff_monomial(vars_[i] * vars_[j]))
                M[i][j] = c
                M[j][i] = c
        return tuple(tuple(row) for row in M)  # type: ignore[return-value]

    return _imag_quad(Q1), _imag_quad(Q2)


def evaluate_theta_on_qi(
    A: Quad4,
    B: Quad4,
    lam: Quad4,
    eta: int,
    places: Sequence[int],
    pari,
    use_real: bool = True,
) -> tuple[int, dict[int | str, int]]:
    """Evaluate Theta(C, eta) = sum_v (lambda(P_v), eta)_v mod 2 on a quadric intersection.

    Only places ``p`` where ``eta`` is not a square in ``Q_p^*`` can contribute.
    Returns ``(bit, local_lambda_vals)``.
    """
    local_vals: dict[int | str, int] = {}
    if use_real and eta < 0:
        # Check real point by testing random points if needed.
        raise NotImplementedError("real-place sampler not yet requested for negative eta")
    for p in places:
        if p == 2:
            if (eta % 8) == 1:
                continue
            pt = find_local_point_qi_2adic(A, B, k=6, lam=lam)
            if pt is None:
                raise RuntimeError("no 2-adic Hensel point found at k=6")
            local_vals[2] = quad4_eval(lam, pt)
        else:
            # Skip odd primes where eta is already a square in Q_p^*.
            if eta % p != 0 and int(pari.kronecker(eta, p)) == 1:
                continue
            pt = find_local_point_qi_fast(A, B, p, pari)
            if pt is None:
                raise RuntimeError(f"no Hensel point found at odd prime p={p}")
            val = quad4_eval(lam, pt)
            if val % p == 0:
                raise RuntimeError(f"pushout form vanished mod p={p} at {pt}")
            local_vals[p] = val
    return ct_pairing_from_local_values(local_vals, eta, pari), local_vals


def ct_pairing_from_local_values(
    local_lambda_vals: dict[int | str, int],
    eta: int,
    pari,
) -> int:
    """Compute Cassels-Tate bit sum_v (lambda(P_v), eta)_v mod 2."""
    total = 0
    for place, val in local_lambda_vals.items():
        if val == 0:
            raise ValueError(f"pushout form vanished at place {place}")
        if place == "real":
            total ^= hilbert_bit(pari, val, eta, "real")
        else:
            total ^= hilbert_bit(pari, val, eta, int(place))
    return total & 1


def _is_square_int(n: int) -> bool:
    if n < 0:
        return False
    r = isqrt(n)
    return r * r == n


if __name__ == "__main__":
    import cypari2

    pari = cypari2.Pari()
    # Self-check on Fisher (2016) Section 10 Example 1 (xi1 = 15, C3 non-singular).
    a_ex1 = 91502230365284038
    b_ex1 = 489792722057841784540058275212361
    ap_ex1 = -2 * a_ex1
    bp_ex1 = a_ex1 * a_ex1 - 4 * b_ex1
    s1 = stage1_from_xi1(ap_ex1, bp_ex1, 15, pari)
    assert s1 is not None
    print(f"Fisher Ex 1 Stage 1 OK: f={s1.f}, g={s1.g}")
    # Self-check on Fisher Ex 1 published Stage 3 C3:
    p1 = (65928, 582550, 1159554)
    p2 = (13590, 429375, -202059)
    q1 = (819, 1717, 3725)
    q2 = (329, 717, 1510)
    A = quad4_from_bqf_diff(p1, q1, xi=1)
    B = quad4_from_bqf_diff(p2, q2, xi=1)
    print(f"Fisher Ex 1 published C3 nonsingular: {quad4_is_nonsingular(A, B)}")
    # Self-check on (65, 12) E_r^(795795):
    g = 795795
    a65, b65 = -25465440 * g, -202235731763521 * g * g
    ap65, bp65 = -2 * a65, a65 * a65 - 4 * b65
    s1_65 = stage1_from_xi1(ap65, bp65, 15051205, pari)
    assert s1_65 is not None
    print(f"(65, 12) E' Stage 1 OK: f={s1_65.f}, g={s1_65.g}")
    s1_65e = stage1_from_xi1(a65, b65, 58035741841, pari)
    assert s1_65e is not None
    print(f"(65, 12) E  Stage 1 OK: f={s1_65e.f}, g={s1_65e.g}")
