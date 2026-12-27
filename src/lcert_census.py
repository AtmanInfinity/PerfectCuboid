"""Certified L(E, 1) != 0 for pair and covering curves of undecided fibers (src/lcert).

Input: a triage CSV with columns m, n and one column per pair curve (uv, uw, vw) whose value starts
with LIVE, OR a jobs CSV with columns m, n, curve where curve is one of uv, uw, vw, e_plus,
e_minus, e_tr, e_tr_m1, e2b. For each curve the certified sum is computed; certified = True means
L(E, 1) != 0 (hence rank 0 by modularity and Kolyvagin) AND the required rational torsion order
holds (4 on uv/uw/vw/e_tr/e_tr_m1; 8 on e_plus/e_minus; 16 on e2b, whose torsion is always
Z/2 x Z/8, docs/math/face-exclusion.md). For covering curves (e_plus, e_minus, e_tr, e_tr_m1),
excluding the entire fiber also requires other_classes == 0 from src/covering_census.py
(docs/math/covering-exclusions.md); for e2b, rank 0 alone excludes the fiber.

Output: one CSV row per curve, written as computed; an interrupted run resumes.

    PYTHONPATH=src python3 src/lcert_census.py jobs.csv out.csv [--processes 4]
        [--skip-settled] [--cheapest-first] [--memory-gb 6.5]

The three options only change the order and the work done, never a result: --skip-settled drops
curves of fibers that already have a certified curve in out.csv, both at the start and while the
run goes on; --cheapest-first runs the curves needing the fewest terms first (so fibers close
sooner and their other curves are skipped); --memory-gb starts a job only while the estimated
memory of the running jobs (about 1.1 bytes per term, src/lcert/lcert.c) fits.
"""
import argparse
import csv

from covering_census import covering_ell_curve
from fiber_curves import e2_curve, new_pari, pair_curve, run_resumable
from lcert import MAX_TERMS, build, build_apgen, certify, terms_for

FIELDS = ["m", "n", "curve", "conductor", "terms", "S", "tail_bound", "round_bound", "certified"]
PAIR_CURVES = ("uv", "uw", "vw")
COVERING_CURVES = ("e_plus", "e_minus", "e_tr", "e_tr_m1")
E2_CURVES = ("e2b",)
CURVES = PAIR_CURVES + COVERING_CURVES + E2_CURVES
EXPECTED_TORSION = {"uv": 4, "uw": 4, "vw": 4, "e_tr": 4, "e_tr_m1": 4, "e_plus": 8, "e_minus": 8,
                    "e2b": 16}
COST = {"vw": 0, "uw": 1, "e_tr": 2, "e_tr_m1": 2, "e_minus": 3, "e_plus": 4, "uv": 5, "e2b": 6}


def curve_for(pari, m, n, curve):
    if curve in PAIR_CURVES:
        return pair_curve(pari, m, n, curve)
    if curve in COVERING_CURVES:
        return covering_ell_curve(pari, m, n, curve)
    if curve in E2_CURVES:
        return e2_curve(pari, m, n, curve)
    raise ValueError(f"unknown curve: {curve!r}")


def work(job):
    m, n, curve = job
    pari = new_pari()
    E = pari.ellminimalmodel(curve_for(pari, m, n, curve))
    tors = int(pari.elltors(E)[0])
    r = certify(pari, E, first_tail=1.0)
    certified = bool(r["certified"] and tors == EXPECTED_TORSION[curve])
    return {
        "m": m,
        "n": n,
        "curve": curve,
        "conductor": r["N"],
        "terms": r["B"],
        "S": repr(r["S"]),
        "tail_bound": repr(r["tail_bound"]),
        "round_bound": repr(r["round_bound"]),
        "certified": certified,
    }


def jobs_from(path):
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    if rows and "curve" in rows[0]:
        jobs = [(int(r["m"]), int(r["n"]), r["curve"]) for r in rows]
        bad = [j for j in jobs if j[2] not in CURVES]
        if bad:
            raise ValueError(f"unknown curve in jobs list: {bad[:3]}")
        return jobs
    jobs = [(int(r["m"]), int(r["n"]), c) for r in rows for c in PAIR_CURVES if r[c].startswith("LIVE")]
    return sorted(jobs, key=lambda j: (COST[j[2]], j[0], j[1]))


