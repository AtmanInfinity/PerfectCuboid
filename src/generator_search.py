"""Generators for rank-1 quotient curves of the covering-curve families, raced over several routes.

Covering-curve quadratic Chabauty (src/covering_qc_proved.py) needs a saturated generator on both
quotients of a family. When PARI's ellrank finds none, this program races two other routes on each
curve and keeps whichever finds a point first:

  magma      4-descent and PointSearch on the free Magma calculator [cfoss2008], [cfoss2015],
             [bosma1997], one call at a time (the calculator's terms), with class groups bounded
             under GRH. Runs in a background thread: it costs no local CPU.
  ratpoints  ratpoints 3.2.0 [ratpoints2026] on every two-cover (PARI ell2cover) of the curve and of
             each curve isogenous to it, at rising height bounds; the point is mapped back and checked.
             Then, for a curve with rational 2-torsion, on the 2-isogeny descent quartics
             w^2 = d u^4 + A u^2 + B/d of every element d of both 2-isogeny Selmer groups at each
             rational 2-torsion point, one d per class modulo the images of 2-torsion. ell2cover
             gives only a basis of the 2-Selmer group; when Sha[2] is non-trivial (most of these
             curves) no basis class need contain a rational point, while some d always does.
             Before both, on the second-descent quartics of every such class [fisher2015]: the conic
             of the class parametrised, each twist xi2 for which both halves are soluble over Q
             (Hilbert symbols, solved as linear algebra over F_2), the resulting quartic freed of
             square content and reduced with PARI hyperellred [pari2191]. A class with no soluble
             xi2 has no rational point, so the 2-isogeny quartic route skips it.

Only the point is used: each one is checked on its curve, of infinite order, and saturated with
ellsaturation before it goes into the generator table, so neither Magma nor GRH enters any result.

Several runs (on one machine or several) can share the work: --shared-generators imports the
points their tables hold (checked and saturated again) and skips curves they have solved, and
--claims DIR --session NAME gives each (curve, route, height) to one run only, so a run that has
finished its own curves takes others' instead of idling (--start-m spreads the starting points), and
--shared-logs GLOB skips any attempt another run has already logged with an equal or higher bound.

Everything is resumable. The rank scan (one line per fiber), the attempt log (one line per curve,
route and setting) and the generator table are appended to as work finishes; a restart skips what is
done and every route skips curves another route has solved. Finally the program writes job rows
for src/covering_qc_proved.py --candidates for every family whose two quotients now have generators.

    python3 src/generator_search.py data/census/open_fibers_m101_150.csv \\
        --scan data/census/jobs/rank1_scan_m101_150.jsonl \\
        --log data/census/jobs/generator_search_m101_150.jsonl \\
        --generators data/census/generators_m101_150.csv \\
        --jobs data/census/jobs/covering_qc_candidates_m101_150.csv \\
        [--ratpoints PATH] [--iso-heights 1e5] [--heights 1e6,1e7,3e7] [--no-magma] [--threads 1]

Tried and dropped as slower on these curves (cycle 19): ellheegner, ellrank at higher effort,
mwrank, and Magma ThreeDescent (beyond the calculator's 300 s).
"""
import argparse
import csv
import glob
import hashlib
import json
import math
import os
import queue
import shutil
import subprocess
import threading
import time

import cypari2

from covering_qc import (
    FAMILIES,
    build_quotients,
    choose_good_ordinary_primes,
    curve_spec,
)
from fiber_curves import SEED_ENV, new_pari, search_seed, seed_rand

GEN_FIELDS = ["m", "n", "curve", "x", "y", "height", "route"]
JOB_FIELDS = ["m", "n", "family", "p", "prec", "terms", "sat_B", "effort", "sieve_primes", "excluded"]
MAGMA_CODE = """SetClassGroupBounds("GRH");
E:=EllipticCurve(%s);
cands:=[E] cat [C : C in IsogenousCurves(E) | not IsIsomorphic(C,E)];
found:=false;
for C in cands do
  T,mp:=TwoDescent(C : RemoveTorsion:=true);
  for i in [1..#T] do F:=FourDescent(T[i]);
    for D in F do pts:=PointSearch(D, %d);
      if #pts gt 0 then E1,m:=AssociatedEllipticCurve(D); b,iso:=IsIsomorphic(E1,C);
        P:=iso(m(pts[1]));
        if C ne E then _,phi:=IsIsogenous(C,E); P:=phi(P); end if;
        if Order(P) eq 0 then printf "POINT %%o %%o\\n", P[1], P[2]; found:=true; break; end if;
      end if;
    end for; if found then break; end if;
  end for; if found then break; end if;
end for;
if not found then print "NONE"; end if;"""


def _default_ratpoints():
    """ratpoints from $RATPOINTS, else from PATH; no machine-specific fallback."""
    for cand in (os.environ.get("RATPOINTS"), shutil.which("ratpoints")):
        if cand and os.path.exists(cand):
            return cand
    return "ratpoints"


