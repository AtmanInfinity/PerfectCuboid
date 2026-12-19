#!/usr/bin/env python3
"""Independent directed-interval verification of R-010, R-011, and R-016 (resumable, phased).

Uses independent_lcert.c (hardware FE_UPWARD/FE_DOWNWARD long double interval arithmetic)
together with 100-digit mpmath bounds for q = exp(-2*pi/sqrt(N)) and the tail 4*q_hi^(B+1)/(1-q_hi).

Phases:
  init       11a1 self-test, 50-digit mpmath.iv cross-check (10 curves), pure-Python a_p point
             counting (20 curves), and full R-016 triage pool reconstruction.
  e3         All 1,150 rows of data/lvalues/e3_lcert_m2_150.csv (resumable -> lvalues-e3.jsonl).
  zeros      All 205 numerical-zero E3 rows of data/lvalues/e3_lvalues_ambiguous_m2_150.csv.
  r016-small All R-016 rows with B <= 35,000,000 (123 cert uw, 1 cert uv, 62 vw, 23 uw, small uv).
  r016-uv    All 9 large certified E_UV rows (B > 35,000,000) in R-016 (resumable -> lvalues-r016.jsonl).
  finalize   Validate every assertion across all phases and write lvalues-check.json.
"""
import argparse
import csv
import json
import math
import multiprocessing as mp
import subprocess
import sys
import time
from fractions import Fraction
from pathlib import Path

import cypari2
import mpmath as mpmath

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
BIN = Path("/tmp/ind_lcert")
INIT_JSON = HERE / "lvalues-init.json"
E3_JSONL = HERE / "lvalues-e3.jsonl"
ZEROS_JSONL = HERE / "lvalues-zeros.jsonl"
R016_JSONL = HERE / "lvalues-r016.jsonl"
OUT = HERE / "lvalues-check.json"


def build_bin():
    src = HERE / "independent_lcert.c"
    subprocess.run(["gcc", "-O2", "-frounding-math", "-o", str(BIN), str(src), "-lm"], check=True)
    return str(BIN)


def mp_qd_and_tail(N: int, B: int):
    """Independent 100-digit mpmath computation of Qd = floor(q*2^63) and rigorous tail upper bound."""
    with mpmath.workdps(100):
        q = mpmath.exp(-2 * mpmath.pi / mpmath.sqrt(N))
        scaled = q * (1 << 63)
        Qd = int(mpmath.floor(scaled))
        frac_part = scaled - Qd
        assert frac_part > mpmath.mpf("1e-50") and (1 - frac_part) > mpmath.mpf("1e-50"), (N, frac_part)
        qh = mpmath.mpf(Qd + 1) / mpmath.mpf(1 << 63)
        tail = 4 * mpmath.power(qh, B + 1) / (1 - qh)
        tail_up = float(tail * (1 + mpmath.mpf("1e-30")))
        tail_frac = Fraction(int(mpmath.ceil(tail * (10**40))) + 1, 10**40)
    return Qd, tail_up, tail_frac


def build_pair_curve(pari, m, n, kind):
    U, V, W = m * m - n * n, 2 * m * n, m * m + n * n
    A, B = {"uv": (U, V), "uw": (U, W), "vw": (V, W)}[kind]
    r1 = (A + B) ** 2
    r2 = (A - B) ** 2
    return pari.ellminimalmodel(pari.ellinit([0, -(r1 + r2), 0, r1 * r2, 0]))


_PARI = None


def _init_worker():
    global _PARI
    _PARI = cypari2.Pari()
    _PARI.allocatemem(400 * 10**6, 2 * 10**9)


