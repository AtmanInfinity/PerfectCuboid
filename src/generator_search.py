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

Only the point is used: each one is checked on its curve, of infinite order, and saturated with
ellsaturation before it goes into the generator table, so neither Magma nor GRH enters any result.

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
from fiber_curves import new_pari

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
    for cand in (
        os.environ.get("RATPOINTS"),
        shutil.which("ratpoints"),
        "/home/antigravity/ext/ratpoints/ratpoints",
        "/home/claude/ext/ratpoints/ratpoints",
    ):
        if cand and os.path.exists(cand):
            return cand
    return "/home/claude/ext/ratpoints/ratpoints"


DEFAULT_RATPOINTS = _default_ratpoints()


def _jsonl(path):
    try:
        with open(path) as f:
            return [json.loads(line) for line in f if line.strip()]
    except FileNotFoundError:
        return []


_LOG_LOCK = threading.Lock()


def _append(path, row):
    with _LOG_LOCK, open(path, "a") as f:
        f.write(json.dumps(row) + "\n")


def key_of(E):
    """The curve as the generator table names it: a1 a2 a3 a4 a6, space-separated."""
    return " ".join(str(int(a)) for a in E[:5])


class Table:
    """The generator table: one checked, saturated point per curve; shared by all routes."""

    def __init__(self, path):
        self.path, self.lock = path, threading.Lock()
        self.rows = []
        if os.path.exists(path):
            with open(path, newline="") as f:
                self.rows = list(csv.DictReader(f))
        self.keys = {r["curve"] for r in self.rows}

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


def _rank_entry(pari, E):
    """{'lo', 'hi', 'points'} for E, tightening bounds via ellisomat when ellrank(E, 1) leaves lo < hi."""
    pari.setrand(1)
    rk = pari.ellrank(E, 1)
    lo, hi = int(rk[0]), int(rk[1])
    has_pt = len(rk) > 3 and len(rk[3]) > 0
    if lo < hi:
        for e in list(pari.ellisomat(E)[0])[1:]:
            C = pari.ellinit(e[0])
            pari.setrand(1)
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
        row = {"m": m, "n": n, "curves": curves}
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
    """Check and store the points the Magma thread has found (main thread only)."""
    while True:
        try:
            m, n, key, x, y, route = found.get_nowait()
        except queue.Empty:
            return
        table.add(pari, m, n, key, [pari(x), pari(y)], route)


def ratpoints_point(pari, E, Q, M, phi, out):
    """The first point of infinite order on E from ratpoints output on the two-cover y^2 = Q(x)."""
    for line in out.splitlines():
        X, _, Z = (int(t) for t in line.strip("() ").replace(":", " ").split())
        if Z == 0:
            continue
        xq = pari(X) / Z
        yy = pari.subst(Q, "x", xq)
        a, b = int(pari.numerator(yy)), int(pari.denominator(yy))
        if a < 0 or math.isqrt(a) ** 2 != a or math.isqrt(b) ** 2 != b:
            continue
        r = pari(math.isqrt(a)) / math.isqrt(b)
        try:
            P = [pari.subst(pari.subst(M[0], "x", xq), "y", r), pari.subst(pari.subst(M[1], "x", xq), "y", r)]
        except cypari2.PariError:     # the map's poles (u = 0 on a 2-isogeny quartic): a torsion image
            continue
        if phi is not None:
            P = pari.ellisogenyapply(phi, P)
        if list(P) != [0] and pari.ellisoncurve(E, P) and int(pari.ellorder(E, P)) == 0:
            return P
    return None


def _sqfree(pari, n):
    s, n = (-1 if n < 0 else 1), abs(int(n))
    for p, e in zip(*[list(v) for v in pari.factor(n)], strict=True):
        if int(e) % 2:
            s *= int(p)
    return s


def isogeny_quartics(pari, E):
    """The 2-isogeny descent quartics of E, one per Selmer class modulo the images of 2-torsion.

    For each rational root e of the 2-division polynomial, E is y^2 = x(x^2 + A x + B) after the
    shift x -> x + e (in the model Y^2 = X^3 + b2 X^2 + 8 b4 X + 16 b6, X = 4x), and E' is
    y^2 = x(x^2 - 2A x + A^2 - 4B). For each side and each d in its Selmer group, a point on
    w^2 = d u^4 + A u^2 + B/d gives (d u^2, d u w) on that side; E' points go back to E by the
    dual isogeny (y^2/(4x^2), y(B' - x^2)/(8x^2)). Returns (name, Q, M) like pari.ell2cover: Q
    the quartic in x, M = [X, Y] as rational functions of (x, y) giving the point on E itself."""
    from fisher_two_power_descent import _prime_factors, compute_two_isogeny_selmer_phi

    a1, a3 = int(E[0]), int(E[2])
    f = pari(f"x^3+({int(E[5])})*x^2+({8 * int(E[6])})*x+({16 * int(E[7])})")
    roots = [int(-pari.polcoef(g, 0)) for g in pari.factor(f)[0] if int(pari.poldegree(g)) == 1]
    x, y = pari("x"), pari("y")
    out = []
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
                Xs, Ys = d * x**2, d * x * y
                if side == 1:
                    Xs, Ys = Ys**2 / (4 * Xs**2), Ys * (b - Xs**2) / (8 * Xs**2)
                x0 = (Xs + e) / 4
                out.append((f"iso{ti}.{side}.{d}", d * x**4 + a * x**2 + pari(b) / d,
                            [x0, (Ys / 4 - a1 * x0 - a3) / 2]))
    return out


