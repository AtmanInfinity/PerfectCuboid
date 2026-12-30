# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Clean-room local 4-descent rational-point search (replaces Magma FourDescent + PointSearch).

Uses our Apache-2.0 Fisher 2-power-isogeny tower (src/fisher_2power_tower.py) and
PARI/GP qfsolve/qfparam + optional ratpoints C binary (zero Magma, zero GRH).
Every returned point (x, y) is verified exactly on E : y^2 = x(x^2 + a*x + b)
and checked to have infinite order via PARI ellorder.

Reference benchmark against Magma 2.30-1 FourDescent + PointSearch can be run with:
    PYTHONPATH=src python3 src/fisher_four_descent_search.py --benchmark MAGMA_LOG.jsonl

Acceptance gate (docs/side-developments.md): this module replaces Magma as the default
generator-search route only once it meets or exceeds Magma's measured benchmarks on the
shared 101-300 curve set (generator hit rate >= Magma, median wall-clock <= Magma,
zero Magma/GRH, every point PARI-verified and saturated). Current baseline (xi2 = ±1,
bound = 5000, no C_4 reduction): 0/5 on the first 5 Magma-solved 201-300 curves
(80.15s / 32.90s / 1.14s / 3.61s / 0.09s vs. Magma 84.1s / 20.8s / 78.7s / 38.9s / 79.4s).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import subprocess
import time
from dataclasses import dataclass
from fractions import Fraction
from math import isqrt
from pathlib import Path

from fisher_2power_tower import (
    BQF,
    Stage1Cover,
    Stage2Cover,
    bqf_eval,
    reduce_stage2_forms,
    stage1_from_xi1,
    stage2_from_stage1,
)

# ratpoints from $RATPOINTS, else from PATH (src/generator_search.py finds it the same way)
DEFAULT_RATPOINTS = Path(os.environ.get("RATPOINTS") or shutil.which("ratpoints") or "ratpoints")


@dataclass(frozen=True)
class FoundPoint:
    x: Fraction
    y: Fraction
    route: str
    seconds: float
    xi1: int
    xi2: int | None = None


def verify_point_on_curve(a: int, b: int, x: Fraction, y: Fraction) -> bool:
    """Exact rational verification of y^2 = x(x^2 + a*x + b)."""
    return y * y == x * (x * x + a * x + b)


def is_infinite_order(pari, a: int, b: int, x: Fraction, y: Fraction) -> bool:
    """Check in PARI that (x, y) lies on y^2 = x^3 + a*x^2 + b*x and has infinite order."""
    if not verify_point_on_curve(a, b, x, y):
        return False
    E = pari.ellinit([0, a, 0, b, 0])
    P = [pari(x.numerator) / pari(x.denominator), pari(y.numerator) / pari(y.denominator)]
    return int(pari.ellorder(E, P)) == 0