DEFAULT_RATPOINTS = _default_ratpoints()


def _jsonl(path):
    try:
        with open(path) as f:
            return [json.loads(line) for line in f if line.strip()]
    except FileNotFoundError:
        return []


def _jsonl_lenient(path):
    """The lines of another run's log that parse (its last line may still be being written)."""
    out = []
    try:
        with open(path, errors="replace") as f:
            for line in f:
                try:
                    out.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
    except OSError:
        pass
    return out


_LOG_LOCK = threading.Lock()


def _append(path, row):
    with _LOG_LOCK, open(path, "a") as f:
        f.write(json.dumps(row) + "\n")


def key_of(E):
    """The curve as the generator table names it: a1 a2 a3 a4 a6, space-separated."""
    return " ".join(str(int(a)) for a in E[:5])


class Table:
    """The generator table: one checked, saturated point per curve; shared by all routes."""

    def __init__(self, path, shared=(), every=60.0):
        self.path, self.lock = path, threading.Lock()
        self.rows = []
        if os.path.exists(path):
            with open(path, newline="") as f:
                self.rows = list(csv.DictReader(f))
        self.keys = {r["curve"] for r in self.rows}
        self.shared, self.every, self.synced = list(shared), every, 0.0

    def sync(self, pari):
        """Import points that other runs' generator tables (glob patterns in shared) hold for curves
        this table lacks, at most every `every` seconds. Each point goes through add, so it is checked
        on its curve and saturated again here; a row that fails the check is skipped."""
        if not self.shared or time.time() - self.synced < self.every:
            return 0
        self.synced = time.time()
        new = 0
        for pat in self.shared:
            for path in sorted(glob.glob(pat)):
                if os.path.abspath(path) == os.path.abspath(self.path):
                    continue
                try:
                    with open(path, newline="") as f:
                        rows = list(csv.DictReader(f))
                except (OSError, csv.Error):
                    continue
                for r in rows:
                    key = r.get("curve")
                    if not key or key in self.keys or not r.get("x"):
                        continue
                    try:
                        new += self.add(pari, int(r["m"]), int(r["n"]), key, [pari(r["x"]), pari(r["y"])],
                                        r.get("route") or "another run's table")
                    except (AssertionError, cypari2.PariError, ValueError, KeyError):
                        continue
        return new

    def has(self, key):
        return key in self.keys

    def add(self, pari, m, n, key, P, route):
        E = pari.ellinit([int(a) for a in key.split()])
        assert pari.ellisoncurve(E, P) and int(pari.ellorder(E, P)) == 0, "not a point of infinite order"
        P = pari.ellsaturation(E, [P], 500)[0]
        row = {"m": m, "n": n, "curve": key, "x": str(P[0]), "y": str(P[1]),
               "height": f"{float(pari.ellheight(E, P)):.6f}", "route": route}
        with self.lock:
            if key in self.keys:
                return False
            new = not os.path.exists(self.path)
            with open(self.path, "a", newline="") as f:
                w = csv.DictWriter(f, fieldnames=GEN_FIELDS, lineterminator="\n")
                if new:
                    w.writeheader()
                w.writerow(row)
            self.rows.append(row)
            self.keys.add(key)
        return True


class Claims:
    """Claims on (curve, route, height) shared by several runs through one directory, so that runs
    on different machines can take work from a common list without doing it twice.

    The shared folder may show a new file to the other machines only after a few seconds, so a claim
    is written, left to settle for `settle` seconds, and then kept only if it is the oldest claim on
    that work (ties broken by run name); the others withdraw. A claim older than `stale` seconds whose
    work has no attempt-log line is taken to belong to a run that stopped. A double claim that slips
    through costs only time: every point is checked and the table keeps one per curve."""

    def __init__(self, directory, session, settle=15.0, stale=4 * 3600.0):
        self.dir, self.session, self.settle, self.stale = directory, session, settle, stale
        os.makedirs(directory, exist_ok=True)

    def _stem(self, work):
        return hashlib.sha1(work.encode()).hexdigest()[:20]

    def _claims(self, stem):
        out = []
        for path in glob.glob(os.path.join(self.dir, stem + ".*.claim")):
            try:
                with open(path) as f:
                    t, who = f.read().split()[:2]
                out.append((float(t), who, path))
            except (OSError, ValueError):
                continue
        return sorted(out)

    def claim(self, work):
        """True if this run should do `work` (a string); False if another run holds it."""
        stem = self._stem(work)
        now = time.time()
        live = [c for c in self._claims(stem) if now - c[0] < self.stale]
        if any(who != self.session for _, who, _ in live):
            return False
        if any(who == self.session for _, who, _ in live):
            return True
        mine = os.path.join(self.dir, f"{stem}.{self.session}.claim")
        with open(mine, "w") as f:
            f.write(f"{now:.3f} {self.session} {work}\n")
        time.sleep(self.settle)
        live = [c for c in self._claims(stem) if time.time() - c[0] < self.stale]
        if live and live[0][1] != self.session:
            try:
                os.remove(mine)
            except OSError:
                pass
            return False
        return True