def ratpoints_search(pari, m, n, key, H, table, log, tried, exe, found, threads=1, which="basis"):
    """ratpoints on the two-covers of the curve and its isogenous curves (which = "basis") or on
    its 2-isogeny descent quartics (which = "iso"); stops when another route solves the curve (the
    running ratpoints is killed)."""
    E = pari.ellinit([int(a) for a in key.split()])
    if which == "iso":
        covers = [(name, Q, M, None) for name, Q, M in isogeny_quartics(pari, E)]
    else:
        cands = [(E, None)] + [(pari.ellinit(e[0]), e[2]) for e in list(pari.ellisomat(E)[0])[1:]]
        covers = [(f"{ci}.{qi}", cov[0], cov[1], phi)
                  for ci, (C, phi) in enumerate(cands) for qi, cov in enumerate(pari.ell2cover(C))]
    for name, Q, M, phi in covers:
        drain(pari, found, table)
        if table.has(key):
            return True
        if (key, f"ratpoints {name}", H) in tried:
            continue
        coeffs = " ".join(str(pari.polcoef(Q, i)) for i in range(5))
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
        P = ratpoints_point(pari, E, Q, M, phi, proc.stdout.read())
        row = {"m": m, "n": n, "curve": key, "route": f"ratpoints {name}", "setting": H,
               "x": str(P[0]) if P else None, "y": str(P[1]) if P else None,
               "seconds": round(time.time() - t, 1)}
        _append(log, row)
        tried.add((key, f"ratpoints {name}", H))
        print(m, n, key[:40], name, H, "found" if P else "none", flush=True)
        if P:
            where = ("a 2-isogeny descent quartic of the curve" if name.startswith("iso") else
                     "a two-cover of the curve" if phi is None else "a two-cover of an isogenous curve")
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
    ap.add_argument("--iso-heights", default="1e5",
                    help="height bounds for the 2-isogeny descent quartics, searched first (empty: none)")
    ap.add_argument("--magma-bound", type=int, default=10**7)
    ap.add_argument("--no-magma", action="store_true")
    ap.add_argument("--open", dest="open_csv", default=None,
                    help="further restrict to fibers open in this (m,n) or fiber_status CSV")
    ap.add_argument("--time-budget", type=float, default=None,
                    help="soft wall-clock limit in minutes for the ratpoints loop")
    ap.add_argument("--threads", type=int, default=0,
                    help="ratpoints sieve threads (0 = auto from CPU and available RAM)")
    x = ap.parse_args(argv)
    threads = default_processes(x.threads)
    t0 = time.time()
    pari = new_pari(10**9, 38)
    fibers = sorted({(int(r["m"]), int(r["n"])) for r in _rows(x.open_fibers)})
    if x.open_csv:
        open_set = read_open_fibers(x.open_csv)
        fibers = [mn for mn in fibers if mn in open_set]
    scanned = scan(pari, fibers, x.scan)
    table = Table(x.generators)
    log = _jsonl(x.log)
    tried = {(r["curve"], r["route"], r["setting"]) for r in log}
    want = wanted(scanned, table)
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
        passes = [(int(float(h)), "iso") for h in x.iso_heights.split(",") if h]
        passes += [(int(float(h)), "basis") for h in x.heights.split(",")]
        for H, which in passes:
            if stop:
                break
            for m, n, key in want:
                if budget_s is not None and time.time() - t0 >= budget_s:
                    print(f"time budget {x.time_budget} min reached; stopping ratpoints", flush=True)
                    stop = True
                    break
                if not table.has(key):
                    ratpoints_search(pari, m, n, key, H, table, x.log, tried, x.ratpoints, found, threads,
                                     which)
    while worker and worker.is_alive():
        drain(pari, found, table)
        worker.join(5)
    drain(pari, found, table)
    rows = write_jobs(pari, scanned, table, x.jobs)
    print(len(rows), "new job rows in", x.jobs, flush=True)


if __name__ == "__main__":
    main()