def map_stage1_point(a: int, b: int, xi1: int, u: int, v: int, w: int) -> tuple[Fraction, Fraction] | None:
    """Map (u, v, w) on w^2 = xi1*u^4 + a*u^2*v^2 + (b/xi1)*v^4 to (x, y) on E."""
    if v == 0 or u == 0:
        return None
    if b % xi1 != 0:
        return None
    if w * w != xi1 * u**4 + a * u**2 * v**2 + (b // xi1) * v**4:
        return None
    x = Fraction(xi1 * u * u, v * v)
    y = Fraction(xi1 * u * w, v * v * v)
    if not verify_point_on_curve(a, b, x, y):
        return None
    return x, y


def map_stage1_bqf_point(s1: Stage1Cover, l: int, m: int) -> tuple[Fraction, Fraction] | None:
    """Map (l, m) on Stage 1 conic parametrization (f, g, h) to (x, y) on E if f*g is a square."""
    fv = bqf_eval(s1.f, l, m)
    gv = bqf_eval(s1.g, l, m)
    hv = bqf_eval(s1.h, l, m)
    if fv == 0 or gv == 0:
        return None
    prod = fv * gv
    if prod <= 0:
        return None
    r = isqrt(prod)
    if r * r != prod:
        return None
    x = Fraction(s1.xi1 * fv, gv)
    y = Fraction(s1.xi1 * hv * r, gv * gv)
    if not verify_point_on_curve(s1.a, s1.b, x, y):
        return None
    return x, y


def map_stage2_point(s2: Stage2Cover, l: int, m: int) -> tuple[Fraction, Fraction] | None:
    """Map (l, m) on Stage 2 (p1, p2, p3) to E if xi2 * g(p1, p2) is a square."""
    u = bqf_eval(s2.p1, l, m)
    v = bqf_eval(s2.p2, l, m)
    return map_stage1_bqf_point(s2.stage1, u, v)


def _squarefree_part(n: int) -> int:
    if n == 0:
        return 0
    sgn = -1 if n < 0 else 1
    n = abs(n)
    out = 1
    p = 2
    while p * p <= n and p <= 10000:
        cnt = 0
        while n % p == 0:
            n //= p
            cnt ^= 1
        if cnt:
            out *= p
        p += 1 if p == 2 else 2
    r = isqrt(n)
    if r * r == n:
        return sgn * out
    return sgn * out * n


def _ratpoints_quartic(
    coeffs: tuple[int, int, int, int, int],
    bound: int,
    ratpoints: Path,
    timeout: float = 15.0,
) -> list[tuple[int, int, int]]:
    """Run ratpoints on w^2 = c0 + c1*u + c2*u^2 + c3*u^3 + c4*u^4 and return (u, v, w) hits."""
    if not ratpoints.is_file() or timeout <= 0:
        return []
    c0, c1, c2, c3, c4 = coeffs
    poly_arg = f"{c0} {c1} {c2} {c3} {c4}"
    cmd = [str(ratpoints), poly_arg, str(bound), "-y", "-q"]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, check=False)
    except subprocess.TimeoutExpired:
        return []
    hits: list[tuple[int, int, int]] = []
    for line in proc.stdout.splitlines():
        line = line.strip()
        if not line.startswith("("):
            continue
        # ratpoints prints (u : v) for y^2 = f(u/v)*v^4
        inner = line.strip("()").split(":")
        if len(inner) == 2:
            try:
                u, v = int(inner[0]), int(inner[1])
            except ValueError:
                continue
            val = c0 * v**4 + c1 * u * v**3 + c2 * u**2 * v**2 + c3 * u**3 * v + c4 * u**4
            if val < 0:
                continue
            w = isqrt(val)
            if w * w == val:
                hits.append((u, v, w))
    return hits


def _quartic_from_bqf_product(f: BQF, g: BQF) -> tuple[int, int, int, int, int]:
    """Expand f(u, 1) * g(u, 1) as (c0, c1, c2, c3, c4)."""
    a2, a1, a0 = f
    b2, b1, b0 = g
    return (
        a0 * b0,
        a1 * b0 + a0 * b1,
        a2 * b0 + a1 * b1 + a0 * b2,
        a2 * b1 + a1 * b2,
        a2 * b2,
    )


def _divisors_squarefree(n: int, limit: int = 32) -> list[int]:
    """Return small squarefree signed divisors of n (for Stage 1 xi1 candidates)."""
    n = abs(n)
    primes: list[int] = []
    p = 2
    tmp = n
    while p * p <= tmp and p <= 20000 and len(primes) < 10:
        if tmp % p == 0:
            primes.append(p)
            while tmp % p == 0:
                tmp //= p
        p += 1 if p == 2 else 2
    if tmp > 1 and tmp < 10**9:
        primes.append(tmp)
    divs = [1, -1]
    for q in primes:
        new_divs = []
        for d in divs:
            new_divs.append(d * q)
        divs.extend(new_divs)
        if len(divs) >= limit * 2:
            break
    return sorted(set(divs), key=lambda x: (abs(x), x))[:limit]


def map_dual_2isogeny(
    a: int, b: int, x_dual: Fraction, y_dual: Fraction
) -> tuple[Fraction, Fraction] | None:
    """Map (x', y') on E' : Y^2 = X^3 - 2a X^2 + (a^2 - 4b) X back to E via phi_hat."""
    if x_dual == 0:
        return None
    b_dual = a * a - 4 * b
    x = (y_dual * y_dual) / (4 * x_dual * x_dual)
    y = (y_dual * (x_dual * x_dual - b_dual)) / (8 * x_dual * x_dual)
    if not verify_point_on_curve(a, b, x, y):
        return None
    return x, y


def _worker_entry(conn, fn, args, kwargs) -> None:
    try:
        conn.send(("ok", fn(*args, **kwargs)))
    except (ValueError, RuntimeError, ArithmeticError, OSError) as exc:  # pragma: no cover - IPC boundary
        conn.send(("err", repr(exc)))
    finally:
        conn.close()


