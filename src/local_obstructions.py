"""Exact prime-power modular enumeration and p-adic local solubility for perfect cuboids.

Mathematics (see docs/math/local-obstructions.md):
- A primitive perfect cuboid satisfies a^2 + b^2 = d^2, a^2 + c^2 = e^2, b^2 + c^2 = f^2,
  a^2 + b^2 + c^2 = g^2 with gcd(a, b, c) = 1.
- For a prime power M = p^k, `modular_counts(M)` counts locally primitive ordered triples
  (a, b, c) in (Z/MZ)^3 (gcd(a, b, c, p) = 1) satisfying the three face-diagonal square conditions
  and the space-diagonal square condition.
- For p = 7, the classical divisibility theorem 7 | abc (Roberts [roberts2010]; Lean proof
  lean/PerfectCuboid/Div7.lean) forces the exact 4/13 (30.77%) reduction at M = 7, and lifting
  to M = 49 multiplies both counts by 7^3 = 343 with no additional mod-49 obstruction.
- For every prime p, `zp_witness(p)` exhibits a nonzero primitive integer triple (a, b, c) whose
  four diagonal sums are nonzero squares in Z_p by Hensel's lemma, proving that no pure p-adic
  local obstruction rules out perfect cuboids globally.

Dependency: Python 3 standard library only.

    PYTHONPATH=src python3 src/local_obstructions.py
"""
import argparse
from math import gcd


def is_prime(n: int) -> bool:
    """Deterministic trial-division primality test for small integers."""
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True


def prime_power(modulus: int) -> tuple[int, int]:
    """Return (p, k) when modulus == p**k with p prime and k >= 1; else raise ValueError."""
    if modulus < 2:
        raise ValueError(f"modulus must be a prime power >= 2, got {modulus}")
    p = next(q for q in range(2, modulus + 1) if modulus % q == 0)
    k, rem = 0, modulus
    while rem % p == 0:
        rem //= p
        k += 1
    if rem != 1:
        raise ValueError(f"modulus {modulus} is not a prime power")
    return p, k


def modular_counts(modulus: int) -> dict:
    """Exact counts of locally primitive face- and full-compatible triples mod M = p^k."""
    p, k = prime_power(modulus)
    squares = {(x * x) % modulus for x in range(modulus)}
    face = full = face_div_p = full_not_div_p = 0
    for a in range(modulus):
        a2 = (a * a) % modulus
        a_div = a % p == 0
        for b in range(modulus):
            b2 = (b * b) % modulus
            if (a2 + b2) % modulus not in squares:
                continue
            ab_div = a_div or (b % p == 0)
            g_ab = gcd(a, b)
            for c in range(modulus):
                if gcd(g_ab, gcd(c, p)) != 1:
                    continue
                c2 = (c * c) % modulus
                if (a2 + c2) % modulus not in squares or (b2 + c2) % modulus not in squares:
                    continue
                face += 1
                any_div = ab_div or (c % p == 0)
                if any_div:
                    face_div_p += 1
                if (a2 + b2 + c2) % modulus in squares:
                    full += 1
                    if not any_div:
                        full_not_div_p += 1
    return {
        "modulus": modulus,
        "prime": p,
        "exponent": k,
        "face_compatible": face,
        "full_compatible": full,
        "face_with_edge_div_p": face_div_p,
        "full_without_edge_div_p": full_not_div_p,
    }


def zp_witness(p: int) -> tuple[int, int, int]:
    """Explicit positive primitive triple (a, b, c) giving a smooth Z_p perfect cuboid."""
    if not is_prime(p):
        raise ValueError(f"p must be prime, got {p}")
    if p == 2:
        return (16, 4, 3)
    if p == 3:
        return (9, 3, 4)
    if p == 5:
        return (25, 20, 21)
    return (p, 3, 4)


def is_zp_square(n: int, p: int) -> bool:
    """Return True iff the positive integer n is a nonzero square in Z_p (by Hensel's lemma)."""
    if n <= 0 or not is_prime(p):
        raise ValueError(f"expected positive integer n and prime p, got n={n}, p={p}")
    v = 0
    u = n
    while u % p == 0:
        u //= p
        v += 1
    if v % 2 != 0:
        return False
    if p == 2:
        return u % 8 == 1
    return pow(u, (p - 1) // 2, p) == 1


def verify_zp_witness(p: int, triple: tuple[int, int, int]) -> bool:
    """Check that (a, b, c) is locally primitive at p and all four diagonal sums are Z_p-squares."""
    a, b, c = triple
    if a <= 0 or b <= 0 or c <= 0 or gcd(gcd(a, b), gcd(c, p)) != 1:
        return False
    sums = (a * a + b * b, a * a + c * c, b * b + c * c, a * a + b * b + c * c)
    return all(is_zp_square(s, p) for s in sums)


def main() -> None:
    parser = argparse.ArgumentParser(description="Prime-power modular counts and Z_p solubility.")
    parser.add_argument(
        "--moduli",
        type=int,
        nargs="*",
        default=[4, 8, 16, 32, 3, 9, 27, 5, 25, 7, 49, 11, 13, 19],
        help="Prime-power moduli to enumerate.",
    )
    args = parser.parse_args()
    for m in args.moduli:
        r = modular_counts(m)
        red = 100.0 * (r["face_compatible"] - r["full_compatible"]) / r["face_compatible"]
        print(
            f"M={m:3d} (p={r['prime']:2d}^{r['exponent']}): "
            f"face={r['face_compatible']:6d} full={r['full_compatible']:6d} "
            f"reduction={red:5.2f}% face_div_p={r['face_with_edge_div_p']:6d} "
            f"full_not_div_p={r['full_without_edge_div_p']}"
        )


if __name__ == "__main__":
    main()
