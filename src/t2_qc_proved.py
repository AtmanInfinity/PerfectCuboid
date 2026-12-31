"""X = T^2 quadratic Chabauty with proved root counts, on the fibers that src/t2_qc.py excluded.

For each excluding row of a t2_qc CSV, this reruns the fiber's pair at the row's prime with the root
handling of src/t2_qc_series.py (proved counts on every residue disk of C_{U,V,W},
docs/math/t2-qc-root-counts.md) in place of approximate roots, then the same Mordell-Weil sieve
(t2_qc.t2_mw_sieve) to at least the row's range. Settings come from the source row: pair, p, prec,
terms, sat_B and effort. src/t2_qc.py is not changed (the R-019 record pins it).

Each row records whether the proved candidate set equals the old root finder's (same_as_old); a
difference is reported, not trusted either way. A fiber counts as excluded only when the proved run
leaves no sieve survivor. Generators are searched as t2_qc.prove_fiber_t2 does (ellrank, seed fixed
with fiber_curves.seed_rand: the run's --seed, 1 by default; up to two effort levels above the row's);
where ellrank proves rank 1 but finds no
point, a point from --generators is used once it is checked on the curve, of infinite order, and
saturated below sat_B by PARI's ellsaturation.

usage: python3 src/t2_qc_proved.py SOURCE_CSV [SOURCE_CSV ...] --out OUT_CSV [--open OPEN_CSV]
           [--generators GENERATORS_CSV] [--no-compare] [--processes 2] [--deadline 3600]
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import time

from fiber_curves import new_pari, run_resumable, seed_rand

FIELDS = ["m", "n", "pair", "p", "prec", "terms", "sat_B", "effort", "ell_max", "M1", "M2",
          "candidates_old", "candidates", "same_as_old", "final_surv", "sieve_primes", "seconds",
          "excluded", "note"]
ELL_ENV, NO_COMPARE_ENV, GEN_ENV = "T2_QC_ELL_MAX", "T2_QC_NO_COMPARE", "T2_QC_GENERATORS"
GENERATORS = {}


def _rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def sieve_bound(sieve_primes: str) -> int:
    """The sieve range of the original run: at least 8000 (t2_qc's default) and past its largest prime."""
    return max([8000] + [int(q) + 1 for q in sieve_primes.split()])


def jobs_from(sources, open_fibers=None):
    """(m, n, pair, settings) for each excluding row (one per fiber and pair; a later source wins)."""
    opn = None if open_fibers is None else {(int(r["m"]), int(r["n"])) for r in _rows(open_fibers)}
    rows = {}
    for path in sources:
        for r in _rows(path):
            if r["excluded"] != "True" or not r["pair"]:
                continue
            key = (int(r["m"]), int(r["n"]), r["pair"])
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


def prove(pari, m, n, pair, s, compare=True):
    """One fiber and pair: the row for FIELDS (without seconds)."""
    from covering_qc import find_saturated_generator
    from fiber_curves import sides
    from t2_qc import T2QC, t2_curve, t2_mw_sieve
    from t2_qc_series import run_t2_qc_proved

    U, V, W = sides(m, n)
    nm1, nm2 = pair.split("_")
    effort, sat_B, p = int(s["effort"]), int(s["sat_B"]), int(s["p"])
    gens = {}
    for i, nm in ((1, nm1), (2, nm2)):
        _, Em, _ = t2_curve(pari, U, V, W, nm)
        u, G = None, None
        for extra in range(3):
            seed_rand(pari)
            u, G, _ = find_saturated_generator(pari, Em, max_effort=effort + extra, sat_B=sat_B)
            if u == 1 and G is None:
                G = _from_file(pari, Em, sat_B)
            if u == 1 and G is not None:
                break
        if u != 1 or G is None:
            raise ValueError(f"no rank-1 generator for {nm} up to effort {effort + 2}")
        gens[i] = G
    qc = T2QC(pari, U, V, W, nm1, nm2, p=p, prec=int(s["prec"]), terms=int(s["terms"]), sat_B=sat_B,
              gens=gens, is_pythagorean=True)
    old = None
    if compare:
        M1o, M2o, old, _ = qc.run_qc()
    M1, M2, new, meta = run_t2_qc_proved(qc)
    ell_max = max(sieve_bound(s["sieve_primes"]), int(os.environ.get(ELL_ENV, "0")))
    _, _, surv, used = t2_mw_sieve(qc, M1, M2, new, ell_max=ell_max)
    return {"m": m, "n": n, "pair": pair, "p": p, "prec": s["prec"], "terms": s["terms"], "sat_B": sat_B,
            "effort": effort, "ell_max": ell_max, "M1": M1, "M2": M2,
            "candidates_old": len(old) if compare else "", "candidates": len(new),
            "same_as_old": (new == old and (M1, M2) == (M1o, M2o)) if compare else "",
            "final_surv": len(surv), "sieve_primes": " ".join(str(x[0]) for x in used),
            "excluded": len(surv) == 0, "note": f"disks {meta['disks']}, targets {meta['targets']}"}


def _work(job):
    m, n, pair, settings = job
    t0 = time.time()
    row = prove(new_pari(2 * 10**9, 38), m, n, pair, json.loads(settings),
                compare=os.environ.get(NO_COMPARE_ENV) != "1")
    row["seconds"] = round(time.time() - t0, 1)
    return row


def _on_timeout(job, kind):
    m, n, pair, settings = job
    s = json.loads(settings)
    return {"m": m, "n": n, "pair": pair, **{k: s[k] for k in ("p", "prec", "terms", "sat_B", "effort")},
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
    a.add_argument("sources", nargs="+", help="t2_qc CSVs whose excluding rows are rerun")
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
    run_resumable(jobs, ("m", "n", "pair"), _work, x.out, FIELDS,
                  processes=default_processes(x.processes, mem_per_worker_gb=2.0),
                  progress=5, deadline=x.deadline, on_timeout=_on_timeout, **run_control_kwargs(x))


if __name__ == "__main__":
    main()
