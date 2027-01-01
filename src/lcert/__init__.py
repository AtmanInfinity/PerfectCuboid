"""Certified non-vanishing of L(E, 1) for root number +1, by a direct sum with explicit error bounds.

The C program lcert.c does the sum; this module gets the conductor and the a_p from PARI, picks the
number of terms B so that the tail bound is at most `tail`, and parses the answer. If L(E, 1) != 0
then E has rank 0 (modularity; Gross-Zagier and Kolyvagin).
"""
import functools
import math
import os
import subprocess
import sys
import tempfile
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
_SOURCES = {}                   # C source bytes, read once per process


def _compile(name, flags):
    """Path of a binary compiled from the C source as it was when this process first asked for it.

    The binary's name carries a hash of the source, so a long run never picks up a later edit
    (mistake-proofing: an untested change cannot enter a running census), and two versions never
    overwrite each other. The path is also put in LCERT_BINARY_<NAME>, so child processes use the same
    build however they are started. The compiler is fail-fast; the binary appears only when complete.
    This guards against later edits of the sources, not against deliberate tampering (setting the
    variables, or rewriting the binaries in TMPDIR)."""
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
MAX_TERMS = 8 * 10**9           # largest B that lcert.c and docs/math/certified-l-values.md cover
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


@functools.cache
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


def _exp_neg_termwise(x, terms=60):
    """Reference for _exp_neg (the original term-by-term Fraction sum; kept for the tests)."""
    s, t = Fraction(0), Fraction(1)
    for k in range(terms + 1):
        s += t
        t *= -x / (k + 1)
    return s - abs(t), s + abs(t)


def _exp_neg(x, terms=60):
    """Exact enclosure of exp(-x) for 0 < x < 2: Taylor sum, Lagrange remainder at most x^(K+1)/(K+1)!.

    The sum s = sum_{k<=K} (-x)^k / k! is formed over its common denominator d^K K! (x = a/d) as one
    integer, instead of K + 1 Fraction additions with a gcd each: the same rationals, about 3 times
    faster (52 ms -> 16 ms per call on 2026-12-23; tests/test_lcert_exact_bounds.py checks equality
    with _exp_neg_termwise)."""
    x = Fraction(x)
    if x <= 0:
        raise ValueError("_exp_neg needs x > 0")
    a, d, K = x.numerator, x.denominator, terms
    fK = math.factorial(K)
    num, ak, dpow, w = 0, 1, d**K, fK          # term k: (-a)^k d^(K-k) K!/k!
    for k in range(K + 1):
        num += ak * dpow * w
        ak *= -a
        if k < K:
            dpow //= d
            w //= k + 1
    s = Fraction(num, d**K * fK)
    t = Fraction(a ** (K + 1), d ** (K + 1) * math.factorial(K + 1))
    return s - t, s + t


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


def run_sum(pari, E, N, B, Qd, workers=None):
    """S and ABSUM from lcert.c: a_p from apgen.c (fast; docs/math/certified-l-values.md, 'Computing
    a_p') fed into lcert.c, or from PARI if apgen cannot settle some a_p. From SPLIT_TERMS terms on,
    two apgen processes count chunks of primes at the same time (or LCERT_WORKERS when set and > 0);
    lcert.c reads the same a_p in the same order either way, so the output is the same.
    Returns (stdout, stderr, returncode)."""
    if workers is None:
        env_w = os.environ.get("LCERT_WORKERS")
        if env_w and int(env_w) > 0:
            workers = int(env_w) if B >= CHUNK else 1
        else:
            workers = 2 if B >= SPLIT_TERMS else 1
    out = run_sum_apgen(pari, E, N, B, Qd, workers=workers)
    return out if out is not None else run_sum_pari(pari, E, N, B, Qd)


def short_model_roots(pari, Em):
    """['-r', e1, e2, e3] if x^3 - 27 c4 x - 54 c6 has three rational (hence integer) roots, else [].

    With them apgen also knows #E(F_p) and #E~(F_p) modulo 8 (docs/math/certified-l-values.md)."""
    roots = pari(f"nfroots(,x^3-27*({Em[9]})*x-54*({Em[10]}))")
    if len(roots) != 3 or any(int(pari.denominator(r)) != 1 for r in roots):
        return []
    return ["-r", *(str(int(r)) for r in roots)]


CHUNK_PRIMES_SPAN = 100_000_000     # integers per apgen chunk: aligned with SMALLJAC_FROM so [100M,200M) uses sjgen
APGEN_MAX_P = 2**32 - 1             # apgen uses 32-bit prime arithmetic
SMALLJAC_FROM = 100_000_000         # chunks from here on are counted by sjgen.c (smalljac), when it builds
VENDOR = os.path.join(os.path.dirname(HERE), "vendor", "smalljac")
SMALLJAC_SOURCES = ("smalljac.c", "smalljactab.c", "jacorder.c", "jacstructure.c", "jac.c", "hecurve.c",
                    "hecurve1.c", "hecurve1x.c", "pointcount.c", "ffpoly.c", "ffpolyext.c", "ff.c", "ffext.c",
                    "mpzutil.c", "cstd.c")