_SETTLED_CACHE = {}


def settled_fibers(out_csv):
    """Fibers with a certified curve in out_csv (empty if it does not exist yet), cached by (mtime_ns, size)."""
    import os
    try:
        st = os.stat(out_csv)
    except FileNotFoundError:
        return set()
    sig = (st.st_mtime_ns, st.st_size)
    hit = _SETTLED_CACHE.get(out_csv)
    if hit is not None and hit[0] == sig:
        return hit[1]
    with open(out_csv, newline="") as f:
        res = {(int(r["m"]), int(r["n"])) for r in csv.DictReader(f) if r["certified"] == "True"}
    _SETTLED_CACHE[out_csv] = (sig, res)
    return res


def terms_needed(jobs, cache_path):
    """{job: B} for the second (longer) stage of certify, with conductors cached in cache_path."""
    import os
    known = {}
    if os.path.exists(cache_path):
        with open(cache_path, newline="") as f:
            known = {(int(r["m"]), int(r["n"]), r["curve"]): int(r["conductor"]) for r in csv.DictReader(f)}
    pari, new = None, []
    for job in jobs:
        if job not in known:
            pari = pari or new_pari()
            E = pari.ellminimalmodel(curve_for(pari, *job))
            known[job] = int(pari.ellglobalred(E)[0])
            new.append(job)
    if new:
        os.makedirs(os.path.dirname(os.path.abspath(cache_path)), exist_ok=True)
        with open(cache_path, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["m", "n", "curve", "conductor"])
            for j, N in sorted(known.items()):
                w.writerow([*j, N])
    return {j: terms_for(known[j], 1e-3) for j in jobs}


def skip_settled(jobs, out_csv):
    """Jobs whose fiber has no certified curve in out_csv yet (finished jobs are kept: run_resumable skips them)."""
    import os
    if not os.path.exists(out_csv):
        return jobs
    with open(out_csv, newline="") as f:
        rows = list(csv.DictReader(f))
    done = {(int(r["m"]), int(r["n"]), r["curve"]) for r in rows}
    settled = {(int(r["m"]), int(r["n"])) for r in rows if r["certified"] == "True"}
    kept = [j for j in jobs if j in done or (j[0], j[1]) not in settled]
    print(f"skip-settled: {len(jobs) - len(kept)} curves of {len(settled)} already certified fibers skipped")
    return kept


def read_open_fibers(path):
    """Read open (m, n) fibers from either an m,n CSV or a fiber_status.py CSV (m,n,settled_by)."""
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        return set()
    if "settled_by" in rows[0]:
        return {(int(r["m"]), int(r["n"])) for r in rows if not r["settled_by"].strip()}
    return {(int(r["m"]), int(r["n"])) for r in rows}


def filter_open(jobs, open_set, out_csv):
    """Keep finished jobs in out_csv and jobs whose fiber is in open_set."""
    import os
    done = set()
    if os.path.exists(out_csv):
        with open(out_csv, newline="") as f:
            done = {(int(r["m"]), int(r["n"]), r["curve"]) for r in csv.DictReader(f)}
    kept = [j for j in jobs if j in done or (j[0], j[1]) in open_set]
    print(f"open-filter: {len(jobs) - len(kept)} curves of already-settled fibers skipped")
    return kept


def _prescreen_one(item):
    j, effort, seconds = item
    from isogeny_rank import isogeny_rank_prescreen

    pari = new_pari()
    E = pari.ellminimalmodel(curve_for(pari, *j))
    lo, up = isogeny_rank_prescreen(pari, E, effort=effort, seconds=seconds)
    return j, lo, up