def _run_with_hard_timeout(seconds: float, fn, *args, **kwargs):
    """Run fn in a forked subprocess with a strict wall-clock kill timeout.

    Unlike POSIX SIGALRM, this interrupts blocking C calls inside cypari2/PARI.
    Returns ``None`` on timeout or worker error.
    """
    import multiprocessing as mp

    if seconds <= 0:
        return None
    ctx = mp.get_context("fork")
    parent_conn, child_conn = ctx.Pipe(duplex=False)
    proc = ctx.Process(target=_worker_entry, args=(child_conn, fn, args, kwargs))
    proc.start()
    child_conn.close()
    try:
        if parent_conn.poll(seconds):
            try:
                status, payload = parent_conn.recv()
            except EOFError:
                proc.join(timeout=1.0)
                return None
            proc.join(timeout=1.0)
            return payload if status == "ok" else None
        proc.terminate()
        proc.join(timeout=0.5)
        if proc.is_alive():
            proc.kill()
            proc.join(timeout=0.5)
        return None
    finally:
        parent_conn.close()


def _small_pari():
    from cypari2 import Pari

    return Pari(8_000_000)


def _selmer_worker(a: int, b: int) -> tuple[tuple[int, ...], tuple[int, ...]] | None:
    from fisher_two_power_descent import two_isogeny_selmer

    res = two_isogeny_selmer(a, b, _small_pari())
    return res.sel_phi, res.sel_phi_hat


def _stage1_worker(a: int, b: int, xi1: int) -> Stage1Cover | None:
    return stage1_from_xi1(a, b, xi1, _small_pari())


def _stage2_worker(s1: Stage1Cover, xi2: int) -> Stage2Cover | None:
    pari = _small_pari()
    s2_raw = stage2_from_stage1(s1, xi2, pari)
    if s2_raw is None:
        return None
    return reduce_stage2_forms(s2_raw, pari)