def _rank_entry(pari, E):
    """{'lo', 'hi', 'points'} for E, tightening bounds via ellisomat when ellrank(E, 1) leaves lo < hi."""
    seed_rand(pari)
    rk = pari.ellrank(E, 1)
    lo, hi = int(rk[0]), int(rk[1])
    has_pt = len(rk) > 3 and len(rk[3]) > 0
    if lo < hi:
        for e in list(pari.ellisomat(E)[0])[1:]:
            C = pari.ellinit(e[0])
            seed_rand(pari)
            rkc = pari.ellrank(C, 1)
            lo = max(lo, int(rkc[0]))
            hi = min(hi, int(rkc[1]))
            if lo == hi:
                break
    return {"lo": lo, "hi": hi, "points": has_pt}


def scan(pari, fibers, path):
    """Rank bounds and ellrank points of every quotient, one JSON line per fiber (resumable)."""
    done = {(r["m"], r["n"]): r for r in _jsonl(path)}
    for m, n in fibers:
        if (m, n) in done:
            continue
        curves = {}
        for fam in FAMILIES:
            c, roots, _, _ = curve_spec(m, n, fam)
            _, E1m, _, _, E2m, _ = build_quotients(pari, c, roots)
            for E in (E1m, E2m):
                k = key_of(E)
                if k in curves:
                    continue
                curves[k] = _rank_entry(pari, E)
        row = {"m": m, "n": n, "curves": curves, "seed": search_seed()}
        _append(path, row)
        done[(m, n)] = row
    return [done[f] for f in fibers]


def families_of(pari, m, n):
    """(family, key1, key2) for the three families of a fiber."""
    out = []
    for fam in FAMILIES:
        c, roots, _, _ = curve_spec(m, n, fam)
        _, E1m, _, _, E2m, _ = build_quotients(pari, c, roots)
        out.append((fam, key_of(E1m), key_of(E2m)))
    return out


def wanted(scanned, table):
    """Curves that need a point: rank exactly 1, no ellrank point, not in the table, in a fiber with at
    least two rank-1 quotients (any two of the three quotients form a family)."""
    out = []
    for r in scanned:
        v = r["curves"]
        rank1 = [k for k, c in v.items() if c["lo"] == c["hi"] == 1]
        if len(rank1) < 2:
            continue
        out += [(r["m"], r["n"], k) for k in rank1 if not v[k]["points"] and not table.has(k)]
    return out


class Tried:
    """The attempts already made: this run's own log, and with ``shared`` the logs of other runs.

    (curve, route, setting) is in it if that exact attempt is logged, or if a shared log has the same
    curve and route with a numeric setting at least as large (a larger search bound covers a smaller
    one). A shared attempt that recorded an error (a Magma time-out or service error, a ratpoints
    exit status) does not count."""

    def __init__(self, rows, shared=()):
        self.exact = {(r["curve"], r["route"], r["setting"]) for r in rows}
        self.best = {}
        for pattern in shared:
            for path in sorted(glob.glob(pattern)):
                for r in _jsonl_lenient(path):
                    if not isinstance(r, dict) or "curve" not in r or "route" not in r or r.get("error"):
                        continue
                    try:
                        val = float(r.get("setting"))
                    except (TypeError, ValueError):
                        continue
                    k = (r["curve"], r["route"])
                    self.best[k] = max(self.best.get(k, val), val)

    def add(self, item):
        self.exact.add(item)

    def __contains__(self, item):
        if item in self.exact:
            return True
        curve, route, setting = item
        try:
            return self.best.get((curve, route), float("-inf")) >= float(setting)
        except (TypeError, ValueError):
            return False


def magma_worker(q, found, table, log, tried, bound):
    """One calculator call at a time, for each curve still unsolved. PARI is not thread-safe, so this
    thread does no PARI work: a point goes on `found`, and the main thread checks and stores it."""
    from magma_descent import call_magma
    while True:
        item = q.get()
        if item is None:
            return
        m, n, key = item
        if table.has(key) or (key, "magma", bound) in tried:
            continue
        t = time.time()
        try:
            r = json.loads(call_magma(MAGMA_CODE % ("[" + ", ".join(key.split()) + "]", bound)))
        except (OSError, ValueError) as e:           # network or service error: recorded, not fatal
            r = {"stdout": "", "error": repr(e)}
        out = r.get("stdout", "")
        row = {"m": m, "n": n, "curve": key, "route": "magma", "setting": bound, "x": None,
               "seconds": round(time.time() - t, 1), "magma": r.get("magma"), "error": r.get("error")}
        if "POINT" in out:
            x, y = out.split("POINT", 1)[1].split()[:2]
            route = (f"Magma {_ver(r)} FourDescent with SetClassGroupBounds(\"GRH\"), "
                     f"PointSearch({bound}), seed {_seed(r)}")
            row.update(x=x, y=y, route_note=route)
            found.put((m, n, key, x, y, route))
        _append(log, row)
        print(m, n, key[:40], "magma", "found" if row["x"] else "none", flush=True)