def prescreen_jobs(jobs, out_csv, effort=1, seconds=15, processes=1):
    """Drop unfinished jobs whose Q-isogeny class already proves rank >= 1 via ellisomat+ellrank.

    When ``processes > 1``, evaluates pending curves in parallel across a process pool so
    ``--prescreen`` uses the full ``--processes`` budget.
    """
    import os
    from concurrent.futures import ProcessPoolExecutor

    done = set()
    if os.path.exists(out_csv):
        with open(out_csv, newline="") as f:
            done = {(int(r["m"]), int(r["n"]), r["curve"]) for r in csv.DictReader(f)}
    pending = [j for j in jobs if j not in done]
    results = {}
    if processes > 1 and len(pending) > 1:
        with ProcessPoolExecutor(max_workers=processes) as ex:
            for idx, (j, lo, up) in enumerate(
                ex.map(_prescreen_one, [(j, effort, seconds) for j in pending]), 1
            ):
                results[j] = (lo, up)
                if idx % 100 == 0:
                    print(f"prescreen progress: {idx}/{len(pending)}", flush=True)
    else:
        for j in pending:
            _, lo, up = _prescreen_one((j, effort, seconds))
            results[j] = (lo, up)

    kept, skipped_pos, proved_zero = [], 0, 0
    for j in jobs:
        if j in done:
            kept.append(j)
            continue
        lo, up = results[j]
        if lo >= 1:
            skipped_pos += 1
            continue
        if up == 0:
            proved_zero += 1
        kept.append(j)
    print(f"prescreen (effort={effort}, processes={processes}): skipped {skipped_pos}/{len(pending)} "
          f"curves with proved rank >= 1 (L(E,1)=0), {proved_zero} proved rank 0, "
          f"{len(kept) - (len(jobs) - len(pending))} remaining", flush=True)
    return kept


def hold_machine_lock():
    """Refuse to start while another census run is active on this machine (fail fast).

    Two runs at once share the cores and the memory budget of neither knows about the other; on
    2026-12-23 that exhausted the machine's memory. The lock is released when the process ends."""
    import fcntl
    import os
    import tempfile
    path = os.path.join(os.environ.get("TMPDIR", tempfile.gettempdir()), "lcert_census.lock")
    f = open(path, "w")  # noqa: SIM115 - kept open for the life of the process
    try:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        raise SystemExit(f"another census run holds {path}; stop it first") from None
    f.write(str(os.getpid()))
    f.flush()
    return f


