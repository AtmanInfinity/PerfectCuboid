# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Genus one models of degree 4 (quadric intersections): invariants, minimisation, reduction, points.

A 4-covering of an elliptic curve is a curve C = {Q1 = Q2 = 0} in P^3. Magma's ``FourDescent``
returns such models already minimised and reduced; PARI/GP has no routine for either, and an
unreduced model from a descent (for example Stage 3 of ``fisher_2power_tower``) can have
coefficients far too large for a point search. This module follows Cremona, Fisher and Stoll
[cfs2010]:

- **Invariants** [cfs2010, Def. 2.4, Thm 2.8]: with A, B the matrices of second partial derivatives
  of Q1, Q2 and F(x, z) = det(Ax + Bz) = a x^4 + b x^3 z + c x^2 z^2 + d x z^3 + e z^4, the model has
  c4 = 2^-4 c4(F) = I(F), c6 = 2^-6 c6(F) = J(F)/2, and its Jacobian is y^2 = x^3 - 27 I x - 27 J.
- **Minimisation** [cfs2010, Lemmas 4.9 to 4.11, Prop. 4.12]: at a prime p of positive level, one of
  three moves lowers the level or keeps it while changing the reduction: a plane in the reduction
  (Situation 1), a cone point at which Q1, Q2 vanish mod p^2 (Situation 2), a line in the reduction
  (the flip-flop, Situation 3). Here the moves are generated from the reduction mod p (common
  kernel, rank-2 members of the pencil and their factors) and each is accepted only if the
  transformed model is integral and its level is lower, so a gap in the case analysis can cost
  minimality but never correctness. At p = 2 the paper's doubling map is replaced by trying every
  plane, point and line of P^3(F_2).
- **Reduction** [cfs2010, Sections 6.2.1 and 6.4, Lemma 6.8]: the pencil is reduced through the
  reduction covariant of F, then P^3 through the covariant sum_j |alpha_j| |f'(theta_j)|^-1/2 |G_j|^2,
  where alpha_j G_j^2 = e theta_j^-1 A + M1 + theta_j M2 + a theta_j^2 B and M1, M2 come from
  adj(adj(A) x + adj(B) z) = a^2 A x^3 + a M1 x^2 z + e M2 x z^2 + e^2 B z^3 [cfs2010, (4.3)].
  LLL on that Gram matrix gives the unimodular change of coordinates.
- **Points** (not from [cfs2010]): a box search on the reduced model, with the pencil member that
  has no x4^2 term giving x4 as a rational function of x1, x2, x3; each point is checked exactly on
  both quadrics.
- **Map to the Jacobian** [cfs2010, Lemma 4.6]: (T1 : -T2 : J) maps C to the 2-covering
  y^2 = F(x, z), where T1, T2 have matrices M1, M2 and J = 1/4 det(grad Q1, grad Q2, grad T1,
  grad T2); then (x, y) = (3 g4 / (4 Y^2), 27 g6 / (8 Y^3)) with the quartic and sextic covariants
  g4, g6 of F [cremona1997, Section 3.2] lands on y^2 = x^3 - 27 I x - 27 J. Every point returned is
  checked on that curve with ``ellisoncurve``.

