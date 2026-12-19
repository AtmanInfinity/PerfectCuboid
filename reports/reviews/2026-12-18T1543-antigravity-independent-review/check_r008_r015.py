#!/usr/bin/env python3
"""Independent verification of R-008, R-009, R-012, R-013, and R-015.

Checks:
  - Exact enumeration of admissible fibers for m in [2,100], [101,150], [151,250]
  - R-008: all 359 E3 rank-0 exclusions (m <= 100) recomputed fresh via PARI ellrank/elltors;
           exact match with fiber_census_m2_100.json and e3_lvalues_rank0_by_descent_m2_150.csv
  - R-009: all 370 E3 rank-0 exclusions (101 <= m <= 150) recomputed fresh via PARI;
           exact match with fiber_census_m101_150.json and excluded_fibers_m101_150.csv
  - R-012: independent run of verify_certificates.py + fresh PARI ellrank/elltors on all 127 fibers
           (68 in 151..200, 59 in 201..250) + check 8125 = 127 + 7998 admissible fibers
  - R-013: exact disjoint counts (1052 E3 + 592 pair + 258 E_2b = 1902, 640 open);
           fresh PARI ellrank/elltors on ALL 592 additional pair exclusions and ALL 258 E_2b exclusions
           (including checking no E_2b torsion point has nonzero square X);
           independent check of e2b_isogeny_check_m101_150.csv
  - R-015: fresh PARI ellisomat + ellrank + torsion check on ALL 95 positive rows in
           isogeny_rank_m101_150.csv (92 additional fibers -> 1994 settled, 548 open),
           plus a random sample of 50 negative rows (seed 20261218)
"""
import csv
import json
import math
import multiprocessing as mp
import random
import subprocess
import sys
import time
from pathlib import Path

import cypari2

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
OUT = HERE / "r008-r015-check.json"


def admissible_fibers(m1, m2):
    return [
        (m, n)
        for m in range(m1, m2 + 1)
        for n in range(1, m)
        if math.gcd(m, n) == 1 and (m - n) % 2 == 1
    ]


def build_pair_curve(pari, m, n, kind):
    U, V, W = m * m - n * n, 2 * m * n, m * m + n * n
    A, B = {"uv": (U, V), "uw": (U, W), "vw": (V, W)}[kind]
    # Direct Weierstrass Jacobian y^2 = x(x - (A+B)^2)(x - (A-B)^2)
    r1 = (A + B) ** 2
    r2 = (A - B) ** 2
    E = pari.ellinit([0, -(r1 + r2), 0, r1 * r2, 0])
    return pari.ellminimalmodel(E)


def build_e2b_curve(pari, m, n):
    U, V, W = m * m - n * n, 2 * m * n, m * m + n * n
    p, q, r = V * V * W * W, U * U * W * W, U * U * V * V
    return pari.ellinit([0, p + q + r, 0, p * q + p * r + q * r, p * q * r])


def torsion_points_and_sq(pari, E):
    t = pari.elltors(E)
    order = int(t[0])
    pts = [[0]]
    for g, o in zip(list(t[2]), [int(x) for x in t[1]]):
        nxt = []
        for p in pts:
            cur = p
            for _ in range(o):
                nxt.append(cur)
                cur = pari.elladd(E, cur, g)
        pts = nxt
    sq = [str(P[0]) for P in pts if len(P) == 2 and P[0] != 0 and bool(pari.issquare(P[0]))]
    return order, sq


_PARI = None


def _init_worker():
    global _PARI
    _PARI = cypari2.Pari()
    _PARI.allocatemem(400 * 10**6, 2 * 10**9)


def _check_pair_job(job):
    m, n, kind = job
    E = build_pair_curve(_PARI, m, n, kind)
    _PARI.setrand(1)
    r = _PARI.ellrank(E, 0)
    tors = int(_PARI.elltors(E)[0])
    cond = int(_PARI.ellglobalred(E)[0])
    return (m, n, kind, tors, int(r[0]), int(r[1]), cond)


def _check_e2b_job(job):
    m, n = job
    E = build_e2b_curve(_PARI, m, n)
    _PARI.setrand(1)
    r = _PARI.ellrank(E, 0)
    order, sq = torsion_points_and_sq(_PARI, E)
    cond = int(_PARI.ellglobalred(E)[0])
    return (m, n, order, int(r[0]), int(r[1]), cond, sq)