def _selmer_classes(
    a: int, b: int, fallback_limit: int = 24, timeout_s: float = 3.0
) -> tuple[list[int], list[int]]:
    """Return (sel_phi, sel_phi_hat) using hard-timed exact Selmer, falling back to small divisors."""
    out = _run_with_hard_timeout(timeout_s, _selmer_worker, a, b)
    if out is not None:
        sel_phi, sel_phi_hat = out
        if sel_phi:
            return (
                sorted(set(sel_phi), key=lambda d: (d == 1, abs(d) + abs(b // d), abs(d), d))[:fallback_limit],
                sorted(set(sel_phi_hat), key=lambda d: (abs(d), d))[:fallback_limit],
            )
    b_dual = a * a - 4 * b
    return (
        _divisors_squarefree(b, limit=fallback_limit),
        _divisors_squarefree(b_dual, limit=fallback_limit),
    )


def _bqf_real_represents_sign(q: BQF, sgn: int) -> bool:
    """True iff A*u^2 + B*u*v + C*v^2 can take the sign of ``sgn`` over R."""
    A, B, C = q
    if A * sgn > 0 or C * sgn > 0:
        return True
    disc = B * B - 4 * A * C
    return disc > 0


def _candidate_xi2_classes(s1: Stage1Cover, sel_phi_hat: list[int], limit: int = 12) -> list[int]:
    """Enumerate true second-descent xi2 classes compatible over R with both f and g."""
    from fisher_2power_tower import bqf_disc

    raw: list[int] = [1, -1]
    raw.extend(sel_phi_hat)
    for d in (bqf_disc(s1.f), bqf_disc(s1.g)):
        if d != 0:
            raw.extend(_divisors_squarefree(d, limit=8))
    seen: set[int] = set()
    out: list[int] = []
    for xi2 in sorted(raw, key=lambda x: (abs(x), x)):
        if xi2 == 0:
            continue
        sf = _squarefree_part(xi2)
        if sf == 0 or sf in seen:
            continue
        seen.add(sf)
        sgn = 1 if sf > 0 else -1
        if not (_bqf_real_represents_sign(s1.f, sgn) and _bqf_real_represents_sign(s1.g, sgn)):
            continue
        out.append(sf)
        if len(out) >= limit:
            break
    return out


def _order_by_coeff_size(cands: list[int], b: int) -> list[int]:
    """Order xi1 candidates by smallest max(|xi1|, |b/xi1|) so compact ELS quartics run first."""
    return sorted(
        {d for d in cands if d != 0 and b % d == 0},
        key=lambda d: (max(abs(d), abs(b // d)), abs(d), d),
    )


def _bqf_square(q: BQF) -> tuple[int, int, int, int, int]:
    """Expand (a*l^2 + b*l*m + c*m^2)^2 as (c0, c1, c2, c3, c4) for m^4..l^4."""
    a, b, c = q
    return (c * c, 2 * b * c, 2 * a * c + b * b, 2 * a * b, a * a)


def _conic_param_worker(A: int, C: int, D: int) -> tuple[BQF, BQF, BQF] | None:
    from fisher_2power_tower import parametrize_conic_abc

    return parametrize_conic_abc(A, 0, C, _small_pari(), D=D)


def _search_c2_conic_sub(
    pari,
    a: int,
    b: int,
    e1: int,
    e2: int,
    e3: int,
    reps: list[tuple[int, int, int]],
    *,
    bound: int = 500000,
    ratpoints: Path = DEFAULT_RATPOINTS,
    max_seconds: float = 6.0,
) -> tuple[Fraction, Fraction, int, int] | None:
    """Parametrize Q2: d1*z1^2 + (e1-e3)*w^2 = d3*z3^2 and search the resulting Q1 binary quartic."""
    t0 = time.time()
    c2 = e2 - e1
    c3 = e1 - e3
    for d1, d2, d3 in reps:
        rem = max_seconds - (time.time() - t0)
        if rem <= 0:
            return None
        par = _run_with_hard_timeout(min(rem, 1.5), _conic_param_worker, d1, c3, d3)
        if par is None:
            continue
        f, g, _h = par
        f2 = _bqf_square(f)
        g2 = _bqf_square(g)
        coeffs = [d2 * (d1 * f2[i] - c2 * g2[i]) for i in range(5)]
        cg = 0
        for c in coeffs:
            cg = math.gcd(cg, abs(c))
        if cg > 1:
            sq = 1
            tmp = cg
            for p in (2, 3, 5, 7, 11, 13, 17, 19, 23):
                while tmp % (p * p) == 0:
                    tmp //= p * p
                    sq *= p
            if sq > 1:
                coeffs = [c // (sq * sq) for c in coeffs]
        rem = max_seconds - (time.time() - t0)
        if rem <= 0:
            return None
        hits = _ratpoints_quartic(tuple(coeffs), bound, ratpoints, timeout=min(rem, 3.0))  # type: ignore[arg-type]
        for u, v, _w in hits:
            z1 = bqf_eval(f, u, v)
            w = bqf_eval(g, u, v)
            if w == 0:
                continue
            x = Fraction(e1) + Fraction(d1 * z1 * z1, w * w)
            rhs = (x - e1) * (x - e2) * (x - e3)
            if rhs >= 0:
                rn, rd = isqrt(rhs.numerator), isqrt(rhs.denominator)
                if rn * rn == rhs.numerator and rd * rd == rhs.denominator:
                    y = Fraction(rn, rd)
                    if is_infinite_order(pari, a, b, x, y):
                        return x, y, d1, d2
    return None


def search_curve_fisher(
    pari,
    a: int,
    b: int,
    *,
    xi1_candidates: list[int] | None = None,
    bound: int = 10000,
    ratpoints: Path = DEFAULT_RATPOINTS,
    max_seconds: float = 30.0,
) -> FoundPoint | None:
    """Clean-room search on E and dual E' Stage 1 (C_1) & reduced Stage 2 (C_2) quartics (zero Magma/GRH)."""
    t0 = time.time()

    def _rem() -> float:
        return max_seconds - (time.time() - t0)

    # Pass 0: exact full-2-torsion Sel^(2)(E) + compiled C99 multi-prime mod-p sieve (when E[2] subset E(Q))
    disc_sq = a * a - 4 * b
    if disc_sq > 0:
        s_disc = isqrt(disc_sq)
        if s_disc * s_disc == disc_sq:
            e1, e2, e3 = (-a + s_disc) // 2, (-a - s_disc) // 2, 0
            try:
                from qi_point_search import search_c2_diagonal_c

                sel2_out = _run_with_hard_timeout(min(max(0.5, _rem() * 0.25), 3.0), full_2selmer_classes, e1, e2, e3)
                if sel2_out is not None:
                    _, reps = sel2_out
                    for d1, d2, d3 in reps:
                        rem = _rem()
                        if rem <= 0:
                            return None
                        hits = search_c2_diagonal_c(
                            d1, d2, d3, e2 - e1, e3 - e1,
                            bound=min(bound, 5000), max_points=3, timeout=min(2.0, rem),
                        )
                        for h_pt in hits:
                            pt = map_c2_point_to_curve(e1, e2, e3, d1, d2, d3, h_pt)
                            if pt is not None and is_infinite_order(pari, a, b, pt[0], pt[1]):
                                return FoundPoint(
                                    x=pt[0], y=pt[1], route="full_2selmer_c2_qi_c99",
                                    seconds=round(time.time() - t0, 3), xi1=d1, xi2=d2,
                                )
                    # Pass 0b: conic-substitution quartic reduction on each exact Sel^(2) coset
                    q_pt = _search_c2_conic_sub(
                        pari, a, b, e1, e2, e3, reps,
                        bound=max(bound, 1000000), ratpoints=ratpoints, max_seconds=min(_rem(), 6.0),
                    )
                    if q_pt is not None:
                        return FoundPoint(
                            x=q_pt[0], y=q_pt[1], route="full_2selmer_conic_sub_ratpoints",
                            seconds=round(time.time() - t0, 3), xi1=q_pt[2], xi2=q_pt[3],
                        )
            except (ValueError, RuntimeError, ArithmeticError, OSError):
                pass

    if xi1_candidates is not None:
        raw_phi = xi1_candidates
        a_dual, b_dual = -2 * a, a * a - 4 * b
        raw_hat = _divisors_squarefree(b_dual, limit=16)
    else:
        a_dual, b_dual = -2 * a, a * a - 4 * b
        sel_t = min(max(0.5, _rem() * 0.2), 3.0)
        raw_phi, raw_hat = _selmer_classes(a, b, fallback_limit=24, timeout_s=sel_t)

    cands_phi = _order_by_coeff_size(raw_phi, b)
    cands_hat = _order_by_coeff_size(raw_hat, b_dual)

    # Pass 1a: fast C-speed Stage 1 quartics on E (smallest coefficients first)
    for xi1 in cands_phi:
        rem = _rem()
        if rem <= 0:
            return None
        c1 = (b // xi1, 0, a, 0, xi1)
        for u, v, w in _ratpoints_quartic(c1, bound, ratpoints, timeout=min(2.5, rem)):
            pt = map_stage1_point(a, b, xi1, u, v, w)
            if pt is not None and is_infinite_order(pari, a, b, pt[0], pt[1]):
                return FoundPoint(
                    x=pt[0], y=pt[1], route="fisher_stage1_ratpoints",
                    seconds=round(time.time() - t0, 3), xi1=xi1,
                )

    # Pass 1b: fast C-speed Stage 1 quartics on 2-isogenous dual E', mapped back via phi_hat
    for xi1 in cands_hat:
        rem = _rem()
        if rem <= 0:
            return None
        c1_dual = (b_dual // xi1, 0, a_dual, 0, xi1)
        for u, v, w in _ratpoints_quartic(c1_dual, bound, ratpoints, timeout=min(2.5, rem)):
            pt_dual = map_stage1_point(a_dual, b_dual, xi1, u, v, w)
            if pt_dual is None:
                continue
            pt = map_dual_2isogeny(a, b, pt_dual[0], pt_dual[1])
            if pt is not None and is_infinite_order(pari, a, b, pt[0], pt[1]):
                return FoundPoint(
                    x=pt[0], y=pt[1], route="fisher_dual_stage1_ratpoints",
                    seconds=round(time.time() - t0, 3), xi1=xi1,
                )

    # Pass 2: Stage 1 conic parametrization & reduced Stage 2 covers with true xi2 classes (hard-timed)
    for xi1 in cands_phi:
        rem = _rem()
        if rem <= 0:
            return None
        s1 = _run_with_hard_timeout(min(rem, 2.5), _stage1_worker, a, b, xi1)
        if s1 is None:
            continue
        fg = _quartic_from_bqf_product(s1.f, s1.g)
        for l, m, _w in _ratpoints_quartic(fg, min(bound, 5000), ratpoints, timeout=min(2.5, _rem())):
            pt = map_stage1_bqf_point(s1, l, m)
            if pt is not None and is_infinite_order(pari, a, b, pt[0], pt[1]):
                return FoundPoint(
                    x=pt[0], y=pt[1], route="fisher_c1_fg_ratpoints",
                    seconds=round(time.time() - t0, 3), xi1=xi1,
                )

        xi2_list = _candidate_xi2_classes(s1, raw_hat, limit=12)
        for xi2 in xi2_list:
            rem = _rem()
            if rem <= 0:
                return None
            s2 = _run_with_hard_timeout(min(rem, 2.0), _stage2_worker, s1, xi2)
            if s2 is None:
                continue
            q_s2 = _quartic_from_bqf_product(s2.q1, s2.q2)
            for l, m, _w in _ratpoints_quartic(q_s2, min(bound, 2000), ratpoints, timeout=min(2.0, _rem())):
                pt = map_stage2_point(s2, l, m)
                if pt is not None and is_infinite_order(pari, a, b, pt[0], pt[1]):
                    return FoundPoint(
                        x=pt[0], y=pt[1], route="fisher_stage2_reduced_ratpoints",
                        seconds=round(time.time() - t0, 3), xi1=xi1, xi2=xi2,
                    )
    return None


def _f2_nullspace_basis(ncols: int, rows: list[list[int]]) -> list[list[int]]:
    """Return an F_2 basis for ker(rows) inside F_2^ncols."""
    mat = [list(r) for r in rows]
    pivots: list[int] = []
    r_idx = 0
    for c in range(ncols):
        piv = next((i for i in range(r_idx, len(mat)) if mat[i][c]), None)
        if piv is None:
            continue
        mat[r_idx], mat[piv] = mat[piv], mat[r_idx]
        for i in range(len(mat)):
            if i != r_idx and mat[i][c]:
                mat[i] = [mat[i][j] ^ mat[r_idx][j] for j in range(ncols)]
        pivots.append(c)
        r_idx += 1
    piv_set = set(pivots)
    basis: list[list[int]] = []
    for free in range(ncols):
        if free in piv_set:
            continue
        vec = [0] * ncols
        vec[free] = 1
        for i, pc in enumerate(pivots):
            if mat[i][free]:
                vec[pc] = 1
        basis.append(vec)
    return basis


def _vec_to_d(vec: list[int], gens: list[int]) -> int:
    val = 1
    for bit, g in zip(vec, gens, strict=True):
        if bit:
            val *= g
    return val


def full_2selmer_classes(
    e1: int, e2: int, e3: int
) -> tuple[list[tuple[int, int, int]], list[tuple[int, int, int]]]:
    """Return (torsion_classes, non_torsion_coset_reps) of exact Sel^(2)(E) for y^2=(x-e1)(x-e2)(x-e3).

    Pure Python, zero PARI/Magma/GRH (reuses ``descent_cert`` without modifying it).
    Each class is a triple ``(d1, d2, d3)`` of squarefree integers with ``d3 = sqf(d1*d2)``.
    """
    from descent_cert import _build_selmer_matrix, certify_full_2selmer, delta_v

    cert = certify_full_2selmer(e1, e2, e3)
    odd_primes = cert["odd_primes"]
    gens = [-1, 2] + odd_primes
    ng = len(gens)

    local_vecs: dict[int, list[tuple[int, ...]]] = {}
    for p in [0, 2] + odd_primes:
        from descent_cert import _parse_local_point

        local_vecs[p] = [delta_v(_parse_local_point(tok), e1, e2, e3, p) for tok in cert["witnesses"][str(p)]]

    ncols, rows = _build_selmer_matrix(e1, e2, e3, odd_primes, local_vecs)
    basis = _f2_nullspace_basis(ncols, rows)

    def _decode(v: list[int]) -> tuple[int, int, int]:
        d1 = _vec_to_d(v[:ng], gens)
        d2 = _vec_to_d(v[ng:], gens)
        d3 = _squarefree_part(d1 * d2)
        return d1, d2, d3

    def _sf_triple(x1: int, x2: int) -> tuple[int, int, int]:
        d1 = _squarefree_part(x1)
        d2 = _squarefree_part(x2)
        return d1, d2, _squarefree_part(d1 * d2)

    tors_set: set[tuple[int, int, int]] = {
        (1, 1, 1),
        _sf_triple((e1 - e2) * (e1 - e3), e1 - e2),
        _sf_triple(e2 - e1, (e2 - e1) * (e2 - e3)),
        _sf_triple(e3 - e1, e3 - e2),
    }

    # Enumerate full subgroup when small (dim <= 8 -> <= 255 elements); otherwise return basis reps.
    all_vecs: list[list[int]] = []
    if len(basis) <= 8:
        for mask in range(1, 1 << len(basis)):
            v = [0] * ncols
            for bit, bv in enumerate(basis):
                if (mask >> bit) & 1:
                    v = [v[j] ^ bv[j] for j in range(ncols)]
            all_vecs.append(v)
    else:
        all_vecs = basis

    tors_classes = sorted(tors_set)
    # Pick one representative per coset of E(Q)[2] inside Sel^(2)(E)
    seen_cosets: set[frozenset[tuple[int, int, int]]] = {frozenset(tors_set)}
    reps: list[tuple[int, int, int]] = []
    for v in all_vecs:
        t = _decode(v)
        coset = frozenset(_sf_triple(t[0] * s[0], t[1] * s[1]) for s in tors_set)
        if coset not in seen_cosets:
            seen_cosets.add(coset)
            # Keep smallest-coefficient representative in the coset
            reps.append(min(coset, key=lambda c: (max(abs(c[0]), abs(c[1]), abs(c[2])), abs(c[0]) + abs(c[1]))))
    return tors_classes, reps


def c2_quadrics_from_selmer(
    e1: int, e2: int, e3: int, d1: int, d2: int, d3: int
) -> tuple[tuple[tuple[int, int, int, int], ...], tuple[tuple[int, int, int, int], ...]]:
    """Build canonical 2-covering quadric intersection in P^3 with coords [z1:z2:z3:w].

        Q1 : d1*z1^2 - d2*z2^2 - (e2 - e1)*w^2 = 0
        Q2 : d1*z1^2 - d3*z3^2 - (e3 - e1)*w^2 = 0

    Stored as doubled symmetric 4x4 matrices (consistent with qi_point_search).
    """
    Q1 = (
        (2 * d1, 0, 0, 0),
        (0, -2 * d2, 0, 0),
        (0, 0, 0, 0),
        (0, 0, 0, -2 * (e2 - e1)),
    )
    Q2 = (
        (2 * d1, 0, 0, 0),
        (0, 0, 0, 0),
        (0, 0, -2 * d3, 0),
        (0, 0, 0, -2 * (e3 - e1)),
    )
    return Q1, Q2


def map_c2_point_to_curve(
    e1: int, e2: int, e3: int, d1: int, d2: int, d3: int, pt: tuple[int, int, int, int]
) -> tuple[Fraction, Fraction] | None:
    """Map [z1:z2:z3:w] on the canonical C_2 quadric intersection to (x, y) on y^2=(x-e1)(x-e2)(x-e3)."""
    z1, z2, z3, w = pt
    if w == 0:
        return None
    prod = d1 * d2 * d3
    if prod <= 0:
        return None
    s = isqrt(prod)
    if s * s != prod:
        return None
    x = Fraction(e1) + Fraction(d1 * z1 * z1, w * w)
    y = Fraction(s * z1 * z2 * z3, w * w * w)
    if y * y != (x - e1) * (x - e2) * (x - e3):
        return None
    return x, y


def _quad4_max_abs(Q) -> int:
    return max(abs(Q[i][j]) for i in range(4) for j in range(4))


def _quad4_congruence(Q, U: list[list[int]]) -> tuple[tuple[int, int, int, int], ...]:
    """Compute U^T * Q * U for 4x4 integer matrices Q and U."""
    QU = [[sum(Q[i][k] * U[k][j] for k in range(4)) for j in range(4)] for i in range(4)]
    return tuple(
        tuple(sum(U[k][i] * QU[k][j] for k in range(4)) for j in range(4))  # type: ignore[misc]
        for i in range(4)
    )


def reduce_quadric_intersection_lll(
    A: tuple[tuple[int, int, int, int], ...],
    B: tuple[tuple[int, int, int, int], ...],
    pari,
    *,
    max_iters: int = 3,
) -> tuple[tuple[tuple[int, int, int, int], ...], tuple[tuple[int, int, int, int], ...]]:
    """Clean-room GL_2(Z) x GL_4(Z) LLL reduction for a quadric intersection {A=0, B=0} in P^3.

    Preserves the genus-1 curve up to exact unimodular equivalence over Z:
    1. Pencil reduction: LLL-reduce the 2x10 upper-triangular basis (A, B) via pari.qflll.
    2. Coordinate reduction: apply pari.qflllgram on a definite pencil member (or the
       positive-definite Gram proxy A^2 + B^2 when no small member is definite) and keep
       the unimodular change of basis U whenever max(|A|, |B|) strictly decreases.
    """
    cur_A, cur_B = A, B
    best = max(_quad4_max_abs(cur_A), _quad4_max_abs(cur_B))

    for _ in range(max_iters):
        improved = False
        # Step 1: GL_2(Z) pencil reduction on the 10 symmetric coordinates
        cols = [
            [cur_A[i][j] for i in range(4) for j in range(i, 4)],
            [cur_B[i][j] for i in range(4) for j in range(i, 4)],
        ]
        # qflll takes column vectors as a 10x2 matrix
        M = pari.matrix(10, 2, [cols[j][i] for i in range(10) for j in range(2)])
        T = pari.qflll(M)
        if T.ncols() == 2:
            t00, t01 = int(T[0, 0]), int(T[0, 1])
            t10, t11 = int(T[1, 0]), int(T[1, 1])
            if abs(t00 * t11 - t01 * t10) == 1:
                cand_A = tuple(
                    tuple(t00 * cur_A[i][j] + t10 * cur_B[i][j] for j in range(4))
                    for i in range(4)
                )
                cand_B = tuple(
                    tuple(t01 * cur_A[i][j] + t11 * cur_B[i][j] for j in range(4))
                    for i in range(4)
                )
                score = max(_quad4_max_abs(cand_A), _quad4_max_abs(cand_B))
                if score < best:
                    cur_A, cur_B = cand_A, cand_B  # type: ignore[assignment]
                    best = score
                    improved = True

        # Step 2: GL_4(Z) coordinate reduction using positive-definite Gram proxy A^T A + B^T B
        # (plus any definite small combination s*A + t*B when encountered)
        proxies: list[list[list[int]]] = [
            [
                [sum(cur_A[k][i] * cur_A[k][j] + cur_B[k][i] * cur_B[k][j] for k in range(4)) for j in range(4)]
                for i in range(4)
            ]
        ]
        for s, t in ((1, 0), (0, 1), (1, 1), (1, -1)):
            comb = [[s * cur_A[i][j] + t * cur_B[i][j] for j in range(4)] for i in range(4)]
            G_test = pari.matrix(4, 4, [comb[i][j] for i in range(4) for j in range(4)])
            sig = pari.qfsign(G_test)
            if int(sig[0]) == 4:
                proxies.append(comb)
            elif int(sig[1]) == 4:
                proxies.append([[-comb[i][j] for j in range(4)] for i in range(4)])

        for P in proxies:
            Gp = pari.matrix(4, 4, [P[i][j] for i in range(4) for j in range(4)])
            if int(pari.qfsign(Gp)[0]) != 4:
                continue
            U_mat = pari.qflllgram(Gp)
            U = [[int(U_mat[i, j]) for j in range(4)] for i in range(4)]
            cand_A = _quad4_congruence(cur_A, U)
            cand_B = _quad4_congruence(cur_B, U)
            score = max(_quad4_max_abs(cand_A), _quad4_max_abs(cand_B))
            if score < best:
                cur_A, cur_B = cand_A, cand_B  # type: ignore[assignment]
                best = score
                improved = True

        if not improved:
            break
    return cur_A, cur_B


def _short_weierstrass_to_2tors(pari, curve_str: str) -> tuple[int, int] | None:
    """Convert 'a1 a2 a3 a4 a6' curve string to y^2 = x(x^2 + a*x + b) if it has rational 2-torsion."""
    ainv = [int(x) for x in curve_str.split()]
    if len(ainv) != 5:
        return None
    a1, a2, a3, a4, _a6 = ainv
    # Multiply by 16: (4(2y + a1*x + a3))^2 = X^3 + A*X^2 + B*X + C with X = 4x
    A = 4 * a2 + a1 * a1
    B = 16 * a4 + 8 * a1 * a3
    E = pari.ellinit(ainv)
    tors = pari.elltors(E)
    r_frac: Fraction | None = None
    for gen in tors[2]:
        if int(pari.ellorder(E, gen)) % 2 == 0:
            P2 = pari.ellmul(E, gen, int(pari.ellorder(E, gen)) // 2)
            r_frac = 4 * Fraction(int(pari.numerator(P2[0])), int(pari.denominator(P2[0])))
            break
    if r_frac is None:
        return None
    d = r_frac.denominator
    a_frac = A + 3 * r_frac
    b_frac = B + 2 * A * r_frac + 3 * r_frac * r_frac
    scale = d
    while (a_frac * scale).denominator != 1 or (b_frac * scale * scale).denominator != 1:
        scale *= d
    a_new = int(a_frac * scale)
    b_new = int(b_frac * scale * scale)
    g = math.gcd(abs(a_new), isqrt(abs(b_new)) if b_new != 0 else 0)
    if g > 1 and a_new % g == 0 and b_new % (g * g) == 0:
        a_new //= g
        b_new //= g * g
    return a_new, b_new


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--benchmark", default=None, help="magma_log.jsonl to benchmark against")
    ap.add_argument("--limit", type=int, default=5, help="Max curves to benchmark")
    ap.add_argument("--bound", type=int, default=5000)
    ap.add_argument("--max-seconds", type=float, default=15.0)
    args = ap.parse_args(argv)

    if not args.benchmark:
        ap.error("pass --benchmark MAGMA_LOG.jsonl")

    from fiber_curves import new_pari

    pari = new_pari()
    rows = []
    with open(args.benchmark, encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            if r.get("x"):
                rows.append(r)
    rows = rows[: args.limit]
    found = 0
    for r in rows:
        ab = _short_weierstrass_to_2tors(pari, r["curve"])
        if ab is None:
            print(f"({r['m']},{r['n']}) skip (no int 2-tors shift)")
            continue
        a, b = ab
        t0 = time.time()
        pt = search_curve_fisher(pari, a, b, bound=args.bound, max_seconds=args.max_seconds)
        dt = time.time() - t0
        if pt is not None:
            found += 1
            print(f"({r['m']},{r['n']}) FOUND via {pt.route} in {dt:.2f}s (magma took {r.get('seconds')}s) xi1={pt.xi1}")
        else:
            print(f"({r['m']},{r['n']}) miss in {dt:.2f}s (magma took {r.get('seconds')}s)")
    print(f"Benchmark summary: {found}/{len(rows)} found locally without Magma/GRH")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
