# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Exact rational point search on a quadric intersection {A = 0, B = 0} in P^3.

Clean-room Python implementation (zero Magma, zero GRH) supporting:
1. Exact verification ``quad4_eval(A, pt) == 0 and quad4_eval(B, pt) == 0``.
2. Exact 2-variable elimination for ``(x0, x1)`` given fixed ``(x2, x3)`` via
   eliminating ``x0^2`` and solving the resulting univariate integer polynomial
   (degree <= 4) with rational root checks (exact divisor / Newton-isqrt).
3. Multi-prime ``mod p`` filtering on ``(x2, x3)`` for quick rejection when
   searching larger bounds.

Used by ``src/fisher_four_descent_search.py`` to search minimized/reduced
``C_4`` quadric intersections produced by ``reduce_quadric_intersection_lll``.
"""
from __future__ import annotations

from collections.abc import Sequence
from math import gcd, isqrt

Quad4 = tuple[tuple[int, int, int, int], ...]


def quad4_eval(Q: Quad4, pt: Sequence[int]) -> int:
    """Evaluate (1/2) * pt^T * Q * pt for a doubled symmetric 4x4 matrix Q."""
    s = 0
    for i in range(4):
        s += (Q[i][i] // 2) * pt[i] * pt[i]
        for j in range(i + 1, 4):
            s += Q[i][j] * pt[i] * pt[j]
    return s


def is_on_qi(A: Quad4, B: Quad4, pt: Sequence[int]) -> bool:
    """Exact check that nonzero ``pt`` lies on {A = 0, B = 0} in P^3."""
    return any(pt) and quad4_eval(A, pt) == 0 and quad4_eval(B, pt) == 0


def _primitive(pt: tuple[int, int, int, int]) -> tuple[int, int, int, int]:
    g = 0
    for v in pt:
        g = gcd(g, abs(v))
    if g <= 1:
        return pt
    return (pt[0] // g, pt[1] // g, pt[2] // g, pt[3] // g)


def _poly_eval(coeffs: Sequence[int], x: int) -> int:
    """Evaluate coeffs[0] + coeffs[1]*x + ... + coeffs[d]*x^d."""
    acc = 0
    for c in reversed(coeffs):
        acc = acc * x + c
    return acc


def _int_roots_quadratic(c0: int, c1: int, c2: int) -> list[int]:
    """Exact integer roots of c2*x^2 + c1*x + c0 = 0."""
    if c2 == 0:
        if c1 == 0:
            return []
        if c0 % c1 == 0:
            return [-c0 // c1]
        return []
    disc = c1 * c1 - 4 * c2 * c0
    if disc < 0:
        return []
    s = isqrt(disc)
    if s * s != disc:
        return []
    out: list[int] = []
    denom = 2 * c2
    for num in (-c1 - s, -c1 + s):
        if num % denom == 0:
            r = num // denom
            if r not in out:
                out.append(r)
    return out


def _quad_coeffs_in_x0_x1(Q: Quad4, x2: int, x3: int) -> tuple[int, int, int, int, int, int]:
    """Expand (1/2) x^T Q x as c20*x0^2 + c11*x0*x1 + c02*x1^2 + c10*x0 + c01*x1 + c00."""
    c20 = Q[0][0] // 2
    c11 = Q[0][1]
    c02 = Q[1][1] // 2
    c10 = Q[0][2] * x2 + Q[0][3] * x3
    c01 = Q[1][2] * x2 + Q[1][3] * x3
    c00 = (Q[2][2] // 2) * x2 * x2 + Q[2][3] * x2 * x3 + (Q[3][3] // 2) * x3 * x3
    return c20, c11, c02, c10, c01, c00


def _solve_system_x0_x1_mod_p(
    A: Quad4, B: Quad4, x2: int, x3: int, p: int
) -> bool:
    """Return True iff A = B = 0 has a solution (x0, x1) in F_p^2 for given (x2, x3)."""
    a20, a11, a02, a10, a01, a00 = (v % p for v in _quad_coeffs_in_x0_x1(A, x2, x3))
    b20, b11, b02, b10, b01, b00 = (v % p for v in _quad_coeffs_in_x0_x1(B, x2, x3))
    for x1 in range(p):
        # A(x0) = a20*x0^2 + p1*x0 + p0, B(x0) = b20*x0^2 + q1*x0 + q0
        p1 = (a11 * x1 + a10) % p
        p0 = (a02 * x1 * x1 + a01 * x1 + a00) % p
        q1 = (b11 * x1 + b10) % p
        q0 = (b02 * x1 * x1 + b01 * x1 + b00) % p
        # Fast resultant check mod p before inner loop:
        # Sylvester(a20,p1,p0; b20,q1,q0) = (a20*q0 - b20*p0)^2 - (a20*q1 - b20*p1)*(p1*q0 - q1*p0)
        t1 = (a20 * q0 - b20 * p0) % p
        t2 = (a20 * q1 - b20 * p1) % p
        t3 = (p1 * q0 - q1 * p0) % p
        if (t1 * t1 - t2 * t3) % p != 0:
            continue
        for x0 in range(p):
            if (a20 * x0 * x0 + p1 * x0 + p0) % p == 0 and (b20 * x0 * x0 + q1 * x0 + q0) % p == 0:
                return True
    return False


def _solve_x0_x1_given_x2_x3(
    A: Quad4, B: Quad4, x2: int, x3: int
) -> list[tuple[int, int, int, int]]:
    """Find integer solutions (x0, x1) for fixed (x2, x3) using exact Sylvester resultant in x0."""
    a20, a11, a02, a10, a01, a00 = _quad_coeffs_in_x0_x1(A, x2, x3)
    b20, b11, b02, b10, b01, b00 = _quad_coeffs_in_x0_x1(B, x2, x3)

    # Res_x0(a20 x0^2 + (a11 x1 + a10) x0 + (a02 x1^2 + a01 x1 + a00), B)
    # = (a20 q0 - b20 p0)^2 - (a20 q1 - b20 p1)*(p1 q0 - q1 p0), degree <= 4 in x1.
    def _add(p: list[int], q: list[int]) -> list[int]:
        n = max(len(p), len(q))
        return [(p[i] if i < len(p) else 0) + (q[i] if i < len(q) else 0) for i in range(n)]

    def _sub(p: list[int], q: list[int]) -> list[int]:
        n = max(len(p), len(q))
        return [(p[i] if i < len(p) else 0) - (q[i] if i < len(q) else 0) for i in range(n)]

    def _mul(p: list[int], q: list[int]) -> list[int]:
        out = [0] * (len(p) + len(q) - 1)
        for i, pi in enumerate(p):
            for j, qj in enumerate(q):
                out[i + j] += pi * qj
        return out

    p1 = [a10, a11]
    p0 = [a00, a01, a02]
    q1 = [b10, b11]
    q0 = [b00, b01, b02]

    t1 = _sub([a20 * c for c in q0], [b20 * c for c in p0])
    t2 = _sub([a20 * c for c in q1], [b20 * c for c in p1])
    t3 = _sub(_mul(p1, q0), _mul(q1, p0))
    res = _sub(_mul(t1, t1), _mul(t2, t3))
    # Strip trailing zeros
    while len(res) > 1 and res[-1] == 0:
        res.pop()

    # Special case: resultant vanishes identically -> solve A(x0, x1) = 0 directly on small box skipped
    if len(res) == 1:
        return []

    hits: list[tuple[int, int, int, int]] = []
    # Find rational roots x1 = num / den via PARI-free integer/rational check for degree <= 4
    # First handle x1 = 0
    cand_x1: list[int] = [0]
    if len(res) == 2:
        if res[0] % res[1] == 0:
            cand_x1.append(-res[0] // res[1])
    elif len(res) == 3:
        cand_x1.extend(_int_roots_quadratic(res[0], res[1], res[2]))
    else:
        # Factor over Z via small divisors of constant term (bounded to keep search fast)
        c0 = res[0]
        if c0 != 0:
            a0 = abs(c0)
            lim = min(isqrt(a0), 2000)
            for d in range(1, lim + 1):
                if a0 % d == 0:
                    for r in (d, -d):
                        if _poly_eval(res, r) == 0:
                            cand_x1.append(r)
                    q = a0 // d
                    if q != d and q <= 10**9:
                        for r in (q, -q):
                            if _poly_eval(res, r) == 0:
                                cand_x1.append(r)

    for x1 in set(cand_x1):
        pa2, pa1, pa0 = a20, a11 * x1 + a10, a02 * x1 * x1 + a01 * x1 + a00
        for x0 in _int_roots_quadratic(pa0, pa1, pa2):
            pt = (x0, x1, x2, x3)
            if is_on_qi(A, B, pt):
                hits.append(_primitive(pt))
    return hits


def search_qi_points_p3(
    A: Quad4,
    B: Quad4,
    *,
    bound: int = 30,
    max_points: int = 1,
    sieve_primes: tuple[int, ...] = (5, 7, 11, 13, 17, 19, 23, 29, 31, 37),
) -> list[tuple[int, int, int, int]]:
    """Search primitive integer points [x0:x1:x2:x3] on {A = 0, B = 0} with |x2|, |x3| <= bound.

    Returns a list of verified primitive points on the quadric intersection.
    Uses ``mod p`` Sylvester-resultant pre-filtering for ``sieve_primes`` before
    exact integer resultant root-finding.
    """
    found: list[tuple[int, int, int, int]] = []
    seen: set[tuple[int, int, int, int]] = set()

    # Check coordinate points & simple small boxes first
    for pt in ((1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)):
        if is_on_qi(A, B, pt):
            pr = _primitive(pt)
            if pr not in seen:
                seen.add(pr)
                found.append(pr)
                if len(found) >= max_points:
                    return found

    # Precompute mod-p feasibility table on (x2 mod p, x3 mod p) once per prime.
    # For homogeneous A, B, solvability mod p depends only on (x2 % p, x3 % p),
    # replacing O(B^2 * sum p^2) modular loops with O(sum p^2) table lookups.
    mod_tables: list[tuple[int, list[bool]]] = []
    for p in sieve_primes:
        tbl = [False] * (p * p)
        for r3 in range(p):
            row_off = r3 * p
            for r2 in range(p):
                if r2 == 0 and r3 == 0:
                    tbl[0] = True
                else:
                    tbl[row_off + r2] = _solve_system_x0_x1_mod_p(A, B, r2, r3, p)
        mod_tables.append((p, tbl))

    for x3 in range(1, bound + 1):
        row_checks = [(p, tbl, (x3 % p) * p) for p, tbl in mod_tables]
        for x2 in range(-bound, bound + 1):
            if gcd(abs(x2), x3) != 1:
                continue
            ok = True
            for p, tbl, r3_off in row_checks:
                if not tbl[r3_off + (x2 % p)]:
                    ok = False
                    break
            if not ok:
                continue
            for pt in _solve_x0_x1_given_x2_x3(A, B, x2, x3):
                if pt not in seen:
                    seen.add(pt)
                    found.append(pt)
                    if len(found) >= max_points:
                        return found
    return found


def search_c2_diagonal_c(
    d1: int,
    d2: int,
    d3: int,
    c2: int,
    c3: int,
    *,
    bound: int = 5000,
    max_points: int = 1,
    timeout: float = 5.0,
    binary: str | None = None,
) -> list[tuple[int, int, int, int]]:
    """Run the compiled C99 multi-prime mod-p sieve on the canonical diagonal 2-covering.

        d1*z1^2 - c2*w^2 = d2*z2^2
        d1*z1^2 - c3*w^2 = d3*z3^2

    Every returned tuple ``(z1, z2, z3, w)`` is re-verified in exact Python integer arithmetic.
    Returns ``[]`` if the binary is absent, times out, or reports ``__int128`` overflow risk.
    The binary is ``binary``, else $QI_SEARCH_C, else src/qi_search_c.c compiled once into the
    user's cache folder (see qi_search_binary).
    """
    import subprocess
    from pathlib import Path

    bin_path = Path(binary) if binary else qi_search_binary()
    if bin_path is None or not bin_path.is_file() or timeout <= 0:
        return []
    cmd = [str(bin_path), str(d1), str(d2), str(d3), str(c2), str(c3), str(bound), str(max_points)]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, check=False)
    except subprocess.TimeoutExpired:
        return []
    if proc.returncode != 0:
        return []
    out: list[tuple[int, int, int, int]] = []
    for line in proc.stdout.splitlines():
        parts = line.split()
        if len(parts) != 4:
            continue
        try:
            z1, z2, z3, w = (int(v) for v in parts)
        except ValueError:
            continue
        lhs = d1 * z1 * z1
        w2 = w * w
        if lhs - c2 * w2 == d2 * z2 * z2 and lhs - c3 * w2 == d3 * z3 * z3:
            out.append((z1, z2, z3, w))
    return out


def qi_search_binary():
    """Path of the compiled src/qi_search_c.c: $QI_SEARCH_C if set, else a build in
    $XDG_CACHE_HOME/perfect-cuboid (or ~/.cache/perfect-cuboid), rebuilt when the source is newer.
    None if no C compiler is available."""
    import os
    import shutil
    import subprocess
    from pathlib import Path

    if os.environ.get("QI_SEARCH_C"):
        return Path(os.environ["QI_SEARCH_C"])
    src = Path(__file__).with_name("qi_search_c.c")
    cache = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "perfect-cuboid"
    out = cache / "qi_search_c"
    if out.is_file() and out.stat().st_mtime >= src.stat().st_mtime:
        return out
    cc = shutil.which("cc") or shutil.which("gcc")
    if cc is None:
        return None
    cache.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(f".tmp{os.getpid()}")
    r = subprocess.run([cc, "-O2", "-std=c99", "-o", str(tmp), str(src)], capture_output=True, check=False)
    if r.returncode != 0:
        return None
    tmp.replace(out)
    return out