def _ver(r):
    return (r.get("magma") or {}).get("version", "?") if isinstance(r.get("magma"), dict) else "?"


def _seed(r):
    return (r.get("magma") or {}).get("seed", "?") if isinstance(r.get("magma"), dict) else "?"


def drain(pari, found, table):
    """Check and store the points the Magma thread has found (main thread only), and import the
    points other runs' tables have found (Table.sync)."""
    table.sync(pari)
    while True:
        try:
            m, n, key, x, y, route = found.get_nowait()
        except queue.Empty:
            return
        table.add(pari, m, n, key, [pari(x), pari(y)], route)


def _quartic_x_point(pari, E, Q, M, phi, xq):
    """The point of E (infinite order, or None) above x = xq on the two-cover y^2 = Q(x)."""
    yy = pari.subst(Q, "x", xq)
    a, b = int(pari.numerator(yy)), int(pari.denominator(yy))
    if a < 0 or math.isqrt(a) ** 2 != a or math.isqrt(b) ** 2 != b:
        return None
    r = pari(math.isqrt(a)) / math.isqrt(b)
    try:
        P = [pari.subst(pari.subst(M[0], "x", xq), "y", r), pari.subst(pari.subst(M[1], "x", xq), "y", r)]
    except cypari2.PariError:     # the map's poles (u = 0 on a 2-isogeny quartic): a torsion image
        return None
    if phi is not None:
        P = pari.ellisogenyapply(phi, P)
    if list(P) != [0] and pari.ellisoncurve(E, P) and int(pari.ellorder(E, P)) == 0:
        return P
    return None


def _ratpoints_lines(out):
    for line in out.splitlines():
        X, _, Z = (int(t) for t in line.strip("() ").replace(":", " ").split())
        yield X, Z


def ratpoints_point(pari, E, Q, M, phi, out):
    """The first point of infinite order on E from ratpoints output on the two-cover y^2 = Q(x)."""
    for X, Z in _ratpoints_lines(out):
        if Z == 0:
            continue
        P = _quartic_x_point(pari, E, Q, M, phi, pari(X) / Z)
        if P is not None:
            return P
    return None


def _sqfree(pari, n):
    s, n = (-1 if n < 0 else 1), abs(int(n))
    for p, e in zip(*[list(v) for v in pari.factor(n)], strict=True):
        if int(e) % 2:
            s *= int(p)
    return s


def _isogeny_classes(pari, E):
    """(name, e, side, a, b, d) for each 2-isogeny descent class: every rational root e of the
    2-division polynomial, both sides (E: (A, B); E': (-2A, A^2 - 4B)), every d in that side's
    Selmer group, one d per class modulo the images of 2-torsion."""
    from fisher_two_power_descent import _prime_factors, compute_two_isogeny_selmer_phi

    f = pari(f"x^3+({int(E[5])})*x^2+({8 * int(E[6])})*x+({16 * int(E[7])})")
    roots = [int(-pari.polcoef(g, 0)) for g in pari.factor(f)[0] if int(pari.poldegree(g)) == 1]
    x = pari("x")
    for ti, e in enumerate(sorted(roots)):
        g = pari.subst(f, "x", x + e)
        A, B = int(pari.polcoef(g, 2)), int(pari.polcoef(g, 1))
        for side, (a, b) in enumerate(((A, B), (-2 * A, A * A - 4 * B))):
            supp = sorted(set([2] + _prime_factors(b, pari) + _prime_factors(a * a - 4 * b, pari)))
            sel = sorted({_sqfree(pari, d) for d in compute_two_isogeny_selmer_phi(a, b, pari, supp)},
                         key=lambda d: (abs(d), d))
            tors = {1, _sqfree(pari, b)}
            tors |= {_sqfree(pari, -pari.polcoef(h, 0)) for h in pari.factor(pari(f"x^2+({a})*x+({b})"))[0]
                     if int(pari.poldegree(h)) == 1 and pari.polcoef(h, 0) != 0}
            tors = {_sqfree(pari, s * t) for s in tors for t in tors}
            seen = set(tors)
            for d in sel:
                if d in seen:
                    continue
                seen |= {_sqfree(pari, d * t) for t in tors}
                yield f"iso{ti}.{side}.{d}", e, side, a, b, d