def _check_iso_job(job):
    m, n, kind = job
    if kind == "e2b":
        E = build_e2b_curve(_PARI, m, n)
        order, sq = torsion_points_and_sq(_PARI, E)
        tors_ok = (order == 16 and not sq)
    else:
        E = build_pair_curve(_PARI, m, n, kind)
        order = int(_PARI.elltors(E)[0])
        tors_ok = (order == 4)
    iso = list(_PARI("(E)->apply(c->ellinit(c), ellisomat(E,,1)[1])")(E))
    ups = []
    for Ec in iso:
        _PARI.setrand(1)
        r = _PARI.ellrank(Ec, 0)
        ups.append(int(r[1]))
    return (m, n, kind, tors_ok, len(iso), ups, 0 in ups)


def main():
    t0 = time.time()
    out = {}

    # 1. Admissible fiber counts
    f_2_100 = admissible_fibers(2, 100)
    f_101_150 = admissible_fibers(101, 150)
    f_151_250 = admissible_fibers(151, 250)
    out["fiber_counts"] = {
        "m2_100": len(f_2_100),
        "m101_150": len(f_101_150),
        "m151_250": len(f_151_250),
    }
    assert len(f_2_100) == 2040
    assert len(f_101_150) == 2542
    assert len(f_151_250) == 8125

    # 2. Load census files
    c_2_100 = json.loads((ROOT / "data/census/fiber_census_m2_100.json").read_text())
    c_101_150 = json.loads((ROOT / "data/census/fiber_census_m101_150.json").read_text())
    assert set(c_2_100.keys()) == {f"{m},{n}" for m, n in f_2_100}
    assert set(c_101_150.keys()) == {f"{m},{n}" for m, n in f_101_150}

    r008_fibers = sorted(
        tuple(map(int, k.split(",")))
        for k, (t, lo, up, _) in c_2_100.items()
        if t == 4 and lo == 0 and up == 0
    )
    r009_fibers = sorted(
        tuple(map(int, k.split(",")))
        for k, (t, lo, up, _) in c_101_150.items()
        if t == 4 and lo == 0 and up == 0
    )
    r010_ambig = sorted(
        tuple(map(int, k.split(",")))
        for k, (t, lo, up, _) in c_2_100.items()
        if t == 4 and lo == 0 and up > 0
    )
    r011_ambig = sorted(
        tuple(map(int, k.split(",")))
        for k, (t, lo, up, _) in c_101_150.items()
        if t == 4 and lo == 0 and up > 0
    )
    assert len(r008_fibers) == 359
    assert len(r009_fibers) == 370
    assert len(r010_ambig) == 524
    assert len(r011_ambig) == 831

    # Check excluded_fibers_m101_150.csv matches r009_fibers
    with (ROOT / "data/census/excluded_fibers_m101_150.csv").open(newline="") as f:
        excl_csv = sorted((int(r["m"]), int(r["n"])) for r in csv.DictReader(f))
    assert excl_csv == r009_fibers

    # Check e3_lvalues_rank0_by_descent_m2_150.csv matches r008 + r009
    with (ROOT / "data/lvalues/e3_lvalues_rank0_by_descent_m2_150.csv").open(newline="") as f:
        rk0_lvals = list(csv.DictReader(f))
    rk0_set = sorted((int(r["m"]), int(r["n"])) for r in rk0_lvals)
    assert rk0_set == sorted(r008_fibers + r009_fibers)
    assert all(r["L1_zero"] == "False" for r in rk0_lvals)
    min_abs_l = min(abs(float(r["L1"])) for r in rk0_lvals)

    # Check e3_lvalues_ambiguous_m2_150.csv matches r010_ambig + r011_ambig
    with (ROOT / "data/lvalues/e3_lvalues_ambiguous_m2_150.csv").open(newline="") as f:
        amb_rows = list(csv.DictReader(f))
    amb_100 = [r for r in amb_rows if int(r["m"]) <= 100]
    amb_150 = [r for r in amb_rows if int(r["m"]) > 100]
    assert sorted((int(r["m"]), int(r["n"])) for r in amb_100) == r010_ambig
    assert sorted((int(r["m"]), int(r["n"])) for r in amb_150) == r011_ambig
    r010_nz = sorted((int(r["m"]), int(r["n"])) for r in amb_100 if r["L1_zero"] == "False")
    r011_nz = sorted((int(r["m"]), int(r["n"])) for r in amb_150 if r["L1_zero"] == "False")
    assert len(r010_nz) == 468
    assert len(r011_nz) == 682

    # 3. Load R-012 certificates and run shipped verifier
    verif_script = ROOT / "reports/reviews/2026-12-17-chatgpt-abc-and-descent/descent/verify_certificates.py"
    c151 = ROOT / "reports/reviews/2026-12-17-chatgpt-abc-and-descent/descent/screen_m151_200_certificates.json"
    c201 = ROOT / "reports/reviews/2026-12-17-chatgpt-abc-and-descent/descent/screen_m201_250_certificates.json"
    verif_proc = subprocess.run([sys.executable, str(verif_script), str(c151), str(c201)],
                                capture_output=True, text=True, check=True)
    certs_151 = json.loads(c151.read_text())
    certs_201 = json.loads(c201.read_text())
    r012_fibers = sorted((c["m"], c["n"]) for c in certs_151 + certs_201)
    assert len(certs_151) == 68 and len(certs_201) == 59 and len(r012_fibers) == 127
    assert len(set(r012_fibers)) == 127
    assert set(r012_fibers).issubset(set(f_151_250))

    # 4. R-013 disjoint breakdown
    e3_settled_101_150 = set(r009_fibers) | set(r011_nz)
    assert len(e3_settled_101_150) == 1052

    with (ROOT / "data/census/pair_census_m101_150.csv").open(newline="") as f:
        pair_rows = list(csv.DictReader(f))
    assert len(pair_rows) == 2542
    pair_excl_jobs = []
    pair_new_fibers = set()
    for r in pair_rows:
        mn = (int(r["m"]), int(r["n"]))
        ex = r["excluded_by"].split()
        # Check vw reproduces r009 exactly
        if mn in set(r009_fibers):
            assert "vw" in ex, f"vw missing on {mn}"
        else:
            assert "vw" not in ex, f"unexpected vw on {mn}"
        if mn not in e3_settled_101_150 and ex:
            pair_new_fibers.add(mn)
            for p in ex:
                pair_excl_jobs.append((mn[0], mn[1], p))
    assert len(pair_new_fibers) == 592

    with (ROOT / "data/census/e2_census_undecided_m101_150.csv").open(newline="") as f:
        e2_rows = list(csv.DictReader(f))
    e2_new_fibers = set()
    for r in e2_rows:
        mn = (int(r["m"]), int(r["n"]))
        assert int(r["e2b_torsion"]) == 16
        assert r["e2b_square_torsion_x"] == ""
        assert int(r["e2a_torsion"]) == 4
        if "e2b" in r["excluded_by"].split() and mn not in e3_settled_101_150 and mn not in pair_new_fibers:
            e2_new_fibers.add(mn)
    assert len(e2_new_fibers) == 258
    r013_settled = e3_settled_101_150 | pair_new_fibers | e2_new_fibers
    assert len(r013_settled) == 1902
    r013_open = set(f_101_150) - r013_settled
    assert len(r013_open) == 640

    # Check e2b_isogeny_check_m101_150.csv
    with (ROOT / "data/census/e2b_isogeny_check_m101_150.csv").open(newline="") as f:
        e2b_iso_rows = list(csv.DictReader(f))
    e2b_iso_confirmed = sum(
        1 for r in e2b_iso_rows if "0" in (r["iso1_upper"], r["iso2_upper"], r["iso3_upper"])
    )
    assert len(e2b_iso_rows) == 258 and e2b_iso_confirmed == 191

    # 5. R-015 positive rows and sample of negative rows
    with (ROOT / "data/census/isogeny_rank_m101_150.csv").open(newline="") as f:
        iso_rows = list(csv.DictReader(f))
    iso_pos_rows = [r for r in iso_rows if r["rank0"] == "True"]
    iso_neg_rows = [r for r in iso_rows if r["rank0"] == "False"]
    iso_pos_fibers = {(int(r["m"]), int(r["n"])) for r in iso_pos_rows}
    iso_new_fibers = iso_pos_fibers - r013_settled
    assert len(iso_pos_rows) == 95
    assert len(iso_new_fibers) == 92
    r015_settled = r013_settled | iso_new_fibers
    assert len(r015_settled) == 1994
    assert len(set(f_101_150) - r015_settled) == 548

    rng = random.Random(20261218)
    iso_neg_sample = rng.sample(iso_neg_rows, 50)

    # 6. Parallel PARI verification across 4 workers
    print(f"Starting parallel PARI checks: "
          f"R-008={len(r008_fibers)}, R-009={len(r009_fibers)}, R-012={len(r012_fibers)}, "
          f"R-013_pair={len(pair_excl_jobs)}, R-013_e2b={len(e2_new_fibers)}, "
          f"R-015_pos={len(iso_pos_rows)}, R-015_neg_sample={len(iso_neg_sample)}", flush=True)

    with mp.Pool(4, initializer=_init_worker) as pool:
        # R-008
        r008_res = pool.map(_check_pair_job, [(m, n, "vw") for m, n in r008_fibers])
        r008_ok = all(t == 4 and lo == 0 and up == 0 and cond == c_2_100[f"{m},{n}"][3]
                      for m, n, _, t, lo, up, cond in r008_res)
        print(f"R-008 done ({time.time()-t0:.1f}s): ok={r008_ok}", flush=True)

        # R-009
        r009_res = pool.map(_check_pair_job, [(m, n, "vw") for m, n in r009_fibers])
        r009_ok = all(t == 4 and lo == 0 and up == 0 and cond == c_101_150[f"{m},{n}"][3]
                      for m, n, _, t, lo, up, cond in r009_res)
        print(f"R-009 done ({time.time()-t0:.1f}s): ok={r009_ok}", flush=True)

        # R-012
        r012_res = pool.map(_check_pair_job, [(m, n, "vw") for m, n in r012_fibers])
        r012_ok = all(t == 4 and lo == 0 and up == 0 for _, _, _, t, lo, up, _ in r012_res)
        print(f"R-012 done ({time.time()-t0:.1f}s): ok={r012_ok}", flush=True)

        # R-013 pair exclusions
        r013_pair_res = pool.map(_check_pair_job, pair_excl_jobs)
        r013_pair_ok = all(t == 4 and up == 0 for _, _, _, t, _, up, _ in r013_pair_res)
        r013_pair_fibers_confirmed = {(m, n) for m, n, _, t, _, up, _ in r013_pair_res if t == 4 and up == 0}
        print(f"R-013 pair done ({time.time()-t0:.1f}s): ok={r013_pair_ok} fibers={len(r013_pair_fibers_confirmed)}", flush=True)

        # R-013 E_2b exclusions
        r013_e2b_res = pool.map(_check_e2b_job, sorted(e2_new_fibers))
        r013_e2b_ok = all(order == 16 and up == 0 and not sq for _, _, order, _, up, _, sq in r013_e2b_res)
        print(f"R-013 E_2b done ({time.time()-t0:.1f}s): ok={r013_e2b_ok} fibers={len(r013_e2b_res)}", flush=True)

        # R-015 positive rows
        r015_pos_jobs = [(int(r["m"]), int(r["n"]), r["curve"]) for r in iso_pos_rows]
        r015_pos_res = pool.map(_check_iso_job, r015_pos_jobs)
        r015_pos_ok = True
        r015_pos_mismatches = []
        for rec, (m, n, kind, tors_ok, csize, ups, rk0) in zip(iso_pos_rows, r015_pos_res):
            exp_size = int(rec["class_size"])
            if not (tors_ok and rk0 and csize == exp_size):
                r015_pos_ok = False
                r015_pos_mismatches.append((m, n, kind, tors_ok, csize, exp_size, ups))
        print(f"R-015 pos done ({time.time()-t0:.1f}s): ok={r015_pos_ok} ({len(r015_pos_res)} rows)", flush=True)

        # R-015 negative sample
        r015_neg_jobs = [(int(r["m"]), int(r["n"]), r["curve"]) for r in iso_neg_sample]
        r015_neg_res = pool.map(_check_iso_job, r015_neg_jobs)
        r015_neg_match = sum(
            1
            for rec, (_, _, _, _, csize, _, rk0) in zip(iso_neg_sample, r015_neg_res)
            if (not rk0) and csize == int(rec["class_size"])
        )
        print(f"R-015 neg sample done ({time.time()-t0:.1f}s): {r015_neg_match}/{len(iso_neg_sample)} match", flush=True)

    # Also verify src/fiber_status.py reproduces exact counts for R-013, R-015, R-016
    sys.path.insert(0, str(ROOT / "src"))
    import fiber_status
    base_kwargs = dict(
        e3_census=str(ROOT / "data/census/fiber_census_m101_150.json"),
        e3_lvalues=str(ROOT / "data/lvalues/e3_lvalues_ambiguous_m2_150.csv"),
        pair_census=str(ROOT / "data/census/pair_census_m101_150.csv"),
        e2_census=str(ROOT / "data/census/e2_census_undecided_m101_150.csv"),
    )
    s_r013 = fiber_status.summary(fiber_status.collect(101, 150, **base_kwargs))
    s_r015 = fiber_status.summary(
        fiber_status.collect(101, 150, **base_kwargs, isogeny_rank=[str(ROOT / "data/census/isogeny_rank_m101_150.csv")])
    )
    s_r016 = fiber_status.summary(
        fiber_status.collect(
            101,
            150,
            **base_kwargs,
            isogeny_rank=[str(ROOT / "data/census/isogeny_rank_m101_150.csv")],
            lcert=[str(ROOT / "data/lvalues/lcert_m101_150.csv")],
        )
    )

    out.update({
        "elapsed_seconds": round(time.time() - t0, 2),
        "r008": {
            "count": len(r008_fibers),
            "all_pari_confirmed": r008_ok,
            "ambiguous_count": len(r010_ambig),
            "rank0_lvalues_min_abs": min_abs_l,
        },
        "r009": {
            "count": len(r009_fibers),
            "all_pari_confirmed": r009_ok,
            "ambiguous_count": len(r011_ambig),
            "excluded_csv_matches": excl_csv == r009_fibers,
        },
        "r012": {
            "count_151_200": len(certs_151),
            "count_201_250": len(certs_201),
            "total": len(r012_fibers),
            "undecided": len(f_151_250) - len(r012_fibers),
            "shipped_verifier_stdout": verif_proc.stdout.strip().splitlines(),
            "all_pari_confirmed": r012_ok,
        },
        "r013": {
            "e3_total": len(e3_settled_101_150),
            "pair_additional_fibers": len(pair_new_fibers),
            "pair_exclusion_curves_checked": len(pair_excl_jobs),
            "all_pair_pari_confirmed": r013_pair_ok,
            "e2b_additional_fibers": len(e2_new_fibers),
            "all_e2b_pari_confirmed": r013_e2b_ok,
            "e2b_isogeny_check_confirmed": e2b_iso_confirmed,
            "total_excluded": len(r013_settled),
            "open": len(r013_open),
            "fiber_status_summary": s_r013,
        },
        "r015": {
            "total_rows_in_csv": len(iso_rows),
            "positive_rows": len(iso_pos_rows),
            "additional_fibers": len(iso_new_fibers),
            "all_positive_confirmed": r015_pos_ok,
            "positive_mismatches": r015_pos_mismatches,
            "negative_sample_size": len(iso_neg_sample),
            "negative_sample_matches": r015_neg_match,
            "total_excluded": len(r015_settled),
            "open": len(f_101_150) - len(r015_settled),
            "fiber_status_summary": s_r015,
        },
        "r016_fiber_status_summary": s_r016,
    })

    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print("Wrote", OUT)
    assert r008_ok and r009_ok and r012_ok and r013_pair_ok and r013_e2b_ok and r015_pos_ok
    assert s_r013 == {"fibers": 2542, "settled": 1902, "open": 640}
    assert s_r015 == {"fibers": 2542, "settled": 1994, "open": 548}
    assert s_r016 == {"fibers": 2542, "settled": 2119, "open": 423}
    print("ALL R-008..R-015 CHECKS PASSED!")


if __name__ == "__main__":
    main()
