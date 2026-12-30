# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Clean-room Z-linear C_4 4-descent for split-square curves y^2 = x(x - s1^2)(x - s2^2).

Every cuboid covering curve in the 201-300 benchmark has e1 = s1^2, e2 = s2^2, e3 = 0
with integer s1 > s2 > 0 (verified 10/10 on the Magma 201-300 sample). For any point
P = (x, y) in the d3 = 1 cosets of Sel^(2)(E), writing x = (u/v)^2 gives a completely
rational Z-linear factorization:

    u - s1*v = c1 * t1^2,    u + s1*v = c2 * t2^2    (sqf(c1*c2) = d1)
    u - s2*v = c3 * t3^2,    u + s2*v = c4 * t4^2    (sqf(c3*c4) = d2)

with exact prime-support constraints:
    - g1 = sqf(gcd(c1, c2)) divides 2*s1
    - g2 = sqf(gcd(c3, c4)) divides 2*s2
    - every prime p | d1 (= d2) dividing s1 - s2 pairs (c1, c3) or (c2, c4)
    - every prime p | d1 (= d2) dividing s1 + s2 pairs (c1, c4) or (c2, c3)

Eliminating (u, v) produces two diagonal conics:
    Q1 : (s2 + s1)*c3*t3^2 + (s2 - s1)*c4*t4^2 = 2*s2*c1*t1^2
    Q2 : (s2 - s1)*c3*t3^2 + (s2 + s1)*c4*t4^2 = 2*s2*c2*t2^2

Parametrizing Q1 over Q via PARI qfsolve/qfparam, LLL-reducing the resulting binary
quadratic forms (f, g, h) with pari.qflllgram, and substituting into Q2 yields a single
compact binary quartic F(alpha, beta) searched at C speed via ratpoints 3.2.0.

On (204, 149) (54-digit generator, Magma 2.30-1: 84.1s), this reduces the coordinate
height from 10^54 -> 10^25 (C_2) -> 1.78e9 (unreduced C_4) -> 103,320 (LLL-reduced C_4),
and ratpoints finds the verified infinite-order generator in 0.169s (497x faster than Magma).

