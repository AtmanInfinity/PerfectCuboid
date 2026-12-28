"""Higher 2-power isogeny descent (Magma) on curves whose rank 2-descent leaves at "0 or 2".

PARI's ellrank combines 2-descent with the 2-part of the Cassels pairing, and by its documentation it
cannot decide the rank when the Tate-Shafarevich group has elements of order 4. Fisher's higher
descents on curves with a rational 2-torsion point [fisher2015] can, and Magma implements them as
TwoPowerIsogenyDescentRankBound(E, P) [bosma1997]. This script sends one curve per request to the free
Magma online calculator (https://magma-maths.org/calc/, limit 300 s per run), once from each rational
2-torsion point P, and keeps the smallest bound. It also records the curve's rational torsion
(PARI), since an exclusion needs both rank 0 and the torsion order the argument requires. A bound of 0 proves rank 0, given Magma's
correctness: Magma is closed source, so a result from this script alone is CONDITIONAL until a
second system confirms it (docs/conventions/code.md).

    PYTHONPATH=src python3 src/magma_descent.py JOBS.csv OUT.csv [--processes 2]

JOBS.csv has columns m, n, curve (curve as in src/open_invariants.py). OUT.csv gets one summary row
per curve; OUT.jsonl keeps each request's exact Magma input and the calculator's full reply.
Resumable (src/fiber_curves.run_resumable).
"""
import argparse
import csv
import fcntl
import hashlib
import json
import os
import re
import tempfile
import urllib.request

from fiber_curves import new_pari, run_resumable
from open_invariants import CURVES, REQUIRED_TORSION
from open_invariants import curve as build_curve

API = "https://calculator.magma-maths.org/execute"
FIELDS = ["m", "n", "curve", "a_invariants", "torsion", "required_torsion", "magma_version", "bounds", "rank_bound", "magma_seconds",
          "reply_sha256", "status"]
LINE = re.compile(r"^point (\S.*\S) bound (\d+) cpu ([0-9.]+)$")


def magma_code(a):
    """Magma input: the bound from each non-zero rational 2-torsion point, with a fixed seed."""
    return (
        "SetSeed(1);\n"
        f"E:=EllipticCurve({list(a)});\n"
        "A,f:=TwoTorsionSubgroup(E);\n"
        "for g in A do if g ne A!0 then P:=f(g); t:=Cputime(); b:=TwoPowerIsogenyDescentRankBound(E,P); "
        'print "point", P, "bound", b, "cpu", Cputime(t); end if; end for;'
    )


def call_magma(code, timeout=330):
    """One request to the calculator. A lock file (MAGMA_LOCK, default in the temp directory) keeps
    to one job at a time across every process on this machine, as the calculator's terms ask."""
    body = json.dumps({"code": "SetColumns(0);\n" + code}).encode()
    req = urllib.request.Request(API, data=body, headers={"Content-Type": "application/json"})
    with open(os.environ.get("MAGMA_LOCK", os.path.join(tempfile.gettempdir(), "magma_calculator.lock")), "a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read()


def parse(reply, expected=3):
    """List of (point, bound) from the calculator's stdout; raises if the run did not finish.
    `expected` is the number of non-zero rational 2-torsion points (3 for full 2-torsion)."""
    data = json.loads(reply)
    if not data.get("success"):
        raise RuntimeError(f"Magma run failed: {data.get('error')}")
    found = [LINE.match(s.strip()) for s in data["stdout"].splitlines()]
    out = [(m.group(1), int(m.group(2))) for m in found if m]
    if len(out) != expected:
        raise RuntimeError(f"expected {expected} bounds, got {len(out)}")
    return data, out


def work(job, archive):
    m, n, name = job
    pari = new_pari()
    E = build_curve(pari, m, n, name)
    a = [int(x) for x in E[:5]]
    torsion = int(pari.elltors(E)[0])
    code = magma_code(a)
    reply = call_magma(code)
    with open(archive, "a") as f:
        f.write(json.dumps({"m": m, "n": n, "curve": name, "input": code, "reply": reply.decode()}) + "\n")
    data, bounds = parse(reply)
    return {
        "m": m, "n": n, "curve": name, "a_invariants": " ".join(map(str, a)),
        "torsion": torsion, "required_torsion": REQUIRED_TORSION[name],
        "magma_version": data["magma"]["version"], "bounds": " ".join(str(b) for _, b in bounds),
        "rank_bound": min(b for _, b in bounds), "magma_seconds": data["magma"]["time_sec"],
        "reply_sha256": hashlib.sha256(reply).hexdigest(), "status": "ok",
    }


def main():
    from functools import partial

    from fiber_curves import (
        add_curve_filter_args,
        add_run_control_args,
        apply_common_filters,
        default_processes,
        parse_args_with_config,
        run_control_kwargs,
    )

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("jobs_csv")
    ap.add_argument("out_csv")
    ap.add_argument("--processes", type=int, default=0,
                    help="worker count (0 = auto from CPU and available RAM)")
    ap.add_argument("--deadline", type=int, default=360,
                    help="per-job deadline in seconds (default: 360)")
    add_curve_filter_args(ap)
    add_run_control_args(ap)
    args = parse_args_with_config(ap)
    with open(args.jobs_csv, newline="") as f:
        jobs = [(int(r["m"]), int(r["n"]), r["curve"]) for r in csv.DictReader(f)]
    bad = [j for j in jobs if j[2] not in CURVES]
    if bad:
        raise ValueError(f"unknown curve in jobs list: {bad[:3]}")
    jobs = apply_common_filters(
        jobs, m_range=args.m_range,
        only_curves=args.only_curves, exclude_curves=args.exclude_curves, limit=args.limit,
    )
    archive = args.out_csv.removesuffix(".csv") + ".jsonl"

    def on_fail(job, outcome):
        return {"m": job[0], "n": job[1], "curve": job[2], "status": outcome}

    run_resumable(jobs, ("m", "n", "curve"), partial(work, archive=archive), args.out_csv, FIELDS,
                  processes=default_processes(args.processes), progress=5,
                  deadline=args.deadline, on_timeout=on_fail,
                  **run_control_kwargs(args, default_fail_fast=3))


if __name__ == "__main__":
    main()
