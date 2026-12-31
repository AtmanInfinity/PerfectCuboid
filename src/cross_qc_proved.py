"""Pole-at-T=0 quadratic Chabauty with proved root counts, on the fibers that src/cross_qc.py excluded.

For each excluding row of a cross_qc CSV (modes cross, cross_e2b and dual_t2), this reruns the fiber's
pair at the row's prime with the root handling of src/cross_qc_series.py (proved counts on every
residue disk, docs/math/cross-qc-root-counts.md) in place of approximate roots, then the same
Mordell-Weil sieve (_BasePoleQC._sieve_loop) to at least the row's range. Settings come from the
source row: mode, pair, p, prec, terms, sat_B and effort. src/cross_qc.py is not changed. CrossQC rows
also need other_classes == 0 for the fiber (covering_census.py); that guard is the caller's, as before.

Each row records whether the proved candidate set equals the old root finder's (same_as_old); a
difference is reported, not trusted either way. A fiber counts as excluded only when the proved run
leaves no sieve survivor. Generators are searched as cross_qc.evaluate_fiber does (ellrank, seed fixed
with fiber_curves.seed_rand: the run's --seed, 1 by default; up to two effort levels above the row's);
where ellrank proves rank 1 but finds no
point, a point from --generators is used once it is checked on the curve, of infinite order, and
saturated below sat_B by PARI's ellsaturation.

usage: python3 src/cross_qc_proved.py SOURCE_CSV [SOURCE_CSV ...] --out OUT_CSV [--open OPEN_CSV]
           [--generators GENERATORS_CSV] [--no-compare] [--processes 2] [--deadline 3600]
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import time

from fiber_curves import new_pari, run_resumable, seed_rand

FIELDS = ["m", "n", "mode", "pair", "p", "prec", "terms", "sat_B", "effort", "ell_max", "M1", "M2",
          "candidates_old", "candidates", "same_as_old", "final_surv", "sieve_primes", "seconds",
          "excluded", "note"]
ELL_ENV, NO_COMPARE_ENV, GEN_ENV = "CROSS_QC_ELL_MAX", "CROSS_QC_NO_COMPARE", "CROSS_QC_GENERATORS"
GENERATORS = {}


def _rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def sieve_bound(sieve_primes: str) -> int:
    """The sieve range of the original run: at least 4000 (cross_qc's default) and past its largest prime."""
    return max([4000] + [int(q) + 1 for q in sieve_primes.split()])


def jobs_from(sources, open_fibers=None):
    """(m, n, mode, pair, settings) for each excluding row (one per fiber, mode and pair; a later source wins)."""
    opn = None if open_fibers is None else {(int(r["m"]), int(r["n"])) for r in _rows(open_fibers)}
    rows = {}
    for path in sources:
        for r in _rows(path):
            if r["excluded"] != "True" or not r["pair"]:
                continue
            key = (int(r["m"]), int(r["n"]), r["mode"], r["pair"])
            if opn is None or key[:2] in opn:
                rows[key] = r
    keep = ("p", "prec", "terms", "sat_B", "effort", "sieve_primes")
    return [(*k, json.dumps({f: rows[k][f] for f in keep}, sort_keys=True)) for k in sorted(rows)]


def _from_file(pari, Em, sat_B):
    if not GENERATORS and os.environ.get(GEN_ENV):
        from covering_qc_proved import load_generators
        GENERATORS.update(load_generators(os.environ[GEN_ENV]))
    key = tuple(int(a) for a in Em[:5])
    if key not in GENERATORS:
        return None
    P = [pari(GENERATORS[key][0]), pari(GENERATORS[key][1])]
    if not pari.ellisoncurve(Em, P) or int(pari.ellorder(Em, P)) != 0:
        raise ValueError(f"generator file point for {list(key)} is not a point of infinite order")
    return pari.ellsaturation(Em, [P], sat_B)[0]


def prove(pari, m, n, mode, pair, s, compare=True):
    """One fiber, mode and pair: the row for FIELDS (without seconds)."""
    from covering_qc import find_saturated_generator
    from cross_qc import CrossQC, DualT2QC, e2b_curve, ij_curve, pm_curve
    from cross_qc_series import run_cross_qc_proved
    from fiber_curves import sides

    U, V, W = sides(m, n)
    effort, sat_B, p = int(s["effort"]), int(s["sat_B"]), int(s["p"])
    if mode in ("cross", "cross_e2b"):
        pm = "e_plus" if pair.startswith("e_plus") else "e_minus"
        ij = pair.rsplit("_", 1)[1]
        curves = (pm_curve(pari, U, V, W, pm)[1],
                  (e2b_curve(pari, U, V, W) if ij == "e2b" else ij_curve(pari, U, V, W, ij))[1])
    elif mode == "dual_t2":
        ij = pair.split("_")[0]
        curves = (ij_curve(pari, U, V, W, ij)[1], e2b_curve(pari, U, V, W)[1])
    else:
        raise ValueError(f"unknown mode {mode!r}")
    gens = {}
    for i, Em in zip((1, 2), curves, strict=True):
        u, G = None, None
        for extra in range(3):
            seed_rand(pari)
            u, G, _ = find_saturated_generator(pari, Em, max_effort=effort + extra, sat_B=sat_B)
            if u == 1 and G is None:
                G = _from_file(pari, Em, sat_B)
            if u == 1 and G is not None:
                break
        if u != 1 or G is None:
            raise ValueError(f"no rank-1 generator for curve {i} up to effort {effort + 2}")
        gens[i] = G
    kw = {"prec": int(s["prec"]), "terms": int(s["terms"]), "sat_B": sat_B, "gens": gens}
    qc = CrossQC(pari, U, V, W, pm, ij, p, **kw) if mode != "dual_t2" else DualT2QC(pari, U, V, W, ij, p, **kw)
    old = None
    if compare:
        M1o, M2o, old, _ = qc.run_qc()
    M1, M2, new, meta = run_cross_qc_proved(qc)
    ell_max = max(sieve_bound(s["sieve_primes"]), int(os.environ.get(ELL_ENV, "0")))
    _, _, surv, used = qc._sieve_loop(M1, M2, set(new), qc.image_mod_ell, max_ell=ell_max, max_primes=60)
    return {"m": m, "n": n, "mode": mode, "pair": pair, "p": p, "prec": s["prec"], "terms": s["terms"],
            "sat_B": sat_B, "effort": effort, "ell_max": ell_max, "M1": M1, "M2": M2,
            "candidates_old": len(old) if compare else "", "candidates": len(new),
            "same_as_old": (new == old and (M1, M2) == (M1o, M2o)) if compare else "",
            "final_surv": len(surv), "sieve_primes": " ".join(map(str, used)),
            "excluded": len(surv) == 0, "note": f"disks {meta['disks']}, targets {meta['targets']}"}


def _work(job):
    m, n, mode, pair, settings = job
    t0 = time.time()
    row = prove(new_pari(2 * 10**9, 38), m, n, mode, pair, json.loads(settings),
                compare=os.environ.get(NO_COMPARE_ENV) != "1")
    row["seconds"] = round(time.time() - t0, 1)
    return row


def _on_timeout(job, kind):
    m, n, mode, pair, settings = job
    s = json.loads(settings)
    return {"m": m, "n": n, "mode": mode, "pair": pair, **{k: s[k] for k in ("p", "prec", "terms", "sat_B", "effort")},
            "ell_max": "", "M1": "", "M2": "", "candidates_old": "", "candidates": "", "same_as_old": "",
            "final_surv": "", "sieve_primes": "", "seconds": "", "excluded": False, "note": kind}


def main(argv=None):
    from fiber_curves import (
        add_run_control_args,
        apply_common_filters,
        default_processes,
        parse_args_with_config,
        run_control_kwargs,
    )

    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("sources", nargs="+", help="cross_qc CSVs whose excluding rows are rerun")
    a.add_argument("--out", required=True, help="output CSV (resumable)")
    a.add_argument("--open", default=None, help="only fibers in this CSV (columns m, n)")
    a.add_argument("--generators", help="CSV of points found by other routes (curve, x, y)")
    a.add_argument("--processes", type=int, default=0, help="worker count (0 = auto)")
    a.add_argument("--deadline", type=int, default=3600)
    a.add_argument("--ell-max", type=int, default=0, help="sieve at least this far")
    a.add_argument("--no-compare", action="store_true", help="skip the old root finder's comparison")
    add_run_control_args(a)
    x = parse_args_with_config(a, argv)
    if x.ell_max:
        os.environ[ELL_ENV] = str(x.ell_max)
    if x.no_compare:
        os.environ[NO_COMPARE_ENV] = "1"
    if x.generators:
        os.environ[GEN_ENV] = x.generators
    jobs = apply_common_filters(jobs_from(x.sources, x.open), m_range=x.m_range, limit=x.limit)
    run_resumable(jobs, ("m", "n", "mode", "pair"), _work, x.out, FIELDS,
                  processes=default_processes(x.processes, mem_per_worker_gb=2.0),
                  progress=5, deadline=x.deadline, on_timeout=_on_timeout, **run_control_kwargs(x))


if __name__ == "__main__":
    main()