def main():
    import os
    ap = argparse.ArgumentParser(description="Certified L(E, 1) != 0 census via src/lcert.")
    ap.add_argument("jobs_csv")
    ap.add_argument("out_csv")
    ap.add_argument("--processes", type=int, default=0,
                    help="worker count (0 = auto from CPU and available RAM)")
    ap.add_argument("--apgen-workers", type=int, default=None,
                    help="apgen/sjgen chunk worker threads per curve (sets LCERT_WORKERS)")
    ap.add_argument("--skip-settled", action="store_true",
                    help="skip curves of fibers that already have a certified curve in out_csv "
                         "(saves time only; src/fiber_status.py decides what is excluded)")
    ap.add_argument("--open", dest="open_csv", default=None,
                    help="keep only fibers present in this open-fibers CSV (m,n) or fiber_status CSV (empty settled_by)")
    ap.add_argument("--prescreen", action="store_true",
                    help="run fast ellisomat+ellrank prescreen and skip curves with proved rank >= 1 (L(E,1)=0)")
    ap.add_argument("--prescreen-effort", type=int, default=1,
                    help="ellrank effort level for --prescreen (default: 1)")
    ap.add_argument("--cheapest-first", action="store_true",
                    help="run the curves needing the fewest terms first (order only)")
    ap.add_argument("--memory-gb", type=float, default=None,
                    help="start a job only while the running jobs' estimated memory fits")
    ap.add_argument("--deadline", type=int, default=None,
                    help="per-job deadline in seconds (passed to run_resumable)")
    ap.add_argument("--max-terms", type=int, default=None,
                    help="skip curves estimated to need more than this many terms")
    ap.add_argument("--plan", action="store_true",
                    help="print a bucketed term-tier histogram and peak RAM estimate, then exit")
    from fiber_curves import (
        add_curve_filter_args,
        add_run_control_args,
        apply_common_filters,
        default_processes,
        parse_args_with_config,
        run_control_kwargs,
    )
    add_curve_filter_args(ap)
    add_run_control_args(ap)
    args = parse_args_with_config(ap)
    procs = default_processes(args.processes)
    readonly = args.dry_run or args.plan
    if args.apgen_workers is not None and args.apgen_workers > 0:
        os.environ["LCERT_WORKERS"] = str(args.apgen_workers)
    lock = None if readonly else hold_machine_lock()  # noqa: F841 - held until the process ends
    if not readonly:
        build(), build_apgen()     # read and compile the C sources once, here: every job inherits this snapshot
    jobs = apply_common_filters(
        jobs_from(args.jobs_csv),
        m_range=args.m_range,
        only_curves=args.only_curves,
        exclude_curves=args.exclude_curves,
    )
    if args.open_csv:
        jobs = filter_open(jobs, read_open_fibers(args.open_csv), args.out_csv)
    if args.skip_settled:
        jobs = skip_settled(jobs, args.out_csv)
    if args.prescreen and not readonly:
        jobs = prescreen_jobs(
            jobs, args.out_csv, effort=args.prescreen_effort, processes=procs
        )
    weight = None
    if args.cheapest_first or args.memory_gb or args.max_terms is not None or args.plan:
        import json as _json
        import tempfile
        cache = os.path.join(os.environ.get("TMPDIR", tempfile.gettempdir()), "lcert_conductors.csv")
        terms = terms_needed(jobs, cache)
        if args.plan:
            done_keys = set()
            if os.path.exists(args.out_csv):
                with open(args.out_csv, newline="") as f:
                    done_keys = {(int(r["m"]), int(r["n"]), r["curve"]) for r in csv.DictReader(f)}
            pending = [j for j in jobs if j not in done_keys]
            tiers = [
                ("<=100M", 10**8),
                ("<=500M", 5 * 10**8),
                ("<=2B", 2 * 10**9),
                ("<=10B", 10**10),
                (">10B", float("inf")),
            ]
            lo_prev = -1
            tier_rows = []
            for label, hi in tiers:
                sub = [j for j in pending if lo_prev < terms[j] <= hi]
                peak_gb = round(max((0.4 + 1.1e-9 * min(terms[j], MAX_TERMS) for j in sub), default=0.0), 2)
                tier_rows.append({"tier": label, "curves": len(sub), "max_est_gb": peak_gb})
                lo_prev = hi
            if args.json_output:
                print(_json.dumps({
                    "plan": True,
                    "jobs": len(jobs),
                    "done": len(done_keys),
                    "pending": len(pending),
                    "tiers": tier_rows,
                }), flush=True)
            else:
                print(f"[plan] {len(jobs)} jobs ({len(done_keys)} done, {len(pending)} pending)")
                for tr in tier_rows:
                    print(f"  {tr['tier']:8s}  {tr['curves']:5d} curves  (max est {tr['max_est_gb']:.2f} GB/curve)")
            return
        if args.max_terms is not None:
            kept = [j for j in jobs if terms[j] <= args.max_terms]
            print(f"max-terms {args.max_terms}: kept {len(kept)}/{len(jobs)} curves", flush=True)
            jobs = kept
        if args.cheapest_first:
            jobs = sorted(jobs, key=lambda j: (terms[j], j))
        weight = lambda j: 0.4 + 1.1e-9 * min(terms[j], MAX_TERMS)   # GB: lcert.c tables + PARI
        if args.apgen_workers == 0 and jobs:
            cpus = os.cpu_count() or 1
            if args.memory_gb:
                max_wt = max(weight(j) for j in jobs[:procs])
                est_conc = max(1, min(procs, int(args.memory_gb // max(max_wt, 0.4))))
            else:
                est_conc = max(1, min(procs, len(jobs)))
            auto_w = max(1, cpus // est_conc)
            os.environ["LCERT_WORKERS"] = str(auto_w)
            print(f"auto LCERT_WORKERS={auto_w} (cores={cpus}, est_concurrent={est_conc})", flush=True)
    elif args.apgen_workers == 0 and jobs:
        cpus = os.cpu_count() or 1
        auto_w = max(1, cpus // max(1, min(procs, len(jobs))))
        os.environ["LCERT_WORKERS"] = str(auto_w)
        print(f"auto LCERT_WORKERS={auto_w} (cores={cpus})", flush=True)
    if args.limit is not None:
        jobs = jobs[:max(0, args.limit)]

    def skip(job):
        if args.skip_settled and (job[0], job[1]) in settled_fibers(args.out_csv):
            return "fiber already has a certified curve"
        return None

    run_resumable(
        jobs,
        ("m", "n", "curve"),
        work,
        args.out_csv,
        FIELDS,
        processes=procs,
        progress=10,
        skip=skip,
        weight=weight,
        capacity=args.memory_gb,
        deadline=args.deadline,
        **run_control_kwargs(args),
    )


if __name__ == "__main__":
    main()