def _eval_lcert_row(row):
    m, n, curve = int(row["m"]), int(row["n"]), row["curve"]
    B = int(row["terms"])
    exp_N = int(row["conductor"])
    exp_cert = row["certified"] == "True"
    S_repo = float(row["S"])
    T_repo = float(row["tail_bound"])
    R_repo = float(row["round_bound"])

    E = build_pair_curve(_PARI, m, n, curve)
    N = int(_PARI.ellglobalred(E)[0])
    rootno = int(_PARI.ellrootno(E))
    tors = int(_PARI.elltors(E)[0])
    assert N == exp_N, f"conductor mismatch {(m,n,curve)}: {N} vs {exp_N}"
    assert rootno == 1, f"rootno != 1 on {(m,n,curve)}: {rootno}"
    assert tors == 4, f"tors != 4 on {(m,n,curve)}: {tors}"

    Qd, tail_up, tail_frac = mp_qd_and_tail(N, B)
    aps = _PARI("(E,B)->my(v=vectorsmall(primepi(B)),i=0); forprime(p=2,B,v[i++]=ellap(E,p)); v")(E, B)
    inp = f"{N} {B} {len(aps)} {Qd}\n" + " ".join(str(int(x)) for x in aps) + "\n"
    proc = subprocess.run([str(BIN)], input=inp, capture_output=True, text=True, check=True)
    vals = dict(line.split(" ", 1) for line in proc.stdout.strip().splitlines())
    s_lo = Fraction(vals["S_LO"])
    s_hi = Fraction(vals["S_HI"])
    L_lo = s_lo - tail_frac
    L_hi = s_hi + tail_frac
    ind_cert = (L_lo > 0) or (L_hi < 0)

    s_repo_f = Fraction(row["S"])
    r_repo_f = Fraction(row["round_bound"])
    t_repo_f = Fraction(row["tail_bound"])
    partial_consistent = (s_lo - r_repo_f <= s_repo_f <= s_hi + r_repo_f)
    ulp53 = Fraction(abs(S_repo)) * Fraction(1, 2**52)
    partial_consistent_with_f64 = (s_lo - r_repo_f - ulp53 <= s_repo_f <= s_hi + r_repo_f + ulp53)
    repo_lo = s_repo_f - t_repo_f - r_repo_f
    repo_hi = s_repo_f + t_repo_f + r_repo_f
    intervals_overlap = max(L_lo, repo_lo) <= min(L_hi, repo_hi)

    width = float(s_hi - s_lo)
    margin = float(L_lo) if L_lo > 0 else (float(-L_hi) if L_hi < 0 else 0.0)
    return {
        "m": m,
        "n": n,
        "curve": curve,
        "N": N,
        "B": B,
        "exp_cert": exp_cert,
        "ind_cert": ind_cert,
        "partial_consistent": partial_consistent,
        "partial_consistent_with_f64": partial_consistent_with_f64,
        "intervals_overlap": intervals_overlap,
        "S_repo": S_repo,
        "S_lo": float(s_lo),
        "S_hi": float(s_hi),
        "tail_ind": tail_up,
        "tail_repo": T_repo,
        "round_repo": R_repo,
        "interval_width": width,
        "margin": margin,
    }


def _eval_zero_row(row):
    m, n = int(row["m"]), int(row["n"])
    E = build_pair_curve(_PARI, m, n, "vw")
    N = int(_PARI.ellglobalred(E)[0])
    rn = int(_PARI.ellrootno(E))
    _PARI.set_real_precision(38)
    L1 = abs(float(_PARI.ellL1(E)))
    return {"m": m, "n": n, "N": N, "rootno": rn, "abs_L1": L1, "below_1e_20": L1 < 1e-20}


def load_done_keys(jsonl_path: Path):
    done = {}
    if jsonl_path.exists():
        for ln in jsonl_path.read_text(encoding="utf-8").splitlines():
            if not ln.strip():
                continue
            rec = json.loads(ln)
            key = (rec["m"], rec["n"], rec.get("curve", "vw"))
            done[key] = rec
    return done


def run_resumable_pool(rows, jsonl_path: Path, worker_fn, workers: int, progress_every: int = 50):
    done = load_done_keys(jsonl_path)
    todo = [r for r in rows if (int(r["m"]), int(r["n"]), r.get("curve", "vw")) not in done]
    print(f"{jsonl_path.name}: total={len(rows)} already_done={len(rows)-len(todo)} todo={len(todo)}", flush=True)
    if not todo:
        return
    t0 = time.time()
    n_done = 0
    with jsonl_path.open("a", encoding="utf-8") as f, mp.Pool(workers, initializer=_init_worker) as pool:
        for res in pool.imap_unordered(worker_fn, todo, chunksize=1):
            f.write(json.dumps(res) + "\n")
            f.flush()
            n_done += 1
            if n_done % progress_every == 0 or n_done == len(todo):
                print(f"  {jsonl_path.name}: {n_done}/{len(todo)} done ({time.time()-t0:.1f}s) last=({res['m']},{res['n']},{res.get('curve','vw')})", flush=True)