Nothing here is trusted for a result: a model is only a place to search, and a point is used only
after the exact checks above. Matrices are 4 x 4 integer symmetric matrices of second partial
derivatives (even diagonal), as in ``fisher_2power_tower`` (``Quad4``).
"""

from __future__ import annotations

from fractions import Fraction
from itertools import product
from math import gcd

Mat = list[list[int]]


# ---------------------------------------------------------------------------------- basic algebra


def as_mat(Q) -> Mat:
    return [[int(Q[i][j]) for j in range(4)] for i in range(4)]


def _pmat(pari, M) -> object:
    n = len(M)
    return pari.matrix(n, len(M[0]), [M[i][j] for i in range(n) for j in range(len(M[0]))])


def quadric_coeffs(A: Mat) -> dict[tuple[int, int], Fraction]:
    """{(i, j): coefficient of x_i x_j} for i <= j of the quadric with Hessian matrix A."""
    return {(i, j): Fraction(A[i][i], 2) if i == j else Fraction(A[i][j])
            for i in range(4) for j in range(i, 4)}


def is_integral(A, B) -> bool:
    return all(c.denominator == 1 for Q in (A, B) for c in quadric_coeffs(Q).values())


def evaluate(A, x) -> Fraction:
    """Q(x) = x^T A x / 2."""
    return Fraction(sum(A[i][j] * x[i] * x[j] for i in range(4) for j in range(4)), 2)


def transform(A, B, M, N):
    """[M, N] acting on (Q1, Q2): Q1' = m11 Q1 + m12 Q2, Q2' = m21 Q1 + m22 Q2, then x = N x'.

    Entries may be Fractions. A point x' of the new model gives the point N x' of the old one.
    """
    def comb(s, t):
        return [[s * A[i][j] + t * B[i][j] for j in range(4)] for i in range(4)]

    def conj(Q):
        QN = [[sum(Q[i][k] * N[k][j] for k in range(4)) for j in range(4)] for i in range(4)]
        return [[sum(N[k][i] * QN[k][j] for k in range(4)) for j in range(4)] for i in range(4)]

    return conj(comb(M[0][0], M[0][1])), conj(comb(M[1][0], M[1][1]))


def _intify(A):
    return [[int(v) for v in row] for row in A]


def primitive(A, B):
    """Divide (Q1, Q2) by the content of their coefficients, and clear denominators."""
    cs = [c for Q in (A, B) for c in quadric_coeffs(Q).values() if c]
    den = 1
    for c in cs:
        den = den * c.denominator // gcd(den, c.denominator)
    num = 0
    for c in cs:
        num = gcd(num, int(c * den))
    s = Fraction(den, num)
    return _intify([[v * s for v in r] for r in A]), _intify([[v * s for v in r] for r in B])


def pencil_quartic(A, B, pari) -> list[int]:
    """[a, b, c, d, e] with det(A x + B z) = a x^4 + b x^3 z + c x^2 z^2 + d x z^3 + e z^4."""
    P = pari("x") * _pmat(pari, A) + _pmat(pari, B)
    f = pari.matdet(P)
    return [int(pari.polcoef(f, 4 - k, "x")) for k in range(5)]


def quartic_IJ(F) -> tuple[int, int]:
    a, b, c, d, e = F
    return 12 * a * e - 3 * b * d + c * c, 72 * a * c * e - 27 * a * d * d - 27 * b * b * e + 9 * b * c * d - 2 * c ** 3


def invariants(A, B, pari) -> tuple[int, int, Fraction]:
    """(c4, 2 c6, Delta) of the model: c4 = I(F), c6 = J(F)/2, Delta = (c4^3 - c6^2)/1728."""
    I, J = quartic_IJ(pencil_quartic(A, B, pari))
    return I, J, (Fraction(I) ** 3 - Fraction(J, 2) ** 2) / 1728


def jacobian(A, B, pari):
    """PARI ell structure of the Jacobian y^2 = x^3 - 27 I x - 27 J [cfs2010, Thm 2.8(iii)]."""
    I, J, _ = invariants(A, B, pari)
    return pari.ellinit([0, 0, 0, -27 * I, -27 * J])


def _vp(n, p) -> int:
    n = Fraction(n)
    if n == 0:
        return 10 ** 9
    v, a, b = 0, n.numerator, n.denominator
    while a % p == 0:
        a //= p
        v += 1
    while b % p == 0:
        b //= p
        v -= 1
    return v


def levels(A, B, pari) -> dict[int, int]:
    """{p: level} at the primes where the model is not minimal: (v_p(Delta) - v_p(Delta_min)) / 12."""
    _, _, D = invariants(A, B, pari)
    E = jacobian(A, B, pari)
    Dmin = int(pari.ellminimalmodel(E)[11])
    out = {}
    for p in [int(q) for q in pari.factor(abs(D.numerator))[0]]:
        k = _vp(D, p) - _vp(Dmin, p)
        if k:
            out[p] = k // 12
    return out


# ------------------------------------------------------------------------- linear algebra mod p


def _unimodular_with_rows(pari, ell):
    """K in SL4(Z) with ell . K = (1, 0, 0, 0) for a primitive integer row vector ell."""
    v = pari.matrix(1, 4, ell)
    ker = pari.matkerint(v)                      # 4 x 3, basis of {w : ell . w = 0}
    # u with ell . u = 1
    H = pari.mathnf(pari.matrix(1, 4, ell), 1)   # [H, U]: v * U = H = [0, 0, 0, g]
    U = H[1]
    u = [U[i, 3] for i in range(4)]
    cols = [u] + [[ker[i, j] for i in range(4)] for j in range(3)]
    K = [[int(cols[j][i]) for j in range(4)] for i in range(4)]
    return K


def _det4(M):
    from sympy import Matrix
    return int(Matrix(M).det())


def _primitive_lift(v, p):
    w = [int(x) % p for x in v]
    w = [x - p if x > p // 2 else x for x in w]
    g = 0
    for x in w:
        g = gcd(g, x)
    return [x // g for x in w] if g else w


def _plane_mover(pari, ell, p):
    """N in GL4(Z), det +-1, with ell(N x) = (unit) x1 mod p, i.e. N moves the plane ell = 0 to x1 = 0."""
    ell = _primitive_lift(ell, p)
    return _unimodular_with_rows(pari, ell)


def _point_mover(pari, v, p):
    """N in GL4(Z), det +-1, whose first column is a lift of the point v mod p."""
    v = _primitive_lift(v, p)
    K = _unimodular_with_rows(pari, v)           # v . K = e1  =>  v = e1 . K^-1, first row of K^-1
    from sympy import Matrix
    Kinv = Matrix(K).inv()
    return [[int(Kinv[j, i]) for j in range(4)] for i in range(4)]   # transpose: first column v


def _line_mover(pari, vs, p):
    """N in GL4(Z) whose columns 3 and 4 span, mod p, the 2-dimensional space spanned by vs."""
    N1 = _point_mover(pari, vs[0], p)
    from sympy import Matrix
    w = list(Matrix(N1).inv() * Matrix(vs[1]))
    w = [int(x) % p for x in w]
    tail = w[1:]
    if all(x == 0 for x in tail):
        return None
    t = _primitive_lift(tail, p)
    # complete t (length 3) to a unimodular 3 x 3 matrix with first column t
    v3 = pari.matrix(1, 3, t)
    ker = pari.matkerint(v3)
    H = pari.mathnf(v3, 1)
    u = [H[1][i, 2] for i in range(3)]
    cols = [u] + [[ker[i, j] for i in range(3)] for j in range(2)]
    K3 = Matrix([[int(cols[j][i]) for j in range(3)] for i in range(3)])
    T3 = K3.inv().T
    N2 = Matrix.eye(4)
    for i in range(3):
        for j in range(3):
            N2[i + 1, j + 1] = T3[i, j]
    N = Matrix(N1) * N2                          # columns 1, 2 span <vs> mod p
    P = Matrix([[0, 0, 1, 0], [0, 0, 0, 1], [1, 0, 0, 0], [0, 1, 0, 0]])
    N = N * P                                    # now columns 3, 4
    return [[int(N[i, j]) for j in range(4)] for i in range(4)]


def _kernel_mod(pari, rows, p):
    """Basis (list of integer vectors) of {x mod p : rows . x = 0}."""
    if not rows:
        return [[int(i == j) for i in range(4)] for j in range(4)]
    n = len(rows[0])
    M = pari.matrix(len(rows), n, [int(r[j]) % p for r in rows for j in range(n)])
    K = pari.matker(M * pari.Mod(1, p))
    return [[int(pari.lift(K[i, j])) for i in range(n)] for j in range(K.ncols())]


def _restrict(Q, basis):
    """Matrix of Q restricted to the span of the basis vectors: S^T Q S."""
    k = len(basis)
    return [[sum(basis[a][i] * Q[i][j] * basis[b][j] for i in range(4) for j in range(4))
             for b in range(k)] for a in range(k)]


def _linear_factors(pari, Q, p, basis=None):
    """Linear forms (rows on Z^4) over F_p whose product is the quadric Q mod p (rank <= 2), if split.

    Q is a Hessian matrix; p odd. With ``basis`` the form is first restricted to that subspace and
    the factors are returned as forms on the subspace coordinates.
    """
    S = basis if basis is not None else [[int(i == j) for i in range(4)] for j in range(4)]
    m = len(S)
    R = _restrict(Q, S)
    Rm = [[R[i][j] % p for j in range(m)] for i in range(m)]
    if all(v == 0 for r in Rm for v in r):
        return None                              # Q vanishes on the subspace
    ker = _kernel_mod(pari, Rm, p)
    rank = m - len(ker)
    if rank > 2:
        return []
    if rank == 1:
        row = next(r for r in Rm if any(r))
        return [row]
    # rank 2: restrict to two vectors completing a basis of the kernel, factor the binary form
    cand = [[int(i == j) for i in range(m)] for j in range(m)]
    W = []
    for c in cand:
        trial = W + [c]
        Mx = pari.matrix(len(trial + ker), m, [x % p for v in trial + ker for x in v])
        if int(pari.matrank(Mx * pari.Mod(1, p))) == len(trial + ker):
            W.append(c)
        if len(W) == 2:
            break
    q = [[sum(W[a][i] * Rm[i][j] * W[b][j] for i in range(m) for j in range(m)) % p for b in range(2)]
         for a in range(2)]
    # binary form q00/2 s^2 + q01 s t + q11/2 t^2, roots (s : t)
    inv2 = pow(2, -1, p)
    a2, a1, a0 = q[0][0] * inv2 % p, q[0][1] % p, q[1][1] * inv2 % p
    roots = []
    if a2 == 0:
        roots.append((1, 0))
        if a1:
            roots.append((-a0 * pow(a1, -1, p) % p, 1))
    else:
        disc = (a1 * a1 - 4 * a2 * a0) % p
        if pari.kronecker(disc, p) == -1:
            return []                            # factors over F_{p^2} only
        r = int(pari.lift(pari.sqrt(pari.Mod(disc, p)))) if disc else 0
        inv = pow(2 * a2, -1, p)
        for sgn in (1, -1):
            roots.append(((-a1 + sgn * r) * inv % p, 1))
    out = []
    for s, t in roots:
        direc = [(s * W[0][i] + t * W[1][i]) % p for i in range(m)]
        lf = _kernel_mod(pari, ker + [direc], p)         # forms vanishing on kernel and on direc
        # _kernel_mod gives vectors x with rows . x = 0; a linear form ell with ell(v) = 0 for v in
        # ker and direc is such an x when the rows are those vectors
        if lf:
            out.append(lf[0])
    return out


def _all_subspaces(p, dim):
    """All dim-dimensional subspaces of F_p^4 (as lists of basis vectors), for small p."""
    from itertools import combinations
    pts = []
    for v in product(range(p), repeat=4):
        if any(v):
            k = next(i for i in range(4) if v[i])
            if v[k] == 1:
                pts.append(list(v))
    if dim == 1:
        return [[v] for v in pts]
    if dim == 3:
        return [("plane", v) for v in pts]
    seen, out = set(), []
    for a, b in combinations(pts, 2):
        span = set()
        for s, t in product(range(p), repeat=2):
            w = tuple((s * a[i] + t * b[i]) % p for i in range(4))
            if any(w):
                k = next(i for i in range(4) if w[i])
                inv = pow(w[k], -1, p)
                span.add(tuple(x * inv % p for x in w))
        key = frozenset(span)
        if key not in seen:
            seen.add(key)
            out.append([a, b])
    return out


# ------------------------------------------------------------------------------------ minimisation


def _try(A, B, p, kind, data, pari):
    """Apply one move of [cfs2010, Lemma 4.10]; return (A', B', N) if the result is integral."""
    I2 = [[1, 0], [0, 1]]
    if kind == "plane":
        N0 = _plane_mover(pari, data, p)
        N = [[N0[i][j] * (p if j == 0 else 1) for j in range(4)] for i in range(4)]
        M = [[Fraction(1, p), 0], [0, Fraction(1, p)]]
    elif kind == "point":
        N0 = _point_mover(pari, data, p)
        N = [[N0[i][j] * (Fraction(1, p) if j == 0 else 1) for j in range(4)] for i in range(4)]
        M = I2
    elif kind == "line":
        N0 = _line_mover(pari, data, p)
        if N0 is None:
            return None
        N = [[N0[i][j] * (p if j < 2 else 1) for j in range(4)] for i in range(4)]
        M = [[Fraction(1, p), 0], [0, Fraction(1, p)]]
    elif kind == "pencil":
        lam = data                                # (Q2 - lam Q1)/p, or Q1/p when lam is None
        N = [[int(i == j) for j in range(4)] for i in range(4)]
        M = [[Fraction(1, p), 0], [0, 1]] if lam is None else [[1, 0], [Fraction(-lam, p), Fraction(1, p)]]
    elif kind == "content":
        N = [[int(i == j) for j in range(4)] for i in range(4)]
        M = [[Fraction(1, p), 0], [0, Fraction(1, p)]]
    else:
        raise ValueError(kind)
    A2, B2 = transform(A, B, M, N)
    if not is_integral(A2, B2):
        return None
    return _intify(A2), _intify(B2), N


def _candidates(A, B, p, pari):
    """Moves suggested by the reduction mod p.

    ('content', None) divides both quadrics by p; ('pencil', lam) replaces Q2 by (Q2 - lam Q1)/p (or Q1
    by Q1/p) when that member of the pencil vanishes mod p, which lowers the level of F = det(Ax + Bz)
    [cfs2010, Lemma 4.7]; ('plane', ell), ('point', v) and ('line', [v, w]) are Situations 1, 2 and 3
    of [cfs2010, proof of Lemma 4.10].
    """
    out = []
    Am = [[x % p for x in r] for r in A]
    Bm = [[x % p for x in r] for r in B]
    if all(x == 0 for r in Am + Bm for x in r):
        out.append(("content", None))
    # a member of the pencil that vanishes mod p (the binary quartic F is then not minimal)
    qa, qb = quadric_coeffs(A), quadric_coeffs(B)
    if all(c % p == 0 for c in qa.values()):
        out.append(("pencil", None))
    else:
        k = next(key for key, c in qa.items() if c % p)
        lam = int(qb[k] * pow(int(qa[k]), -1, p)) % p
        if all((qb[key] - lam * qa[key]) % p == 0 for key in qa):
            out.append(("pencil", lam))
    if p <= 3:
        for v in _all_subspaces(p, 3):
            out.append(("plane", v[1]))
        for v in _all_subspaces(p, 1):
            out.append(("point", v[0]))
        for v in _all_subspaces(p, 2):
            out.append(("line", v))
        return out
    ker = _kernel_mod(pari, Am + Bm, p)
    for v in ker:
        out.append(("point", v))
    if len(ker) >= 2:
        out.append(("line", ker[:2]))
    # planes: common linear factors of Q1, Q2 mod p
    for Q, other in ((Am, Bm), (Bm, Am)):
        fs = _linear_factors(pari, Q, p)
        if fs is None:
            continue
        for ell in fs:
            H = _kernel_mod(pari, [ell], p)          # basis of the plane
            R = _restrict(other, H)
            if all(x % p == 0 for r in R for x in r):
                out.append(("plane", ell))
        break
    # lines: rank <= 2 members of the pencil, their planes, the other quadric on each plane
    members = [(1, 0), (0, 1)] + [(t, 1) for t in range(1, p)] if p < 200 else [(1, 0), (0, 1)]
    if p >= 200:
        members += _rank2_members(Am, Bm, p, pari)
    for s, t in members:
        Q = [[(s * Am[i][j] + t * Bm[i][j]) % p for j in range(4)] for i in range(4)]
        if len(_kernel_mod(pari, Q, p)) < 2:
            continue
        other = Bm if s else Am
        fs = _linear_factors(pari, Q, p) or []
        for ell in fs:
            H = _kernel_mod(pari, [ell], p)
            gs = _linear_factors(pari, other, p, basis=H)
            if gs is None:
                out.append(("plane", ell))
                continue
            for g in gs:
                ys = _kernel_mod_n(pari, [g], p, 3)          # the line {y in H : g . y = 0}
                vs = [[sum(y[a] * H[a][i] for a in range(3)) % p for i in range(4)] for y in ys]
                if len(vs) == 2:
                    out.append(("line", vs))
    return out


def _kernel_mod_n(pari, rows, p, n):
    M = pari.matrix(len(rows), n, [int(r[j]) % p for r in rows for j in range(n)])
    K = pari.matker(M * pari.Mod(1, p))
    return [[int(pari.lift(K[i, j])) for i in range(n)] for j in range(K.ncols())]


def _rank2_members(Am, Bm, p, pari):
    """(s, t) with rank(s A + t B) <= 2 mod p: common roots of the 3 x 3 minors."""
    t = pari("t")
    P = _pmat(pari, Am) * t + _pmat(pari, Bm)
    g = pari(0)
    for rows in _combos(4, 3):
        for cols in _combos(4, 3):
            sub = pari.matrix(3, 3, [P[i, j] for i in rows for j in cols])
            g = pari.gcd(g, pari.matdet(sub) * pari.Mod(1, p))
    out = []
    if g != 0 and pari.poldegree(g) > 0:
        for r in pari.polrootsmod(g, p):
            out.append((int(pari.lift(r)), 1))
    return out


def _combos(n, k):
    from itertools import combinations
    return list(combinations(range(n), k))


def minimise(A, B, pari, max_steps=200):
    """Minimise (Q1, Q2) at every prime of positive level [cfs2010, Prop. 4.12].

    Returns (A', B', N, report) with A', B' integral, N the accumulated change of coordinates
    (a point x' of the new model gives N x' on the old one, up to scaling) and report the level
    left at each prime (0 everywhere when minimisation succeeded).
    """
    A, B = primitive(as_mat(A), as_mat(B))
    Ntot = [[Fraction(int(i == j)) for j in range(4)] for i in range(4)]
    lv = levels(A, B, pari)
    for p in sorted(q for q, k in lv.items() if k > 0):
        steps = 0
        while levels(A, B, pari).get(p, 0) > 0 and steps < max_steps:
            steps += 1
            cur = levels(A, B, pari)[p]
            done = False
            cands = _candidates(A, B, p, pari)
            for kind, data in cands:
                if kind == "line":
                    continue
                r = _try(A, B, p, kind, data, pari)
                if r and levels(r[0], r[1], pari).get(p, 0) < cur:
                    A, B = r[0], r[1]
                    Ntot = _mul(Ntot, r[2])
                    done = True
                    break
            if done:
                continue
            # flip-flops keep the level; look one move further for a drop
            for kind, data in cands:
                if kind != "line":
                    continue
                r = _try(A, B, p, kind, data, pari)
                if not r:
                    continue
                for kind2, data2 in _candidates(r[0], r[1], p, pari):
                    if kind2 == "line":
                        continue
                    r2 = _try(r[0], r[1], p, kind2, data2, pari)
                    if r2 and levels(r2[0], r2[1], pari).get(p, 0) < cur:
                        A, B = r2[0], r2[1]
                        Ntot = _mul(_mul(Ntot, r[2]), r2[2])
                        done = True
                        break
                if done:
                    break
            if not done:
                break
    report = {p: k for p, k in levels(A, B, pari).items() if k > 0}
    return A, B, Ntot, report


def _mul(X, Y):
    return [[sum(Fraction(X[i][k]) * Y[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


# --------------------------------------------------------------------------------------- reduction


def _pencil_M1M2(A, B, pari):
    """M1, M2 of [cfs2010, (4.3)] (requires a = det A and e = det B nonzero)."""
    x = pari("x")
    Pa, Pb = _pmat(pari, A), _pmat(pari, B)
    adjA, adjB = pari.matadjoint(Pa), pari.matadjoint(Pb)
    R = pari.matadjoint(adjA * x + adjB)
    F = pencil_quartic(A, B, pari)
    a, e = F[0], F[4]
    M1 = [[Fraction(int(pari.polcoef(R[i, j], 2, "x")), a) for j in range(4)] for i in range(4)]
    M2 = [[Fraction(int(pari.polcoef(R[i, j], 1, "x")), e) for j in range(4)] for i in range(4)]
    return M1, M2


def _reduce_pencil(A, B, pari, prec=60):
    """SL2(Z) change of pencil basis reducing F = det(Ax + Bz) [cfs2010, Section 6.2.1]."""
    F = pencil_quartic(A, B, pari)
    if F[0] == 0:
        A = [[A[i][j] + B[i][j] for j in range(4)] for i in range(4)]
        F = pencil_quartic(A, B, pari)
    f = pari.Pol(F, "x")
    rts = pari.polroots(f, precision=prec * 4)
    df = pari.deriv(f, "x")
    g00 = g01 = g11 = pari(0)
    for th in rts:
        w = 1 / pari.abs(pari.subst(df, "x", th))
        g00 += w
        g01 += -w * pari.real(th)
        g11 += w * pari.norm(th)
    G = pari.matrix(2, 2, [g00, g01, g01, g11])
    U = pari.qflllgram(G)
    u = [[int(U[i, j]) for j in range(2)] for i in range(2)]
    # F'(x, z) = F(u00 x + u01 z, u10 x + u11 z): pencil matrix M = U^T
    M = [[u[0][0], u[1][0]], [u[0][1], u[1][1]]]
    Id = [[int(i == j) for j in range(4)] for i in range(4)]
    A2, B2 = transform(A, B, M, Id)
    return _intify(A2), _intify(B2)


def reduce(A, B, pari, prec=80):
    """Reduce an integral model by the covariant of [cfs2010, Lemma 6.8]; return (A', B', V).

    A point x' of the new model gives V x' on the old one. If the covariant cannot be computed
    (a zero coefficient a or e of F that a change of pencil basis does not remove), the model is
    returned unchanged with V = 1.
    """
    A, B = _reduce_pencil(as_mat(A), as_mat(B), pari, prec)
    Id = [[int(i == j) for j in range(4)] for i in range(4)]
    F = pencil_quartic(A, B, pari)
    for shift in range(6):
        if F[0] and F[4]:
            break
        M = [[1, 0], [shift + 1, 1]] if not F[4] else [[1, shift + 1], [0, 1]]
        A, B = map(_intify, transform(A, B, M, Id))
        F = pencil_quartic(A, B, pari)
    if not (F[0] and F[4]):
        return A, B, Id
    a, e = F[0], F[4]
    M1, M2 = _pencil_M1M2(A, B, pari)
    f = pari.Pol(F, "x")
    df = pari.deriv(f, "x")
    rts = pari.polroots(f, precision=prec * 4)
    G = [[pari(0)] * 4 for _ in range(4)]
    for th in rts:
        R = [[e / th * A[i][j] + pari(M1[i][j].numerator) / M1[i][j].denominator
              + th * pari(M2[i][j].numerator) / M2[i][j].denominator + a * th * th * B[i][j]
              for j in range(4)] for i in range(4)]
        k = max(range(4), key=lambda i: float(pari.abs(R[i][i])))
        col = [R[i][k] for i in range(4)]
        w = 1 / (pari.abs(R[k][k]) * pari.sqrt(pari.abs(pari.subst(df, "x", th))))
        for i in range(4):
            for j in range(4):
                G[i][j] += w * pari.real(pari.conj(col[i]) * col[j])
    Gp = pari.matrix(4, 4, [G[i][j] for i in range(4) for j in range(4)])
    V = pari.qflllgram(Gp)
    if V.ncols() < 4:
        return A, B, Id
    Vm = [[int(V[i, j]) for j in range(4)] for i in range(4)]
    A2, B2 = transform(A, B, [[1, 0], [0, 1]], Vm)
    return _intify(A2), _intify(B2), Vm


def covariant(A, B, pari, prec=80):
    """The reduction covariant of [cfs2010, Lemma 6.8] as a real 4 x 4 PARI matrix, or None.

    The real points of C lie where this form is small compared with the quadrics, so it tells a
    point search how far to go in each direction.
    """
    r = nondegenerate_pencil(as_mat(A), as_mat(B), pari)
    if r is None:
        return None
    A, B = r
    F = pencil_quartic(A, B, pari)
    a, e = F[0], F[4]
    M1, M2 = _pencil_M1M2(A, B, pari)
    f = pari.Pol(F, "x")
    df = pari.deriv(f, "x")
    G = [[pari(0)] * 4 for _ in range(4)]
    for th in pari.polroots(f, precision=prec * 4):
        R = [[e / th * A[i][j] + pari(M1[i][j].numerator) / M1[i][j].denominator
              + th * pari(M2[i][j].numerator) / M2[i][j].denominator + a * th * th * B[i][j]
              for j in range(4)] for i in range(4)]
        k = max(range(4), key=lambda i: float(pari.abs(R[i][i])))
        col = [R[i][k] for i in range(4)]
        w = 1 / (pari.abs(R[k][k]) * pari.sqrt(pari.abs(pari.subst(df, "x", th))))
        for i in range(4):
            for j in range(4):
                G[i][j] += w * pari.real(pari.conj(col[i]) * col[j])
    return pari.matrix(4, 4, [G[i][j] for i in range(4) for j in range(4)])


def size(A, B) -> int:
    """Largest absolute value of a quadric coefficient (a measure of the model's size)."""
    return int(max(abs(c) for Q in (A, B) for c in quadric_coeffs(Q).values()))


# ------------------------------------------------------------------------------------------ points

_GP_SEARCH = """
(A, B, Bd) -> my(res = List(), Q1, Q2, L, be, ga, x4, P, v);
  \\\\ Q1 := A44*Q2 - B44*Q1 has no x4^2 term: x4 = -ga/be, then check Q2 (and Q1 once)
  L = A[4,4]*B - B[4,4]*A;
  for (x1 = 0, Bd, for (x2 = if (x1, -Bd, 0), Bd, for (x3 = if (x1 || x2, -Bd, 0), Bd,
    if (!x1 && !x2 && !x3, next);
    if (gcd([x1, x2, x3]) > 1, next);
    v = [x1, x2, x3, 0]~;
    be = L[4,1]*x1 + L[4,2]*x2 + L[4,3]*x3;
    ga = (v~ * L * v) / 2;
    if (be,
      P = [be*x1, be*x2, be*x3, -ga]~;
      if ((P~ * A * P) == 0 && (P~ * B * P) == 0, listput(res, P/content(P))),
      if (ga == 0,
        \\\\ x4 free on L: solve Q1 (or Q2) as a quadratic in x4
        my(M = if (A[4,4], A, B), al = M[4,4]/2, bb = M[4,1]*x1 + M[4,2]*x2 + M[4,3]*x3,
           cc = (v~ * M * v)/2, D, s);
        if (al, D = bb^2 - 4*al*cc;
          if (issquare(D, &s), foreach([s, -s], r,
            P = [2*al*x1, 2*al*x2, 2*al*x3, -bb + r]~;
            if ((P~ * A * P) == 0 && (P~ * B * P) == 0, listput(res, P/content(P)))))))))));
  my(e4 = [0, 0, 0, 1]~); if ((e4~ * A * e4) == 0 && (e4~ * B * e4) == 0, listput(res, e4));
  Set(res)
"""


_GP_ELLIPSOID = """
(A, B, G, k, b, m) -> my(res = List(), idx = [i | i <- [1..4], i != k], Gk, L, P, x, be, ga, V, v);
  \\\\ Schur complement of G at coordinate k: the form on the other three coordinates
  Gk = matrix(3, 3, i, j, G[idx[i], idx[j]] - G[idx[i], k] * G[k, idx[j]] / G[k, k]);
  Gk = (Gk + Gk~) / 2;
  L = A[k,k]*B - B[k,k]*A;
  V = qfminim(Gk, b, m, 2)[3];                 \\\\ at most m, one of each pair +-v; real form (flag 2)
  for (j = 1, #V, v = V[, j];
    x = vector(4); for (i = 1, 3, x[idx[i]] = v[i]); x = x~;
    be = sum(i = 1, 3, L[k, idx[i]] * v[i]);
    ga = (x~ * L * x) / 2;
    if (be,
      P = be * x; P[k] = -ga;
      if ((P~ * A * P) == 0 && (P~ * B * P) == 0, listput(res, P / content(P)))));
  Set(res)
"""


def search_ellipsoid(A, B, G, count, pari) -> list[list[int]]:
    """Points of C found by enumerating, for each coordinate k solved for, the integer vectors of
    the other three coordinates inside an ellipsoid of the covariant G (``qfminim``), sized so that
    about ``count`` vectors are visited. G is ``covariant(A, B)``; every point is checked."""
    f = pari(_GP_ELLIPSOID)
    found = set()
    for k in range(1, 5):
        idx = [i for i in range(1, 5) if i != k]
        Gk = pari.matrix(3, 3, [G[i - 1, j - 1] - G[i - 1, k - 1] * G[k - 1, j - 1] / G[k - 1, k - 1]
                               for i in idx for j in idx])
        vol = 4.18879 / float(pari.sqrt(pari.matdet(Gk)))       # volume of {v : v^T Gk v <= 1}
        b = (count / vol) ** (2 / 3)
        for pt in f(_pmat(pari, A), _pmat(pari, B), G, k, b, 2 * count):
            x = [int(pt[j]) for j in range(4)]
            g = 0
            for v in x:
                g = gcd(g, v)
            x = [v // g for v in x]
            if next(v for v in x if v) < 0:
                x = [-v for v in x]
            if evaluate(A, x) == 0 and evaluate(B, x) == 0:
                found.add(tuple(x))
    return sorted(list(t) for t in found)


def search(A, B, bound, pari) -> list[list[int]]:
    """Points of C with three of their four coordinates at most ``bound`` in absolute value.

    The search runs four times, solving for each coordinate in turn; every point is checked on Q1
    and Q2 and returned once, primitive, with its first nonzero coordinate positive.
    """
    f = pari(_GP_SEARCH)
    found = set()
    for k in range(4):
        perm = [i for i in range(4) if i != k] + [k]          # new coordinate j is old perm[j]
        P = [[int(perm[j] == i) for j in range(4)] for i in range(4)]
        A2, B2 = map(_intify, transform(A, B, [[1, 0], [0, 1]], P))
        for pt in f(_pmat(pari, A2), _pmat(pari, B2), bound):
            y = [int(pt[j]) for j in range(4)]
            x = [0] * 4
            for j in range(4):
                x[perm[j]] = y[j]
            g = 0
            for v in x:
                g = gcd(g, v)
            x = [v // g for v in x]
            if next(v for v in x if v) < 0:
                x = [-v for v in x]
            if evaluate(A, x) == 0 and evaluate(B, x) == 0:
                found.add(tuple(x))
    return sorted(list(t) for t in found)


# ----------------------------------------------------------------------------- map to the Jacobian


def _g4_g6(F, X, Z):
    a, b, c, d, e = F
    g4 = ((3 * b * b - 8 * a * c) * X ** 4 + 4 * (b * c - 6 * a * d) * X ** 3 * Z
          + 2 * (2 * c * c - 24 * a * e - 3 * b * d) * X ** 2 * Z ** 2 + 4 * (c * d - 6 * b * e) * X * Z ** 3
          + (3 * d * d - 8 * c * e) * Z ** 4)
    g6 = ((b ** 3 + 8 * a * a * d - 4 * a * b * c) * X ** 6
          + 2 * (16 * a * a * e + 2 * a * b * d - 4 * a * c * c + b * b * c) * X ** 5 * Z
          + 5 * (8 * a * b * e + b * b * d - 4 * a * c * d) * X ** 4 * Z ** 2
          + 20 * (b * b * e - a * d * d) * X ** 3 * Z ** 3
          - 5 * (8 * a * d * e + b * d * d - 4 * b * c * e) * X ** 2 * Z ** 4
          - 2 * (16 * a * e * e + 2 * b * d * e - 4 * c * c * e + c * d * d) * X * Z ** 5
          - (d ** 3 + 8 * b * e * e - 4 * c * d * e) * Z ** 6)
    return g4, g6


def quartic_point_to_jacobian(F, X, Z, Y):
    """(x, y) on y^2 = x^3 - 27 I x - 27 J from a point Y^2 = F(X, Z) with Y != 0."""
    g4, g6 = _g4_g6(F, Fraction(X), Fraction(Z))
    Y = Fraction(Y)
    return 3 * g4 / (4 * Y * Y), 27 * g6 / (8 * Y ** 3)


def nondegenerate_pencil(A, B, pari):
    """An SL2(Z) change of pencil basis (same curve, same points) with a = det A and e = det B nonzero."""
    Id = [[int(i == j) for j in range(4)] for i in range(4)]
    for M in ([[1, 0], [0, 1]], [[1, 1], [0, 1]], [[1, 0], [1, 1]], [[1, 1], [1, 2]], [[2, 1], [1, 1]],
              [[1, 2], [1, 3]], [[3, 1], [2, 1]], [[1, 3], [1, 4]]):
        A2, B2 = map(_intify, transform(A, B, M, Id))
        F = pencil_quartic(A2, B2, pari)
        if F[0] and F[4]:
            return A2, B2
    return None


def to_two_covering(A, B, x, pari):
    """(X, Z, Y) with Y^2 = F(X, Z) from a point x of C [cfs2010, Lemma 4.6]; None if T1 = T2 = 0.

    Needs a = det A and e = det B nonzero (see ``nondegenerate_pencil``); F is det(Ax + Bz).
    """
    F = pencil_quartic(A, B, pari)
    if not (F[0] and F[4]):
        return None
    M1, M2 = _pencil_M1M2(A, B, pari)
    x = [Fraction(v) for v in x]
    X = evaluate(M1, x)
    Z = -evaluate(M2, x)
    rows = [[sum(Q[i][j] * x[j] for j in range(4)) for i in range(4)] for Q in (A, B, M1, M2)]
    from sympy import Matrix
    Y = Fraction(Matrix(rows).det()) / 4
    a, b, c, d, e = F
    if Y * Y != a * X ** 4 + b * X ** 3 * Z + c * X * X * Z * Z + d * X * Z ** 3 + e * Z ** 4:
        return None
    if X == 0 and Z == 0:
        return None
    return X, Z, Y


def to_jacobian(A, B, x, pari):
    """[x, y] on the Jacobian y^2 = x^3 - 27 I x - 27 J (checked), or None."""
    r = nondegenerate_pencil(A, B, pari)
    if r is None:
        return None
    A, B = r
    t = to_two_covering(A, B, x, pari)
    if t is None or t[2] == 0:
        return None
    F = pencil_quartic(A, B, pari)
    X, Y = quartic_point_to_jacobian(F, *t)
    E = jacobian(A, B, pari)
    P = [pari(X.numerator) / X.denominator, pari(Y.numerator) / Y.denominator]
    if not pari.ellisoncurve(E, P):
        return None
    return P


def to_curve(E_target, E_from, P, pari):
    """Move P from E_from to E_target if they are isomorphic, or by a rational isogeny if isogenous.

    Returns a point of E_target (checked with ``ellisoncurve``) or None. Through an isogeny the image
    of a point of infinite order has infinite order, but the image of a generator need not be one:
    saturate afterwards (``ellsaturation``).
    """
    vm = pari("(E) -> my(v); [ellminimalmodel(E, &v), v]")
    m2, v2 = vm(E_target)
    key = [m2[i] for i in range(5)]

    def via(Ec, Q):
        mc, vc = vm(Ec)
        if [mc[i] for i in range(5)] != key:
            return None
        R = pari.ellchangepointinv(pari.ellchangepoint(Q, vc), v2)
        return R if pari.ellisoncurve(E_target, R) else None

    R = via(E_from, P)
    if R is not None:
        return R
    iso = pari("(E, P) -> my(L = ellisomat(E)[1], out = List()); "
               "for (i = 1, #L, my(c = L[i][1], f = L[i][2]); "
               "listput(out, [ellinit(c), ellisogenyapply(f, P)])); out")
    from cypari2.handle_error import PariError
    try:
        cands = iso(E_from, P)
    except PariError:                                     # ellisomat refuses some CM curves
        return None
    for Ec, Q in cands:
        R = via(Ec, Q)
        if R is not None:
            return R
    return None


def generators(E_target, A, B, pari, bound=None, count=None, sat_B=20):
    """Points of infinite order on E_target found on the 4-covering {Q1 = Q2 = 0}.

    Minimises and reduces the model, then searches it: with ``count``, about that many vectors per
    solved coordinate inside an ellipsoid of the reduction covariant (``search_ellipsoid``), which
    follows the shape of the real points when the reduced model is unbalanced; with ``bound``, a box
    (``search``). Each point is mapped to the Jacobian and then to E_target, and saturated at the
    primes up to ``sat_B`` (the map C -> E multiplies heights by 16). Returns (points, info) with
    points as PARI vectors, each checked on E_target and of infinite order (the first point found,
    saturated), and info a dict of sizes and levels for the log.
    """
    A1, B1, _, left = minimise(A, B, pari)
    A2, B2, _ = reduce(A1, B1, pari)
    info = {"size_in": size(as_mat(A), as_mat(B)), "size_min": size(A1, B1), "size_red": size(A2, B2),
            "levels_left": left}
    J = jacobian(A2, B2, pari)
    found = []
    if count is not None:
        G = covariant(A2, B2, pari)
        if G is not None:
            found = search_ellipsoid(A2, B2, G, count, pari)
    if bound is not None:
        found += [x for x in search(A2, B2, bound, pari) if x not in found]
    pts = []
    for x in found:
        q = to_jacobian(A2, B2, x, pari)
        if q is None:
            continue
        R = to_curve(E_target, J, q, pari)
        if R is None or int(pari.ellorder(E_target, R)) != 0:
            continue
        pts.append(R)
    info["points"] = len(pts)
    if not pts:
        return [], info
    S = pari.ellsaturation(E_target, [pts[0]], sat_B)          # rank-1 curves: one point suffices
    return [S[0]], info


# ------------------------------------------------------------------- 4-coverings from the tower


def tower_coverings(E, pari, local_check=True):
    """Quadric intersections for E (a curve with a rational 2-torsion point) from Fisher's tower.

    For each 2-isogeny descent class d and each xi2 the second descent leaves
    (``generator_search._second_descent``), Stages 1 and 2 of ``fisher_2power_tower`` parametrise
    the two conics, and Stage 3 gives C_3 = {p1(c, d) = xi3 q1(t, s), p2(c, d) = xi3 q2(t, s)} in P^3
    [fisher2015, Sections 1 and 9]. A rational point of the class lies on C_3 for some squarefree
    xi3 made of the primes of Res(p1, p2) Res(q1, q2) and 2, with either sign; the C_3 are yielded
    for those xi3 for which C_3 is nonsingular and has a smooth point mod every odd one of these
    primes (``find_local_point_qi_fast``). That test looks only for points that are smooth mod p, and
    at these primes the reduction is often singular, so it can drop a class that has rational points;
    with ``local_check=False`` every nonsingular C_3 is yielded, and the caller can keep those that
    ``minimise`` brings to level 0 (a model soluble at p has a minimal model of level 0 there,
    [cfs2010, Prop. 4.8]). Yields (name, A, B).
    """
    import math
    from itertools import combinations

    import fisher_2power_tower as ft
    import generator_search as gs
    from fisher_two_power_descent import _prime_factors

    for name, _e, _side, a, b, d in gs._isogeny_classes(pari, E):
        sd = gs._second_descent(pari, a, b, d)
        if sd is None or not sd[2]:
            continue
        s1 = ft.stage1_from_xi1(a, b, d, pari)
        if s1 is None:
            continue
        for xi2 in sd[2]:
            s2 = ft.stage2_from_stage1(s1, xi2, pari)
            if s2 is None:
                continue
            R = abs(gs._bqf_resultant(s2.p1, s2.p2) * gs._bqf_resultant(s2.q1, s2.q2))
            ps = sorted(set(_prime_factors(R, pari)) | {2}) if R else [2]
            for k in range(len(ps) + 1):
                for sub in combinations(ps, k):
                    for sg in (1, -1):
                        xi3 = sg * math.prod(sub)
                        s3 = ft.stage3_from_stage2(s2, xi3)
                        if not ft.quad4_is_nonsingular(s3.A, s3.B):
                            continue
                        if not local_check or all(
                                ft.find_local_point_qi_fast(s3.A, s3.B, p, pari, max_tries=40) is not None
                                for p in ps if p > 2):
                            yield f"{name}.{xi2}.{xi3}", as_mat(s3.A), as_mat(s3.B)