def build_sjgen():
    """Compile sjgen.c with the vendored smalljac sources (src/vendor/smalljac), or None if that fails
    (no compiler, no GMP, or LCERT_SMALLJAC=0): the sums then use apgen alone.

    sjgen takes apgen's arguments and prints the same bytes (tests/test_lcert_sjgen.py); smalljac is
    faster for large primes: 2 * 10^6 integers at 2 * 10^8 in 1.2 s against apgen's 1.6 s, at 10^9 in
    1.1 s against 2.2 s, near 4 * 10^9 in 1.5 s against 4.3 s (2026-12-24, docs/performance.md); below
    about 10^8 apgen is as fast or faster, hence SMALLJAC_FROM."""
    import hashlib
    if os.environ.get("LCERT_SMALLJAC", "1") == "0":
        return None
    pinned = os.environ.get("LCERT_BINARY_SJGEN")
    if pinned and os.path.exists(pinned):
        return pinned
    flags = ["-O3", "-march=native", "-fcommon", "-w", "-DSMALLJAC_GENUS=1"]
    files = [os.path.join(HERE, "sjgen.c")] + [os.path.join(VENDOR, f) for f in SMALLJAC_SOURCES]
    h = hashlib.sha256(" ".join(flags).encode())
    try:
        for f in files + sorted(os.path.join(VENDOR, x) for x in os.listdir(VENDOR) if x.endswith(".h")):
            with open(f, "rb") as g:
                h.update(g.read())
    except OSError:
        return None
    out_dir = os.environ.get("TMPDIR", "/tmp")
    binary = os.path.join(out_dir, f"sjgen-{h.hexdigest()[:12]}")
    if not os.path.exists(binary):
        try:
            os.makedirs(out_dir, exist_ok=True)
            with tempfile.TemporaryDirectory(dir=out_dir) as tmp:
                part = os.path.join(tmp, "sjgen")
                subprocess.run(["gcc", *flags, "-I", VENDOR, "-o", part, *files, "-lgmp", "-lm"], check=True,
                               capture_output=True)
                os.replace(part, binary)
        except (OSError, subprocess.SubprocessError):
            return None
    os.environ["LCERT_BINARY_SJGEN"] = binary
    return binary


def ap_cache_dir(args):
    """Folder for the a_p of one curve and bound: TMPDIR/lcert_ap_cache/<sha256 of the apgen arguments>.

    The key includes the apgen binary's hashed name, so a cache made by another apgen is never used."""
    import hashlib
    key = hashlib.sha256("\0".join(args).encode()).hexdigest()[:24]
    return os.path.join(os.environ.get("TMPDIR", "/tmp"), "lcert_ap_cache", key)


def ap_chunks(B, span=None):
    """[(lo, hi), ...] covering [2, B] in order."""
    span = span or CHUNK_PRIMES_SPAN
    return [(lo, min(lo + span - 1, B)) for lo in range(2, B + 1, span)]


def _sha256_file(path):
    import hashlib
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while block := f.read(1 << 20):
            h.update(block)
    return h.hexdigest()


def _chunk_ok(path):
    """True if a cached chunk still has the bytes apgen wrote (its SHA-256 is kept beside it when
    apgen exits with 0). A chunk without that record, or that differs from it, is removed and counted
    again. This guards against a truncated, corrupted or stray file, not against someone who rewrites
    both the chunk and its record."""
    try:
        with open(path + ".sha256") as g:
            ok = g.read().strip() == _sha256_file(path)
    except OSError:
        ok = False
    if not ok:
        for q in (path, path + ".sha256"):
            try:
                os.remove(q)
            except OSError:
                pass
    return ok


def apgen_args(pari, E, lo, hi):
    """(head, tail) of an apgen command for the primes lo <= p <= hi of E: head = [binary, -r roots
    (if any), c4, c6, #torsion] of the minimal model, tail = "p a_p" for the primes 2, 3 and those of
    bad reduction in [lo, hi], with a_p from PARI. The command is head + [lo, hi] + tail."""
    Em = pari.ellminimalmodel(E)
    t = int(pari.elltors(Em)[0])
    special = sorted({2, 3} | {int(p) for p in pari.factor(abs(int(Em[11])))[0]})
    head = [build_apgen(), *short_model_roots(pari, Em), str(Em[9]), str(Em[10]), str(t)]
    tail = []
    for p in special:
        if lo <= p <= hi:
            tail += [str(p), str(int(pari.ellap(Em, p)))]
    return head, tail