def check_ap_point_counting(pari, curves):
    primes = [p for p in range(2, 201) if all(p % d for d in range(2, math.isqrt(p) + 1))]
    checked_pairs = 0
    mismatches = 0
    for m, n, kind in curves:
        E = build_pair_curve(pari, m, n, kind)
        a1, a2, a3, a4, a6 = [int(E[i]) for i in range(5)]
        disc = int(E[11])
        for p in primes:
            if disc % p == 0:
                continue
            pts = 1
            if p == 2:
                for x in range(2):
                    rhs = (x**3 + a2 * x**2 + a4 * x + a6) % 2
                    for y in range(2):
                        if (y * y + (a1 * x + a3) * y) % 2 == rhs:
                            pts += 1
            else:
                for x in range(p):
                    rhs = (4 * (x**3 + a2 * x**2 + a4 * x + a6) + (a1 * x + a3) ** 2) % p
                    if rhs == 0:
                        pts += 1
                    elif pow(rhs, (p - 1) // 2, p) == 1:
                        pts += 2
            ap_py = p + 1 - pts
            ap_pari = int(pari.ellap(E, p))
            checked_pairs += 1
            if ap_py != ap_pari:
                mismatches += 1
    return {"curves": len(curves), "good_prime_checks": checked_pairs, "mismatches": mismatches}


def check_mpmath_iv_crosscheck(pari, rows):
    ok = 0
    with mpmath.workdps(50):
        for row in rows:
            m, n, curve = int(row["m"]), int(row["n"]), row["curve"]
            B = int(row["terms"])
            E = build_pair_curve(pari, m, n, curve)
            N = int(pari.ellglobalred(E)[0])
            an = [int(x) for x in pari.ellan(E, B)]
            mpmath.iv.dps = 50
            q_iv = mpmath.iv.exp(-2 * mpmath.iv.pi / mpmath.iv.sqrt(N))
            s_iv = mpmath.iv.mpf(0)
            qn = mpmath.iv.mpf(1)
            for k in range(1, B + 1):
                qn *= q_iv
                if an[k - 1]:
                    s_iv += (2 * an[k - 1] / mpmath.iv.mpf(k)) * qn
            Qd, _, _ = mp_qd_and_tail(N, B)
            aps = pari("(E,B)->my(v=vectorsmall(primepi(B)),i=0); forprime(p=2,B,v[i++]=ellap(E,p)); v")(E, B)
            inp = f"{N} {B} {len(aps)} {Qd}\n" + " ".join(str(int(x)) for x in aps) + "\n"
            proc = subprocess.run([str(BIN)], input=inp, capture_output=True, text=True, check=True)
            vals = dict(line.split(" ", 1) for line in proc.stdout.strip().splitlines())
            s_lo_c = mpmath.mpf(vals["S_LO"])
            s_hi_c = mpmath.mpf(vals["S_HI"])
            iv_lo = mpmath.mpf(s_iv.a)
            iv_hi = mpmath.mpf(s_iv.b)
            assert s_lo_c <= iv_lo and iv_hi <= s_hi_c, (m, n, s_lo_c, iv_lo, iv_hi, s_hi_c)
            ok += 1
    return {"checked": ok, "all_contained": ok == len(rows)}


def check_r016_triage(pari):
    sys.path.insert(0, str(ROOT / "src"))
    import fiber_status
    st = fiber_status.collect(
        101,
        150,
        e3_census=str(ROOT / "data/census/fiber_census_m101_150.json"),
        e3_lvalues=str(ROOT / "data/lvalues/e3_lvalues_ambiguous_m2_150.csv"),
        pair_census=str(ROOT / "data/census/pair_census_m101_150.csv"),
        e2_census=str(ROOT / "data/census/e2_census_undecided_m101_150.csv"),
        isogeny_rank=[str(ROOT / "data/census/isogeny_rank_m101_150.csv")],
    )
    open_548 = sorted(mn for mn, v in st.items() if not v)
    assert len(open_548) == 548

    with (ROOT / "data/census/pair_census_m101_150.csv").open(newline="") as f:
        pair_map = {(int(r["m"]), int(r["n"])): r for r in csv.DictReader(f)}
    with (ROOT / "data/census/rootnumbers_open_m101_150.csv").open(newline="") as f:
        rn_map = {(int(r["m"]), int(r["n"])): r for r in csv.DictReader(f)}

    pool = {"uv": [], "uw": [], "vw": []}
    rn_mismatches = 0
    for mn in open_548:
        pr = pair_map[mn]
        for c in ("uv", "uw", "vw"):
            if pr[f"{c}_torsion"] != "4":
                continue
            if pr[f"{c}_rank_lower"] not in ("0", "-1"):
                continue
            E = build_pair_curve(pari, mn[0], mn[1], c)
            rn_fresh = int(pari.ellrootno(E))
            if mn in rn_map and rn_map[mn].get(f"{c}_rootno"):
                if int(rn_map[mn][f"{c}_rootno"]) != rn_fresh:
                    rn_mismatches += 1
            if rn_fresh == 1:
                pool[c].append((*mn, c))

    with (ROOT / "data/lvalues/lcert_m101_150.csv").open(newline="") as f:
        lcert_rows = list(csv.DictReader(f))
    tested = {(int(r["m"]), int(r["n"]), r["curve"]) for r in lcert_rows}
    with (ROOT / "data/lvalues/jobs/lcert_m101_150_jobs.csv").open(newline="") as f:
        jobs1 = {(int(r["m"]), int(r["n"]), r["curve"]) for r in csv.DictReader(f)}
    with (ROOT / "data/lvalues/jobs/r016_uw_untested.csv").open(newline="") as f:
        jobs2 = {(int(r["m"]), int(r["n"]), r["curve"]) for r in csv.DictReader(f)}

    assert jobs1.isdisjoint(jobs2)
    assert tested == (jobs1 | jobs2)
    assert len(tested) == 257

    breakdown = {}
    for c in ("uw", "uv", "vw"):
        pset = set(pool[c])
        t_in = pset & tested
        t_out = pset - tested
        extra = {x for x in tested if x[2] == c} - pset
        breakdown[c] = {
            "eligible": len(pset),
            "tested": len(t_in),
            "untested": len(t_out),
            "extra_outside_pool": len(extra),
        }

    cert_rows = [r for r in lcert_rows if r["certified"] == "True"]
    cert_by_curve = {c: sum(1 for r in cert_rows if r["curve"] == c) for c in ("uw", "uv", "vw")}
    cert_fibers = {(int(r["m"]), int(r["n"])) for r in cert_rows}
    assert cert_fibers.issubset(set(open_548))

    return {
        "open_after_r015": len(open_548),
        "fresh_rootno_mismatches": rn_mismatches,
        "jobs1_count": len(jobs1),
        "jobs2_count": len(jobs2),
        "lcert_csv_rows": len(lcert_rows),
        "pool_breakdown": breakdown,
        "certified_by_curve": cert_by_curve,
        "certified_distinct_fibers": len(cert_fibers),
        "final_settled": 1994 + len(cert_fibers),
        "final_open": 548 - len(cert_fibers),
    }


def phase_init():
    build_bin()
    pari = cypari2.Pari()
    pari.allocatemem(400 * 10**6, 2 * 10**9)

    E11 = pari.ellinit([0, -1, 1, -10, -20])
    N11, B11 = 11, 20
    Qd11, tail11, tail11_f = mp_qd_and_tail(N11, B11)
    aps11 = pari("(E,B)->my(v=vectorsmall(primepi(B)),i=0); forprime(p=2,B,v[i++]=ellap(E,p)); v")(E11, B11)
    inp11 = f"{N11} {B11} {len(aps11)} {Qd11}\n" + " ".join(str(int(x)) for x in aps11) + "\n"
    p11 = subprocess.run([str(BIN)], input=inp11, capture_output=True, text=True, check=True)
    v11 = dict(line.split(" ", 1) for line in p11.stdout.strip().splitlines())
    L11_lo_f = Fraction(v11["S_LO"]) - tail11_f
    L11_hi_f = Fraction(v11["S_HI"]) + tail11_f
    L11_ref = Fraction("0.25384186085591068433775892335090946104")
    assert L11_lo_f < L11_ref < L11_hi_f

    with (ROOT / "data/lvalues/e3_lcert_m2_150.csv").open(newline="") as f:
        e3_rows = list(csv.DictReader(f))
    with (ROOT / "data/lvalues/lcert_m101_150.csv").open(newline="") as f:
        r016_rows = list(csv.DictReader(f))

    small_10 = sorted(e3_rows, key=lambda r: int(r["terms"]))[:10]
    iv_check = check_mpmath_iv_crosscheck(pari, small_10)
    ap_curves = [(int(r["m"]), int(r["n"]), r["curve"]) for r in e3_rows[:10] + r016_rows[:10]]
    ap_check = check_ap_point_counting(pari, ap_curves)
    assert ap_check["mismatches"] == 0
    triage = check_r016_triage(pari)

    data = {
        "self_test_11a1": {"S_lo": v11["S_LO"], "S_hi": v11["S_HI"], "tail": tail11},
        "mpmath_iv_crosscheck": iv_check,
        "pure_python_ap_check": ap_check,
        "r016_triage": triage,
    }
    INIT_JSON.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print("phase_init PASS")


def phase_e3(start=0, end=None):
    build_bin()
    with (ROOT / "data/lvalues/e3_lcert_m2_150.csv").open(newline="") as f:
        rows = list(csv.DictReader(f))
    rows = rows[start:end]
    run_resumable_pool(rows, E3_JSONL, _eval_lcert_row, workers=4, progress_every=100)


def phase_zeros():
    with (ROOT / "data/lvalues/e3_lvalues_ambiguous_m2_150.csv").open(newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["L1_zero"] == "True"]
    run_resumable_pool(rows, ZEROS_JSONL, _eval_zero_row, workers=4, progress_every=50)


def phase_r016_small():
    build_bin()
    with (ROOT / "data/lvalues/lcert_m101_150.csv").open(newline="") as f:
        rows = [r for r in csv.DictReader(f) if int(r["terms"]) <= 35_000_000]
    run_resumable_pool(rows, R016_JSONL, _eval_lcert_row, workers=4, progress_every=25)


def phase_r016_uv(start=0, end=None):
    build_bin()
    with (ROOT / "data/lvalues/lcert_m101_150.csv").open(newline="") as f:
        rows = [r for r in csv.DictReader(f) if int(r["terms"]) > 35_000_000 and r["certified"] == "True"]
    rows = rows[start:end]
    run_resumable_pool(rows, R016_JSONL, _eval_lcert_row, workers=3, progress_every=1)


def phase_finalize():
    init_data = json.loads(INIT_JSON.read_text(encoding="utf-8"))
    e3_map = load_done_keys(E3_JSONL)
    zeros_map = load_done_keys(ZEROS_JSONL)
    r016_map = load_done_keys(R016_JSONL)

    with (ROOT / "data/lvalues/e3_lcert_m2_150.csv").open(newline="") as f:
        e3_rows = list(csv.DictReader(f))
    with (ROOT / "data/lvalues/lcert_m101_150.csv").open(newline="") as f:
        r016_rows = list(csv.DictReader(f))

    assert len(e3_map) == len(e3_rows) == 1150, f"missing E3 rows: {len(e3_map)}/{len(e3_rows)}"
    assert len(zeros_map) == 205, f"missing zero rows: {len(zeros_map)}/205"

    e3_res = list(e3_map.values())
    e3_100 = [r for r in e3_res if r["m"] <= 100]
    e3_150 = [r for r in e3_res if r["m"] > 100]
    assert len(e3_100) == 468 and len(e3_150) == 682
    assert all(r["ind_cert"] and r["partial_consistent_with_f64"] and r["intervals_overlap"] for r in e3_res)

    z_res = list(zeros_map.values())
    z_100 = [z for z in z_res if z["m"] <= 100]
    z_150 = [z for z in z_res if z["m"] > 100]
    assert len(z_100) == 56 and len(z_150) == 149
    assert all(z["below_1e_20"] for z in z_res)

    r016_summed = list(r016_map.values())
    cert_checked = [r for r in r016_summed if r["exp_cert"]]
    uncert_checked = [r for r in r016_summed if not r["exp_cert"]]
    assert len(cert_checked) == 133, f"expected 133 certified R-016 rows, got {len(cert_checked)}"
    assert all(r["ind_cert"] and r["partial_consistent_with_f64"] and r["intervals_overlap"] for r in cert_checked)
    assert all((not r["ind_cert"]) and r["partial_consistent_with_f64"] and r["intervals_overlap"] for r in uncert_checked)

    # Verify large uncertified uv rows metadata
    r016_large_uncert = [r for r in r016_rows if int(r["terms"]) > 35_000_000 and r["certified"] == "False"]
    pari = cypari2.Pari()
    pari.allocatemem(400 * 10**6, 2 * 10**9)
    large_uncert_meta_ok = True
    for r in r016_large_uncert:
        m, n, c = int(r["m"]), int(r["n"]), r["curve"]
        E = build_pair_curve(pari, m, n, c)
        N = int(pari.ellglobalred(E)[0])
        rn = int(pari.ellrootno(E))
        tors = int(pari.elltors(E)[0])
        _, tail_up, _ = mp_qd_and_tail(N, int(r["terms"]))
        if not (
            N == int(r["conductor"])
            and rn == 1
            and tors == 4
            and abs(float(r["S"])) <= float(r["tail_bound"]) + float(r["round_bound"])
            and abs(float(r["tail_bound"]) - tail_up) / max(tail_up, 1e-30) < 1e-6
        ):
            large_uncert_meta_ok = False
    assert large_uncert_meta_ok

    summary = {
        "self_test_11a1": init_data["self_test_11a1"],
        "mpmath_iv_crosscheck": init_data["mpmath_iv_crosscheck"],
        "pure_python_ap_check": init_data["pure_python_ap_check"],
        "r010": {
            "certified_count": len(e3_100),
            "all_independently_certified": all(r["ind_cert"] for r in e3_100),
            "all_bounds_consistent_with_f64": all(r["partial_consistent_with_f64"] and r["intervals_overlap"] for r in e3_100),
            "f64_serialization_exceeds_small_B_round_bound_rows": sum(not r["partial_consistent"] for r in e3_100),
            "min_margin": min(r["margin"] for r in e3_100),
            "max_interval_width": max(r["interval_width"] for r in e3_100),
            "numerical_zero_count": len(z_100),
            "all_zeros_below_1e_20": all(z["below_1e_20"] for z in z_100),
        },
        "r011": {
            "certified_count": len(e3_150),
            "all_independently_certified": all(r["ind_cert"] for r in e3_150),
            "all_bounds_consistent_with_f64": all(r["partial_consistent_with_f64"] and r["intervals_overlap"] for r in e3_150),
            "f64_serialization_exceeds_small_B_round_bound_rows": sum(not r["partial_consistent"] for r in e3_150),
            "min_margin": min(r["margin"] for r in e3_150),
            "max_interval_width": max(r["interval_width"] for r in e3_150),
            "numerical_zero_count": len(z_150),
            "all_zeros_below_1e_20": all(z["below_1e_20"] for z in z_150),
        },
        "r016": {
            "triage": init_data["r016_triage"],
            "certified_rows_checked": len(cert_checked),
            "all_133_certified_independently_confirmed": all(r["ind_cert"] for r in cert_checked),
            "f64_serialization_exceeds_small_B_round_bound_rows": sum(not r["partial_consistent"] for r in r016_summed),
            "min_certified_margin": min(r["margin"] for r in cert_checked),
            "max_certified_interval_width": max(r["interval_width"] for r in cert_checked),
            "non_certified_rows_summed": len(uncert_checked),
            "non_certified_rows_all_unconfirmed_as_expected": all(not r["ind_cert"] for r in uncert_checked),
            "non_certified_uw_checked": sum(1 for r in uncert_checked if r["curve"] == "uw"),
            "non_certified_vw_checked": sum(1 for r in uncert_checked if r["curve"] == "vw"),
            "non_certified_uv_summed": sum(1 for r in uncert_checked if r["curve"] == "uv"),
            "large_uncert_uv_metadata_checked": len(r016_large_uncert),
            "large_uncert_uv_metadata_ok": large_uncert_meta_ok,
        },
    }
    OUT.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print("ALL L-VALUE CHECKS PASSED! Summary written to", OUT)
    print(json.dumps(summary, indent=2))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("phase", choices=["init", "e3", "zeros", "r016-small", "r016-uv", "finalize"])
    p.add_argument("--start", type=int, default=0)
    p.add_argument("--end", type=int, default=None)
    a = p.parse_args()
    if a.phase == "init":
        phase_init()
    elif a.phase == "e3":
        phase_e3(a.start, a.end)
    elif a.phase == "zeros":
        phase_zeros()
    elif a.phase == "r016-small":
        phase_r016_small()
    elif a.phase == "r016-uv":
        phase_r016_uv(a.start, a.end)
    elif a.phase == "finalize":
        phase_finalize()


if __name__ == "__main__":
    main()