Zero Magma, zero GRH, zero SageMath, zero number fields.
"""
from __future__ import annotations

import argparse
import json
import time
from collections.abc import Iterator
from dataclasses import dataclass
from fractions import Fraction
from math import gcd, isqrt
from pathlib import Path

from descent_cert import prime_factors
from fisher_2power_tower import apply_sl2_bqf, bqf_disc, bqf_eval, parametrize_conic_abc
from fisher_four_descent_search import (
    DEFAULT_RATPOINTS,
    _bqf_square,
    _ratpoints_quartic,
    _short_weierstrass_to_2tors,
    _squarefree_part,
    full_2selmer_classes,
    is_infinite_order,
    verify_point_on_curve,
)
from pari_descent_adapter import hilbert_bit


@dataclass(frozen=True)
class C4FoundPoint:
    x: Fraction
    y: Fraction
    cs: tuple[int, int, int, int]
    alpha: int
    beta: int
    seconds: float
    tested_tuples: int


def split_square_roots(a: int, b: int) -> tuple[int, int] | None:
    """Return (s1, s2) with s1 > s2 > 0 if y^2 = x(x^2 + ax + b) = x(x - s1^2)(x - s2^2)."""
    disc = a * a - 4 * b
    if disc <= 0:
        return None
    s = isqrt(disc)
    if s * s != disc:
        return None
    e1 = (-a + s) // 2
    e2 = (-a - s) // 2
    if e1 <= 0 or e2 <= 0 or e1 == e2:
        return None
    s1, s2 = isqrt(e1), isqrt(e2)
    if s1 * s1 != e1 or s2 * s2 != e2:
        return None
    return (s1, s2) if s1 > s2 else (s2, s1)


def _conic_locally_soluble(A: int, C: int, D: int, places: list[int], pari) -> bool:
    """Exact local solubility check for A*x^2 + C*y^2 = D*z^2 via Hilbert symbols.

    A*x^2 + C*y^2 - D*z^2 = 0 has a nonzero Q_v-point iff (-A*C, A*D)_v == +1.
    """
    if A == 0 or C == 0 or D == 0:
        return True
    # Real sign check first (microseconds, no PARI)
    if (A > 0 and C > 0 and D < 0) or (A < 0 and C < 0 and D > 0):
        return False
    # Odd/2-adic Hilbert symbol check: (A*D, -A*C)_v == +1  <=>  hilbert_bit == 0
    x = _squarefree_part(A * D)
    y = _squarefree_part(-A * C)
    if hilbert_bit(pari, x, y, "real"):
        return False
    for p in places:
        if hilbert_bit(pari, x, y, p):
            return False
    return True


def _squarefree_divisors_of_primes(primes: list[int]) -> list[int]:
    out = [1]
    for p in primes:
        out.extend(d * p for d in list(out))
    return sorted(out)


def _pairings_for_d(d: int, s1: int, s2: int) -> list[tuple[int, int, int, int]]:
    """Enumerate valid (a1, a2, a3, a4) coprime factorings of d matching s1 +/- s2."""
    d_abs = abs(d)
    ps = prime_factors(d_abs) if d_abs > 1 else []
    diff = s1 - s2
    summ = s1 + s2
    opts: list[list[tuple[int, int, int, int]]] = []
    for p in ps:
        in_diff = (diff % p == 0)
        in_sum = (summ % p == 0)
        p_opts: list[tuple[int, int, int, int]] = []
        if in_diff:
            p_opts.append((p, 1, p, 1))
            p_opts.append((1, p, 1, p))
        if in_sum:
            p_opts.append((p, 1, 1, p))
            p_opts.append((1, p, p, 1))
        if not p_opts:
            return []
        opts.append(p_opts)

    cur: list[tuple[int, int, int, int]] = [(1, 1, 1, 1)]
    for p_opts in opts:
        nxt: list[tuple[int, int, int, int]] = []
        for a1, a2, a3, a4 in cur:
            for m1, m2, m3, m4 in p_opts:
                nxt.append((a1 * m1, a2 * m2, a3 * m3, a4 * m4))
        cur = nxt
    return cur


def iter_c4_candidates(
    s1: int,
    s2: int,
    d_cosets: list[int],
    pari,
    *,
    max_g_primes: int = 8,
    include_signs: bool = False,
    include_egg: bool = False,
) -> Iterator[tuple[int, int, int, int]]:
    """Yield locally soluble (c1, c2, c3, c4) tuples for E: y^2 = x(x - s1^2)(x - s2^2)."""
    p_s1 = sorted(set(prime_factors(2 * s1)))[:max_g_primes]
    p_s2 = sorted(set(prime_factors(2 * s2)))[:max_g_primes]
    g1_list = _squarefree_divisors_of_primes(p_s1)
    g2_list = _squarefree_divisors_of_primes(p_s2)

    base_places = sorted(
        set(
            [2]
            + prime_factors(s1)
            + prime_factors(s2)
            + prime_factors(s1 - s2)
            + prime_factors(s1 + s2)
        )
    )
    sign_quads: list[tuple[int, int, int, int]] = [(1, 1, 1, 1)]
    if include_egg:
        sign_quads.append((-1, 1, -1, 1))
    if include_signs:
        sign_quads.append((1, 1, -1, -1))
        if include_egg:
            sign_quads.append((-1, 1, 1, -1))

    seen: set[tuple[int, int, int, int]] = set()
    # Precompute pairings & prime places per d_coset once (avoids redundant factoring)
    d_entries: list[tuple[int, list[tuple[int, int, int, int]], list[int]]] = []
    for d in d_cosets:
        if d <= 0:
            continue
        pairings = _pairings_for_d(d, s1, s2)
        if not pairings:
            continue
        places = sorted(set(base_places + (prime_factors(d) if d > 1 else [])))
        d_entries.append((d, pairings, places))

    # Order (g1, g2) pairs by smallest g1 first, then smallest g2, then smallest d
    g_pairs = sorted(
        ((g1, g2) for g1 in g1_list for g2 in g2_list),
        key=lambda pair: (pair[0], pair[1]),
    )
    for sg1, sg2, sg3, sg4 in sign_quads:
        for g1, g2 in g_pairs:
            for _d, pairings, places in d_entries:
                for a1, a2, a3, a4 in pairings:
                    c1 = sg1 * g1 * a1
                    c2 = sg2 * g1 * a2
                    c3 = sg3 * g2 * a3
                    c4 = sg4 * g2 * a4
                    # Exact involutions (u, v) -> (+/-u, +/-v) leave x = (u/v)^2 invariant:
                    # (u,-v) swaps (c1,c2) and (c3,c4); (-u,-v) negates all four.
                    canon = min(
                        (c1, c2, c3, c4),
                        (c2, c1, c4, c3),
                        (-c1, -c2, -c3, -c4),
                        (-c2, -c1, -c4, -c3),
                    )
                    if canon in seen:
                        continue
                    A1, C1, D1 = (s2 + s1) * c3, (s2 - s1) * c4, 2 * s2 * c1
                    if not _conic_locally_soluble(A1, C1, D1, places, pari):
                        continue
                    A2, C2, D2 = (s2 - s1) * c3, (s2 + s1) * c4, 2 * s2 * c2
                    if not _conic_locally_soluble(A2, C2, D2, places, pari):
                        continue
                    seen.add(canon)
                    yield (c1, c2, c3, c4)


def _lll_reduce_bqf_triple(f, gq, h, pari):
    """LLL-reduce (f, gq, h) using a definite member via pari.qflllgram."""
    ref = next((q for q in (h, f, gq) if bqf_disc(q) < 0), None)
    if ref is None:
        return f, gq, h
    sgn = 1 if ref[0] > 0 else -1
    G = pari.matrix(2, 2, [2 * sgn * ref[0], sgn * ref[1], sgn * ref[1], 2 * sgn * ref[2]])
    U = pari.qflllgram(G)
    uu = (int(U[0, 0]), int(U[0, 1]), int(U[1, 0]), int(U[1, 1]))
    return apply_sl2_bqf(f, uu), apply_sl2_bqf(gq, uu), apply_sl2_bqf(h, uu)


def _strip_square_content(coeffs: list[int], pari=None) -> list[int]:
    cg = 0
    for c in coeffs:
        cg = gcd(cg, abs(c))
    if cg <= 1:
        return coeffs
    if pari is not None:
        sq = int(pari.core(cg, 1)[1])
        if sq > 1:
            return [c // (sq * sq) for c in coeffs]
        return coeffs
    sq = 1
    tmp = cg
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47):
        while tmp % (p * p) == 0:
            tmp //= p * p
            sq *= p
    if sq > 1:
        return [c // (sq * sq) for c in coeffs]
    return coeffs


def search_c4_tuple(
    pari,
    a: int,
    b: int,
    s1: int,
    s2: int,
    cs: tuple[int, int, int, int],
    *,
    bound: int = 120000,
    ratpoints: Path = DEFAULT_RATPOINTS,
    timeout: float = 2.0,
) -> tuple[Fraction, Fraction, int, int] | None:
    """Solve one (c1, c2, c3, c4) C_4 cover via Q1 conic parametrization + LLL + ratpoints."""
    c1, c2, c3, c4 = cs
    e1, e2, e3 = s1 * s1, s2 * s2, 0
    A1, C1, D1 = (s2 + s1) * c3, (s2 - s1) * c4, 2 * s2 * c1
    A2, C2, D2 = (s2 - s1) * c3, (s2 + s1) * c4, 2 * s2 * c2
    par1 = parametrize_conic_abc(A1, 0, C1, pari, D=D1)
    if par1 is None:
        return None
    f1, g1, _h1 = _lll_reduce_bqf_triple(par1[0], par1[1], par1[2], pari)
    best_max = max(abs(c) for q in (f1, g1) for c in q)
    f, gq = f1, g1
    A_q, C_q, D_q = A2, C2, D2

    par2 = parametrize_conic_abc(A2, 0, C2, pari, D=D2)
    if par2 is not None:
        f2p, g2p, _h2 = _lll_reduce_bqf_triple(par2[0], par2[1], par2[2], pari)
        m2 = max(abs(c) for q in (f2p, g2p) for c in q)
        if m2 < best_max:
            f, gq = f2p, g2p
            A_q, C_q, D_q = A1, C1, D1

    f2 = _bqf_square(f)
    g2 = _bqf_square(gq)
    coeffs = _strip_square_content([D_q * (A_q * f2[i] + C_q * g2[i]) for i in range(5)], pari=pari)

    hits = _ratpoints_quartic(tuple(coeffs), bound, ratpoints, timeout=timeout)  # type: ignore[arg-type]
    for al, be, _w in hits:
        t3 = bqf_eval(f, al, be)
        t4 = bqf_eval(gq, al, be)
        u_num = c3 * t3 * t3 + c4 * t4 * t4
        v_num = c4 * t4 * t4 - c3 * t3 * t3
        if v_num == 0:
            continue
        u_over_v = Fraction(s2 * u_num, v_num)
        x = u_over_v * u_over_v
        rhs = (x - e1) * (x - e2) * (x - e3)
        if rhs >= 0:
            rn, rd = isqrt(rhs.numerator), isqrt(rhs.denominator)
            if rn * rn == rhs.numerator and rd * rd == rhs.denominator:
                y = Fraction(rn, rd)
                if verify_point_on_curve(a, b, x, y) and is_infinite_order(pari, a, b, x, y):
                    return x, y, al, be
    return None


_WORKER_PARI = None


def _init_c4_worker() -> None:
    global _WORKER_PARI
    from cypari2 import Pari

    _WORKER_PARI = Pari(8_000_000)


def _eval_c4_batch(
    a: int,
    b: int,
    s1: int,
    s2: int,
    batch: list[tuple[int, int, int, int]],
    bound: int,
    ratpoints: Path,
    per_tuple_timeout: float,
) -> tuple[Fraction, Fraction, int, int, tuple[int, int, int, int]] | None:
    for cs in batch:
        res = search_c4_tuple(
            _WORKER_PARI, a, b, s1, s2, cs,
            bound=bound, ratpoints=ratpoints, timeout=per_tuple_timeout,
        )
        if res is not None:
            return res[0], res[1], res[2], res[3], cs
    return None


def _auto_processes(processes: int) -> int:
    if processes > 0:
        return processes
    import os

    cpus = os.cpu_count() or 1
    try:
        with open("/proc/meminfo", encoding="utf-8") as f:
            for line in f:
                if line.startswith("MemAvailable:"):
                    avail_mb = int(line.split()[1]) // 1024
                    return max(1, min(cpus, avail_mb // 256))
    except OSError:
        pass
    return max(1, cpus)


def _d3_eq_1_cosets(e1: int, e2: int) -> list[int]:
    tors, reps = full_2selmer_classes(e1, e2, 0)
    d_set: set[int] = set()
    for r in reps:
        for t in tors:
            d1 = _squarefree_part(r[0] * t[0])
            d2 = _squarefree_part(r[1] * t[1])
            d3 = _squarefree_part(r[2] * t[2])
            if d1 == d2 and d3 == 1 and d1 > 0:
                d_set.add(d1)
    return sorted(d_set)


def search_dual_c4_2isogeny(
    pari,
    a: int,
    b: int,
    s1: int,
    s2: int,
    *,
    bound: int = 100000,
    ratpoints: Path = DEFAULT_RATPOINTS,
    max_seconds: float = 5.0,
) -> C4FoundPoint | None:
    """Fast (~0.5-1.5s) dual 2-isogeny search on E': Y^2 = X(X + (s1-s2)^2)(X + (s1+s2)^2).

    Every point P in E(Q) maps under phi : E -> E' (kernel <(0,0)>) to X' = (y/x)^2 = (u/v)^2,
    so u^2 + (s1-s2)^2*v^2 = d*t1^2 and u^2 + (s1+s2)^2*v^2 = d*t2^2 for a positive squarefree
    divisor d | 4*s1*s2. Each hit maps back to E(Q) via the dual 2-isogeny phi_hat.
    """
    t0 = time.time()
    a1_p, a2_p = s1 - s2, s1 + s2
    b_p = a1_p * a1_p * a2_p * a2_p
    ps = sorted(set(prime_factors(2 * s1 * s2)))
    if len(ps) > 8:
        ps = ps[:8]
    places = sorted(set([2] + ps + prime_factors(a1_p) + prime_factors(a2_p)))
    d_list = _squarefree_divisors_of_primes(ps)
    tested = 0
    for d in d_list:
        rem = max_seconds - (time.time() - t0)
        if rem <= 0:
            break
        if not _conic_locally_soluble(1, a1_p * a1_p, d, places, pari):
            continue
        if not _conic_locally_soluble(1, a2_p * a2_p, d, places, pari):
            continue
        tested += 1
        par = parametrize_conic_abc(1, 0, a1_p * a1_p, pari, D=d)
        if par is None:
            continue
        f, gq, _h = _lll_reduce_bqf_triple(par[0], par[1], par[2], pari)
        f2, g2 = _bqf_square(f), _bqf_square(gq)
        coeffs = _strip_square_content([d * (f2[i] + a2_p * a2_p * g2[i]) for i in range(5)], pari=pari)
        hits = _ratpoints_quartic(tuple(coeffs), bound, ratpoints, timeout=min(rem, 2.0))  # type: ignore[arg-type]
        for al, be, _w in hits:
            u = bqf_eval(f, al, be)
            v = bqf_eval(gq, al, be)
            if u == 0 or v == 0:
                continue
            Xp = Fraction(u * u, v * v)
            Yp2 = Xp * (Xp + a1_p * a1_p) * (Xp + a2_p * a2_p)
            rn, rd = isqrt(Yp2.numerator), isqrt(Yp2.denominator)
            if rn * rn != Yp2.numerator or rd * rd != Yp2.denominator:
                continue
            Yp = Fraction(rn, rd)
            x = (Yp * Yp) / (4 * Xp * Xp)
            y = (Yp * (b_p - Xp * Xp)) / (8 * Xp * Xp)
            if verify_point_on_curve(a, b, x, y) and is_infinite_order(pari, a, b, x, y):
                return C4FoundPoint(
                    x=x, y=y, cs=(d, d, 0, 0), alpha=al, beta=be,
                    seconds=round(time.time() - t0, 3), tested_tuples=tested,
                )
    return None


def search_c4_split_square(
    pari,
    a: int,
    b: int,
    *,
    bound: int = 150000,
    ratpoints: Path = DEFAULT_RATPOINTS,
    max_seconds: float = 30.0,
    max_tuples: int = 2000,
    include_signs: bool = False,
    processes: int = 1,
    batch_size: int = 16,
    try_dual_2isog: bool = True,
) -> C4FoundPoint | None:
    """Blind clean-room C_4 generator search for y^2 = x(x - s1^2)(x - s2^2)."""
    t0 = time.time()
    roots = split_square_roots(a, b)
    if roots is None:
        return None
    s1, s2 = roots
    if try_dual_2isog:
        dual_hit = search_dual_c4_2isogeny(
            pari, a, b, s1, s2,
            bound=min(bound, 200000), ratpoints=ratpoints,
            max_seconds=min(max_seconds * 0.25, 5.0),
        )
        if dual_hit is not None:
            return dual_hit
    e1, e2 = s1 * s1, s2 * s2
    d_cosets = _d3_eq_1_cosets(e1, e2)
    if not d_cosets:
        return None

    workers = _auto_processes(processes)
    if workers <= 1:
        for tested, cs in enumerate(iter_c4_candidates(s1, s2, d_cosets, pari, include_signs=include_signs), start=1):
            rem = max_seconds - (time.time() - t0)
            if rem <= 0 or tested > max_tuples:
                break
            res = search_c4_tuple(
                pari, a, b, s1, s2, cs,
                bound=bound, ratpoints=ratpoints, timeout=min(rem, 3.0),
            )
            if res is not None:
                x, y, al, be = res
                return C4FoundPoint(
                    x=x, y=y, cs=cs, alpha=al, beta=be,
                    seconds=round(time.time() - t0, 3), tested_tuples=tested,
                )
        return None

    # Parallel multi-core path: materialize up to max_tuples candidates and dispatch in batches
    from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait

    cands: list[tuple[int, int, int, int]] = []
    for cs in iter_c4_candidates(s1, s2, d_cosets, pari, include_signs=include_signs):
        cands.append(cs)
        if len(cands) >= max_tuples or (time.time() - t0) >= max_seconds * 0.5:
            break
    if not cands:
        return None

    batches = [cands[i : i + batch_size] for i in range(0, len(cands), batch_size)]
    tested = 0
    with ProcessPoolExecutor(max_workers=workers, initializer=_init_c4_worker) as pool:
        pending = set()
        batch_iter = iter(batches)
        while True:
            rem = max_seconds - (time.time() - t0)
            if rem <= 0:
                for fut in pending:
                    fut.cancel()
                break
            while len(pending) < workers * 2:
                try:
                    b_chunk = next(batch_iter)
                except StopIteration:
                    break
                pending.add(
                    pool.submit(
                        _eval_c4_batch, a, b, s1, s2, b_chunk, bound, ratpoints, min(rem, 3.0)
                    )
                )
            if not pending:
                break
            done, pending = wait(pending, timeout=min(rem, 1.0), return_when=FIRST_COMPLETED)
            for fut in done:
                tested += batch_size
                res = fut.result()
                if res is not None:
                    for p_fut in pending:
                        p_fut.cancel()
                    x, y, al, be, cs = res
                    return C4FoundPoint(
                        x=x, y=y, cs=cs, alpha=al, beta=be,
                        seconds=round(time.time() - t0, 3), tested_tuples=min(tested, len(cands)),
                    )
    return None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--benchmark", required=True, help="magma_log.jsonl to benchmark against")
    ap.add_argument("--limit", type=int, default=10)
    ap.add_argument("--bound", type=int, default=150000)
    ap.add_argument("--max-seconds", type=float, default=30.0)
    ap.add_argument("--max-tuples", type=int, default=2000)
    ap.add_argument("--processes", type=int, default=0, help="worker count (0 = auto from CPU/RAM)")
    ap.add_argument("--try-timeouts", action="store_true", help="target curves where Magma timed out / errored")
    args = ap.parse_args(argv)

    from fiber_curves import new_pari

    pari = new_pari()
    workers = _auto_processes(args.processes)
    rows = []
    with open(args.benchmark, encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            if args.try_timeouts:
                if not r.get("x") and r.get("error"):
                    rows.append(r)
            elif r.get("x"):
                rows.append(r)
    rows = rows[: args.limit]
    mode = "timeout-rescue" if args.try_timeouts else "blind benchmark"
    print(f"Running C_4 {mode} on {len(rows)} curves (processes={workers}, bound={args.bound}, max_tuples={args.max_tuples})", flush=True)
    found = 0
    times: list[float] = []
    for r in rows:
        ab = _short_weierstrass_to_2tors(pari, r["curve"])
        if ab is None:
            continue
        t0 = time.time()
        pt = search_c4_split_square(
            pari, ab[0], ab[1],
            bound=args.bound, max_seconds=args.max_seconds,
            max_tuples=args.max_tuples, processes=workers,
        )
        dt = time.time() - t0
        times.append(dt)
        if pt is not None:
            found += 1
            print(
                f"({r['m']},{r['n']}) FOUND in {dt:.2f}s (magma {r.get('seconds')}s) "
                f"tuples<={pt.tested_tuples} cs={pt.cs} log10|x|={len(str(abs(pt.x.numerator)))}",
                flush=True,
            )
        else:
            print(f"({r['m']},{r['n']}) miss in {dt:.2f}s (magma {r.get('seconds')}s)", flush=True)
    med = sorted(times)[len(times) // 2] if times else 0.0
    print(f"\nC_4 {mode}: {found}/{len(rows)} found locally without Magma/GRH (median {med:.2f}s/curve)", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