def _quartic_and_map(pari, E, e, side, a, b, d):
    """The quartic Q(x) = d x^4 + a x^2 + b/d of a class and the map M = [X, Y] from (x, y) on
    y^2 = Q(x) to E itself."""
    a1, a3 = int(E[0]), int(E[2])
    x, y = pari("x"), pari("y")
    Xs, Ys = d * x**2, d * x * y
    if side == 1:
        Xs, Ys = Ys**2 / (4 * Xs**2), Ys * (b - Xs**2) / (8 * Xs**2)
    x0 = (Xs + e) / 4
    return d * x**4 + a * x**2 + pari(b) / d, [x0, (Ys / 4 - a1 * x0 - a3) / 2]


def _bqf_resultant(f, g):
    """Resultant of the binary quadratic forms f = (A, B, C) and g (A u^2 + B u v + C v^2)."""
    a, b, c = f
    d, e, k = g
    return (a * k - c * d) ** 2 - (a * e - b * d) * (b * k - c * e)


def _soluble_twists(pari, forms, primes):
    """Every xi = +-(product of a subset of primes) for which q(l, m) = xi z^2 is soluble over Q for
    every q in forms. A q(x, y) = A x^2 + B x y + C y^2 with A != 0 and disc = B^2 - 4AC: the conic
    q = xi z^2 is soluble iff the Hilbert symbol (disc, A xi)_p is 1 at every place p. The symbols are
    multiplicative in xi, so the solutions are an affine subspace over F_2, found by elimination."""
    from fisher_two_power_descent import _prime_factors

    gens = [-1] + list(primes)
    rows = []                                       # (mask, rhs, pivot), reduced
    for A, B, C in forms:
        if A == 0:
            A, C = C, A
        disc = B * B - 4 * A * C
        if A == 0 or disc == 0:                     # B u v = xi z^2, or a square form: no condition
            continue
        places = sorted(set([2] + _prime_factors(abs(disc), pari) + _prime_factors(abs(A), pari)
                            + list(primes))) + [0]
        for p in places:
            rhs = int(pari.hilbert(disc, A, p)) == -1
            mask = sum(1 << i for i, t in enumerate(gens) if int(pari.hilbert(disc, t, p)) == -1)
            for pm, prhs, pv in rows:
                if mask >> pv & 1:
                    mask, rhs = mask ^ pm, rhs ^ prhs
            if mask == 0:
                if rhs:
                    return []
                continue
            pv = mask.bit_length() - 1
            rows = [((pm ^ mask, prhs ^ rhs, v) if pm >> pv & 1 else (pm, prhs, v)) for pm, prhs, v in rows]
            rows.append((mask, rhs, pv))
    pivots = {pv for _, _, pv in rows}
    free = [i for i in range(len(gens)) if i not in pivots]
    out = []
    for bits in range(1 << len(free)):
        sol = sum(1 << i for j, i in enumerate(free) if bits >> j & 1)
        for pm, prhs, pv in rows:
            if prhs ^ ((pm & sol & ~(1 << pv)).bit_count() & 1):
                sol |= 1 << pv
        val = 1
        for i, t in enumerate(gens):
            if sol >> i & 1:
                val *= t
        out.append(val)
    return out


