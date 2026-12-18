"""Certified non-vanishing of L(E, 1) for root number +1, by a direct sum with explicit error bounds.

The C program lcert.c does the sum; this module gets the conductor and the a_p from PARI, picks the
number of terms B so that the tail bound is at most `tail`, and parses the answer. If L(E, 1) != 0
then E has rank 0 (modularity; Gross-Zagier and Kolyvagin).
"""
import math
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
BINARY = os.path.join(os.environ.get("TMPDIR", "/tmp"), "lcert_bin")


def build():
    """Compile lcert.c once (fails fast if the compiler fails)."""
    src = os.path.join(HERE, "lcert.c")
    if not os.path.exists(BINARY) or os.path.getmtime(BINARY) < os.path.getmtime(src):
        subprocess.run(["gcc", "-O2", "-o", BINARY, src, "-lm"], check=True)
    return BINARY


def terms_for(N, tail):
    """Smallest B with 4 q^(B+1) / (1 - q) <= tail, q = exp(-2 pi / sqrt N)."""
    r = 2 * math.pi / math.sqrt(N)
    return max(10, math.ceil(math.log(4 / (-math.expm1(-r)) / tail) / r))


def certify(pari, E, tail=1e-3, first_tail=None):
    """{'S', 'tail_bound', 'round_bound', 'certified', 'N', 'B'} for L(E,1); E must have root number +1.

    With first_tail (e.g. 1.0) a shorter sum is tried first; it is kept if it already certifies, or if |S| < 1e-4
    (L(E,1) numerically near zero: the 1e-3 sum could not certify it either; this only skips work, it never certifies). Otherwise the full sum is run."""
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
    aps = pari("(E,B)->my(v=vectorsmall(primepi(B)),i=0); forprime(p=2,B,v[i++]=ellap(E,p)); v")(E, B)
    data = f"{N} {B} {len(aps)}\n" + " ".join(str(int(x)) for x in aps) + "\n"
    out = subprocess.run([build()], input=data, capture_output=True, text=True, check=True).stdout.split("\n")
    vals = dict(line.split(" ", 1) for line in out if " " in line)
    return {"S": float(vals["S"]), "tail_bound": float(vals["tail_bound"]), "round_bound": float(vals["round_bound"]),
            "certified": "CERTIFIED_NONZERO" in out, "N": N, "B": B}