def _fsync_path(path):
    """fsync a file or a folder (for a folder: its entries, so a rename survives a crash)."""
    fd = os.open(path, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def private_cache_dir(cache):
    """cache, created private to the user (mode 700) or made so if it already exists and is ours; a
    folder owned by someone else is not used, and a new private temporary folder is returned instead.
    (Review of 2026-12-23: makedirs(exist_ok=True) leaves an existing folder's mode unchanged.)"""
    os.makedirs(cache, mode=0o700, exist_ok=True)
    if os.stat(cache).st_uid != os.getuid():
        return tempfile.mkdtemp(prefix="lcert_ap_")
    os.chmod(cache, 0o700)
    return cache


def run_sum_apgen(pari, E, N, B, Qd, workers=1):
    """None if apgen fails (then nothing from this attempt is used).

    Checkpointing: apgen counts the primes in chunks of CHUNK_PRIMES_SPAN integers, up to `workers`
    chunks at a time, and each finished chunk is kept in ap_cache_dir (written to a .part file and
    renamed when apgen exits with 0, with its SHA-256 beside it). A sum that is killed and started
    again reuses the finished chunks whose bytes still match that record (_chunk_ok). lcert.c reads the chunks in order while later ones are counted, so it sees exactly the
    a_p stream of one apgen over [2, B]. The cache is removed once lcert.c has finished."""
    import shutil
    import threading
    head, tail = apgen_args(pari, E, 2, B)
    model_coeffs = [str(int(x)) for x in pari.ellminimalmodel(E)[:5]]
    sjgen = build_sjgen() if B >= SMALLJAC_FROM else None
    k = int(pari.primepi(B))
    cache = private_cache_dir(ap_cache_dir(head + [str(B)] + tail))
    chunks = ap_chunks(B)
    done = [threading.Event() for _ in chunks]
    codes = [None] * len(chunks)
    lock, nxt = threading.Lock(), [0]

    def path(i):
        return os.path.join(cache, f"{chunks[i][0]}_{chunks[i][1]}.ap")

    def worker(aerr):
        while True:
            with lock:
                i = nxt[0]
                nxt[0] += 1
            if i >= len(chunks):
                return
            try:
                if os.path.exists(path(i)) and _chunk_ok(path(i)):
                    codes[i] = 0
                elif any(c not in (None, 0) for c in codes):
                    codes[i] = -1                     # an earlier chunk failed: stop counting
                else:
                    span = [str(chunks[i][0]), str(chunks[i][1])]
                    codes[i] = None
                    if sjgen and chunks[i][0] >= SMALLJAC_FROM:
                        with open(path(i) + ".part", "wb") as f:
                            codes[i] = subprocess.call([sjgen] + head[1:] + span + tail, stdout=f, stderr=aerr)
                    if codes[i] != 0 and chunks[i][1] <= APGEN_MAX_P:
                        with open(path(i) + ".part", "wb") as f:
                            codes[i] = subprocess.call(head + span + tail, stdout=f, stderr=aerr)
                    if codes[i] != 0 and chunks[i][1] > APGEN_MAX_P:
                        # Each process owns its PARI instance. Never call cypari2 from a worker thread.
                        args = [sys.executable, os.path.join(HERE, "pari_chunk.py"),
                                ",".join(model_coeffs), *span]
                        with open(path(i) + ".part", "wb") as f:
                            codes[i] = subprocess.call(args, stdout=f, stderr=aerr)
                    if codes[i] == 0:
                        _fsync_path(path(i) + ".part")          # durable before the name changes
                        with open(path(i) + ".sha256.part", "w") as g:
                            g.write(_sha256_file(path(i) + ".part") + "\n")
                            g.flush()
                            os.fsync(g.fileno())
                        os.replace(path(i) + ".sha256.part", path(i) + ".sha256")
                        os.replace(path(i) + ".part", path(i))
                        _fsync_path(cache)                       # and the new names themselves
            except (OSError, subprocess.SubprocessError):   # fail, never hang: the reader waits on done[i]
                codes[i] = -2
            finally:
                done[i].set()

    with tempfile.TemporaryFile("w+") as err, tempfile.TemporaryFile("w+") as aerr:
        threads = [threading.Thread(target=worker, args=(aerr,), daemon=True) for _ in range(max(1, workers))]
        for th in threads:
            th.start()
        lc = subprocess.Popen([build()], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=err, text=True)
        lc.stdin.write(f"{N} {B} {k} {Qd}\n")
        lc.stdin.flush()
        failed = False
        for i in range(len(chunks)):
            done[i].wait()
            if codes[i] != 0:
                failed = True
                break
            try:
                with open(path(i), "rb") as f:
                    while block := f.read(1 << 20):
                        lc.stdin.buffer.write(block)
            except BrokenPipeError:                   # lcert.c stopped early: its exit code says why
                break
        for th in threads:
            th.join()
        try:
            lc.stdin.close()
        except BrokenPipeError:
            pass
        if failed:                                    # apgen could not settle some a_p: discard
            lc.kill()
            lc.wait()
            shutil.rmtree(cache, ignore_errors=True)
            return None
        stdout = lc.stdout.read()
        code = lc.wait()
        err.seek(0)
        if code == 0:
            shutil.rmtree(cache, ignore_errors=True)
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
    if B > MAX_TERMS:                                 # fail fast: lcert.c's rounding proof covers B <= 8 * 10^9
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
