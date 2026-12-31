"""Covering-curve quadratic Chabauty with proved root counts, on the exclusions withdrawn in R-019.

For each row of a covering-QC CSV (src/covering_qc.py) that excluded its fiber, this reruns the fiber
with the root handling of src/covering_qc_series.py (proved counts on every residue disk,
docs/math/covering-qc-root-counts.md) in place of approximate roots, then the same Mordell-Weil sieve
(covering_qc.mw_sieve). Settings come from the source row: p, prec, terms, sat_B, effort and the
sieve range (at least 5000 and past the row's largest sieve prime). src/covering_qc.py is not changed:
the R-019 record pins it.

Each row also records whether the proved candidate set equals the one the old root finder gave
(`same_as_old`); a difference is reported, not trusted either way. A fiber counts as excluded only
when the proved run leaves no sieve survivor, and only for fibers whose covering census row has
other_classes == 0 (docs/math/covering-exclusions.md). The bad-prime target sets are those of
docs/math/covering-qc-local-sets.md (Theorem 2.1').

ellrank's point search is random, so the seed is fixed (fiber_curves.seed_rand: the run's --seed,
1 by default) before generators are searched,
and two effort levels above the row's are allowed: any saturated generators serve, and the proof does
not depend on which are found. Where ellrank proves rank 1 but finds no point, a point from
--generators (found by another route: 4-descent, ratpoints, mwrank) is used once it is checked here:
on the curve, of infinite order, and saturated at every prime below sat_B by PARI's ellsaturation,
exactly as ellrank's own points are. Only the point is taken from the other route.

usage: python3 src/covering_qc_proved.py SOURCE_CSV [SOURCE_CSV ...] --covering COVERING_CSV
           --open OPEN_FIBERS_CSV --out OUT_CSV [--generators GENERATORS_CSV] [--candidates]
           [--processes 2] [--deadline 1800]
(R-032: the two covering-QC CSVs of R-019 and R-020, data/census/covering_m101_150.csv and
data/census/jobs/undecided_after_r030_m101_150.csv, the 114 fibers open before R-032. R-034:
data/census/jobs/covering_qc_r034_m101_150.csv with --generators data/census/generators_m101_150.csv.)
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import time

from fiber_curves import new_pari, run_resumable, seed_rand

FIELDS = ["m", "n", "family", "p", "prec", "terms", "sat_B", "effort", "ell_max", "M1", "M2",
          "candidates_old", "candidates", "same_as_old", "final_surv", "seconds", "excluded", "note"]


def sieve_bound(sieve_primes: str) -> int:
    """The sieve range of the original run: at least 5000 and past its largest sieve prime."""
    return max([5000] + [int(q) + 1 for q in sieve_primes.split()])


def _rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def jobs_from(sources, covering, open_fibers, candidates=False):
    """(m, n, family, settings) for each excluding row whose fiber is open and has other_classes == 0.
    With candidates=True every row is a job, whatever its `excluded` column, keyed by (m, n, family, p):
    the rows src/generator_search.py writes, one per good prime.

    A fiber left out because its covering census row lacks other_classes == 0 is reported, not run."""
    ok = {(int(r["m"]), int(r["n"])) for r in _rows(covering) if r.get("other_classes") == "0"}
    opn = {(int(r["m"]), int(r["n"])) for r in _rows(open_fibers)}
    rows = {}
    for path in sources:
        for r in _rows(path):
            key = (int(r["m"]), int(r["n"]), r["family"]) + ((r["p"],) if candidates else ())
            if (candidates or r["excluded"] == "True") and key[:2] in opn:
                rows[key] = r
    missing = sorted({k[:2] for k in rows} - ok)
    if missing:
        raise SystemExit(f"fibers without other_classes == 0 in {covering}: {missing[:5]}")
    keep = ("p", "prec", "terms", "sat_B", "effort", "sieve_primes")
    return [(*k, json.dumps({f: rows[k][f] for f in keep}, sort_keys=True)) for k in sorted(rows)]


ELL_ENV = "COVERING_QC_ELL_MAX"     # --ell-max, passed to the worker processes
NO_COMPARE_ENV = "COVERING_QC_NO_COMPARE"
GENERATORS = {}
GEN_ENV = "COVERING_QC_GENERATORS"


def load_generators(path):
    """{a-invariants: (x, y)} from a generators CSV (columns curve, x, y; curve as 5 integers)."""
    return {tuple(int(a) for a in r["curve"].split()): (r["x"], r["y"]) for r in _rows(path)}


def _from_file(pari, Em, sat_B):
    """A point of Em from GENERATORS, checked and B-saturated, or None."""
    if not GENERATORS and os.environ.get(GEN_ENV):        # worker processes start without it
        GENERATORS.update(load_generators(os.environ[GEN_ENV]))
    key = tuple(int(a) for a in Em[:5])
    if key not in GENERATORS:
        return None
    P = [pari(GENERATORS[key][0]), pari(GENERATORS[key][1])]
    if not pari.ellisoncurve(Em, P) or int(pari.ellorder(Em, P)) != 0:
        raise ValueError(f"generator file point for {list(key)} is not a point of infinite order")
    G = pari.ellsaturation(Em, [P], sat_B)[0]
    if int(pari.ellorder(Em, G)) != 0:
        raise RuntimeError("ellsaturation returned torsion point")
    return G


def prove(pari, m, n, family, s, compare=True):
    """One fiber and family: the row for FIELDS (without seconds).

    When compare=False, skip the withdrawn R-019 approximate root finder (old_qc) and leave
    candidates_old and same_as_old blank; the proved root counts and sieve are unchanged."""
    import covering_qc_series as cs
    from covering_qc import (
        CoveringQC,
        build_quotients,
        curve_spec,
        find_saturated_generator,
    )
    from mw_sieve_fast import mw_sieve_fast
    cs.configure(pari)
    effort, sat_B = int(s["effort"]), int(s["sat_B"])
    gens = None
    if effort > 0:
        c, roots, _, _ = curve_spec(m, n, family)
        _, E1m, _, _, E2m, _ = build_quotients(pari, c, roots)
        for extra in range(3):
            seed_rand(pari)
            u1, G1, _ = find_saturated_generator(pari, E1m, max_effort=effort + extra, sat_B=sat_B)
            u2, G2, _ = find_saturated_generator(pari, E2m, max_effort=effort + extra, sat_B=sat_B)
            if u1 == 1 and G1 is None:
                G1 = _from_file(pari, E1m, sat_B)
            if u2 == 1 and G2 is None:
                G2 = _from_file(pari, E2m, sat_B)
            if (u1, u2) == (1, 1) and G1 is not None and G2 is not None:
                break
        if (u1, u2) != (1, 1) or G1 is None or G2 is None:
            raise ValueError(f"no rank-1 generators up to effort {effort + 2}: u = ({u1}, {u2})")
        gens = {1: G1, 2: G2}
    qc_terms = int(s["terms"]) if compare else 1
    qc = CoveringQC(pari, m, n, family, int(s["p"]), prec=int(s["prec"]), terms=qc_terms,
                    sat_B=sat_B, gens=gens)
    if compare:
        M1o, M2o, old, _ = qc.run_qc(use_symmetry=True)
    M1, M2, new, _ = cs.run_qc_proved(qc)
    ell_max = max(sieve_bound(s["sieve_primes"]), int(os.environ.get(ELL_ENV, "0")))
    surv = mw_sieve_fast(qc, M1, M2, new, ell_max=ell_max)[2]
    return {"m": m, "n": n, "family": family, "p": s["p"], "prec": s["prec"], "terms": s["terms"],
            "sat_B": sat_B, "effort": effort, "ell_max": ell_max, "M1": M1, "M2": M2,
            "candidates_old": len(old) if compare else "",
            "candidates": len(new),
            "same_as_old": (new == old and (M1, M2) == (M1o, M2o)) if compare else "",
            "final_surv": len(surv),
            "excluded": len(surv) == 0, "note": ""}


def _work(job):
    m, n, family, settings = job[0], job[1], job[2], job[-1]
    t0 = time.time()
    compare = os.environ.get(NO_COMPARE_ENV) != "1"
    row = prove(new_pari(10**9, 38), m, n, family, json.loads(settings), compare=compare)
    row["seconds"] = round(time.time() - t0, 1)
    return row


def _on_timeout(job, kind):
    m, n, family, settings = job[0], job[1], job[2], job[-1]
    s = json.loads(settings)
    return {"m": m, "n": n, "family": family, **{k: s[k] for k in ("p", "prec", "terms", "sat_B", "effort")},
            "ell_max": max(sieve_bound(s["sieve_primes"]), int(os.environ.get(ELL_ENV, "0"))), "M1": "", "M2": "",
            "candidates_old": "",
            "candidates": "", "same_as_old": "", "final_surv": "", "seconds": "", "excluded": False,
            "note": kind}


def main(argv=None):
    from fiber_curves import (
        add_run_control_args,
        apply_common_filters,
        default_processes,
        parse_args_with_config,
        run_control_kwargs,
    )

    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("sources", nargs="+", help="covering-QC CSVs whose excluding rows are rerun")
    a.add_argument("--covering", required=True, help="covering census CSV (other_classes == 0)")
    a.add_argument("--open", required=True, help="open-fiber CSV: only these fibers are rerun")
    a.add_argument("--out", required=True, help="output CSV (resumable)")
    a.add_argument("--generators", help="CSV of points found by other routes (curve, x, y)")
    a.add_argument("--processes", type=int, default=0,
                   help="worker count (0 = auto from CPU and available RAM)")
    a.add_argument("--deadline", type=int, default=1800)
    a.add_argument("--candidates", action="store_true",
                   help="run every source row (src/generator_search.py job rows), keyed by prime too; "
                        "a fiber already excluded in OUT is not run at its other primes")
    a.add_argument("--skip-settled", action="store_true",
                   help="skip other families/primes of any fiber already excluded in OUT")
    a.add_argument("--ell-max", type=int, default=0,
                   help="sieve at least this far (default: the row's range, at least 5000)")
    a.add_argument("--no-compare", action="store_true",
                   help="skip the old approximate root finder comparison (leaves candidates_old/same_as_old blank)")
    a.add_argument("--memory-gb", type=float, default=None,
                   help="limit concurrent jobs by estimated RAM (~1.0 GB per worker)")
    add_run_control_args(a)
    x = parse_args_with_config(a, argv)
    if x.ell_max:
        os.environ[ELL_ENV] = str(x.ell_max)
    if x.no_compare:
        os.environ[NO_COMPARE_ENV] = "1"
    if x.generators:
        GENERATORS.update(load_generators(x.generators))
        os.environ[GEN_ENV] = x.generators
    key = ("m", "n", "family", "p") if x.candidates else ("m", "n", "family")
    jobs = apply_common_filters(
        jobs_from(x.sources, x.covering, x.open, x.candidates),
        m_range=x.m_range, limit=x.limit,
    )

    excluded_cache = [None, set()]

    def skip(job):
        if (x.candidates or x.skip_settled) and os.path.exists(x.out):
            st = os.stat(x.out)
            sig = (st.st_mtime_ns, st.st_size)
            if excluded_cache[0] != sig:
                excluded_cache[1] = {(int(r["m"]), int(r["n"])) for r in _rows(x.out) if r["excluded"] == "True"}
                excluded_cache[0] = sig
            if (job[0], job[1]) in excluded_cache[1]:
                return "fiber already excluded"
        return None

    weight = (lambda _j: 1.0) if x.memory_gb else None
    run_resumable(
        jobs, key, _work, x.out, FIELDS,
        processes=default_processes(x.processes, mem_per_worker_gb=1.0),
        progress=5, deadline=x.deadline, on_timeout=_on_timeout, skip=skip,
        weight=weight, capacity=x.memory_gb,
        **run_control_kwargs(x),
    )


if __name__ == "__main__":
    main()
