#!/usr/bin/env python3
"""Check the 121 fibers left undecided by R-013 that are absent from data/census/isogeny_rank_m101_150.csv."""
import csv
import json
import multiprocessing as mp
import sys
import time
from pathlib import Path

import cypari2

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
OUT = HERE / "r015-omitted-check.json"

sys.path.insert(0, str(ROOT / "src"))
import fiber_status  # noqa: E402
import isogeny_rank  # noqa: E402

_PARI = None


def _init():
    global _PARI
    _PARI = cypari2.Pari()
    _PARI.allocatemem(400 * 10**6, 2 * 10**9)


def build_pair_curve(pari, m, n, kind):
    U, V, W = m * m - n * n, 2 * m * n, m * m + n * n
    A, B = {"uv": (U, V), "uw": (U, W), "vw": (V, W)}[kind]
    r1, r2 = (A + B) ** 2, (A - B) ** 2
    return pari.ellminimalmodel(pari.ellinit([0, -(r1 + r2), 0, r1 * r2, 0]))


def build_e2b_curve(pari, m, n):
    U, V, W = m * m - n * n, 2 * m * n, m * m + n * n
    p, q, r = V * V * W * W, U * U * W * W, U * U * V * V
    return pari.ellinit([0, p + q + r, 0, p * q + p * r + q * r, p * q * r])


def _run_job(job):
    from cysignals.alarm import AlarmInterrupt, alarm, cancel_alarm
    m, n, curve = job
    E = build_e2b_curve(_PARI, m, n) if curve == "e2b" else build_pair_curve(_PARI, m, n, curve)
    iso = list(_PARI("(E)->apply(c->ellinit(c), ellisomat(E,,1)[1])")(E))
    ups = []
    for Ec in iso:
        _PARI.setrand(1)
        try:
            alarm(60)
            r = _PARI.ellrank(Ec, 0)
            cancel_alarm()
            ups.append(int(r[1]))
        except AlarmInterrupt:
            ups.append(-1)
    return {"m": m, "n": n, "curve": curve, "class_size": len(ups), "upper_bounds": ups, "rank0": 0 in ups}


def main():
    t0 = time.time()
    st = fiber_status.collect(
        101,
        150,
        e3_census=str(ROOT / "data/census/fiber_census_m101_150.json"),
        e3_lvalues=str(ROOT / "data/lvalues/e3_lvalues_ambiguous_m2_150.csv"),
        pair_census=str(ROOT / "data/census/pair_census_m101_150.csv"),
        e2_census=str(ROOT / "data/census/e2_census_undecided_m101_150.csv"),
    )
    open640 = sorted(mn for mn, v in st.items() if not v)
    cands = set(
        isogeny_rank.candidates(
            open640,
            str(ROOT / "data/census/pair_census_m101_150.csv"),
            str(ROOT / "data/census/e2_census_undecided_m101_150.csv"),
        )
    )
    with (ROOT / "data/census/isogeny_rank_m101_150.csv").open(newline="") as f:
        iso_rows = list(csv.DictReader(f))
    iso_set = {(int(r["m"]), int(r["n"]), r["curve"]) for r in iso_rows}
    iso_fibers = {(int(r["m"]), int(r["n"])) for r in iso_rows}
    missing_jobs = sorted(cands - iso_set)
    missing_fibers = sorted(set(open640) - iso_fibers)

    with (ROOT / "data/lvalues/lcert_m101_150.csv").open(newline="") as f:
        lcert_cert_fibers = {(int(r["m"]), int(r["n"])) for r in csv.DictReader(f) if r["certified"] == "True"}

    print(f"Testing {len(missing_jobs)} omitted R-015 candidate curves across {len(missing_fibers)} omitted fibers...", flush=True)
    with mp.Pool(2, initializer=_init) as pool:
        results = pool.map(_run_job, missing_jobs)

    pos_rows = [r for r in results if r["rank0"]]
    pos_fibers = sorted({(r["m"], r["n"]) for r in pos_rows})
    by_curve = {c: sum(1 for r in pos_rows if r["curve"] == c) for c in ("uv", "uw", "e2b")}

    summary = {
        "elapsed_seconds": round(time.time() - t0, 2),
        "r013_open_fibers": len(open640),
        "r015_csv_fibers": len(iso_fibers),
        "r015_csv_rows": len(iso_rows),
        "omitted_fibers": len(missing_fibers),
        "omitted_candidate_curves": len(missing_jobs),
        "all_omitted_fibers_in_r016_certified": set(missing_fibers).issubset(lcert_cert_fibers),
        "omitted_positive_rows": len(pos_rows),
        "omitted_positive_fibers": len(pos_fibers),
        "omitted_positive_by_curve": by_curve,
        "positive_rows_sample": pos_rows[:20],
        "positive_fibers": pos_fibers,
    }
    OUT.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in summary.items() if k not in ("positive_rows_sample", "positive_fibers")}, indent=2))


if __name__ == "__main__":
    main()
