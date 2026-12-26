# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Build split 2-isogeny graph certificates using local square-class linear algebra.

Run with --help. Each ratio is saved separately, allowing interruption and
resumption. No PARI routines are used. Output uses the repository verifier's
isogeny-graph certificate format.
"""

import argparse
import json
import os
from fractions import Fraction
from math import gcd, isqrt
from pathlib import Path

from local_square_classes import dimension, kummer, square_class, support_primes

RATIOS = (
    (3, 4, 5),
    (4, 3, 5),
    (5, 12, 13),
    (12, 5, 13),
    (8, 15, 17),
    (16, 63, 65),
    (64, 1023, 1025),
    (128, 4095, 4097),
    (32, 255, 257),
    (15, 8, 17),
    (256, 16383, 16385),
)


def canonical(roots):
    """Translate and remove the common square factor of three integral roots."""
    if len(roots) != 3 or len(set(roots)) != 3:
        raise ValueError("three distinct roots required")
    r = sorted(roots)
    r = [x - r[0] for x in r]
    common = gcd(r[1], r[2])
    if not common:
        raise ValueError("distinct roots required")
    scale, p = 1, 2
    while p * p <= common:
        while common % (p * p) == 0:
            scale *= p
            common //= p * p
        p += 1
    return tuple(x // (scale * scale) for x in r)


def neighbor(roots, index):
    """Return the canonical split quotient by the indicated 2-torsion point."""
    r1, r2 = [r - roots[index] for j, r in enumerate(roots) if j != index]
    product = r1 * r2
    if product <= 0 or isqrt(product) ** 2 != product:
        return None
    s = isqrt(product)
    return canonical((0, -r1 - r2 + 2 * s, -r1 - r2 - 2 * s))


def graph(roots):
    """Enumerate split neighbors with paths in the verifier's convention."""
    start = canonical(roots)
    paths, queue = {start: []}, [start]
    while queue:
        cur = queue.pop(0)
        for index in range(3):
            nxt = neighbor(cur, index)
            if nxt is not None and nxt not in paths:
                paths[nxt] = paths[cur] + [index]
                queue.append(nxt)
    return paths


def reduce_bits(value, basis):
    """Reduce a bit vector by a binary echelon basis."""
    for pivot in sorted(basis, reverse=True):
        if value >> pivot & 1:
            value ^= basis[pivot]
    return value


def bit_basis(vectors):
    """Return an echelon basis indexed by highest set bit."""
    basis = {}
    for value in vectors:
        value = reduce_bits(value, basis)
        if value:
            basis[value.bit_length() - 1] = value
    return basis


def local_valuation(n, p):
    """Return the exponent of p in a nonzero integer."""
    n, count = abs(n), 0
    if not n:
        raise ValueError("nonzero input required")
    while n % p == 0:
        n //= p
        count += 1
    return count


def local_basis(roots, place):
    """Find independent local Kummer witnesses by a bounded exact search."""
    target, witnesses, vectors = dimension(place), [], []

    def consider(token):
        try:
            value = kummer(token, place, roots)
        except (ValueError, ZeroDivisionError):
            return False
        if len(bit_basis(vectors + [value])) > len(vectors):
            witnesses.append(token)
            vectors.append(value)
        return len(vectors) == target

    for token in ("e1", "e2", "e3"):
        if consider(token):
            return witnesses, vectors
    if place == 0:
        candidates = (Fraction(roots[-1] + 1), Fraction(roots[0] + roots[1], 2))
        for x in candidates:
            if consider(str(x)):
                return witnesses, vectors
    else:
        depth = max(
            local_valuation(roots[i] - roots[j], place)
            for i in range(3)
            for j in range(i)
        )
        for exponent in range(-2, depth + 5):
            step = Fraction(place) ** exponent
            for base in roots:
                for u in range(1, 65):
                    for sign in (1, -1):
                        if consider(str(Fraction(base) + sign * u * step)):
                            return witnesses, vectors
    raise RuntimeError(f"local witness search exhausted at {place} for {roots}")


def selmer(roots):
    """Compute the full Selmer dimension by intersecting local images."""
    primes = support_primes(roots)
    places = (0, *primes)
    witnesses, local = {}, {}
    for place in places:
        pts, vecs = local_basis(roots, place)
        witnesses[str(place)] = pts
        local[place] = bit_basis(vecs)
    generators = (-1, *primes)
    columns = []
    for coordinate in range(2):
        for generator in generators:
            column, offset = 0, 0
            for place in places:
                d = dimension(place)
                value = square_class(generator, place) << (d * coordinate)
                reduced = reduce_bits(value, local[place])
                column |= reduced << offset
                offset += 2 * d
            columns.append(column)
    dim = len(columns) - len(bit_basis(columns))
    return {
        "kind": "full_2selmer_positive_witness",
        "roots": list(roots),
        "odd_primes": [p for p in primes if p != 2],
        "witnesses": witnesses,
        "selmer_dim": dim,
        "rank_upper": dim - 2,
        "proved_rank0": dim == 2,
    }


def solve(h, k, ell, desired=0):
    """Find the smallest rank upper bound in the split isogeny graph."""
    if min(h, k, ell) <= 0 or h * h + k * k != ell * ell:
        raise ValueError("positive right triple required")
    initial = (0, -((ell - k) ** 2), -((ell + k) ** 2))
    best = None
    for roots, path in graph(initial).items():
        cert = selmer(roots)
        wrapped = {
            "kind": "isogeny_graph_full_2selmer",
            "initial_roots": list(initial),
            "isogeny_path": path,
            "certificate": cert,
            "rank_upper": cert["rank_upper"],
            "proved_rank0": cert["proved_rank0"],
        }
        if best is None or wrapped["rank_upper"] < best["rank_upper"]:
            best = wrapped
        if best["rank_upper"] <= desired:
            break
    return {"ratio": [h, k, ell], "certificate": best}


def main():
    """Write one verified-format JSON record per ratio with atomic checkpoints."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--index", type=int, action="append")
    args = parser.parse_args()
    args.directory.mkdir(parents=True, exist_ok=True)
    indices = args.index if args.index is not None else range(len(RATIOS))
    if any(index < 0 or index >= len(RATIOS) for index in indices):
        parser.error("index outside the fixed ratio list")
    for index in indices:
        ratio = RATIOS[index]
        path = args.directory / ("ratio_" + "_".join(map(str, ratio)) + ".json")
        if path.exists():
            if json.loads(path.read_text()).get("ratio") != list(ratio):
                raise ValueError("checkpoint ratio mismatch")
            print("resume", ratio, flush=True)
            continue
        result = solve(*ratio, desired=1 if index in (8, 9) else 0)
        tmp = path.with_suffix(".tmp")
        with tmp.open("w", encoding="utf-8") as handle:
            json.dump(result, handle, indent=2, sort_keys=True)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        tmp.replace(path)
        print(ratio, "rank upper", result["certificate"]["rank_upper"], flush=True)


if __name__ == "__main__":
    main()
