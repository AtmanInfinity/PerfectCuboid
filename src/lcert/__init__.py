"""Certified non-vanishing of L(E, 1) for root number +1, by a direct sum with explicit error bounds.

The C program lcert.c does the sum; this module gets the conductor and the a_p from PARI, picks the
number of terms B so that the tail bound is at most `tail`, and parses the answer. If L(E, 1) != 0
then E has rank 0 (modularity; Gross-Zagier and Kolyvagin).
"""
import itertools
import math
import os
import subprocess
import tempfile
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
_SOURCES = {}                   # C source bytes, read once per process


def _compile(name, flags):
    """Path of a binary compiled from the C source as it was when this process first asked for it.

    The binary's name carries a hash of the source, so a long run never picks up a later edit
    (mistake-proofing: an untested change cannot enter a running census), and two versions never
    overwrite each other. The path is also put in LCERT_BINARY_<NAME>, so child processes use the same
    build however they are started. The compiler is fail-fast; the binary appears only when complete."""
    import hashlib
    pinned = os.environ.get(f"LCERT_BINARY_{name.upper()}")   # set by the parent of a census run
    if pinned and os.path.exists(pinned):
        return pinned
    if name not in _SOURCES:
        with open(os.path.join(HERE, name + ".c"), "rb") as f:
            _SOURCES[name] = f.read()
    code = _SOURCES[name]
    tag = hashlib.sha256(code + " ".join(flags).encode()).hexdigest()[:12]
    out_dir = os.environ.get("TMPDIR", "/tmp")
    binary = os.path.join(out_dir, f"{name}-{tag}")
    if not os.path.exists(binary):
        os.makedirs(out_dir, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=out_dir) as tmp:
            src, part = os.path.join(tmp, name + ".c"), os.path.join(tmp, name)
            with open(src, "wb") as f:
                f.write(code)
            subprocess.run(["gcc", *flags, "-o", part, src, "-lm"], check=True)
            os.replace(part, binary)
    os.environ[f"LCERT_BINARY_{name.upper()}"] = binary        # child processes reuse this build
    return binary


def build():
    """Compile lcert.c once (fails fast if the compiler fails)."""
    return _compile("lcert", ["-O2"])


def terms_for(N, tail):
    """Smallest B with 4 q^(B+1) / (1 - q) <= tail, q = exp(-2 pi / sqrt N) (a choice; the bound is recomputed)."""
    r = 2 * math.pi / math.sqrt(N)
    return max(10, math.ceil(math.log(4 / (-math.expm1(-r)) / tail) / r))


U = Fraction(1, 2**64)          # unit roundoff of a 64-bit significand
MAX_TERMS = 4 * 10**9           # largest B that lcert.c and docs/math/certified-l-values.md cover
ALLOWANCE = 32                  # rounding allowance factor; docs/math/certified-l-values.md derives 18


P_BITS = 256                    # fixed-point precision of the directed tail power


def _arctan_inv(k, terms):
    """Exact enclosure (lo, hi) of arctan(1/k) for integer k > 1: alternating series, error below the next term."""
    s, x2 = Fraction(0), Fraction(1, k * k)
    t = Fraction(1, k)
    for j in range(terms):
        s += t / (2 * j + 1) if j % 2 == 0 else -t / (2 * j + 1)
        t *= x2
    err = t / (2 * terms + 1)
    return s - err, s + err


def pi_bounds():
    """Exact rational lo < pi < hi from Machin's formula pi = 16 arctan(1/5) - 4 arctan(1/239), width < 10^-80."""
    a_lo, a_hi = _arctan_inv(5, 60)
    b_lo, b_hi = _arctan_inv(239, 20)
    return 16 * a_lo - 4 * b_hi, 16 * a_hi - 4 * b_lo


