"""Necessary conditions modulo q for a perfect cuboid, found by exhaustive search over residues.

For each modulus q this lists every residue triple (a, b, c) mod q for which a^2+b^2, a^2+c^2,
b^2+c^2 and a^2+b^2+c^2 are all squares mod q (some d, e, f, g mod q), and tests which of these
statements hold on every such triple:

  edge      q divides a, b or c
  edge_g    q divides a, b, c or g
  any       q divides one of a, b, c, d, e, f, g

with d, e, f, g ranging over all square roots mod q (a statement must hold for every choice).
A statement that holds mod q holds for every perfect cuboid; one that fails mod q may still be
true, but it does not follow from residues mod q alone. Exact integer arithmetic; output is one
JSON line per modulus, appended as each finishes, so a run resumes where it stopped.

    python3 src/modular_scan.py OUT.jsonl --max 200 [--prime-powers]

The statements found are candidates for Lean lemmas in the style of lean/PerfectCuboid/Div13.lean
(proved there by `decide +kernel` on the residues); a statement is a result only once its Lean
proof checks.
"""
import argparse
import json
import os

import numpy as np


def _moduli(qmax, prime_powers):
    out = []
    for q in range(2, qmax + 1):
        p = next(d for d in range(2, q + 1) if q % d == 0)
        k, r = 0, q
        while r % p == 0:
            r //= p
            k += 1
        if r == 1 and (k == 1 or prime_powers):
            out.append(q)
    return out


def scan(q):
    """Which statements hold for every residue solution mod q (see the module docstring)."""
    sq = (np.arange(q, dtype=np.int64) ** 2) % q
    is_sq = np.zeros(q, dtype=bool)
    is_sq[sq] = True
    # allroot0[s]: every r with r^2 = s mod q has r = 0 mod q
    allroot0 = np.zeros(q, dtype=bool)  # every root of s is 0 mod q
    for s in range(q):
        roots = np.nonzero(sq == s)[0]
        if len(roots):
            allroot0[s] = (roots == 0).all()
    b = np.arange(q, dtype=np.int64)
    B, C = np.meshgrid(b, b, indexing="ij")
    B2, C2 = sq[B], sq[C]
    F2 = (B2 + C2) % q
    n, edge_all, edge_g_all, any_all = 0, True, True, True
    for a in range(q):                  # one slice per residue of a keeps memory at q^2
        a2 = int(sq[a])
        D2, E2, G2 = (a2 + B2) % q, (a2 + C2) % q, (a2 + B2 + C2) % q
        ok = is_sq[D2] & is_sq[E2] & is_sq[F2] & is_sq[G2]
        n += int(ok.sum())
        edge = (B == 0) | (C == 0) | (a == 0)
        edge_g = edge | allroot0[G2]            # q | g for every root g of G2
        anyd = edge_g | allroot0[D2] | allroot0[E2] | allroot0[F2]
        edge_all &= bool(edge[ok].all())
        edge_g_all &= bool(edge_g[ok].all())
        any_all &= bool(anyd[ok].all())
    return {"q": q, "solutions": n, "edge": edge_all, "edge_g": edge_g_all, "any": any_all}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("out")
    ap.add_argument("--max", type=int, default=200)
    ap.add_argument("--prime-powers", action="store_true")
    x = ap.parse_args(argv)
    done = set()
    if os.path.exists(x.out):
        with open(x.out) as f:
            done = {json.loads(line)["q"] for line in f if line.strip()}
    with open(x.out, "a") as f:
        for q in _moduli(x.max, x.prime_powers):
            if q in done:
                continue
            row = scan(q)
            f.write(json.dumps(row) + "\n")
            f.flush()
            if row["edge"] or row["edge_g"] or row["any"]:
                print(row, flush=True)


if __name__ == "__main__":
    main()
