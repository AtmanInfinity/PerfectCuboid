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


def _ratpoints_quartic(coeffs: tuple[int, int, int, int, int], bound: int, ratpoints: Path) -> list[tuple[int, int, int]]:
    """Run ratpoints on w^2 = c0 + c1*u + c2*u^2 + c3*u^3 + c4*u^4 and return (u, v, w) hits."""
    if not ratpoints.is_file():
        return []
    c0, c1, c2, c3, c4 = coeffs
    poly_arg = f"{c0} {c1} {c2} {c3} {c4}"
    cmd = [str(ratpoints), poly_arg, str(bound), "-y", "-q"]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=15, check=False)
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
    while p * p <= tmp and len(primes) < 10:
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


def _call_with_timeout(seconds: float, fn, *args, **kwargs):
    """Run fn with a POSIX SIGALRM wall-clock guard (returns None on timeout)."""
    import signal

    if seconds <= 0 or not hasattr(signal, "SIGALRM"):
        return fn(*args, **kwargs)
    sec_int = max(1, math.ceil(seconds))

    def _handler(_signum, _frame):
        raise TimeoutError("qfsolve timed out")

    old = signal.signal(signal.SIGALRM, _handler)
    signal.alarm(sec_int)
    try:
        return fn(*args, **kwargs)
    except TimeoutError:
        return None
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, old)


def _selmer_xi1_candidates(pari, a: int, b: int, fallback_limit: int = 24) -> list[int]:
    """Use exact Sel^(phi)(E) from fisher_two_power_descent when fast; fall back to squarefree divisors."""
    try:
        from fisher_two_power_descent import two_isogeny_selmer

        res = _call_with_timeout(5.0, two_isogeny_selmer, a, b, pari)
        if res is not None and res.sel_phi:
            # Put non-trivial classes (skipping 1 if others exist) sorted by |d|
            cands = sorted(set(res.sel_phi), key=lambda d: (d == 1, abs(d), d))
            return cands[:fallback_limit]
    except (ValueError, RuntimeError, TimeoutError, ArithmeticError):
        return _divisors_squarefree(b, limit=fallback_limit)
    return _divisors_squarefree(b, limit=fallback_limit)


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
    """Clean-room search on exact Sel^(phi) Stage 1 (C_1) & reduced Stage 2 (C_2) quartics using PARI + ratpoints."""
    t0 = time.time()
    cands = xi1_candidates if xi1_candidates is not None else _selmer_xi1_candidates(pari, a, b, fallback_limit=24)

    def _rem() -> float:
        return max_seconds - (time.time() - t0)

    # Pass 1: fast C-speed Stage 1 2-isogeny quartics across all Sel^(phi) classes first
    for xi1 in cands:
        if _rem() <= 0:
            return None
        if xi1 == 0 or b % xi1 != 0:
            continue
        c1 = (b // xi1, 0, a, 0, xi1)
        for u, v, w in _ratpoints_quartic(c1, bound, ratpoints):
            pt = map_stage1_point(a, b, xi1, u, v, w)
            if pt is not None and is_infinite_order(pari, a, b, pt[0], pt[1]):
                return FoundPoint(x=pt[0], y=pt[1], route="fisher_stage1_ratpoints", seconds=round(time.time() - t0, 3), xi1=xi1)

    # Pass 2: Stage 1 conic parametrization & reduced Stage 2 covers (with SIGALRM timeout guard)
    for xi1 in cands:
        rem = _rem()
        if rem <= 0:
            return None
        if xi1 == 0 or b % xi1 != 0:
            continue
        s1 = _call_with_timeout(min(rem, 4.0), stage1_from_xi1, a, b, xi1, pari)
        if s1 is None:
            continue
        fg = _quartic_from_bqf_product(s1.f, s1.g)
        for l, m, _w in _ratpoints_quartic(fg, min(bound, 5000), ratpoints):
            pt = map_stage1_bqf_point(s1, l, m)
            if pt is not None and is_infinite_order(pari, a, b, pt[0], pt[1]):
                return FoundPoint(x=pt[0], y=pt[1], route="fisher_c1_fg_ratpoints", seconds=round(time.time() - t0, 3), xi1=xi1)

        for xi2 in (1, -1):
            rem = _rem()
            if rem <= 0:
                return None
            s2_raw = _call_with_timeout(min(rem, 3.0), stage2_from_stage1, s1, xi2, pari)
            if s2_raw is None:
                continue
            s2 = reduce_stage2_forms(s2_raw, pari)
            q_s2 = _quartic_from_bqf_product(s2.q1, s2.q2)
            for l, m, _w in _ratpoints_quartic(q_s2, min(bound, 2000), ratpoints):
                pt = map_stage2_point(s2, l, m)
                if pt is not None and is_infinite_order(pari, a, b, pt[0], pt[1]):
                    return FoundPoint(
                        x=pt[0], y=pt[1], route="fisher_stage2_reduced_ratpoints",
                        seconds=round(time.time() - t0, 3), xi1=xi1, xi2=xi2,
                    )
    return None


def _short_weierstrass_to_2tors(pari, curve_str: str) -> tuple[int, int] | None:
    """Convert 'a1 a2 a3 a4 a6' curve string to y^2 = x(x^2 + a*x + b) if it has rational 2-torsion."""
    ainv = [int(x) for x in curve_str.split()]
    if len(ainv) != 5:
        return None
    a1, a2, a3, a4, _a6 = ainv
    # Multiply by 16: (4(2y + a1*x + a3))^2 = X^3 + A*X^2 + B*X + C with X = 4x
    A = 4 * a2 + a1 * a1
    B = 8 * a4 + 4 * a1 * a3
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