def _round(x, bits, up):
    """x rounded to a multiple of 2^-bits, down or up (directed)."""
    num = x.numerator << bits
    v = -((-num) // x.denominator) if up else num // x.denominator
    return Fraction(v, 1 << bits)


def _exp_neg(x, terms=60):
    """Exact enclosure of exp(-x) for 0 < x < 2: Taylor sum, Lagrange remainder at most x^(K+1)/(K+1)!."""
    s, t = Fraction(0), Fraction(1)
    for k in range(terms + 1):
        s += t
        t *= -x / (k + 1)
    return s - abs(t), s + abs(t)


def q_bounds(N):
    """Exact rational lo <= exp(-2 pi / sqrt N) <= hi, width far below 2^-63 (no floating point)."""
    pi_lo, pi_hi = pi_bounds()
    r = math.isqrt(N * 10**160)
    s_lo, s_hi = Fraction(r, 10**80), Fraction(r + 1, 10**80)            # s_lo <= sqrt(N) < s_hi
    x_lo = _round(2 * pi_lo / s_hi, 320, up=False)
    x_hi = _round(2 * pi_hi / s_lo, 320, up=True)
    if not 0 < x_lo <= x_hi < 2:
        raise ValueError("conductor too small for lcert")
    return _exp_neg(x_hi)[0], _exp_neg(x_lo)[1]


def pow_up(Xnum, k, bits=P_BITS):
    """Upper bound, as a Fraction, for (Xnum / 2^bits)^k with 0 < Xnum < 2^bits: square-and-multiply in
    fixed point with every product rounded up, so each step can only overestimate."""
    one = 1 << bits
    r, b = one, Xnum
    while k:
        if k & 1:
            r = -((-r * b) >> bits)
        b = -((-b * b) >> bits)
        k >>= 1
    return Fraction(r, one)


def bounds(pari, N, B):
    """(Qd, tail): Qd = floor(q 2^63) for q = exp(-2 pi / sqrt N), and an upper bound for the tail
    |2 sum_{n>B} a_n/n q^n| <= 4 qh^(B+1) / (1 - qh), qh = (Qd + 1) / 2^63 > q, as a Fraction.

    Both are proved with exact rational arithmetic (q_bounds, pow_up); no floating-point or library
    transcendental function is used. Fails fast if the enclosure of q cannot decide the floor.
    The pari argument is kept for compatibility and not used."""
    q_lo, q_hi = q_bounds(N)
    Qd = (q_lo.numerator << 63) // q_lo.denominator
    if Fraction(Qd + 1, 2**63) <= q_hi:
        raise ValueError("enclosure of q does not decide floor(q 2^63)")
    qh = Fraction(Qd + 1, 2**63)
    tail = 4 * pow_up((Qd + 1) << (P_BITS - 63), B + 1) / (1 - qh)
    return Qd, tail


def float_up(x):
    """The least binary64 number >= x (x a non-negative Fraction): a stored upper bound never rounds down."""
    f = float(x)
    return math.nextafter(f, math.inf) if Fraction(f) < x else f


CHUNK = 2_000_000                # primes are sent to lcert.c in ranges of this many integers


def build_apcert():
    """Compile apcert.c (certificates for a_p, docs/math/ap-certificates.md)."""
    return _compile("apcert", ["-O2"])


def build_apgen():
    """Compile apgen.c once (fails fast if the compiler fails); integer arithmetic only, so -O3 is safe."""
    return _compile("apgen", ["-O3", "-march=native"])


SPLIT_TERMS = int(float(os.environ.get("LCERT_SPLIT_TERMS", "2.6e9")))   # two counting processes from here:
# with --memory-gb 6.5 such sums run one at a time, so the second core would otherwise be idle
# apgen's time per prime (microseconds) measured at these p on this project's 2-core machine; only the
# balance of a split depends on it, never a result.
COST_POINTS = ((1e6, 3.2), (1e8, 7.5), (1e9, 13.5), (3e9, 26.0))


def _cost(p):
    if p <= COST_POINTS[0][0]:
        return COST_POINTS[0][1]
    for (x0, c0), (x1, c1) in itertools.pairwise(COST_POINTS):
        if p <= x1 or (x1, c1) == COST_POINTS[-1]:   # log-log interpolation, extrapolated past the end
            f = math.log(p / x0) / math.log(x1 / x0)
            return c0 * (c1 / c0) ** f


def _work(x, steps=400):
    """Approximate counting time for the primes up to x: the integral of cost(p) / log(p)."""
    if x <= 3:
        return 0.0
    total, a = 0.0, 3.0
    r = (x / a) ** (1 / steps)
    for _ in range(steps):
        b = a * r
        m = (a * b) ** 0.5
        total += _cost(m) / math.log(m) * (b - a)
        a = b
    return total


def balanced_split(B):
    """M with about equal counting work on the primes in [2, M] and in (M, B] (only speed depends on it)."""
    half = _work(B) / 2
    lo, hi = 3, B
    while hi - lo > max(1, B // 10**6):
        mid = (lo + hi) // 2
        lo, hi = (mid, hi) if _work(mid) < half else (lo, mid)
    return lo


def run_sum(pari, E, N, B, Qd):
    """S and ABSUM from lcert.c: a_p from apgen.c (fast; docs/math/certified-l-values.md, 'Computing
    a_p') piped straight into lcert.c, or from PARI if apgen cannot settle some a_p. From SPLIT_TERMS
    terms on, two apgen processes count the lower and the upper primes at the same time; lcert.c
    reads the same a_p in the same order either way, so the output is the same.
    Returns (stdout, stderr, returncode)."""
    out = run_sum_apgen(pari, E, N, B, Qd, workers=2 if B >= SPLIT_TERMS else 1)
    return out if out is not None else run_sum_pari(pari, E, N, B, Qd)


def short_model_roots(pari, Em):
    """['-r', e1, e2, e3] if x^3 - 27 c4 x - 54 c6 has three rational (hence integer) roots, else [].

    With them apgen also knows #E(F_p) and #E~(F_p) modulo 8 (docs/math/certified-l-values.md)."""
    roots = pari(f"nfroots(,x^3-27*({Em[9]})*x-54*({Em[10]}))")
    if len(roots) != 3 or any(int(pari.denominator(r)) != 1 for r in roots):
        return []
    return ["-r", *(str(int(r)) for r in roots)]


def run_sum_apgen(pari, E, N, B, Qd, workers=1):
    """None if apgen fails (then nothing from this attempt is used). With workers=2 the primes above
    balanced_split(B) are counted at the same time into a temporary file, appended after the rest."""
    Em = pari.ellminimalmodel(E)
    t = int(pari.elltors(Em)[0])
    special = sorted({2, 3} | {int(p) for p in pari.factor(abs(int(Em[11])))[0]})
    head = [build_apgen(), *short_model_roots(pari, Em), str(Em[9]), str(Em[10]), str(t)]
    tail = []
    for p in special:
        if p <= B:
            tail += [str(p), str(int(pari.ellap(Em, p)))]
    M = balanced_split(B) if workers == 2 else B
    k = int(pari.primepi(B))
    with tempfile.TemporaryFile("w+") as err, tempfile.TemporaryFile("w+") as aerr, \
            tempfile.TemporaryFile("w+b", dir=os.environ.get("TMPDIR")) as upper:
        lc = subprocess.Popen([build()], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=err, text=True)
        lc.stdin.write(f"{N} {B} {k} {Qd}\n")
        lc.stdin.flush()
        ap = subprocess.Popen(head + ["2", str(M)] + tail, stdout=lc.stdin, stderr=aerr)
        ap2 = subprocess.Popen(head + [str(M + 1), str(B)] + tail, stdout=upper, stderr=aerr) if M < B else None
        acode = ap.wait()
        acode2 = ap2.wait() if ap2 else 0
        if acode == 0 and acode2 == 0 and ap2:        # the upper primes follow the lower ones
            lc.stdin.flush()
            upper.seek(0)
            try:
                while chunk := upper.read(1 << 20):
                    lc.stdin.buffer.write(chunk)
            except BrokenPipeError:                   # lcert.c stopped early: its exit code says why
                pass
        try:
            lc.stdin.close()
        except BrokenPipeError:
            pass
        if acode != 0 or acode2 != 0:                 # apgen could not settle some a_p: discard
            lc.kill()
            lc.wait()
            return None
        stdout = lc.stdout.read()
        code = lc.wait()
        err.seek(0)
        return stdout, err.read(), code


def run_sum_pari(pari, E, N, B, Qd):
    """Run lcert.c, streaming a_p from PARI's ellap range by range. Returns (stdout, stderr, returncode)."""
    k = int(pari.primepi(B))
    chunk = pari("(E,a,b)->my(v=vectorsmall(primepi(b)-primepi(a-1)),i=0); forprime(p=a,b,v[i++]=ellap(E,p)); v")
    with tempfile.TemporaryFile("w+") as err:
        proc = subprocess.Popen([build()], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=err, text=True)
        try:
            proc.stdin.write(f"{N} {B} {k} {Qd}\n")
            for a in range(2, B + 1, CHUNK):
                v = chunk(E, a, min(a + CHUNK - 1, B))
                proc.stdin.write(" ".join(str(int(x)) for x in v) + "\n")
            proc.stdin.close()
        except BrokenPipeError:                       # lcert.c refused early; its reason is in stderr
            pass
        stdout = proc.stdout.read()
        code = proc.wait()
        err.seek(0)
        return stdout, err.read(), code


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
    if B > MAX_TERMS:                                 # fail fast: lcert.c's rounding proof covers B <= 4 * 10^9
        raise ValueError(f"needs {B} terms, more than the {MAX_TERMS} that lcert covers")
    Qd, tail_bound = bounds(pari, N, B)
    stdout, stderr, code = run_sum(pari, E, N, B, Qd)
    if code != 0:                                     # fail fast, with the program's own reason in the log
        raise RuntimeError(f"lcert exit {code}: {stderr.strip()}")
    out = stdout.split("\n")
    vals = dict(line.split(" ", 1) for line in out if " " in line)
    S, absum = Fraction(vals["S"]), Fraction(vals["ABSUM"])
    # rounding (with the dyadic q) plus the last printed digit of S and ABSUM
    round_bound = ALLOWANCE * (B + 2) * U * absum * (1 + Fraction(1, 10**18)) + abs(S) / 10**20
    # stored bounds are rounded outward (review of 2026-12-22, 14:01); the decision uses the exact values
    return {"S": float(S), "tail_bound": float_up(tail_bound), "round_bound": float_up(round_bound),
            "certified": abs(S) > tail_bound + round_bound, "N": N, "B": B}