def _second_descent(pari, a, b, d):
    """Fisher's second 2-isogeny descent [fisher2015] on the class d: the conic
    d u^2 + a u v + (b/d) v^2 = w^2 parametrised as (u, v, w) = (f, g, h)(l, m), and every xi2 for
    which both f(l, m) = xi2 s^2 and g(l, m) = xi2 t^2 are soluble. A rational point (U : V : W) of
    w^2 = d U^4 + a U^2 V^2 + (b/d) V^4 gives f(l, m) = lam U^2, g(l, m) = lam V^2 for coprime (l, m),
    and lam divides Res(f, g); so a class with no such xi2 has no rational point.
    Returns (f, g, [xi2, ...]), or None if the conic itself has no point."""
    from fisher_2power_tower import parametrize_conic_abc
    from fisher_two_power_descent import _prime_factors

    res = parametrize_conic_abc(d, a, b // d, pari, D=1)
    if res is None:
        return None
    f, g, _ = res
    R = _bqf_resultant(f, g)
    return f, g, _soluble_twists(pari, (f, g), _prime_factors(abs(R), pari) if R else [])


def isogeny_quartics(pari, E, prune=True):
    """The 2-isogeny descent quartics of E, one per Selmer class modulo the images of 2-torsion.

    For each rational root e of the 2-division polynomial, E is y^2 = x(x^2 + A x + B) after the
    shift x -> x + e (in the model Y^2 = X^3 + b2 X^2 + 8 b4 X + 16 b6, X = 4x), and E' is
    y^2 = x(x^2 - 2A x + A^2 - 4B). For each side and each d in its Selmer group, a point on
    w^2 = d u^4 + A u^2 + B/d gives (d u^2, d u w) on that side; E' points go back to E by the
    dual isogeny (y^2/(4x^2), y(B' - x^2)/(8x^2)). Returns (name, Q, M) like pari.ell2cover: Q
    the quartic in x, M = [X, Y] as rational functions of (x, y) giving the point on E itself.
    With prune, a class that the second descent (_second_descent) shows has no rational point is
    left out: no point is lost, and fewer quartics are searched."""
    out = []
    for name, e, side, a, b, d in _isogeny_classes(pari, E):
        if prune:
            sd = _second_descent(pari, a, b, d)
            if sd is not None and not sd[2]:
                continue
        Q, M = _quartic_and_map(pari, E, e, side, a, b, d)
        out.append((name, Q, M))
    return out


_HYPERELLRED = None


def _reduce_quartic(pari, co):
    """hyperellred [pari2191] on y^2 = sum co[i] x^i: (reduced coefficients, (a, b, c, d)) with
    x = (a X + b Z)/(c X + d Z) for (X : Z) on the reduced model (same discriminant, GL2(Z) change)."""
    global _HYPERELLRED
    if _HYPERELLRED is None:
        _HYPERELLRED = pari("(G)->my(m, C = hyperellred(G, &m)); [C, m]")
    C, m = _HYPERELLRED(pari.Pol(list(reversed(co)), "x"))
    if int(m[0]) != 1 or C[1] != 0:
        return co, (1, 0, 0, 1)
    U = m[1]
    return [int(pari.polcoef(C[0], i)) for i in range(5)], (int(U[0, 0]), int(U[0, 1]), int(U[1, 0]), int(U[1, 1]))


def _bqf_at(q, x, z):
    return q[0] * x * x + q[1] * x * z + q[2] * z * z


def second_descent_quartics(pari, E):
    """The second-descent quartics of E: for each 2-isogeny descent class d and each soluble xi2
    (_second_descent), the first conic f(l, m) = xi2 s^2 parametrised as (l, m, s) = (p1, p2, p3)(c, z),
    and G(c) = xi2 g(p1(c, 1), p2(c, 1)), which is a square at a lift of a rational point. G is freed
    of square content and reduced with hyperellred, which shrinks its coefficients (about 55 to 20
    digits on these curves). Returns (name, co, back) with co the reduced coefficients c0..c4 and
    back = (Q, M, f, g, p1, p2, U) for second_descent_point."""
    from fisher_2power_tower import parametrize_conic_abc

    out = []
    c = pari("c")
    for name, e, side, a, b, d in _isogeny_classes(pari, E):
        sd = _second_descent(pari, a, b, d)
        if sd is None:
            continue
        f, g, xis = sd
        Q, M = None, None
        for xi2 in xis:
            pr = parametrize_conic_abc(f[0], f[1], f[2], pari, D=xi2)
            if pr is None:
                continue
            p1, p2, _ = pr
            L, Mm = p1[0] * c**2 + p1[1] * c + p1[2], p2[0] * c**2 + p2[1] * c + p2[2]
            G = xi2 * (g[0] * L**2 + g[1] * L * Mm + g[2] * Mm**2)
            co = [int(pari.polcoef(G, i, "c")) for i in range(5)]
            cont = math.gcd(*co)
            if cont == 0:
                continue
            sq = 1
            for p, k in zip(*[list(v) for v in pari.factor(cont)], strict=True):
                sq *= int(p) ** (int(k) // 2)
            co, U = _reduce_quartic(pari, [t // (sq * sq) for t in co])
            if Q is None:
                Q, M = _quartic_and_map(pari, E, e, side, a, b, d)
            out.append((f"{name}.{xi2}", co, (Q, M, f, g, p1, p2, U)))
    return out


def second_descent_point(pari, E, back, X0, Z0):
    """The point of E (infinite order, or None) above (X0 : Z0) on a reduced second-descent quartic."""
    Q, M, f, g, p1, p2, U = back
    X, Z = U[0] * X0 + U[1] * Z0, U[2] * X0 + U[3] * Z0
    lv, mv = _bqf_at(p1, X, Z), _bqf_at(p2, X, Z)
    u, v = _bqf_at(f, lv, mv), _bqf_at(g, lv, mv)
    if v == 0 or u * v < 0:
        return None
    r = pari(u) / v
    nu, de = int(pari.numerator(r)), int(pari.denominator(r))
    if math.isqrt(nu) ** 2 != nu or math.isqrt(de) ** 2 != de:
        return None
    xq = pari(math.isqrt(nu)) / math.isqrt(de)
    for s in (xq, -xq):
        P = _quartic_x_point(pari, E, Q, M, None, s)
        if P is not None:
            return P
    return None


def ratpoints_search(pari, m, n, key, H, table, log, tried, exe, found, threads=1, which="basis"):
    """ratpoints on the two-covers of the curve and its isogenous curves (which = "basis"), on its
    2-isogeny descent quartics (which = "iso") or on its reduced second-descent quartics
    (which = "iso2"); stops when another route solves the curve (the running ratpoints is killed)."""
    E = pari.ellinit([int(a) for a in key.split()])

    def via_x(Q, M, phi):
        def point(out):
            return ratpoints_point(pari, E, Q, M, phi, out)
        return point

    def via_back(back):
        def point(out):
            for X, Z in _ratpoints_lines(out):
                P = second_descent_point(pari, E, back, X, Z)
                if P is not None:
                    return P
            return None
        return point

    if which == "iso2":
        covers = [(name, co, via_back(back)) for name, co, back in second_descent_quartics(pari, E)]
    elif which == "iso":
        covers = [(name, [pari.polcoef(Q, i) for i in range(5)], via_x(Q, M, None))
                  for name, Q, M in isogeny_quartics(pari, E)]
    else:
        cands = [(E, None)] + [(pari.ellinit(e[0]), e[2]) for e in list(pari.ellisomat(E)[0])[1:]]
        covers = [(f"{ci}.{qi}", [pari.polcoef(cov[0], i) for i in range(5)], via_x(cov[0], cov[1], phi))
                  for ci, (C, phi) in enumerate(cands) for qi, cov in enumerate(pari.ell2cover(C))]
    for name, co, point in covers:
        drain(pari, found, table)
        if table.has(key):
            return True
        if (key, f"ratpoints {name}", H) in tried:
            continue
        coeffs = " ".join(str(t) for t in co)
        t = time.time()
        proc = subprocess.Popen([exe, coeffs, str(H), "-q"] + (["-t", str(threads)] if threads > 1 else []),
                                stdout=subprocess.PIPE, text=True)
        while True:
            try:
                proc.wait(timeout=2)
                break
            except subprocess.TimeoutExpired:
                drain(pari, found, table)
                if table.has(key):
                    proc.kill()
                    proc.wait()
                    return True
        P = point(proc.stdout.read())
        row = {"m": m, "n": n, "curve": key, "route": f"ratpoints {name}", "setting": H,
               "x": str(P[0]) if P else None, "y": str(P[1]) if P else None,
               "seconds": round(time.time() - t, 1)}
        if proc.returncode:
            row["error"] = f"ratpoints exit status {proc.returncode}"
        _append(log, row)
        tried.add((key, f"ratpoints {name}", H))
        print(m, n, key[:40], name, H, "found" if P else "none", flush=True)
        if P:
            where = ("a reduced second 2-isogeny descent quartic of the curve" if which == "iso2" else
                     "a 2-isogeny descent quartic of the curve" if name.startswith("iso") else
                     "a two-cover of the curve" if name.startswith("0.") else "a two-cover of an isogenous curve")
            table.add(pari, m, n, key, P, f"ratpoints 3.2.0 on {where}, H <= {H}")
            return True
    return False


def write_jobs(pari, scanned, table, path, count=3):
    """Job rows for src/covering_qc_proved.py --candidates: every family whose two quotients have
    rank 1 and a generator (ellrank or the table), at up to `count` good ordinary primes."""
    have = {(int(r["m"]), int(r["n"]), r["family"], r["p"]) for r in _rows(path)}
    rows = []
    for r in scanned:
        v = r["curves"]
        ok = {k for k, c in v.items() if c["lo"] == c["hi"] == 1 and (c["points"] or table.has(k))}
        for fam, k1, k2 in families_of(pari, r["m"], r["n"]):
            if k1 in ok and k2 in ok:
                c, roots, _, _ = curve_spec(r["m"], r["n"], fam)
                _, E1m, _, _, E2m, _ = build_quotients(pari, c, roots)
                for p in choose_good_ordinary_primes(pari, r["m"], r["n"], E1m, E2m, limit=250, count=count):
                    if (r["m"], r["n"], fam, str(p)) not in have:
                        rows.append({"m": r["m"], "n": r["n"], "family": fam, "p": p, "prec": 14,
                                     "terms": 18, "sat_B": 500, "effort": 1, "sieve_primes": "",
                                     "excluded": ""})
    if rows:
        new = not os.path.exists(path)
        with open(path, "a", newline="") as f:
            w = csv.DictWriter(f, fieldnames=JOB_FIELDS, lineterminator="\n")
            if new:
                w.writeheader()
            w.writerows(rows)
    return rows


def _rows(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def main(argv=None):
    from fiber_curves import default_processes, read_open_fibers

    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("open_fibers")
    ap.add_argument("--scan", required=True)
    ap.add_argument("--log", required=True)
    ap.add_argument("--generators", required=True)
    ap.add_argument("--jobs", required=True)
    ap.add_argument("--ratpoints", default=DEFAULT_RATPOINTS)
    ap.add_argument("--heights", default="1e6,1e7,3e7")
    ap.add_argument("--iso2-heights", default="1e4",
                    help="height bounds for the reduced second-descent quartics, searched first (empty: none)")
    ap.add_argument("--iso-heights", default="1e5",
                    help="height bounds for the 2-isogeny descent quartics, searched next (empty: none)")
    ap.add_argument("--shared-generators", action="append", default=[],
                    help="glob of other runs' generator tables: their points are checked and imported, and "
                         "curves they solve are skipped (repeatable)")
    ap.add_argument("--shared-logs", action="append", default=[],
                    help="glob of other runs' attempt logs (JSON lines); an attempt there on the same curve "
                         "and route with an equal or higher bound counts as done here (may repeat)")
    ap.add_argument("--claims", default=None,
                    help="directory of claims shared with other runs: each (curve, route, height) is done by "
                         "one run only (with --session)")
    ap.add_argument("--session", default=None, help="this run's name in --claims")
    ap.add_argument("--start-m", type=int, default=None,
                    help="start the curve list at the first curve with m >= this, wrapping round, so that "
                         "runs sharing --claims start in different places")
    ap.add_argument("--magma-bound", type=int, default=10**7)
    ap.add_argument("--no-magma", action="store_true")
    ap.add_argument("--open", dest="open_csv", default=None,
                    help="further restrict to fibers open in this (m,n) or fiber_status CSV")
    ap.add_argument("--time-budget", type=float, default=None,
                    help="soft wall-clock limit in minutes for the ratpoints loop")
    ap.add_argument("--threads", type=int, default=0,
                    help="ratpoints sieve threads (0 = auto from CPU and available RAM)")
    ap.add_argument("--seed", type=int, default=None,
                    help="seed for ellrank's random point search (default: the seed recorded in --scan, else 1); "
                         "recorded in every --scan row")
    x = ap.parse_args(argv)
    seeds = [r["seed"] for r in _jsonl(x.scan) if isinstance(r, dict) and r.get("seed") is not None]
    seed = x.seed if x.seed is not None else (int(seeds[-1]) if seeds else 1)
    if x.seed is not None and seeds and int(seeds[-1]) != x.seed:
        print(f"seed {x.seed} differs from the seed {seeds[-1]} recorded in {x.scan}; new rows record {x.seed}",
              flush=True)
    os.environ[SEED_ENV] = str(seed)
    threads = default_processes(x.threads)
    t0 = time.time()
    pari = new_pari(10**9, 38)
    fibers = sorted({(int(r["m"]), int(r["n"])) for r in _rows(x.open_fibers)})
    if x.open_csv:
        open_set = read_open_fibers(x.open_csv)
        fibers = [mn for mn in fibers if mn in open_set]
    scanned = scan(pari, fibers, x.scan)
    table = Table(x.generators, x.shared_generators)
    table.sync(pari)
    claims = Claims(x.claims, x.session or f"pid{os.getpid()}") if x.claims else None
    log = _jsonl(x.log)
    tried = Tried(log, x.shared_logs)
    want = wanted(scanned, table)
    if x.start_m is not None:
        cut = next((i for i, w in enumerate(want) if w[0] >= x.start_m), 0)
        want = want[cut:] + want[:cut]
    print(len(want), "curves without a generator", flush=True)
    q, found = queue.Queue(), queue.Queue()
    worker = None
    for r in log:                    # points in the log that never reached the table (a crash between)
        if r.get("x") and not table.has(r["curve"]):
            found.put((r["m"], r["n"], r["curve"], r["x"], r["y"], r.get("route_note") or r["route"]))
    drain(pari, found, table)
    if not x.no_magma:
        for w in want:
            q.put(w)
        q.put(None)
        worker = threading.Thread(target=magma_worker, daemon=True,
                                  args=(q, found, table, x.log, tried, x.magma_bound))
        worker.start()
    if os.path.exists(x.ratpoints):
        budget_s = x.time_budget * 60 if x.time_budget is not None else None
        stop = False
        passes = [(int(float(h)), "iso2") for h in x.iso2_heights.split(",") if h]
        passes += [(int(float(h)), "iso") for h in x.iso_heights.split(",") if h]
        passes += [(int(float(h)), "basis") for h in x.heights.split(",")]
        for H, which in passes:
            if stop:
                break
            for m, n, key in want:
                if budget_s is not None and time.time() - t0 >= budget_s:
                    print(f"time budget {x.time_budget} min reached; stopping ratpoints", flush=True)
                    stop = True
                    break
                drain(pari, found, table)
                if table.has(key):
                    continue
                if claims is not None and not claims.claim(f"{key}|{which}|{H}"):
                    continue
                ratpoints_search(pari, m, n, key, H, table, x.log, tried, x.ratpoints, found, threads, which)
    while worker and worker.is_alive():
        drain(pari, found, table)
        worker.join(5)
    drain(pari, found, table)
    rows = write_jobs(pari, scanned, table, x.jobs)
    print(len(rows), "new job rows in", x.jobs, flush=True)


if __name__ == "__main__":
    main()
