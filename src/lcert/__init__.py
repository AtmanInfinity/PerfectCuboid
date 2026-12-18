"""Certified non-vanishing of L(E, 1) for root number +1, by a direct sum with explicit error bounds.

The C program lcert.c does the sum; this module gets the conductor and the a_p from PARI, picks the
number of terms B so that the tail bound is at most `tail`, and parses the answer. If L(E, 1) != 0
then E has rank 0 (modularity; Gross-Zagier and Kolyvagin).
"""
import math
import os
import subprocess
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
BINARY = os.path.join(os.environ.get("TMPDIR", "/tmp"), "lcert_bin")


def build():
    """Compile lcert.c once (fails fast if the compiler fails)."""
    src = os.path.join(HERE, "lcert.c")
    if not os.path.exists(BINARY) or os.path.getmtime(BINARY) < os.path.getmtime(src):
        subprocess.run(["gcc", "-O2", "-o", BINARY, src, "-lm"], check=True)
    return BINARY


def terms_for(N, tail):
    """Smallest B with 4 q^(B+1) / (1 - q) <= tail, q = exp(-2 pi / sqrt N) (a choice; the bound is recomputed)."""
    r = 2 * math.pi / math.sqrt(N)
    return max(10, math.ceil(math.log(4 / (-math.expm1(-r)) / tail) / r))


U = Fraction(1, 2**64)          # unit roundoff of a 64-bit significand
ALLOWANCE = 32                  # rounding allowance factor; docs/math/certified-l-values.md derives 18


def bounds(pari, N, B):
    """(Qd, tail): Qd = floor(q 2^63) for q = exp(-2 pi / sqrt N), and an upper bound for the tail
    |2 sum_{n>B} a_n/n q^n| <= 4 qh^(B+1) / (1 - qh), qh = (Qd + 1) / 2^63 > q, as a Fraction."""
    old = pari.default("realprecision")
    pari.set_real_precision(80)
    try:
        Qd = int(pari(f"floor(exp(-2*Pi/sqrt({N})) * 2^63)"))
        t = int(pari(f"my(qh = ({Qd} + 1) / 2^63); ceil(4 * exp(({B} + 1) * log(qh)) / (1 - qh) * 10^40)"))
        tail = Fraction(t + 1, 10**40) * (1 + Fraction(1, 10**30))
    finally:
        pari.set_real_precision(int(old))
    return Qd, tail


def certify(pari, E, tail=1e-3, first_tail=None):
    """{'S', 'tail_bound', 'round_bound', 'certified', 'N', 'B'} for L(E,1); E must have root number +1.

    certified means |S| > tail_bound + round_bound, both rigorous bounds (docs/math/certified-l-values.md),
    so L(E,1) != 0. With first_tail (e.g. 1.0) a shorter sum is tried first; it is kept if it already
    certifies, or if |S| < 1e-4 (L(E,1) numerically near zero; this only skips work, it never certifies).
    """
    if first_tail is not None:
        r = certify(pari, E, first_tail)
        if r["certified"] or abs(r["S"]) < 1e-4:
            return r
    if int(pari.ellrootno(E)) != 1:
        raise ValueError("root number is -1: L(E,1) = 0")
    N = int(pari.ellglobalred(E)[0])
    if N >= 2**64:
        raise ValueError("conductor too large for lcert")
    B = terms_for(N, tail)
    Qd, tail_bound = bounds(pari, N, B)
    aps = pari("(E,B)->my(v=vectorsmall(primepi(B)),i=0); forprime(p=2,B,v[i++]=ellap(E,p)); v")(E, B)
    data = f"{N} {B} {len(aps)} {Qd}\n" + " ".join(str(int(x)) for x in aps) + "\n"
    out = subprocess.run([build()], input=data, capture_output=True, text=True, check=True).stdout.split("\n")
    vals = dict(line.split(" ", 1) for line in out if " " in line)
    S, absum = Fraction(vals["S"]), Fraction(vals["ABSUM"])
    # rounding (with the dyadic q) plus the last printed digit of S and ABSUM
    round_bound = ALLOWANCE * (B + 2) * U * absum * (1 + Fraction(1, 10**18)) + abs(S) / 10**20
    return {"S": float(S), "tail_bound": float(tail_bound), "round_bound": float(round_bound),
            "certified": abs(S) > tail_bound + round_bound, "N": N, "B": B}
